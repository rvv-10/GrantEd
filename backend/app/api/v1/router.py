"""Every v1 route, in one place."""

from fastapi import APIRouter

from app.api.v1 import admin, eligibility, health, schemes

router = APIRouter(prefix="/api/v1")
router.include_router(health.router)
router.include_router(schemes.router)
router.include_router(eligibility.router)
router.include_router(admin.router)
