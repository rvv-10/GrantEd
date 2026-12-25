"""Imports every module's models, so `metadata` knows all 12 tables. For Alembic and the tests."""

from app.core.database import Base
from app.institutions import models as institutions
from app.schemes import models as schemes
from app.sources import models as sources

__all__ = ["institutions", "metadata", "schemes", "sources"]

metadata = Base.metadata
