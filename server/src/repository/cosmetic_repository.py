import logging
from typing import Sequence, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped

from src.model.models import Cosmetic

logger = logging.getLogger(__name__)

class CosmeticRepository:
    """Handles all database operations related to Cosmetic entity"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_default_cosmetic_id(self, cosmetic_type: str) -> Mapped[int]:
        stmt = (
            select(Cosmetic.cosmetic_id)
            .where(
                Cosmetic.type == cosmetic_type,
                Cosmetic.price == 0
            )
        )

        result = await self.db.execute(stmt)

        cosmetic_id = result.scalar_one_or_none()

        if cosmetic_id is None:
            raise Exception(f"Database setup error: No default cosmetic found for type '{cosmetic_type}'.")

        return cosmetic_id

    async def get_all_cosmetics(self, cosmetic_type: Optional[str] = None) -> Sequence[Cosmetic]:
        """
        Retrieves all Cosmetic records from the database.
        """
        logger.info("Fetching all cosmetic items.")
        stmt = select(Cosmetic)

        # Apply filter if cosmetic_type is provided
        if cosmetic_type:
            stmt = stmt.where(Cosmetic.type == cosmetic_type.upper())

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_cosmetic_by_id(self, cosmetic_id: int) -> Optional[Cosmetic]:
        """
        Fetches a cosmetic by its ID.
        """
        stmt = select(Cosmetic).where(Cosmetic.cosmetic_id == cosmetic_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()
