import logging
from typing import Sequence, Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import Card
from src.repository.card_repository import CardRepository

logger = logging.getLogger(__name__)

class CardService:
    """Handles business logic related to Card operations."""

    def __init__(self, db: AsyncSession):
        self.card_repository = CardRepository(db)

    async def get_default_cards(self) -> Sequence[Card]:
        """
        Fetches the default cards (price 0).
        """
        logger.info("Fetching default cards.")

        default_cards = await self.card_repository.get_all_cards(price=0)

        if not default_cards:
            logger.error("No default cards found in the database.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Database setup error: No default cards found."
            )

        logger.info(f"Default cards fetched")

        return default_cards

    async def get_all_cards(self) -> Sequence[Card]:
        """
        Retrieves all available cards from the database.

        Returns:
            A list of Card ORM objects.
        """
        logger.info("Retrieving all cards from the database.")

        return await self.card_repository.get_all_cards()

    async def get_card_by_id(self, card_id: str) -> Optional[Card]:
        """
        Fetches a card by its ID.
        """
        logger.info(f"Fetching card with ID: {card_id}")

        card = await self.card_repository.get_card_by_id(card_id)

        if card is None:
            logger.error(f"Card with ID {card_id} not found.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Card with ID {card_id} not found."
            )

        return card
