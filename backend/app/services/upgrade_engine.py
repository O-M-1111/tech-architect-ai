"""
Deterministic upgrade advisor.
Reuses Phase 12 compatibility gate and Phase 15 bottleneck engine.
"""
import logging
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.core.errors import BadRequestError
from app.schemas.upgrade import (
    CurrentBuildSummary,
    UpgradeAnalysisRequest,
    UpgradeAnalysisResponse,
    UpgradeOption,
)
from app.services.bottleneck_engine import engine as bottleneck_engine
from app.services.compatibility_engine import engine as compat_engine
from app.services.pc_loader import (
    LoadedPart,
    load_build_parts,
    load_candidates_by_type,
)

logger = logging.getLogger(__name__)


UPGRADEABLE_SLOTS = ("cpu", "gpu", "ram", "storage")
SLOT_LABELS = {"cpu": "CPU", "gpu": "GPU", "ram": "RAM", "storage": "Storage"}
SEVERITY_RANK = {"none": 0, "minor": 1, "major": 2, "unknown": 1}

RESOLUTION_KEYS = {
    "1080p": "perf_1080p",
    "1440p": "perf_1440p",
    "4k": "perf_4k",
}


def _slot_perf_score(part: LoadedPart, resolution: str) -> float:
    t = part.component_type
    if t == "cpu":
        cores = float(part.spec.get("cores") or 4)
        threads = float(part.spec.get("threads") or 4)
        boost = float(part.spec.get("boost_clock_ghz") or 4.0)
        return max(0.0, min(100.0, 30.0 + cores * 3.5 + threads * 1.0 + (boost - 4.0) * 5.0))
    if t == "gpu":
        key = RESOLUTION_KEYS.get(resolution.strip().lower(), "perf_1440p")
        raw = float(part.spec.get(key) or 0.0)
        return max(0.0, min(100.0, raw))
    if t == "ram":
        cap = float(part.spec.get("capacity_gb") or 16)
        speed = float(part.spec.get("speed_mhz") or 4800)
        return max(0.0, min(100.0, 30.0 + cap * 0.6 + (speed - 4000) / 60.0))
    if t == "storage":
        read = float(part.spec.get("read_mbps") or 500)
        return max(0.0, min(100.0, 40.0 + read / 100.0))
    return 60.0


def _score_option(o: UpgradeOption) -> float:
    bonus = 1.5 if o.bottleneck_severity_delta == "improved" else 1.0
    return o.impact_per_rupee * bonus


def _build_rationale(slot, current, candidate, perf_gain, extra_cost, base_verdict, new_verdict, delta):
    label = SLOT_LABELS.get(slot, slot.upper())
    change = f"{current.brand} {current.model} -> {candidate.brand} {candidate.model}"
    gain = f"+{perf_gain:.1f} performance points"
    if extra_cost > 0:
        cost = f"+Rs {int(extra_cost):,}"
    elif extra_cost < 0:
        cost = f"-Rs {int(-extra_cost):,} (cheaper)"
    else:
        cost = "same price"
    if delta == "improved":
        effect = f"improves the bottleneck verdict from {base_verdict} to {new_verdict}"
    else:
        effect = f"bottleneck verdict remains {base_verdict}"
    return f"{label} upgrade: {change}. {gain}, {cost}; {effect}."


class UpgradeEngine:
    def analyze(self, db: Session, req: UpgradeAnalysisRequest) -> UpgradeAnalysisResponse:
        if not req.component_ids:
            raise BadRequestError("No component_ids provided.")

        try:
            parts = load_build_parts(db, req.component_ids)
        except BadRequestError:
            raise
        except Exception as exc:
            raise BadRequestError(f"Could not load build: {exc}") from exc

        try:
            base_bt = bottleneck_engine.analyze(
                db, req.component_ids, req.resolution, req.primary_usage
            )
            base_verdict = base_bt["verdict"]
            base_severity = base_bt["severity"]
            base_summary = base_bt["summary"]
        except Exception as exc:
            logger.warning("Bottleneck baseline failed: %s", exc)
            base_verdict = "Unknown"
            base_severity = "unknown"
            base_summary = "Baseline bottleneck analysis unavailable."

        total_price = sum(p.price for p in parts.values())

        requested_slots = [s for s in req.include_slots if s in UPGRADEABLE_SLOTS]
        slots = [s for s in requested_slots if s in parts]
        raw_options: list[UpgradeOption] = []

        for slot in slots:
            current = parts[slot]
            current_perf = _slot_perf_score(current, req.resolution)

            try:
                candidates = load_candidates_by_type(db, slot)
            except Exception as exc:
                logger.warning("Candidate load failed for %s: %s", slot, exc)
                continue

            for cand in candidates:
                if cand.pc_component_id == current.pc_component_id:
                    continue

                cand_perf = _slot_perf_score(cand, req.resolution)
                perf_gain = round(cand_perf - current_perf, 2)
                if perf_gain <= 0:
                    continue

                extra_cost = Decimal(f"{cand.price:.2f}") - Decimal(f"{current.price:.2f}")
                if extra_cost < 0 and perf_gain < 5:
                    continue
                if req.upgrade_budget is not None and extra_cost > req.upgrade_budget:
                    continue

                new_ids = [p.pc_component_id for t, p in parts.items() if t != slot]
                new_ids.append(cand.pc_component_id)

                try:
                    compat = compat_engine.check(db, new_ids)
                except Exception as exc:
                    logger.debug("Compat check failed for %s cand %s: %s", slot, cand.pc_component_id, exc)
                    continue
                if compat.overall_status == "ERROR":
                    continue

                try:
                    new_bt = bottleneck_engine.analyze(
                        db, new_ids, req.resolution, req.primary_usage
                    )
                    new_verdict = new_bt["verdict"]
                    new_severity = new_bt["severity"]
                except Exception:
                    new_verdict = base_verdict
                    new_severity = base_severity

                before_rank = SEVERITY_RANK.get(base_severity, 1)
                after_rank = SEVERITY_RANK.get(new_severity, 1)
                if after_rank > before_rank:
                    continue
                delta = "improved" if after_rank < before_rank else "unchanged"

                if extra_cost > 0:
                    impact = round(perf_gain / (float(extra_cost) / 1000.0), 4)
                else:
                    impact = round(perf_gain, 4)

                rationale = _build_rationale(
                    slot, current, cand, perf_gain, extra_cost,
                    base_verdict, new_verdict, delta,
                )

                raw_options.append(UpgradeOption(
                    slot=slot,
                    current_component_id=current.pc_component_id,
                    current_product_id=current.product_id,
                    current_brand=current.brand,
                    current_model=current.model,
                    current_price_inr=Decimal(f"{current.price:.2f}"),
                    candidate_component_id=cand.pc_component_id,
                    candidate_product_id=cand.product_id,
                    candidate_brand=cand.brand,
                    candidate_model=cand.model,
                    candidate_price_inr=Decimal(f"{cand.price:.2f}"),
                    extra_cost_inr=extra_cost.quantize(Decimal("0.01")),
                    performance_gain=perf_gain,
                    bottleneck_before=base_verdict,
                    bottleneck_after=new_verdict,
                    bottleneck_severity_delta=delta,
                    impact_per_rupee=impact,
                    compatibility_status=compat.overall_status,
                    rationale=rationale,
                ))

        per_slot: dict[str, list[UpgradeOption]] = {}
        for o in raw_options:
            per_slot.setdefault(o.slot, []).append(o)

        trimmed: list[UpgradeOption] = []
        for slot, opts in per_slot.items():
            opts.sort(key=_score_option, reverse=True)
            trimmed.extend(opts[: req.max_candidates_per_slot])
        trimmed.sort(key=_score_option, reverse=True)

        summary = CurrentBuildSummary(
            component_count=len(parts),
            total_price_inr=Decimal(f"{total_price:.2f}"),
            verdict=base_verdict,
            severity=base_severity,
            summary=base_summary,
        )

        return UpgradeAnalysisResponse(
            current_build=summary,
            upgrade_budget=req.upgrade_budget,
            options=trimmed,
            meta={
                "resolution": req.resolution,
                "primary_usage": req.primary_usage,
                "slots_analyzed": slots,
                "candidates_evaluated": len(raw_options),
                "note": (
                    "Deterministic: every candidate is a same-slot component that "
                    "improves the per-slot performance score, passes the Phase 12 "
                    "compatibility engine, and does not worsen the Phase 15 bottleneck "
                    "verdict. impact_per_rupee = performance points per Rs 1,000 extra cost."
                ),
            },
        )


engine = UpgradeEngine()
