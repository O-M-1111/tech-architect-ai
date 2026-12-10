from app.models import Mouse
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class MouseStrategy(ScoresJsonStrategy):
    category_slug = "mouse"
    spec_model = Mouse
    value_reference = 5000.0
    dimension_keys = ["tracking", "ergonomics", "build", "features", "value"]
    dimension_labels = {
        "tracking": "Tracking",
        "ergonomics": "Ergonomics",
        "build": "Build Quality",
        "features": "Features",
        "value": "Value",
    }
    usage_weights = {
        "gaming":  {"tracking": 0.40, "ergonomics": 0.20, "build": 0.15, "features": 0.10, "value": 0.15},
        "fps":     {"tracking": 0.45, "ergonomics": 0.25, "build": 0.10, "features": 0.05, "value": 0.15},
        "office":  {"tracking": 0.20, "ergonomics": 0.40, "build": 0.10, "features": 0.10, "value": 0.20},
        "general": {"tracking": 0.30, "ergonomics": 0.25, "build": 0.15, "features": 0.10, "value": 0.20},
        "default": {"tracking": 0.30, "ergonomics": 0.25, "build": 0.15, "features": 0.10, "value": 0.20},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        if ms.get("min_dpi") and (spec.max_dpi or 0) < int(ms["min_dpi"]):
            return False
        if ms.get("min_polling_hz") and (spec.polling_hz or 0) < int(ms["min_polling_hz"]):
            return False
        if ms.get("max_weight_g") and (spec.weight_g or 999) > int(ms["max_weight_g"]):
            return False
        if ms.get("wireless") is True:
            conn = (spec.connectivity or "").lower()
            if not any(k in conn for k in ("bluetooth", "2.4", "wireless", "lightspeed")):
                return False
        return True
