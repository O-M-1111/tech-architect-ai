from app.models import Keyboard
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import Candidate
from app.services.recommendation.scores_json_strategy import ScoresJsonStrategy


class KeyboardStrategy(ScoresJsonStrategy):
    category_slug = "keyboard"
    spec_model = Keyboard
    value_reference = 10000.0
    dimension_keys = ["typing", "gaming", "build", "features", "value"]
    dimension_labels = {
        "typing": "Typing Feel",
        "gaming": "Gaming",
        "build": "Build Quality",
        "features": "Features",
        "value": "Value",
    }
    usage_weights = {
        "gaming":      {"typing": 0.15, "gaming": 0.40, "build": 0.15, "features": 0.15, "value": 0.15},
        "typing":      {"typing": 0.45, "gaming": 0.05, "build": 0.20, "features": 0.10, "value": 0.20},
        "programming": {"typing": 0.40, "gaming": 0.05, "build": 0.15, "features": 0.20, "value": 0.20},
        "office":      {"typing": 0.35, "gaming": 0.05, "build": 0.15, "features": 0.15, "value": 0.30},
        "general":     {"typing": 0.30, "gaming": 0.15, "build": 0.20, "features": 0.15, "value": 0.20},
        "default":     {"typing": 0.30, "gaming": 0.15, "build": 0.20, "features": 0.15, "value": 0.20},
    }

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        spec = c.data["spec"]
        ms = prefs.min_specs
        layout = str(ms.get("layout", "")).strip().lower()
        if layout and layout not in {"", "any"} and layout != (spec.layout or "").lower():
            return False
        if ms.get("hot_swappable") is True and not spec.hot_swappable:
            return False
        if ms.get("rgb") is True and not spec.rgb:
            return False
        if ms.get("wireless") is True:
            conn = (spec.connectivity or "").lower()
            if not any(k in conn for k in ("bluetooth", "2.4", "wireless")):
                return False
        return True
