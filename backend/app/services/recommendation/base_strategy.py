from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.request_context import RecommendationContext


@dataclass
class Candidate:
    id: int
    brand: str
    model: str
    price: Decimal
    data: dict[str, Any] = field(default_factory=dict)
    raw: Any = None


def _norm_weights(d: dict[str, float]) -> dict[str, float]:
    total = sum(max(0.0, v) for v in d.values())
    if total <= 0:
        n = max(1, len(d))
        return {k: 1.0 / n for k in d}
    return {k: max(0.0, v) / total for k, v in d.items()}


class BaseStrategy(ABC):
    category_slug: str = ""
    dimension_keys: list[str] = []
    dimension_labels: dict[str, str] = {}
    usage_weights: dict[str, dict[str, float]] = {}
    default_usage: str = "default"

    @abstractmethod
    def load_candidates(self, db: Session) -> list[Candidate]:
        ...

    @abstractmethod
    def hard_filter(
        self,
        candidates: list[Candidate],
        prefs: RecommendationPreferences,
        context: RecommendationContext | None = None,
    ) -> list[Candidate]:
        ...

    @abstractmethod
    def score_dimensions(
        self,
        c: Candidate,
        prefs: RecommendationPreferences,
        context: RecommendationContext | None = None,
    ) -> dict[str, tuple[float, str]]:
        """Return {dim_key: (score_0_100, short_reason)}."""

    def default_weights(self, prefs: RecommendationPreferences) -> dict[str, float]:
        dims = list(self.dimension_keys)
        if not dims:
            return {}
        if not self.usage_weights:
            return _norm_weights({d: 1.0 for d in dims})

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

    def apply_overrides(
        self,
        weights: dict[str, float],
        overrides: dict[str, float],
    ) -> dict[str, float]:
        if not overrides:
            return weights
        merged = dict(weights)
        for k, v in overrides.items():
            if k in merged:
                merged[k] = float(v)
        return _norm_weights(merged)

    def explain(
        self,
        c: Candidate,
        prefs: RecommendationPreferences,
        contributions: list[dict[str, Any]],
    ) -> str:
        if not contributions:
            return f"{c.brand} {c.model} matches your requirements."
        top = max(contributions, key=lambda x: x["weighted"])
        others = sorted(
            (x for x in contributions if x is not top),
            key=lambda x: x["weighted"],
            reverse=True,
        )[:2]
        tail = ", ".join(f"{o['label'].lower()} {int(o['raw'])}" for o in others)
        return f"{top['reason']} ({tail})" if tail else top["reason"]
