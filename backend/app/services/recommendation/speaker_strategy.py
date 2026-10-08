from app.models import Speaker
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class SpeakerStrategy(ScoresJsonStrategy):
    category_slug = "speaker"
    spec_model = Speaker
    value_reference = 20000.0
    dimension_keys = ["music", "movie", "gaming", "bass", "value"]
    dimension_labels = {
        "music": "Music",
        "movie": "Movies",
        "gaming": "Gaming",
        "bass": "Bass",
        "value": "Value",
    }
    usage_weights = {
        "music":  {"music": 0.45, "movie": 0.15, "gaming": 0.05, "bass": 0.20, "value": 0.15},
        "movies": {"music": 0.15, "movie": 0.45, "gaming": 0.05, "bass": 0.20, "value": 0.15},
        "gaming": {"music": 0.15, "movie": 0.20, "gaming": 0.40, "bass": 0.15, "value": 0.10},
        "tv use": {"music": 0.15, "movie": 0.45, "gaming": 0.10, "bass": 0.20, "value": 0.10},
        "default": {"music": 0.30, "movie": 0.25, "gaming": 0.10, "bass": 0.20, "value": 0.15},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        room = str(ms.get("room_size", "")).strip().lower()
        if room and room not in {"", "any"} and (spec.room_size or "").lower() != room:
            return False
        if ms.get("portable") is True and (spec.type or "").lower() != "portable":
            return False
        if ms.get("has_subwoofer") is True and not spec.has_subwoofer:
            return False
        return True
