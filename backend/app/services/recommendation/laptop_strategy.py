from app.models import Laptop
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class LaptopStrategy(ScoresJsonStrategy):
    category_slug = "laptop"
    spec_model = Laptop
    value_reference = 80000.0
    dimension_keys = ["performance", "display", "battery", "portability", "value"]
    dimension_labels = {
        "performance": "Performance",
        "display": "Display",
        "battery": "Battery",
        "portability": "Portability",
        "value": "Value",
    }
    usage_weights = {
        "gaming":      {"performance": 0.45, "display": 0.20, "battery": 0.05, "portability": 0.10, "value": 0.20},
        "creative":    {"performance": 0.35, "display": 0.35, "battery": 0.10, "portability": 0.05, "value": 0.15},
        "programming": {"performance": 0.30, "display": 0.20, "battery": 0.20, "portability": 0.15, "value": 0.15},
        "battery":     {"performance": 0.15, "display": 0.10, "battery": 0.45, "portability": 0.15, "value": 0.15},
        "general":     {"performance": 0.25, "display": 0.20, "battery": 0.20, "portability": 0.15, "value": 0.20},
        "default":     {"performance": 0.25, "display": 0.20, "battery": 0.20, "portability": 0.15, "value": 0.20},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        if ms.get("ram_gb") and (spec.ram_gb or 0) < int(ms["ram_gb"]):
            return False
        if ms.get("storage_gb") and (spec.storage_gb or 0) < int(ms["storage_gb"]):
            return False
        if ms.get("min_refresh_hz") and (spec.refresh_hz or 0) < int(ms["min_refresh_hz"]):
            return False
        if ms.get("dedicated_gpu") is True and not spec.dedicated_gpu:
            return False
        if ms.get("max_weight_kg") and float(spec.weight_kg or 99) > float(ms["max_weight_kg"]):
            return False
        os_pref = str(ms.get("os", "")).strip().lower()
        if os_pref and os_pref not in {"", "any"} and os_pref not in (spec.os or "").lower():
            return False
        return True
