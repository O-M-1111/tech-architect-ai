"""
Per-request state for the recommendation engine.

Prevents shared mutable state on singleton strategies. Each call to
RecommendationEngine.recommend() creates a fresh context and passes it
through hard_filter and score_dimensions.
"""
from dataclasses import dataclass, field


@dataclass
class RecommendationContext:
    dimension_keys: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
