from fastapi import APIRouter

from app.routes.assistant import router as assistant_router
from app.routes.auth import router as auth_router
from app.routes.bottleneck import router as bottleneck_router
from app.routes.builds import router as builds_router
from app.routes.categories import router as categories_router
from app.routes.compare import router as compare_router
from app.routes.compatibility import router as compatibility_router
from app.routes.health import router as health_router
from app.routes.optimization import router as optimization_router
from app.routes.pc_components import router as pc_components_router
from app.routes.performance import router as performance_router
from app.routes.preferences import router as preferences_router
from app.routes.products import router as products_router
from app.routes.rag import router as rag_router
from app.routes.recommendation import router as recommendation_router
from app.routes.saved import router as saved_router
from app.routes.setup import router as setup_router
from app.routes.upgrade import router as upgrade_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(auth_router, tags=["auth"])
api_router.include_router(categories_router, tags=["categories"])
api_router.include_router(products_router, tags=["products"])
api_router.include_router(pc_components_router, tags=["pc-components"])
api_router.include_router(recommendation_router, tags=["recommendation"])
api_router.include_router(compatibility_router, tags=["compatibility"])
api_router.include_router(optimization_router, tags=["optimization"])
api_router.include_router(performance_router, tags=["performance"])
api_router.include_router(bottleneck_router, tags=["bottleneck"])
api_router.include_router(assistant_router, tags=["assistant"])
api_router.include_router(rag_router, tags=["rag"])
api_router.include_router(setup_router, tags=["setup"])
api_router.include_router(compare_router, tags=["compare"])
api_router.include_router(saved_router, tags=["saved"])
api_router.include_router(builds_router, tags=["builds"])
api_router.include_router(preferences_router, tags=["preferences"])
api_router.include_router(upgrade_router, tags=["upgrade"])
