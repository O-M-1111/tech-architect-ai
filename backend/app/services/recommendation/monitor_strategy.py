from app.models import Monitor
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class MonitorStrategy(ScoresJsonStrategy):
    category_slug = "monitor"
    spec_model = Monitor
    value_reference = 30000.0
    dimension_keys = ["gaming", "productivity", "color", "value"]
    dimension_labels = {
        "gaming": "Gaming",
        "productivity": "Productivity",
        "color": "Color Accuracy",
        "value": "Value",
    }
    usage_weights = {
        "gaming":             {"gaming": 0.50, "productivity": 0.15, "color": 0.15, "value": 0.20},
        "editing":            {"gaming": 0.15, "productivity": 0.25, "color": 0.45, "value": 0.15},
        "programming":        {"gaming": 0.10, "productivity": 0.55, "color": 0.15, "value": 0.20},
        "content creation":   {"gaming": 0.15, "productivity": 0.25, "color": 0.45, "value": 0.15},
        "default":            {"gaming": 0.30, "productivity": 0.30, "color": 0.20, "value": 0.20},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        if ms.get("size_in") and abs(float(spec.size_in or 0) - float(ms["size_in"])) > 3:
            return False
        if ms.get("resolution") and str(ms["resolution"]).lower() not in (spec.resolution or "").lower():
            return False
        if ms.get("min_refresh_hz") and (spec.refresh_hz or 0) < int(ms["min_refresh_hz"]):
            return False
        panel_pref = str(ms.get("panel", "")).strip().lower()
        if panel_pref and panel_pref not in {"", "no preference"} and panel_pref != (spec.panel or "").lower():
            return False
        return True
