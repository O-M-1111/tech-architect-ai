"""
Deterministic multi-category setup builder.

Orchestrates:
    - Phase 13 OptimizationEngine (for the PC slot)
    - Phase 11 RecommendationEngine (for monitor / headphone / speaker / TV)
    - Phase 12 CompatibilityEngine (via the PC BuildOut)

Budget allocation percentages are hand-authored per usage profile.
"""
import logging
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Product, TV
from app.schemas.optimization import BuildOut, OptimizationRequest
from app.schemas.recommendation import RecommendationPreferences
from app.schemas.setup import (
    AllocationEntry,
    CrossCheck,
    OptimizationSuggestion,
    SetupBuildRequest,
    SetupBuildResponse,
    SetupProductItem,
)
from app.services.optimization_engine import engine as optimize_engine
from app.services.pc_loader import load_build_parts
from app.services.recommendation import engine as rec_engine

logger = logging.getLogger(__name__)


ALL_CATEGORIES = ["pc", "monitor", "keyboard", "mouse", "headphone", "speaker", "tv"]
CONSUMER_CATEGORIES = ["monitor", "keyboard", "mouse", "headphone", "speaker", "tv"]
UNSUPPORTED_CATEGORIES: list[str] = []


SETUP_PROFILES: dict[str, dict[str, float]] = {
    "gaming":        {"pc": 0.52, "monitor": 0.16, "keyboard": 0.04, "mouse": 0.03, "headphone": 0.06, "speaker": 0.04, "tv": 0.15},
    "streaming":     {"pc": 0.48, "monitor": 0.16, "keyboard": 0.04, "mouse": 0.03, "headphone": 0.07, "speaker": 0.04, "tv": 0.18},
    "ai/ml":         {"pc": 0.70, "monitor": 0.10, "keyboard": 0.04, "mouse": 0.03, "headphone": 0.04, "speaker": 0.03, "tv": 0.06},
    "video editing": {"pc": 0.65, "monitor": 0.14, "keyboard": 0.05, "mouse": 0.03, "headphone": 0.05, "speaker": 0.03, "tv": 0.05},
    "programming":   {"pc": 0.56, "monitor": 0.20, "keyboard": 0.07, "mouse": 0.04, "headphone": 0.06, "speaker": 0.03, "tv": 0.04},
    "office":        {"pc": 0.52, "monitor": 0.20, "keyboard": 0.06, "mouse": 0.04, "headphone": 0.05, "speaker": 0.03, "tv": 0.10},
    "general":       {"pc": 0.52, "monitor": 0.16, "keyboard": 0.05, "mouse": 0.04, "headphone": 0.07, "speaker": 0.04, "tv": 0.12},
    "default":       {"pc": 0.52, "monitor": 0.16, "keyboard": 0.05, "mouse": 0.04, "headphone": 0.07, "speaker": 0.04, "tv": 0.12},
}

MINIMUM_PROFILE = {"pc": 0.80, "monitor": 0.20, "keyboard": 0.0, "mouse": 0.0, "headphone": 0.0, "speaker": 0.0, "tv": 0.0}

MODE_TO_OPTIMIZER_MODE = {
    "balanced": "balanced",
    "value": "value",
    "performance": "performance",
    "minimum": "min_cost",
}

TOPUP_PRIORITY: dict[str, list[str]] = {
    "gaming":        ["pc", "monitor", "tv", "headphone", "keyboard", "mouse", "speaker"],
    "streaming":     ["pc", "tv", "monitor", "headphone", "keyboard", "mouse", "speaker"],
    "ai/ml":         ["pc", "monitor", "headphone", "keyboard", "mouse", "speaker", "tv"],
    "video editing": ["pc", "monitor", "headphone", "keyboard", "mouse", "speaker", "tv"],
    "programming":   ["pc", "monitor", "keyboard", "mouse", "headphone", "speaker", "tv"],
    "office":        ["pc", "monitor", "tv", "keyboard", "mouse", "headphone", "speaker"],
    "general":       ["pc", "monitor", "tv", "headphone", "keyboard", "mouse", "speaker"],
    "default":       ["pc", "monitor", "tv", "headphone", "keyboard", "mouse", "speaker"],
}

MIN_REMAINING_FOR_TOPUP_PCT = Decimal("0.05")


def _pick_usage_key(usages: list[str]) -> str:
    for u in usages:
        key = (u or "").strip().lower()
        if key in SETUP_PROFILES:
            return key
    return "default"


def _weighted_profile(usages: list[str]) -> dict[str, float]:
    keys = [(u or "").strip().lower() for u in usages]
    keys = [k for k in keys if k in SETUP_PROFILES]
    if not keys:
        return dict(SETUP_PROFILES["default"])
    acc = {c: 0.0 for c in ALL_CATEGORIES}
    for k in keys:
        for c, v in SETUP_PROFILES[k].items():
            acc[c] += v
    n = len(keys)
    return {c: v / n for c, v in acc.items()}


def _apply_mode(profile: dict[str, float], mode: str) -> dict[str, float]:
    if mode == "minimum":
        return dict(MINIMUM_PROFILE)
    if mode == "performance":
        adj = {"pc": +0.10, "monitor": -0.03, "tv": -0.05, "headphone": -0.01, "speaker": -0.01}
        return {c: max(0.0, profile.get(c, 0.0) + adj.get(c, 0.0)) for c in ALL_CATEGORIES}
    return dict(profile)


def _resolve_included(req: SetupBuildRequest) -> list[str]:
    if req.include is not None:
        base = [c.strip().lower() for c in req.include if c.strip().lower() in ALL_CATEGORIES]
    elif req.mode == "minimum":
        base = ["pc", "monitor"]
    else:
        base = list(ALL_CATEGORIES)
    excluded = {c.strip().lower() for c in req.exclude}
    return [c for c in base if c == "pc" or c not in excluded]


def _allocate(total: Decimal, profile: dict[str, float], included: list[str]) -> dict[str, Decimal]:
    subset = {c: profile.get(c, 0.0) for c in included}
    total_pct = sum(subset.values())
    if total_pct <= 0:
        even = total / Decimal(len(included))
        return {c: even.quantize(Decimal("0.01")) for c in included}
    out = {}
    for c, p in subset.items():
        share = Decimal(str(p / total_pct))
        out[c] = (total * share).quantize(Decimal("0.01"))
    return out


def _build_pc(db: Session, req: SetupBuildRequest, budget: Decimal):
    opt_mode = MODE_TO_OPTIMIZER_MODE.get(req.mode, "balanced")
    opt_req = OptimizationRequest(
        budget=budget,
        primary_usage=req.primary_usage,
        resolution=req.resolution,
        ram_gb=req.ram_gb,
        storage_gb=req.storage_gb,
        upgrade_priority=req.upgrade_priority,
        brand_preferences=req.brand_preferences,
        modes=[opt_mode],
    )
    result = optimize_engine.optimize(db, opt_req)
    if not result.builds:
        return None, Decimal("0")
    b = result.builds[0]
    return b, b.total_price_inr


def _build_consumer(db: Session, category: str, req: SetupBuildRequest, budget: Decimal):
    min_specs: dict[str, Any] = {}
    if category == "monitor":
        min_specs["resolution"] = req.resolution
        if any(u.strip().lower() == "gaming" for u in req.primary_usage):
            min_specs["min_refresh_hz"] = 120
    if category == "tv":
        min_specs["resolution"] = "4K"

    prefs = RecommendationPreferences(
        budget_max=budget,
        primary_usage=[u for u in req.primary_usage],
        min_specs=min_specs,
        brand_preference=req.brand_preferences.get(category),
        limit=1,
    )
    response = rec_engine.recommend(db, category, prefs)
    if not response.results:
        return None, Decimal("0")
    r = response.results[0]
    item = SetupProductItem(
        category=category,
        product_id=r.id,
        brand=r.brand,
        model=r.model,
        price_inr=r.price_inr,
        score=r.score,
        why=r.why,
    )
    return item, r.price_inr


def _find_gpu_component_id(pc_build: BuildOut) -> int | None:
    for comp in pc_build.components:
        if comp.component_type == "gpu":
            return comp.pc_component_id
    return None


def _cross_checks(db: Session, pc_build: BuildOut | None, products: list[SetupProductItem], req: SetupBuildRequest):
    checks: list[CrossCheck] = []
    if not pc_build:
        return checks

    gpu_id = _find_gpu_component_id(pc_build)
    if not gpu_id:
        return checks

    monitor = next((p for p in products if p.category == "monitor"), None)
    if monitor:
        try:
            parts = load_build_parts(db, [gpu_id])
            gpu_spec = parts["gpu"].spec
        except Exception:
            gpu_spec = {}
        perf_key = {"1080p": "perf_1080p", "1440p": "perf_1440p", "4k": "perf_4k"}.get(
            req.resolution.strip().lower(), "perf_1440p"
        )
        gpu_fps = float(gpu_spec.get(perf_key) or 0)

        if gpu_fps >= 80:
            checks.append(CrossCheck(rule="gpu_monitor_resolution", status="PASS",
                message=f"GPU delivers ~{int(gpu_fps)} FPS at {req.resolution.upper()} - well matched to a high-refresh monitor."))
        elif gpu_fps >= 60:
            checks.append(CrossCheck(rule="gpu_monitor_resolution", status="PASS",
                message=f"GPU delivers ~{int(gpu_fps)} FPS at {req.resolution.upper()} - meets the 60 FPS baseline."))
        elif gpu_fps >= 45:
            checks.append(CrossCheck(rule="gpu_monitor_resolution", status="WARNING",
                message=f"GPU delivers ~{int(gpu_fps)} FPS at {req.resolution.upper()} - playable but below the monitor's refresh target."))
        else:
            checks.append(CrossCheck(rule="gpu_monitor_resolution", status="ERROR",
                message=f"GPU only delivers ~{int(gpu_fps)} FPS at {req.resolution.upper()} - underpowered for this monitor."))

    tv = next((p for p in products if p.category == "tv"), None)
    if tv:
        product = db.scalar(select(Product).where(Product.id == tv.product_id))
        spec = db.scalar(select(TV).where(TV.product_id == product.id)) if product else None
        if spec:
            gaming_intent = any(u.strip().lower() == "gaming" for u in req.primary_usage)
            if gaming_intent:
                if spec.hdmi_2_1 and spec.vrr:
                    checks.append(CrossCheck(rule="pc_tv_hdmi_2_1", status="PASS",
                        message="TV supports HDMI 2.1 and VRR - capable of 4K120 gaming from the PC without tearing."))
                else:
                    checks.append(CrossCheck(rule="pc_tv_hdmi_2_1", status="WARNING",
                        message="TV lacks HDMI 2.1 and/or VRR - 4K120 and variable refresh from the PC will not work at full capability."))

    return checks


def _suggestions(allocation: list[AllocationEntry], remaining: Decimal, req: SetupBuildRequest):
    if remaining <= 0:
        return []

    usage_key = _pick_usage_key(req.primary_usage)
    priority = TOPUP_PRIORITY.get(usage_key, TOPUP_PRIORITY["default"])
    alloc_by_cat = {a.category: a for a in allocation}

    suggestions: list[OptimizationSuggestion] = []
    for cat in priority:
        entry = alloc_by_cat.get(cat)
        if not entry:
            continue
        headroom = entry.allocated_inr - entry.spent_inr
        if entry.allocated_inr > 0 and headroom > entry.allocated_inr * Decimal("0.15"):
            suggestions.append(OptimizationSuggestion(
                category=cat,
                action="upgrade",
                suggested_extra_budget=headroom,
                reason=f"{cat} used only Rs {entry.spent_inr} of its Rs {entry.allocated_inr} allocation. Upgrading here is the highest-impact next step for '{usage_key}'.",
            ))
        if len(suggestions) >= 2:
            break

    if not suggestions:
        suggestions.append(OptimizationSuggestion(
            category="pc",
            action="reallocate",
            suggested_extra_budget=remaining,
            reason="Budget is nearly fully utilized. Applying the remaining amount to the PC usually yields the largest performance gain.",
        ))
    return suggestions


def _topup(db, req, pc_build, pc_spent, products, spent_map, remaining):
    usage_key = _pick_usage_key(req.primary_usage)
    for cat in TOPUP_PRIORITY.get(usage_key, TOPUP_PRIORITY["default"]):
        if cat == "pc":
            if not pc_build:
                continue
            new_budget = pc_spent + remaining
            new_build, new_spent = _build_pc(db, req, new_budget)
            if new_build and new_spent > pc_spent:
                spent_map["pc"] = new_spent
                return new_build, new_spent, products, spent_map, f"topped_up:{cat}"
        elif cat in CONSUMER_CATEGORIES:
            existing = next((p for p in products if p.category == cat), None)
            if not existing:
                continue
            new_budget = existing.price_inr + remaining
            new_item, new_spent = _build_consumer(db, cat, req, new_budget)
            if new_item and new_item.price_inr > existing.price_inr:
                products = [new_item if p.category == cat else p for p in products]
                spent_map[cat] = new_spent
                return pc_build, pc_spent, products, spent_map, f"topped_up:{cat}"
    return pc_build, pc_spent, products, spent_map, "no_category_had_room"


class SetupBuilder:
    def build(self, db: Session, req: SetupBuildRequest) -> SetupBuildResponse:
        included = _resolve_included(req)
        base_profile = _weighted_profile(req.primary_usage)
        adjusted = _apply_mode(base_profile, req.mode)
        cat_budgets = _allocate(req.budget, adjusted, included)

        pc_build: BuildOut | None = None
        pc_spent = Decimal("0")
        if "pc" in included:
            pc_build, pc_spent = _build_pc(db, req, cat_budgets["pc"])

        products: list[SetupProductItem] = []
        spent_map: dict[str, Decimal] = {}
        if pc_build:
            spent_map["pc"] = pc_spent

        for cat in CONSUMER_CATEGORIES:
            if cat not in included:
                continue
            cat_budget = cat_budgets.get(cat, Decimal("0"))
            if cat_budget <= 0:
                continue
            item, spent = _build_consumer(db, cat, req, cat_budget)
            if item:
                products.append(item)
                spent_map[cat] = spent

        total_spent = sum(spent_map.values(), Decimal("0"))
        remaining = req.budget - total_spent

        topup_meta: dict[str, Any] = {"attempted": False, "outcome": None}
        if req.optimize_with_remaining:
            if remaining > req.budget * MIN_REMAINING_FOR_TOPUP_PCT:
                topup_meta["attempted"] = True
                pc_build, pc_spent, products, spent_map, outcome = _topup(
                    db, req, pc_build, pc_spent, products, spent_map, remaining
                )
                topup_meta["outcome"] = outcome
                total_spent = sum(spent_map.values(), Decimal("0"))
                remaining = req.budget - total_spent
            else:
                topup_meta["attempted"] = True
                topup_meta["outcome"] = "remaining_below_threshold"

        allocation: list[AllocationEntry] = []
        for cat in included:
            allocated = cat_budgets.get(cat, Decimal("0"))
            spent = spent_map.get(cat, Decimal("0"))
            pct = float((spent / req.budget) * 100) if req.budget > 0 else 0.0
            if allocated <= 0:
                note = "Category excluded by mode."
            elif spent <= 0:
                note = "No matching candidates within allocation."
            elif spent <= allocated * Decimal("0.85"):
                note = f"Underspent - {int((1 - spent / allocated) * 100)}% headroom."
            else:
                note = "Well utilized."
            allocation.append(AllocationEntry(
                category=cat, allocated_inr=allocated, spent_inr=spent,
                pct_of_total=round(pct, 2), note=note,
            ))

        cross_checks = _cross_checks(db, pc_build, products, req)
        suggestions = _suggestions(allocation, remaining, req)

        used = float(total_spent)
        budget_f = float(req.budget)
        usage_key = _pick_usage_key(req.primary_usage)
        rationale = (
            f"Setup built with '{req.mode}' mode for '{usage_key}' workloads. "
            f"Allocated across {len(included)} categories: "
            + ", ".join(f"{c} Rs {int(cat_budgets[c])}" for c in included)
            + f". Total spend Rs {int(used)} of Rs {int(budget_f)} ({round(used / budget_f * 100)}%). "
            + (f"Remaining Rs {int(remaining)} - see optimization_suggestions." if remaining > 0 else "Budget fully utilized.")
        )

        return SetupBuildResponse(
            mode=req.mode,
            total_budget=req.budget,
            total_spent=total_spent,
            remaining_budget=remaining,
            included_categories=included,
            allocation=allocation,
            pc=pc_build,
            products=products,
            cross_checks=cross_checks,
            optimization_suggestions=suggestions,
            rationale=rationale,
            meta={
                "usage_key": usage_key,
                "allocation_profile_used": adjusted,
                "raw_category_budgets_inr": {c: str(v) for c, v in cat_budgets.items()},
                "topup": topup_meta,
                "unsupported_categories": UNSUPPORTED_CATEGORIES,
                "note": "All setup categories in the project brief are supported, including keyboard and mouse.",
            },
        )


engine = SetupBuilder()
