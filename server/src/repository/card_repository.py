import logging
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import Card

logger = logging.getLogger(__name__)


class CardRepository:
    """Handles all database operations related to Card entity"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_cards(self, price: int | None = None) -> Sequence[Card]:
        """
        Retrieves all Card records from the database.
        """
        stmt = select(Card)

        if price is not None:
            stmt = stmt.where(Card.price == price)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_card_by_id(self, card_id: str) -> Card:
        """
        Fetches a card by its ID.
        """
        stmt = select(Card).where(Card.card_id == card_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

