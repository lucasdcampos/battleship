import logging
from typing import Sequence

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import Cosmetic
from src.repository.user_cosmetics_repository import UserCosmeticsRepository
from src.service.cosmetic_service import CosmeticService
from src.service.user_service import UserService

logger = logging.getLogger(__name__)


class UserCosmeticsService:
    """Handles business logic related to UserCosmetics operations."""

    def __init__(self, db: AsyncSession):
        self.user_cosmetics_repo = UserCosmeticsRepository(db)
        self.user_service = UserService(db)
        self.cosmetic_service = CosmeticService(db)

    async def get_all_user_cosmetics(self, user_id: str) -> Sequence[Cosmetic]:
        """
        Retrieves all cosmetics owned by a user, ensuring the user exists.
        """
        logger.info(f"Retrieving all cosmetics available for user ID: {user_id}")

        # 1. Check if the user exists
        if not await self.user_service.get_user_by_id(user_id):
            logger.warning(f"User with ID {user_id} not found.")

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found."
            )

        # 2. Fetch the cosmetics
        cosmetics = await self.user_cosmetics_repo.get_user_cosmetics(user_id)

        # Note: If cosmetics list is empty, it returns an empty list (HTTP 200), which is acceptable.

        return cosmetics

    async def is_cosmetic_owned(self, user_id: str, cosmetic_id: int) -> bool:
        """
        Checks if a specific user owns a specific cosmetic.

        Args:
            user_id: The UUID (string) of the user.
            cosmetic_id: The ID of the cosmetic to check.

        Returns:
            True if the user owns the cosmetic, False otherwise.
        """
        logger.info(f"Checking ownership for user {user_id} and cosmetic {cosmetic_id}")


        return await self.user_cosmetics_repo.is_cosmetic_owned(user_id, cosmetic_id)

    async def purchase_cosmetic(self, user_id: str, cosmetic_id: int) -> Sequence[Cosmetic]:
        """
        Handles the logic for purchasing a cosmetic:
        1. Validates cosmetic existence.
        2. Checks ownership.
        3. Checks user funds.
        4. Executes transaction (deducts coins and grants cosmetic).
        5. Returns all cosmetics owned by user
        """
        # 1. Validate cosmetic existence and get price
        cosmetic = await self.cosmetic_service.get_cosmetic_by_id(cosmetic_id)

        price = cosmetic.price
        logger.info(f"Cosmetic {cosmetic_id} price: {price}")

        # 2. Check ownership
        is_owned = await self.is_cosmetic_owned(user_id, cosmetic_id)
        if is_owned:
            logger.warning(f"Purchase failed for user {user_id}: Cosmetic {cosmetic_id} already owned.")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already own this cosmetic."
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

            await self.user_cosmetics_repo.add_cosmetic(user, cosmetic_id)

            logger.info(
                f"User {user_id} successfully purchased cosmetic {cosmetic_id}. New coin balance: {user.coins}")

            return await self.user_cosmetics_repo.get_user_cosmetics(user_id)
        except IntegrityError:
            # Catch unexpected integrity errors (e.g., race condition where user already owns cosmetic)
            await self.user_cosmetics_repo.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A conflict occurred. Item may have been purchased already."
            )
        except Exception as e:
            logger.error(f"Transaction failed for user {user_id} buying {cosmetic_id}: {e}")
            await self.user_cosmetics_repo.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred during the purchase transaction."
            )
