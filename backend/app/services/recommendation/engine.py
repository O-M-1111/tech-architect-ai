from typing import Any

from sqlalchemy.orm import Session

from app.core.errors import BadRequestError, NotFoundError
from app.schemas.recommendation import (
    RecommendationPreferences,
    RecommendationResponse,
    RecommendationResult,
    ScoreContribution,
)
from app.services.recommendation.base_strategy import BaseStrategy
from app.services.recommendation.request_context import RecommendationContext


class RecommendationEngine:
    def __init__(self) -> None:
        self._strategies: dict[str, BaseStrategy] = {}

    def register(self, strategy: BaseStrategy) -> None:
        if not strategy.category_slug:
            raise ValueError("Strategy is missing category_slug")
        self._strategies[strategy.category_slug] = strategy

    def categories(self) -> list[str]:
        return sorted(self._strategies.keys())

    def recommend(
        self,
        db: Session,
        category: str,
        prefs: RecommendationPreferences,
    ) -> RecommendationResponse:
        strategy = self._strategies.get(category)
        if not strategy:
            raise NotFoundError(
                f"No recommendation strategy registered for '{category}'",
                details=[{"available": self.categories()}],
            )

        context = RecommendationContext()

        candidates = strategy.load_candidates(db)
        considered = len(candidates)

        try:
            filtered = strategy.hard_filter(candidates, prefs, context)
        except ValueError as exc:
            raise BadRequestError(str(exc)) from exc
        after_filter = len(filtered)

        if not filtered:
            return RecommendationResponse(
                category=category,
                results=[],
                meta={
                    "candidates_considered": considered,
                    "candidates_after_filter": 0,
                    "weights_used": {},
                    "note": "No candidates matched your filters. Try widening budget or clearing min_specs.",
                },
            )

        weights = strategy.default_weights(prefs)
        weights = strategy.apply_overrides(weights, prefs.weight_overrides)

        scored: list[tuple] = []
        for c in filtered:
            dims = strategy.score_dimensions(c, prefs, context)
            contributions: list[dict[str, Any]] = []
            total = 0.0
            for dim, w in weights.items():
                if w <= 0:
                    continue
                raw, reason = dims.get(dim, (60.0, f"{dim} is neutral for this item"))
                raw = float(max(0.0, min(100.0, raw)))
                weighted = raw * w
                total += weighted
                contributions.append({
                    "key": dim,
                    "label": strategy.dimension_labels.get(dim, dim.title()),
                    "weight": round(w, 4),
                    "raw": round(raw, 2),
                    "weighted": round(weighted, 2),
                    "reason": reason,
                })
            contributions.sort(key=lambda x: x["weighted"], reverse=True)
            why = strategy.explain(c, prefs, contributions)
            scored.append((c, round(total, 2), contributions, why))

        scored.sort(key=lambda t: t[1], reverse=True)
        top = scored[: prefs.limit]

        results = [
            RecommendationResult(
                rank=i + 1,
                id=c.id,
                brand=c.brand,
                model=c.model,
                price_inr=c.price,
                score=total,
                score_breakdown=[ScoreContribution(**c_) for c_ in contribs],
                why=why,
            )
            for i, (c, total, contribs, why) in enumerate(top)
        ]

        return RecommendationResponse(
            category=category,
            results=results,
            meta={
                "candidates_considered": considered,
                "candidates_after_filter": after_filter,
                "weights_used": {k: round(v, 4) for k, v in weights.items()},
            },
        )


engine = RecommendationEngine()
