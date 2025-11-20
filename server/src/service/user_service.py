import logging
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.model.models import User
from src.repository.user_repository import UserRepository
from src.schemas.schemas import UserCreate, TokenUserPayload, UserRead
from src.service.cosmetic_service import CosmeticService
from src.utils.jwt_utils import create_access_token
from src.utils.password_utils import hash_password, verify_password

logger = logging.getLogger(__name__)

class UserService:
    """Handles business logic related to User operations."""

    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)
        self.cosmetic_service = CosmeticService(db)

    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Fetches a user by their user ID."""
        logger.info(f"Fetching user with ID: {user_id}")

        return await self.user_repo.get_user_by_id(user_id)

    async def validate_new_user(self, user_data: UserCreate) -> None:
        if await self.user_repo.get_user_by_username(user_data.username):
            logger.warning(f"User with username {user_data.username} already exists.")

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken."
            )

        if await self.user_repo.get_user_by_email(user_data.email):
            logger.warning(f"User with email {user_data.email} already exists.")

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered."
            )

    async def register_user(self, user_data: UserCreate) -> User:
        """
        Registers a new user, ensuring uniqueness and setting up default config.
        """
        # 1. Check for existing user (username)
        await self.validate_new_user(user_data)

        # 2. Hash the password
        hashed_password = hash_password(user_data.password)

        # 3. Fetch default cosmetic IDs
        default_cosmetics = await self.cosmetic_service.get_default_cosmetic_ids()

        # 5. Create user, config, and default user_cosmetics entries
        new_user = await self.user_repo.create_user_and_config(
            user_data=user_data,
            hashed_password=hashed_password,
            default_cosmetic_ids=default_cosmetics
        )

        logger.info(f"New user created: {new_user.email}")

        return new_user

    async def login_user(self, credentials) -> str:
        """
        Authenticates a user by username/email and password, then generates an access token.

        Returns:
            str: The generated JWT access token.
        """
        logger.info(f"Attempting login for identifier: {credentials.username}")

        # 1. Retrieve the user by username or email
        user = await self.user_repo.get_user_by_username_or_email(
            credentials.username
        )

        # 2. Check if user exists
        if not user:
            logger.warning(f"Login failed: User not found for identifier: {credentials.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials."
            )

        # 3. Verify the password
        if not verify_password(credentials.password, user.password):
            logger.warning(f"Login failed: Incorrect password for user: {user.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials."
            )

        # 4. Prepare user data for JWT payload (the "whole user object" minus sensitive fields)
        # Use TokenUserPayload to serialize the User ORM object into a clean dictionary
        # model_validate is used to create a Pydantic object from the ORM object
        user_payload_data = TokenUserPayload.model_validate(user).model_dump()

        # 5. Generate JWT token

        # Pass the entire user data dictionary to the token utility
        access_token = create_access_token(
            data=user_payload_data
        )

        logger.info(f"User {user.username} successfully logged in and token generated with full user payload.")
        return access_token

    async def add_coins(self, user_id: str, amount: int) -> UserRead:
        """
        Adds a specified amount of coins to a user's balance.
        """
        if amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amount must be positive."
            )

        updated_user = await self.user_repo.add_coins_to_user(user_id, amount)

        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found."
            )

        return UserRead.model_validate(updated_user)
