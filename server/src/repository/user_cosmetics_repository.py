import logging
from typing import Sequence

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import Cosmetic, UserCosmetics, User

logger = logging.getLogger(__name__)


class UserCosmeticsRepository:
    """Handles all database operations related to UserCosmetics entity"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_cosmetics(self, user_id: str) -> Sequence[Cosmetic]:
        """
        Retrieves all Cosmetic entities owned by a specific user_id.
        """
        logger.info(f"Fetching all cosmetics for user ID: {user_id}")

        # We need to join Cosmetic with the UserCosmetics junction table
        # Filtering is done on the UserCosmetics.user_id
        stmt = (
            select(Cosmetic)
            .join(UserCosmetics, UserCosmetics.cosmetic_id == Cosmetic.cosmetic_id)
            .where(UserCosmetics.user_id == user_id)
        )

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def is_cosmetic_owned(self, user_id: str, cosmetic_id: int) -> bool:
        """
        Checks if a specific user owns a specific cosmetic.

        Args:
            user_id: The UUID (string) of the user.
            cosmetic_id: The ID of the cosmetic to check.

        Returns:
            True if the user owns the cosmetic, False otherwise.
        """

        stmt = select(UserCosmetics.user_id).where(
            and_(
                UserCosmetics.user_id == user_id,
                UserCosmetics.cosmetic_id == cosmetic_id
            )
        )

        # If a result is found, the user owns it.
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def add_cosmetic(self, user: User, cosmetic_id: int) -> None:
        new_ownership = UserCosmetics(
            user_id=user.user_id,
            cosmetic_id=cosmetic_id
        )
        self.db.add(new_ownership)

        await self.db.commit()
        await self.db.refresh(user)
