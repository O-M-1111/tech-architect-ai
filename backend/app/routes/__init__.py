from fastapi import APIRouter

from app.routes.categories import router as categories_router
from app.routes.health import router as health_router
from app.routes.pc_components import router as pc_components_router
from app.routes.products import router as products_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(categories_router, tags=["categories"])
api_router.include_router(products_router, tags=["products"])
api_router.include_router(pc_components_router, tags=["pc-components"])
