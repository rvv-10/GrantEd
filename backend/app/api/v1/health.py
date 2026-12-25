"""Is the app running?"""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: Literal["ok"] = "ok"


@router.get("/health")
def read_health() -> Health:
    """200 means the process is up. It doesn't check the database (Day 9 adds one)."""
    return Health()
