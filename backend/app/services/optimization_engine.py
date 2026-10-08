"""
Deterministic budget optimizer.

Not ML. Not LLM. Enumerates every (CPU, GPU) pair, greedily picks the
cheapest compatible motherboard, RAM, storage, PSU, case, cooler, then
keeps only valid builds within budget. Every returned build is verified
against the Phase 12 compatibility engine.
"""
import logging
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    CPU, Case, Cooler, GPU, Motherboard, PCComponent, PSU, Product,
    RAMKit, StorageDevice,
)
from app.schemas.optimization import (
    BuildComponentOut, BuildOut, OptimizationRequest, OptimizationResponse,
)
from app.services.compatibility_engine import engine as compatibility_engine

logger = logging.getLogger(__name__)

SPEC_TABLE = {
    "cpu": CPU, "gpu": GPU, "motherboard": Motherboard, "ram": RAMKit,
    "storage": StorageDevice, "psu": PSU, "case": Case, "cooler": Cooler,
}

BUILD_ORDER = ["cpu", "cooler", "motherboard", "ram", "gpu", "storage", "psu", "case"]

USAGE_PERF_WEIGHTS: dict[str, dict[str, float]] = {
    "gaming":        {"gpu": 0.60, "cpu": 0.25, "ram": 0.10, "storage": 0.05},
    "streaming":     {"gpu": 0.45, "cpu": 0.30, "ram": 0.15, "storage": 0.10},
    "ai/ml":         {"gpu": 0.50, "cpu": 0.20, "ram": 0.20, "storage": 0.10},
    "video editing": {"gpu": 0.40, "cpu": 0.30, "ram": 0.20, "storage": 0.10},
    "programming":   {"gpu": 0.20, "cpu": 0.45, "ram": 0.20, "storage": 0.15},
    "office":        {"gpu": 0.15, "cpu": 0.40, "ram": 0.25, "storage": 0.20},
    "general":       {"gpu": 0.30, "cpu": 0.30, "ram": 0.25, "storage": 0.15},
}
DEFAULT_PERF_WEIGHTS = USAGE_PERF_WEIGHTS["general"]

MIN_COST_PERF_FLOOR_RATIO = 0.60


@dataclass
class _Part:
    component_type: str
    pc_component_id: int
    product_id: int
    brand: str
    model: str
    price: float
    spec: dict[str, Any] = field(default_factory=dict)
    tdp_w: int | None = None
    perf: float | None = None


@dataclass
class _Build:
    cpu: _Part
    gpu: _Part
    mobo: _Part
    ram: _Part
    storage: _Part
    psu: _Part
    case: _Part
    cooler: _Part
    total_price: float
    perf_score: float
    value_score: float

    def all_parts(self) -> list[_Part]:
        return [self.cpu, self.cooler, self.mobo, self.ram,
                self.gpu, self.storage, self.psu, self.case]

    def component_ids(self) -> list[int]:
        return [p.pc_component_id for p in self.all_parts()]


def _load_parts(db: Session, component_type: str) -> list[_Part]:
    spec_model = SPEC_TABLE[component_type]
    rows = db.execute(
        select(PCComponent, Product, spec_model)
        .join(Product, PCComponent.product_id == Product.id)
        .join(spec_model, spec_model.pc_component_id == PCComponent.id)
        .where(PCComponent.component_type == component_type)
    ).all()

    out: list[_Part] = []
    for comp, product, spec in rows:
        spec_dict = {c.name: getattr(spec, c.name) for c in spec.__table__.columns}
        out.append(_Part(
            component_type=component_type,
            pc_component_id=comp.id,
            product_id=product.id,
            brand=product.brand,
            model=product.model,
            price=float(product.price_inr),
            spec=spec_dict,
            tdp_w=comp.tdp_w,
            perf=float(comp.performance_score) if comp.performance_score is not None else None,
        ))
    return out


def _perf_weights_for(usages: list[str]) -> dict[str, float]:
    if not usages:
        return DEFAULT_PERF_WEIGHTS
    merged = {"gpu": 0.0, "cpu": 0.0, "ram": 0.0, "storage": 0.0}
    hits = 0
    for u in usages:
        w = USAGE_PERF_WEIGHTS.get(u.strip().lower())
        if w:
            for k, v in w.items():
                merged[k] += v
            hits += 1
    if hits == 0:
        return DEFAULT_PERF_WEIGHTS
    return {k: v / hits for k, v in merged.items()}


def _gpu_perf(gpu: _Part, resolution: str) -> float:
    key = {
        "1080p": "perf_1080p",
        "1440p": "perf_1440p",
        "4k": "perf_4k",
    }.get(resolution.strip().lower(), "perf_1440p")
    return float(gpu.spec.get(key) or 0.0)


def _cpu_perf(cpu: _Part) -> float:
    cores = float(cpu.spec.get("cores") or 4)
    threads = float(cpu.spec.get("threads") or 4)
    boost = float(cpu.spec.get("boost_clock_ghz") or 4.0)
    return max(0.0, min(100.0, 30.0 + cores * 3.5 + threads * 1.0 + (boost - 4.0) * 5.0))


def _ram_perf(ram: _Part) -> float:
    cap = float(ram.spec.get("capacity_gb") or 16)
    speed = float(ram.spec.get("speed_mhz") or 4800)
    return max(0.0, min(100.0, 30.0 + cap * 0.6 + (speed - 4000) / 60.0))


def _storage_perf(storage: _Part) -> float:
    read = float(storage.spec.get("read_mbps") or 500)
    return max(0.0, min(100.0, 40.0 + read / 100.0))


def _composite_perf(b: _Build, resolution: str, weights: dict[str, float]) -> float:
    gpu_p = _gpu_perf(b.gpu, resolution)
    cpu_p = _cpu_perf(b.cpu)
    ram_p = _ram_perf(b.ram)
    st_p = _storage_perf(b.storage)
    return round(
        weights.get("gpu", 0.0) * gpu_p
        + weights.get("cpu", 0.0) * cpu_p
        + weights.get("ram", 0.0) * ram_p
        + weights.get("storage", 0.0) * st_p,
        2,
    )


def _value(perf: float, total: float) -> float:
    if total <= 0:
        return 0.0
    return round(perf * 100000.0 / total, 2)


def _cheapest(parts: list[_Part], predicate) -> _Part | None:
    valid = [p for p in parts if predicate(p)]
    if not valid:
        return None
    valid.sort(key=lambda p: (p.price, p.pc_component_id))
    return valid[0]


def _case_supports(case: _Part, mobo_ff: str) -> bool:
    support = str(case.spec.get("form_factor_support") or "").upper()
    return mobo_ff.upper() in support


def _cooler_supports(cooler: _Part, cpu_socket: str) -> bool:
    support = str(cooler.spec.get("socket_support") or "").upper()
    return cpu_socket.upper() in support


def _try_build(
    cpu: _Part,
    gpu: _Part,
    mobos: list[_Part],
    rams: list[_Part],
    storages: list[_Part],
    psus: list[_Part],
    cases: list[_Part],
    coolers: list[_Part],
    req: OptimizationRequest,
) -> _Build | None:
    cpu_socket = str(cpu.spec.get("socket") or "").upper()
    if not cpu_socket:
        return None

    mobo = _cheapest(
        mobos,
        lambda m: str(m.spec.get("socket") or "").upper() == cpu_socket,
    )
    if not mobo:
        return None

    mobo_ram_gen = str(mobo.spec.get("ram_generation") or "").upper()
    mobo_ff = str(mobo.spec.get("form_factor") or "").upper()

    ram = _cheapest(
        rams,
        lambda r: str(r.spec.get("generation") or "").upper() == mobo_ram_gen
        and int(r.spec.get("capacity_gb") or 0) >= req.ram_gb,
    )
    if not ram:
        return None

    storage = _cheapest(
        storages,
        lambda s: int(s.spec.get("capacity_gb") or 0) >= req.storage_gb,
    )
    if not storage:
        return None

    gpu_rec_psu = int(gpu.spec.get("recommended_psu_w") or 0)
    psu = _cheapest(psus, lambda p: int(p.spec.get("wattage") or 0) >= gpu_rec_psu)
    if not psu:
        return None

    cooler = _cheapest(
        coolers,
        lambda c: _cooler_supports(c, cpu_socket)
        and int(c.spec.get("tdp_rating_w") or 0) >= (cpu.tdp_w or 65),
    )
    if not cooler:
        return None

    gpu_len = int(gpu.spec.get("length_mm") or 0)
    cooler_h = int(cooler.spec.get("height_mm") or 0)

    case = _cheapest(
        cases,
        lambda c: _case_supports(c, mobo_ff)
        and int(c.spec.get("max_gpu_length_mm") or 0) >= gpu_len
        and int(c.spec.get("max_cooler_height_mm") or 0) >= cooler_h,
    )
    if not case:
        return None

    total = sum(p.price for p in [cpu, cooler, mobo, ram, gpu, storage, psu, case])
    if total > float(req.budget):
        return None

    weights = _perf_weights_for(req.primary_usage)
    b = _Build(
        cpu=cpu, gpu=gpu, mobo=mobo, ram=ram, storage=storage,
        psu=psu, case=case, cooler=cooler,
        total_price=total, perf_score=0.0, value_score=0.0,
    )
    b.perf_score = _composite_perf(b, req.resolution, weights)
    b.value_score = _value(b.perf_score, total)
    return b


def _apply_brand_filters(
    parts_by_type: dict[str, list[_Part]],
    req: OptimizationRequest,
) -> dict[str, list[_Part]]:
    pref = {k.lower(): v.lower() for k, v in (req.brand_preferences or {}).items()}
    if not pref:
        return parts_by_type
    filtered: dict[str, list[_Part]] = {}
    for ctype, parts in parts_by_type.items():
        wanted = pref.get(ctype)
        if wanted and wanted not in {"", "no preference"}:
            reduced = [p for p in parts if p.brand.lower() == wanted]
            filtered[ctype] = reduced or parts
        else:
            filtered[ctype] = parts
    return filtered


_MODE_META = {
    "performance": ("Performance Build", "Maximizes composite performance within budget."),
    "value":       ("Best Value Build", "Best performance per rupee at this budget tier."),
    "balanced":    ("Balanced Build", "Balanced trade-off between raw performance and cost efficiency."),
    "min_cost":    ("Budget Build", "Cheapest build within the performance floor for your workload."),
}


def _select_mode_build(
    mode: str,
    builds: list[_Build],
    max_perf: float,
    max_value: float,
) -> _Build | None:
    if not builds:
        return None
    if mode == "performance":
        return max(builds, key=lambda b: (b.perf_score, -b.total_price))
    if mode == "value":
        return max(builds, key=lambda b: (b.value_score, -b.total_price))
    if mode == "balanced":
        def balanced_score(b: _Build) -> float:
            p = b.perf_score / max_perf if max_perf > 0 else 0.0
            v = b.value_score / max_value if max_value > 0 else 0.0
            return 0.5 * p + 0.5 * v
        return max(builds, key=balanced_score)
    if mode == "min_cost":
        floor = max_perf * MIN_COST_PERF_FLOOR_RATIO
        eligible = [b for b in builds if b.perf_score >= floor] or builds
        return min(eligible, key=lambda b: (b.total_price, -b.perf_score))
    return None


class BudgetOptimizer:
    def optimize(self, db: Session, req: OptimizationRequest) -> OptimizationResponse:
        raw = {ctype: _load_parts(db, ctype) for ctype in SPEC_TABLE.keys()}
        parts_by_type = _apply_brand_filters(raw, req)

        cpus = parts_by_type.get("cpu", [])
        gpus = parts_by_type.get("gpu", [])
        mobos = parts_by_type.get("motherboard", [])
        rams = parts_by_type.get("ram", [])
        storages = parts_by_type.get("storage", [])
        psus = parts_by_type.get("psu", [])
        cases = parts_by_type.get("case", [])
        coolers = parts_by_type.get("cooler", [])

        if not all([cpus, gpus, mobos, rams, storages, psus, cases, coolers]):
            return OptimizationResponse(
                budget=req.budget,
                requirements=self._echo(req),
                builds=[],
                meta={
                    "reason": "One or more component categories are empty in the database.",
                    "candidates_considered": 0,
                },
            )

        candidates: list[_Build] = []
        for gpu in gpus:
            if gpu.price > float(req.budget) * 0.85:
                continue
            for cpu in cpus:
                build = _try_build(cpu, gpu, mobos, rams, storages, psus, cases, coolers, req)
                if build is not None:
                    candidates.append(build)

        if not candidates:
            return OptimizationResponse(
                budget=req.budget,
                requirements=self._echo(req),
                builds=[],
                meta={
                    "reason": "No valid build fits the budget with the given requirements.",
                    "candidates_considered": len(cpus) * len(gpus),
                },
            )

        max_perf = max(b.perf_score for b in candidates)
        max_value = max(b.value_score for b in candidates)

        requested_modes = [m for m in req.modes if m in _MODE_META] or list(_MODE_META.keys())
        selected: dict[str, _Build] = {}
        for mode in requested_modes:
            b = _select_mode_build(mode, candidates, max_perf, max_value)
            if b is not None:
                selected[mode] = b

        builds_out: list[BuildOut] = []
        for mode, b in selected.items():
            name, rationale = _MODE_META[mode]
            compat = compatibility_engine.check(db, b.component_ids())
            builds_out.append(BuildOut(
                mode=mode,
                name=name,
                total_price_inr=Decimal(f"{b.total_price:.2f}"),
                performance_score=b.perf_score,
                value_score=b.value_score,
                compatibility_status=compat.overall_status,
                compatibility_summary=compat.summary,
                compatibility_messages=[r.message for r in compat.results],
                component_ids=b.component_ids(),
                components=[
                    BuildComponentOut(
                        component_type=p.component_type,
                        pc_component_id=p.pc_component_id,
                        product_id=p.product_id,
                        brand=p.brand,
                        model=p.model,
                        price_inr=Decimal(f"{p.price:.2f}"),
                    )
                    for p in self._ordered_parts(b)
                ],
                rationale=rationale,
            ))

        return OptimizationResponse(
            budget=req.budget,
            requirements=self._echo(req),
            builds=builds_out,
            meta={
                "candidates_considered": len(cpus) * len(gpus),
                "valid_builds": len(candidates),
                "modes_returned": list(selected.keys()),
                "perf_weights_used": _perf_weights_for(req.primary_usage),
                "brand_filter_fallbacks": self._brand_fallbacks(raw, parts_by_type),
                "min_cost_floor_ratio": MIN_COST_PERF_FLOOR_RATIO,
            },
        )

    def _ordered_parts(self, b: _Build) -> list[_Part]:
        index = {p.component_type: p for p in b.all_parts()}
        return [index[t] for t in BUILD_ORDER if t in index]

    def _echo(self, req: OptimizationRequest) -> dict:
        return {
            "budget": str(req.budget),
            "primary_usage": req.primary_usage,
            "resolution": req.resolution,
            "ram_gb": req.ram_gb,
            "storage_gb": req.storage_gb,
            "upgrade_priority": req.upgrade_priority,
            "brand_preferences": req.brand_preferences,
        }

    def _brand_fallbacks(
        self,
        raw: dict[str, list[_Part]],
        filtered: dict[str, list[_Part]],
    ) -> list[str]:
        out = []
        for k, v in filtered.items():
            if len(v) != len(raw.get(k, [])):
                out.append(k)
        return out


engine = BudgetOptimizer()
