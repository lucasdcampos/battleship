import logging
from typing import Optional, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.model.models import UserConfig  # Assuming models is in src.model

logger = logging.getLogger(__name__)


class UserConfigRepository:
    """Handles all database operations related to UserConfig entities."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_config_id: int) -> Optional[UserConfig]:
        """
        Fetches a UserConfig record by its primary key (user_config_id).
        """
        logger.info(f"Fetching UserConfig with ID: {user_config_id}")

        stmt = select(UserConfig).where(UserConfig.user_config_id == user_config_id)
        result = await self.db.execute(stmt)

        user_config = result.scalars().first()

        if user_config:
            logger.info(f"UserConfig with ID {user_config_id} found.")
        else:
            logger.warning(f"UserConfig with ID {user_config_id} not found.")

        return user_config

    async def get_config_by_user_id(self, user_id: str) -> Optional[UserConfig]:
        """
        Fetches the UserConfig record associated with a given user ID.

        Args:
            user_id: The UUID (string) of the user.

        Returns:
            The UserConfig ORM object or None if not found.
        """
        logger.info(f"Fetching UserConfig for user_id: {user_id}")

        # Select the UserConfig record where the user_id matches the input
        stmt = select(UserConfig).where(UserConfig.user_id == user_id)

        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def update_config(self, user_config: UserConfig, update_data: Dict[str, Any]) -> UserConfig:
        """
        Updates an existing UserConfig record with new values.

        Args:
            user_config: The existing UserConfig ORM object to be updated.
            update_data: A dictionary containing the fields and values to update.

        Returns:
            The updated UserConfig ORM object.
        """
        logger.info(f"Updating config for user_config_id: {user_config.user_config_id}")

        # 1. Update the ORM object with the new values
        for key, value in update_data.items():
            setattr(user_config, key, value)

        # 2. Add the updated object to the session (required for merging changes)
        self.db.add(user_config)

        # 3. Commit the changes
        await self.db.commit()
        await self.db.refresh(user_config)

        logger.info(f"UserConfig {user_config.user_config_id} updated successfully.")
        return user_config
