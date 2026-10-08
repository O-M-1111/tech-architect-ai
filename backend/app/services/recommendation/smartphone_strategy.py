from app.models import Smartphone
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class SmartphoneStrategy(ScoresJsonStrategy):
    category_slug = "smartphone"
    spec_model = Smartphone
    value_reference = 30000.0
    dimension_keys = ["performance", "camera", "battery", "display", "value"]
    dimension_labels = {
        "performance": "Performance",
        "camera": "Camera",
        "battery": "Battery",
        "display": "Display",
        "value": "Value",
    }
    usage_weights = {
        "gaming":  {"performance": 0.40, "camera": 0.10, "battery": 0.20, "display": 0.15, "value": 0.15},
        "camera":  {"performance": 0.15, "camera": 0.45, "battery": 0.10, "display": 0.15, "value": 0.15},
        "battery": {"performance": 0.15, "camera": 0.10, "battery": 0.45, "display": 0.10, "value": 0.20},
        "display": {"performance": 0.15, "camera": 0.15, "battery": 0.10, "display": 0.45, "value": 0.15},
        "general": {"performance": 0.25, "camera": 0.20, "battery": 0.20, "display": 0.20, "value": 0.15},
        "default": {"performance": 0.25, "camera": 0.20, "battery": 0.20, "display": 0.20, "value": 0.15},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        if ms.get("ram_gb") and (spec.ram_gb or 0) < int(ms["ram_gb"]):
            return False
        if ms.get("storage_gb") and (spec.storage_gb or 0) < int(ms["storage_gb"]):
            return False
        if ms.get("has_5g") is True and not spec.has_5g:
            return False
        if ms.get("min_refresh_hz") and (spec.refresh_hz or 0) < int(ms["min_refresh_hz"]):
            return False
        os_pref = str(ms.get("os", "")).strip().lower()
        if os_pref and os_pref not in {"", "any"} and os_pref not in (spec.os or "").lower():
            return False
        return True
