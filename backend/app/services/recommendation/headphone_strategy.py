from app.models import Headphone
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class HeadphoneStrategy(ScoresJsonStrategy):
    category_slug = "headphone"
    spec_model = Headphone
    value_reference = 10000.0
    dimension_keys = ["gaming", "music", "anc", "mic", "comfort", "value"]
    dimension_labels = {
        "gaming": "Gaming",
        "music": "Music",
        "anc": "Noise Cancellation",
        "mic": "Microphone",
        "comfort": "Comfort",
        "value": "Value",
    }
    usage_weights = {
        "gaming": {"gaming": 0.35, "music": 0.15, "anc": 0.10, "mic": 0.20, "comfort": 0.10, "value": 0.10},
        "music":  {"gaming": 0.10, "music": 0.45, "anc": 0.20, "mic": 0.05, "comfort": 0.10, "value": 0.10},
        "movies": {"gaming": 0.05, "music": 0.30, "anc": 0.35, "mic": 0.05, "comfort": 0.15, "value": 0.10},
        "calls":  {"gaming": 0.05, "music": 0.15, "anc": 0.25, "mic": 0.35, "comfort": 0.15, "value": 0.05},
        "default": {"gaming": 0.20, "music": 0.25, "anc": 0.20, "mic": 0.15, "comfort": 0.10, "value": 0.10},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        if ms.get("has_anc") is True and not spec.has_anc:
            return False
        conn = str(ms.get("connection", "")).strip().lower()
        if conn and conn not in {"", "no preference", "any"} and conn != (spec.connection or "").lower():
            return False
        if ms.get("max_weight_g") and (spec.weight_g or 999) > int(ms["max_weight_g"]):
            return False
        return True
