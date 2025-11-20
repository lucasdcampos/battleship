import logging
import uuid
from typing import Dict, Optional

from fastapi import HTTPException
from sqlalchemy import select, or_, update
from sqlalchemy.ext.asyncio import AsyncSession

# Import the necessary ORM model
from src.model.models import User, UserConfig, Cosmetic, UserCosmetics
from src.schemas.schemas import UserCreate

logger = logging.getLogger(__name__)

class UserRepository:
    """Handles all database operations related to User and UserConfig entities."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Fetches a user by their user ID."""
        logger.info(f"Fetching user with ID: {user_id}")
        stmt = select(User).where(User.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Fetches a user by their email address."""
        stmt = select(User).where(User.email == email)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Fetches a user by their username."""
        stmt = select(User).where(User.username == username)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_user_by_username_or_email(self, identifier: str) -> Optional[User]:
        """Fetches a user by their username OR email address."""
        stmt = select(User).where(
            or_(
                User.username == identifier,
                User.email == identifier
            )
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_user_and_config(self, user_data: UserCreate, hashed_password: str,
                                     default_cosmetic_ids: Dict[str, int]) -> User:
        """
        Creates the User, UserCosmetics (for defaults), and UserConfig in a transactional manner.

        Due to the circular dependency (User -> UserConfig and UserConfig -> User)
        and the dependency on UserCosmetics for UserConfig, this is a multi-step process:
        1. Create UserConfig (temporarily without FK back to User)
        2. Create User (with FK to UserConfig)
        3. Update UserConfig (with FK back to User)
        4. Create UserCosmetics (for the defaults, linked to the new User)
        """

        # 1. Create a placeholder UserConfig (we'll update it later with user_id)
        # Note: At this stage, we cannot populate all fields fully due to missing user_id
        temp_config = UserConfig(
            # Default values are placeholder, will be overwritten in step 3
            user_id="",  # Placeholder value for NOT NULL constraint
            enabled_background=default_cosmetic_ids[Cosmetic.CosmeticType.BACKGROUND.name],
            enabled_destroyer_1=default_cosmetic_ids[Cosmetic.CosmeticType.DESTROYER.name],
            enabled_destroyer_2=default_cosmetic_ids[Cosmetic.CosmeticType.DESTROYER.name],
            enabled_battleship=default_cosmetic_ids[Cosmetic.CosmeticType.BATTLESHIP.name],
            enabled_aircraft=default_cosmetic_ids[Cosmetic.CosmeticType.AIRCRAFT.name],
            enabled_submarine=default_cosmetic_ids[Cosmetic.CosmeticType.SUBMARINE.name],
            enabled_effect=default_cosmetic_ids[Cosmetic.CosmeticType.EFFECT.name],
            enabled_icon=default_cosmetic_ids[Cosmetic.CosmeticType.ICON.name],
        )

        logger.info(f"Creating temporary UserConfig")

        self.db.add(temp_config)
        await self.db.flush()  # Get user_config_id

        logger.info(f"Temporary UserConfig created with user_config_id {temp_config.user_config_id}")

        # 2. Create the User, linking it to the new UserConfig
        db_user = User(
            user_id=str(uuid.uuid4()),
            username=user_data.username,
            email=user_data.email,
            password=hashed_password,
            coins=0,  # Starting coins
            user_config_id=temp_config.user_config_id  # Link to UserConfig
        )

        logger.info(f"Creating new User {db_user.email}")

        self.db.add(db_user)

        await self.db.flush()  # Get user_id

        logger.info(f"New User created with user_id")

        # 3. Update the temporary UserConfig with the newly created user_id
        temp_config.user_id = db_user.user_id
        await self.db.flush()  # Persist user_id in UserConfig

        # 4. Create UserCosmetics entries for all default items
        user_cosmetics_entries = []
        for cosmetic_id in default_cosmetic_ids.values():
            user_cosmetics_entries.append(UserCosmetics(
                user_id=db_user.user_id,
                cosmetic_id=cosmetic_id
            ))

        logger.info(f"Creating UserCosmetics entries for all defaults")

        self.db.add_all(user_cosmetics_entries)

        logger.info(f"UserCosmetics entries created for all defaults.")

        await self.db.commit()
        return db_user

    async def add_coins_to_user(self, user_id: str, amount: int) -> Optional[User]:
        """
        Increments the user's current coin balance by the specified amount.
        """

        try:
            stmt = (
                update(User)
                .where(User.user_id == user_id)
                .values(coins=User.coins + amount)
                .returning(User)  # Return the updated row
            )

            result = await self.db.execute(stmt)
            updated_user = result.scalar_one_or_none()

            if not updated_user:
                return None  # User not found

            await self.db.commit()
            return updated_user
        except Exception as e:
            logger.error(f"Error adding coins to user {user_id}: {e}")
            await self.db.rollback()
            raise HTTPException(status_code=500, detail="Database error during coin addition.")
