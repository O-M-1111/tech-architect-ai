import json
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Product
from app.schemas.recommendation import RecommendationPreferences
from app.services.recommendation.base_strategy import BaseStrategy, Candidate


class ScoresJsonStrategy(BaseStrategy):
    spec_model = None
    value_reference: float = 30000.0

    def load_candidates(self, db: Session) -> list[Candidate]:
        rows = db.execute(
            select(Product, self.spec_model)
            .join(self.spec_model, self.spec_model.product_id == Product.id)
        ).all()

        out: list[Candidate] = []
        for product, spec in rows:
            scores = {}
            if spec.scores_json:
                try:
                    scores = json.loads(spec.scores_json)
                except (TypeError, ValueError):
                    scores = {}
            out.append(
                Candidate(
                    id=product.id,
                    brand=product.brand,
                    model=product.model,
                    price=Decimal(product.price_inr),
                    data={"scores": scores, "spec": spec},
                    raw=product,
                )
            )
        return out

    def hard_filter(
        self,
        candidates: list[Candidate],
        prefs: RecommendationPreferences,
        context=None,
    ) -> list[Candidate]:
        out = []
        brand_pref = (prefs.brand_preference or "").strip().lower()
        for c in candidates:
            if prefs.budget_max is not None and c.price > prefs.budget_max:
                continue
            if prefs.budget_min is not None and c.price < prefs.budget_min:
                continue
            if brand_pref and brand_pref not in {"", "no preference"}:
                if c.brand.lower() != brand_pref:
                    continue
            if not self._spec_match(c, prefs):
                continue
            out.append(c)
        return out

    def _spec_match(self, c: Candidate, prefs: RecommendationPreferences) -> bool:
        return True

    def score_dimensions(
        self,
        c: Candidate,
        prefs: RecommendationPreferences,
        context=None,
    ) -> dict[str, tuple[float, str]]:
        scores: dict = c.data["scores"]
        out: dict[str, tuple[float, str]] = {}

        real_dims = [d for d in self.dimension_keys if d != "value"]
        real_values = [float(scores.get(d, 60.0)) for d in real_dims] or [60.0]
        mean_real = sum(real_values) / len(real_values)

        for dim in self.dimension_keys:
            label = self.dimension_labels.get(dim, dim.title())
            if dim == "value":
                raw = self._value_from_price(mean_real, c.price)
                reason = f"Strong value at \u20b9{int(c.price):,} for the score it delivers"
                out[dim] = (raw, reason)
            else:
                raw = float(scores.get(dim, 60.0))
                out[dim] = (raw, self._reason_for(dim, label, raw, c))
        return out

    def _value_from_price(self, mean_real: float, price: Decimal) -> float:
        ref = Decimal(str(self.value_reference))
        if price <= 0:
            return mean_real
        scaled = float(mean_real) * float(ref / price)
        return max(0.0, min(100.0, scaled))

    def _reason_for(self, dim: str, label: str, raw: float, c: Candidate) -> str:
        if raw >= 90:
            return f"Excellent {label.lower()} ({int(raw)})"
        if raw >= 80:
            return f"Strong {label.lower()} ({int(raw)})"
        if raw >= 70:
            return f"Solid {label.lower()} ({int(raw)})"
        return f"Acceptable {label.lower()} ({int(raw)})"
