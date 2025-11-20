import logging
from typing import Dict, Sequence, Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import Cosmetic
from src.repository.cosmetic_repository import CosmeticRepository

logger = logging.getLogger(__name__)

class CosmeticService:
    """Handles business logic related to Cosmetic operations."""

    def __init__(self, db: AsyncSession):
        self.cosmetic_repo = CosmeticRepository(db)

    async def get_default_cosmetic_ids(self) -> Dict[str, int]:
        """
        Fetches the lowest cosmetic_id for each of the four required types.
        Assumes that the lowest ID is the default.
        """
        logger.info("Fetching default cosmetic IDs.")

        defaults = {}
        required_types = [
            Cosmetic.CosmeticType.BACKGROUND.name,
            Cosmetic.CosmeticType.DESTROYER.name,
            Cosmetic.CosmeticType.BATTLESHIP.name,
            Cosmetic.CosmeticType.AIRCRAFT.name,
            Cosmetic.CosmeticType.SUBMARINE.name,
            Cosmetic.CosmeticType.EFFECT.name,
            Cosmetic.CosmeticType.ICON.name
        ]

        for c_type in required_types:
            defaults[c_type] = await self.cosmetic_repo.get_default_cosmetic_id(c_type)

        logger.info(f"Default cosmetic IDs fetched: {defaults}")

        return defaults

    async def get_all_cosmetics(self, cosmetic_type: Optional[str] = None) -> Sequence[Cosmetic]:
        """
        Retrieves all available cosmetics from the store, optionally filtered by type.

        Args:
            cosmetic_type: Optional filter string (e.g., 'Background', 'Skin').

        Returns:
            A list of Cosmetic ORM objects.
        """
        logger.info(f"Retrieving cosmetics with filter type: {cosmetic_type if cosmetic_type else 'None'}")

        # The repository handles the filtering logic
        cosmetics = await self.cosmetic_repo.get_all_cosmetics(cosmetic_type)

        return cosmetics

    async def get_cosmetic_by_id(self, cosmetic_id: int) -> Optional[Cosmetic]:
        """
        Fetches a cosmetic by its ID.
        """
        logger.info(f"Retrieving cosmetic by ID : {cosmetic_id}")

        cosmetic = await self.cosmetic_repo.get_cosmetic_by_id(cosmetic_id)

        if not cosmetic:
            logger.warning(f"Cosmetic ID {cosmetic_id} not found.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cosmetic not found."
            )

        return cosmetic
