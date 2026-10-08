from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    CPU, Case, Cooler, GPU, Motherboard, PCComponent, PSU, Product,
    RAMKit, StorageDevice,
)
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import BaseStrategy, Candidate, _norm_weights
from app.services.recommendation.request_context import RecommendationContext


SPEC_TABLE = {
    "cpu": CPU,
    "gpu": GPU,
    "motherboard": Motherboard,
    "ram": RAMKit,
    "storage": StorageDevice,
    "psu": PSU,
    "case": Case,
    "cooler": Cooler,
}

DIMENSIONS_BY_TYPE: dict[str, list[str]] = {
    "gpu":         ["performance", "workload", "upgrade", "price_fit", "value"],
    "cpu":         ["performance", "workload", "upgrade", "price_fit", "value"],
    "motherboard": ["features", "upgrade", "price_fit", "value"],
    "ram":         ["capacity", "speed", "price_fit", "value"],
    "storage":     ["capacity", "speed", "price_fit", "value"],
    "psu":         ["power", "efficiency", "price_fit", "value"],
    "case":        ["clearance", "price_fit", "value"],
    "cooler":      ["cooling", "price_fit", "value"],
}

LABELS = {
    "performance": "Performance",
    "workload": "Workload Match",
    "upgrade": "Upgradability",
    "price_fit": "Budget Fit",
    "value": "Value",
    "features": "Features",
    "capacity": "Capacity",
    "speed": "Speed",
    "power": "Power Delivery",
    "efficiency": "Efficiency",
    "clearance": "Clearance",
    "cooling": "Cooling Capacity",
}

USAGE_WEIGHTS = {
    "gaming":      {"performance": 0.35, "workload": 0.20, "upgrade": 0.15, "price_fit": 0.15, "value": 0.15},
    "streaming":   {"performance": 0.30, "workload": 0.20, "upgrade": 0.15, "price_fit": 0.15, "value": 0.20},
    "ai/ml":       {"performance": 0.30, "workload": 0.25, "upgrade": 0.20, "price_fit": 0.10, "value": 0.15},
    "video editing": {"performance": 0.30, "workload": 0.25, "upgrade": 0.15, "price_fit": 0.15, "value": 0.15},
    "programming": {"performance": 0.25, "workload": 0.15, "upgrade": 0.15, "price_fit": 0.25, "value": 0.20},
    "office":      {"performance": 0.20, "workload": 0.15, "upgrade": 0.10, "price_fit": 0.30, "value": 0.25},
    "general":     {"performance": 0.25, "workload": 0.15, "upgrade": 0.15, "price_fit": 0.25, "value": 0.20},
    "default":     {"performance": 0.30, "workload": 0.20, "upgrade": 0.15, "price_fit": 0.15, "value": 0.20},
}


class PCStrategy(BaseStrategy):
    category_slug = "pc"
    usage_weights = USAGE_WEIGHTS
    default_usage = "default"

    def __init__(self) -> None:
        self.dimension_labels: dict[str, str] = LABELS

    def load_candidates(self, db: Session) -> list[Candidate]:
        out: list[Candidate] = []
        for ctype, spec_model in SPEC_TABLE.items():
            rows = db.execute(
                select(PCComponent, Product, spec_model)
                .join(Product, PCComponent.product_id == Product.id)
                .join(spec_model, spec_model.pc_component_id == PCComponent.id)
                .where(PCComponent.component_type == ctype)
            ).all()
            for comp, product, spec in rows:
                spec_dict = {col.name: getattr(spec, col.name) for col in spec.__table__.columns}
                out.append(
                    Candidate(
                        id=comp.id,
                        brand=product.brand,
                        model=product.model,
                        price=Decimal(product.price_inr),
                        data={
                            "component_type": ctype,
                            "spec": spec_dict,
                            "tdp_w": comp.tdp_w,
                            "performance_score": float(comp.performance_score or 0),
                        },
                        raw=comp,
                    )
                )
        return out

    def hard_filter(
        self,
        candidates: list[Candidate],
        prefs: RecommendationPreferences,
        context: RecommendationContext | None = None,
    ) -> list[Candidate]:
        ctype = str(prefs.min_specs.get("component_type", "")).strip().lower()
        if not ctype or ctype not in SPEC_TABLE:
            raise ValueError(
                "PC recommendation requires min_specs.component_type in "
                f"{{{', '.join(SPEC_TABLE.keys())}}}"
            )
        if context is not None:
            context.dimension_keys = list(DIMENSIONS_BY_TYPE[ctype])

        brand_pref = (prefs.brand_preference or "").strip().lower()
        out = []
        for c in candidates:
            if c.data["component_type"] != ctype:
                continue
            if prefs.budget_max is not None and c.price > prefs.budget_max:
                continue
            if prefs.budget_min is not None and c.price < prefs.budget_min:
                continue
            if brand_pref and brand_pref not in {"", "no preference"}:
                if c.brand.lower() != brand_pref:
                    continue
            out.append(c)
        return out

    def default_weights(self, prefs: RecommendationPreferences) -> dict[str, float]:
        """Override: derive dimensions from component_type in min_specs."""
        ctype = str(prefs.min_specs.get("component_type", "")).strip().lower()
        dims = list(DIMENSIONS_BY_TYPE.get(ctype, []))
        if not dims:
            return {}

        merged = {d: 0.0 for d in dims}
        matched = 0
        for usage in prefs.primary_usage:
            w = self.usage_weights.get(usage.strip().lower())
            if not w:
                continue
            for k, v in w.items():
                if k in merged:
                    merged[k] += v
            matched += 1
        if matched == 0:
            fallback = self.usage_weights.get(self.default_usage) or {d: 1.0 for d in dims}
            return _norm_weights({d: float(fallback.get(d, 1.0)) for d in dims})
        return _norm_weights(merged)

    def score_dimensions(
        self,
        c: Candidate,
        prefs: RecommendationPreferences,
        context: RecommendationContext | None = None,
    ) -> dict[str, tuple[float, str]]:
        ctype = c.data["component_type"]
        spec = c.data["spec"]
        price_fit = self._price_fit(c.price, prefs)
        value = self._value(c)
        out: dict[str, tuple[float, str]] = {}

        if ctype == "gpu":
            target_res = str(prefs.min_specs.get("resolution", "1440p")).lower()
            perf_raw = {
                "1080p": float(spec.get("perf_1080p") or 60),
                "1440p": float(spec.get("perf_1440p") or 50),
                "4k":    float(spec.get("perf_4k") or 40),
            }
            perf = perf_raw.get(target_res, perf_raw["1440p"])
            workload = 90.0 if any(u.lower() == "gaming" for u in prefs.primary_usage) else 70.0
            upgrade = min(100.0, float(spec.get("vram_gb") or 0) * 6.0)
            out["performance"] = (perf, f"{int(perf)} FPS class at {target_res.upper()}")
            out["workload"] = (workload, "Well-matched to your primary workload")
            out["upgrade"] = (upgrade, f"{spec.get('vram_gb')}GB VRAM gives good future headroom")
            out["price_fit"] = (price_fit, self._price_fit_reason(c.price, prefs))
            out["value"] = (value, f"Delivers strong performance per rupee at \u20b9{int(c.price):,}")
            return out

        if ctype == "cpu":
            cores = float(spec.get("cores") or 4)
            boost = float(spec.get("boost_clock_ghz") or 4.0)
            perf = min(100.0, 40.0 + cores * 3.5 + (boost - 4.0) * 6.0)
            workload = 92.0 if any(u.lower() in {"gaming", "ai/ml", "video editing"} for u in prefs.primary_usage) else 72.0
            upgrade = min(100.0, cores * 5.0 + float(spec.get("threads") or 4) * 1.5)
            out["performance"] = (perf, f"{int(cores)} cores / {spec.get('threads')} threads, boost {boost}GHz")
            out["workload"] = (workload, "Core count matches your workloads well")
            out["upgrade"] = (upgrade, "Solid multi-thread headroom for future tasks")
            out["price_fit"] = (price_fit, self._price_fit_reason(c.price, prefs))
            out["value"] = (value, f"Balanced price-to-performance at \u20b9{int(c.price):,}")
            return out

        dims = DIMENSIONS_BY_TYPE.get(ctype, [])
        for dim in dims:
            if dim == "price_fit":
                out[dim] = (price_fit, self._price_fit_reason(c.price, prefs))
            elif dim == "value":
                out[dim] = (value, f"Good value at \u20b9{int(c.price):,}")
            else:
                out[dim] = (self._generic_spec_score(dim, spec), f"{LABELS.get(dim, dim)} looks solid")
        return out

    @staticmethod
    def _price_fit(price: Decimal, prefs: RecommendationPreferences) -> float:
        if prefs.budget_max is None:
            return 70.0
        b = float(prefs.budget_max)
        p = float(price)
        if p > b:
            return 0.0
        return round(min(100.0, 100.0 * p / b), 2)

    def _price_fit_reason(self, price: Decimal, prefs: RecommendationPreferences) -> str:
        if prefs.budget_max is None:
            return "No budget cap provided"
        b = float(prefs.budget_max)
        p = float(price)
        pct = round(p / b * 100)
        return f"Uses {pct}% of your \u20b9{int(b):,} budget"

    @staticmethod
    def _value(c: Candidate) -> float:
        perf = float(c.data.get("performance_score") or 60.0)
        per_10k = perf / max(1.0, float(c.price) / 10000.0)
        return round(max(0.0, min(100.0, per_10k)), 2)

    @staticmethod
    def _generic_spec_score(dim: str, spec: dict) -> float:
        mapping = {
            "features":       ("ram_slots", 4.0),
            "capacity":       ("capacity_gb", 30.0),
            "speed":          ("speed_mhz", 15.0),
            "power":          ("wattage", 1.5),
            "efficiency":     None,
            "clearance":      ("max_gpu_length_mm", 2.5),
            "cooling":        ("tdp_rating_w", 3.0),
        }
        if dim == "efficiency":
            e = str(spec.get("efficiency", "")).lower()
            return 90.0 if "gold" in e else 78.0 if "bronze" in e else 70.0
        entry = mapping.get(dim)
        if not entry:
            return 60.0
        key, scale = entry
        return round(min(100.0, float(spec.get(key) or 0) * scale), 2)
