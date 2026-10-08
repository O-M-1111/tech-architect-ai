from app.schemas.common import Envelope, ErrorDetail, ErrorEnvelope
from app.schemas.category import CategoryOut
from app.schemas.product import ProductSummary, ProductDetail
from app.schemas.pc_component import PCComponentSummary, PCComponentDetail
from app.schemas.recommendation import (
    RecommendationPreferences, RecommendationResponse, RecommendationResult, ScoreContribution,
)
from app.schemas.compatibility import (
    CompatibilityCheckRequest, CompatibilityCheckResponse, CompatibilityRuleOut, RuleResult,
)
from app.schemas.optimization import (
    BuildComponentOut, BuildOut, OptimizationRequest, OptimizationResponse,
)
from app.schemas.performance import (
    Contribution, GateStatus, MLPredictRequest, MLPredictResponse, MLStatusResponse,
    MLTrainResponse, PerformanceEstimateRequest, PerformanceEstimateResponse,
)
from app.schemas.bottleneck import BottleneckRequest, BottleneckResponse, Factor
from app.schemas.assistant import (
    AssistantAnswer, AssistantAskRequest, AssistantContext, Citation,
    KnowledgeExcerpt, RetrievedFact,
)
from app.schemas.rag import (
    RagChunk, RagReindexResponse, RagSearchRequest, RagSearchResponse, RagStatusResponse,
)
from app.schemas.setup import (
    AllocationEntry, CrossCheck, OptimizationSuggestion,
    SetupBuildRequest, SetupBuildResponse, SetupProductItem,
)
from app.schemas.compare import (
    CompareRequest, CompareResponse, ComparedProduct, MetricRow, MetricValue,
)
from app.schemas.auth import (
    LoginRequest, RegisterRequest, TokenResponse, UserOut,
)
from app.schemas.saved import (
    SavedListResponse, SavedProductCreate, SavedProductOut,
)
from app.schemas.builds import (
    BuildComponentOut as BuildComponentOutSaved,
    BuildCreateRequest, BuildDetail, BuildSummary,
)
from app.schemas.preferences import (
    PreferenceListResponse, PreferenceOut, PreferenceUpsert,
)
from app.schemas.upgrade import (
    CurrentBuildSummary, UpgradeAnalysisRequest, UpgradeAnalysisResponse, UpgradeOption,
)

__all__ = [
    "Envelope", "ErrorDetail", "ErrorEnvelope", "CategoryOut",
    "ProductSummary", "ProductDetail",
    "PCComponentSummary", "PCComponentDetail",
    "RecommendationPreferences", "RecommendationResponse", "RecommendationResult", "ScoreContribution",
    "CompatibilityCheckRequest", "CompatibilityCheckResponse", "CompatibilityRuleOut", "RuleResult",
    "BuildComponentOut", "BuildOut", "OptimizationRequest", "OptimizationResponse",
    "Contribution", "GateStatus",
    "MLPredictRequest", "MLPredictResponse", "MLStatusResponse", "MLTrainResponse",
    "PerformanceEstimateRequest", "PerformanceEstimateResponse",
    "BottleneckRequest", "BottleneckResponse", "Factor",
    "AssistantAnswer", "AssistantAskRequest", "AssistantContext", "Citation", "KnowledgeExcerpt", "RetrievedFact",
    "RagChunk", "RagReindexResponse", "RagSearchRequest", "RagSearchResponse", "RagStatusResponse",
    "AllocationEntry", "CrossCheck", "OptimizationSuggestion",
    "SetupBuildRequest", "SetupBuildResponse", "SetupProductItem",
    "CompareRequest", "CompareResponse", "ComparedProduct", "MetricRow", "MetricValue",
    "LoginRequest", "RegisterRequest", "TokenResponse", "UserOut",
    "SavedListResponse", "SavedProductCreate", "SavedProductOut",
    "BuildComponentOutSaved", "BuildCreateRequest", "BuildDetail", "BuildSummary",
    "PreferenceListResponse", "PreferenceOut", "PreferenceUpsert",
    "CurrentBuildSummary", "UpgradeAnalysisRequest", "UpgradeAnalysisResponse", "UpgradeOption",
]
