import logging
from typing import Sequence

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import UserCosmetics, User, Card, UserCard

logger = logging.getLogger(__name__)


class UserCardsRepository:
    """Handles all database operations related to UserCard entity"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_cards(self, user_id: str) -> Sequence[Card]:
        """
        Retrieves all Card entities owned by a specific user_id.
        """
        logger.info(f"Fetching all card for user ID: {user_id}")

        stmt = (
            select(Card)
            .join(UserCard, UserCard.card_id == Card.card_id)
            .where(UserCard.user_id == user_id)
        )

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def is_card_owned(self, user_id: str, card_id: int) -> bool:
        """
        Checks if a specific user owns a specific card.

        Args:
            user_id: The UUID (string) of the user.
            card_id: The ID of the card to check.

        Returns:
            True if the user owns the card, False otherwise.
        """

        stmt = select(UserCard.user_id).where(
            and_(
                UserCard.user_id == user_id,
                UserCard.card_id == card_id
            )
        )

        # If a result is found, the user owns it.
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def add_user_card(self, user_id: str, card_id: str) -> None:
        """
        Adds a new UserCards entry to associate a user with a purchased card.
        """
        user_card = UserCard(
            user_id=user_id,
            card_id=card_id
        )

        self.db.add(user_card)
        await self.db.commit()
