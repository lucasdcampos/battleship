import logging
from typing import Sequence

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import Cosmetic, Card
from src.repository.user_cards_repository import UserCardsRepository
from src.service.card_service import CardService
from src.service.user_service import UserService

logger = logging.getLogger(__name__)


class UserCardsService:
    """Handles business logic related to UserCards operations."""

    def __init__(self, db: AsyncSession):
        self.user_cards_repository = UserCardsRepository(db)
        self.user_service = UserService(db)
        self.card_service = CardService(db)

    async def get_all_user_cards(self, user_id: str) -> Sequence[Card]:
        """
        Retrieves all cards owned by a user, ensuring the user exists.
        """
        logger.info(f"Retrieving all cards available for user ID: {user_id}")

        if not await self.user_service.get_user_by_id(user_id):
            logger.warning(f"User with ID {user_id} not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found."
            )

        return await self.user_cards_repository.get_user_cards(user_id)

    async def is_card_owned(self, user_id: str, card_id: int) -> bool:
        """
        Checks if a specific user owns a specific card.

        Args:
            user_id: The UUID (string) of the user.
            card_id: The ID of the card to check.

        Returns:
            True if the user owns the card, False otherwise.
        """
        logger.info(f"Checking ownership for user {user_id} and card {card_id}")


        return await self.user_cards_repository.is_card_owned(user_id, card_id)

    async def purchase_card(self, user_id: str, card_id: int) -> Sequence[Card]:
        """
        Handles the logic for purchasing a card:
        1. Validates card existence.
        2. Checks ownership.
        3. Checks user funds.
        4. Executes transaction (deducts coins and grants card).
        5. Returns all cards owned by user
        """
        # 1. Validate card existence and get price
        card = await self.card_service.get_card_by_id(card_id)

        price = card.price
        logger.info(f"Card {card_id} price: {price}")

        # 2. Check ownership
        is_owned = await self.is_card_owned(user_id, card_id)
        if is_owned:
            logger.warning(f"Purchase failed for user {user_id}: Card {card_id} already owned.")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already own this card."
            )

        # 3. Check user funds and get user's current coins
        user = await self.user_service.get_user_by_id(user_id)
        if user.coins < price:
            logger.warning(f"Purchase failed for user {user_id}: Insufficient funds. Need {price}, have {user.coins}.")
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="Insufficient coins to purchase this item."
            )

        # 4. Execute transaction
        try:
            user.coins -= price

            await self.user_cards_repository.add_user_card(user.user_id, card_id)

            logger.info(
                f"User {user_id} successfully purchased card {card_id}. New coin balance: {user.coins}")

            return await self.user_cards_repository.get_user_cards(user_id)
        except IntegrityError:
            # Catch unexpected integrity errors (e.g., race condition where user already owns cosmetic)
            await self.user_cards_repository.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A conflict occurred. Item may have been purchased already."
            )
        except Exception as e:
            logger.error(f"Transaction failed for user {user_id} buying {card_id}: {e}")
            await self.user_cards_repository.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred during the purchase transaction."
            )
