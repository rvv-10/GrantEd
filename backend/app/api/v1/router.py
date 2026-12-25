"""Every v1 route, in one place."""

from fastapi import APIRouter

from app.api.v1 import eligibility, health

router = APIRouter(prefix="/api/v1")
router.include_router(health.router)
router.include_router(eligibility.router)
