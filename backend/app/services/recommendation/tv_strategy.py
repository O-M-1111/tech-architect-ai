from app.models import TV
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class TVStrategy(ScoresJsonStrategy):
    category_slug = "tv"
    spec_model = TV
    value_reference = 80000.0
    dimension_keys = ["gaming", "movie", "sports", "value"]
    dimension_labels = {
        "gaming": "Gaming",
        "movie": "Movies",
        "sports": "Sports",
        "value": "Value",
    }
    usage_weights = {
        "movies":     {"gaming": 0.10, "movie": 0.55, "sports": 0.15, "value": 0.20},
        "gaming":     {"gaming": 0.55, "movie": 0.15, "sports": 0.10, "value": 0.20},
        "sports":     {"gaming": 0.10, "movie": 0.20, "sports": 0.50, "value": 0.20},
        "mixed use":  {"gaming": 0.25, "movie": 0.30, "sports": 0.25, "value": 0.20},
        "default":    {"gaming": 0.25, "movie": 0.30, "sports": 0.25, "value": 0.20},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        if ms.get("size_in") and abs(float(spec.size_in or 0) - float(ms["size_in"])) > 5:
            return False
        if ms.get("resolution") and str(ms["resolution"]).lower() not in (spec.resolution or "").lower():
            return False
        if ms.get("min_refresh_hz") and (spec.refresh_hz or 0) < int(ms["min_refresh_hz"]):
            return False
        if ms.get("hdmi_2_1") is True and not spec.hdmi_2_1:
            return False
        return True
