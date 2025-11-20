import logging

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import UserConfig
from src.repository.user_config_repository import UserConfigRepository
from src.schemas.schemas import UserConfigUpdate, UserConfigRead
from src.service.cosmetic_service import CosmeticService
from src.service.user_cosmetics_service import UserCosmeticsService

logger = logging.getLogger(__name__)


class UserConfigService:
    """Handles business logic related to UserConfig operations."""

    def __init__(self, db: AsyncSession):
        self.user_config_repo = UserConfigRepository(db)
        self.user_cosmetics_service = UserCosmeticsService(db)
        self.cosmetic_service = CosmeticService(db)

    async def get_user_config_by_id(self, user_config_id: int) -> UserConfig:
        """
        Retrieves a UserConfig entity by ID or raises a 404 error if not found.
        """
        logger.info(f"Attempting to retrieve UserConfig with ID: {user_config_id}")

        user_config = await self.user_config_repo.get_by_id(user_config_id)

        if user_config is None:
            logger.warning(f"UserConfig with ID {user_config_id} not found, raising 404.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User config with id {user_config_id} not found."
            )

        return user_config

    async def get_user_config_by_user_id(self, user_id: str) -> UserConfig:
        """
        Retrieves the user configuration for a given user ID.

        Args:
            user_id: The UUID (string) of the user.

        Returns:
            The UserConfig ORM object.

        Raises:
            HTTPException: If the configuration is not found (should be rare).
        """
        logger.info(f"Attempting to retrieve config for user_id: {user_id}")

        user_config = await self.user_config_repo.get_config_by_user_id(user_id)

        if not user_config:
            logger.error(f"UserConfig not found for user_id: {user_id}. Data inconsistency suspected.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User configuration for user '{user_id}' not found."
            )

        return user_config

    async def update_user_config(self, user_id: str, update_data: UserConfigUpdate) -> UserConfig:
        """
        Validates update data and persists changes to the user's configuration.

        Args:
            user_id: The UUID (string) of the user whose config is being updated.
            update_data: The UserConfigUpdate schema containing fields to change.

        Returns:
            The updated UserConfig ORM object.
        """
        # 1. Get the existing configuration
        user_config = await self.get_user_config_by_user_id(user_id)  # Reuse existing fetch logic

        # Convert the Pydantic model to a dict, excluding unset values
        data_to_update = update_data.model_dump(exclude_unset=True)

        # 2. Validate Cosmetic Ownership
        # Check all 'enabled_' fields in the update data against the user's owned cosmetics
        for key, cosmetic_id in data_to_update.items():
            if key.startswith("enabled_"):
                is_owned = await self.user_cosmetics_service.is_cosmetic_owned(user_id, cosmetic_id)
                if not is_owned:
                    logger.warning(f"User {user_id} attempted to equip unowned cosmetic ID: {cosmetic_id}")
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Cosmetic ID {cosmetic_id} is not owned by the user."
                    )

        # 3. Perform the update via the repository
        updated_config = await self.user_config_repo.update_config(user_config, data_to_update)

        return updated_config

    async def get_full_user_config_by_user_id(self, user_id: str) -> UserConfigRead:
        """
        Retrieves the user configuration for a given user ID.

        Args:
            user_id: The UUID (string) of the user.

        Returns:
            The UserConfig ORM object.

        Raises:
            HTTPException: If the configuration is not found (should be rare).
        """
        logger.info(f"Attempting to retrieve config for user_id: {user_id}")

        try:
            user_config = await self.user_config_repo.get_config_by_user_id(user_id)

            if not user_config:
                logger.error(f"UserConfig not found for user_id: {user_id}. Data inconsistency suspected.")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"User configuration for user '{user_id}' not found."
                )

            enabled_icon = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_icon)
            enabled_background = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_background)
            enabled_effect = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_effect)
            enabled_destroyer_1 = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_destroyer_1)
            enabled_destroyer_2 = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_destroyer_2)
            enabled_battleship = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_battleship)
            enabled_aircraft = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_aircraft)
            enabled_submarine = await self.cosmetic_service.get_cosmetic_by_id(user_config.enabled_submarine)

            full_user_config = UserConfigRead(
                user_config_id=user_config.user_config_id,
                enabled_icon=enabled_icon,
                enabled_background=enabled_background,
                enabled_effect=enabled_effect,
                enabled_destroyer_1=enabled_destroyer_1,
                enabled_destroyer_2=enabled_destroyer_2,
                enabled_battleship=enabled_battleship,
                enabled_aircraft=enabled_aircraft,
                enabled_submarine=enabled_submarine,
                primary_color=user_config.primary_color,
                secondary_color=user_config.secondary_color,
                tertiary_color=user_config.tertiary_color,
                font_color=user_config.font_color,
            )

            return full_user_config
        except Exception as e:
            logger.error(f"Failed to retrieve user config for user_id: {user_id}. Error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while retrieving user configuration."
            )
