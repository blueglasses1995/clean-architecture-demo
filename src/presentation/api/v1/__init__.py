"""API v1 routers"""

from fastapi import APIRouter
from .users import router as users_router
from .products import router as products_router

router = APIRouter()

router.include_router(users_router, prefix="/users", tags=["users"])
router.include_router(products_router, prefix="/products", tags=["products"])
