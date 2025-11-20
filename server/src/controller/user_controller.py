import logging
from typing import Annotated

from fastapi import APIRouter, status, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm

from src.config.auth_config import get_current_user
from src.config.database_config import DBSession, get_session
from src.schemas.schemas import UserRead, UserCreate, UserConfigRead, UserCosmeticsListRead, Token, TokenUserPayload, \
    UserConfigUpdate, CoinAddRequest, CardListResponse
from src.service.user_card_service import UserCardsService
from src.service.user_config_service import UserConfigService
from src.service.user_cosmetics_service import UserCosmeticsService
from src.service.user_service import UserService

logger = logging.getLogger(__name__)

user_controller = APIRouter(
    prefix="/users",
    tags=["User Management"],
)

@user_controller.post(
    "/",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user and set up their default configuration.",
)
async def register_user_endpoint(
    user_data: UserCreate,
    db: DBSession = Depends(get_session),
):
    """
    Creates a new user account with a unique username/email, hashes the password
    using Argon2, and provisions the user's initial configuration with default cosmetics.
    """
    logger.info(f"Received registration request for user: {user_data}")

    user_service = UserService(db)

    try:
        new_user = await user_service.register_user(user_data)
        return new_user
    except HTTPException as e:
        # Re-raise explicit HTTP exceptions from the service layer (e.g., uniqueness errors)
        raise e
    except Exception as e:
        logger.error(f"Unhandled Server Error during registration: {e}")
        # Return a generic 500 error for unhandled exceptions
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during user registration."
        )

@user_controller.get(
    "/cosmetics/",
    response_model=UserCosmeticsListRead,
    status_code=status.HTTP_200_OK,
    summary="Get all cosmetics owned by a specific user.",
    response_description="A list of all cosmetic items owned by the user."
)
async def get_all_user_cosmetics_endpoint(
        db: DBSession = Depends(get_session),
        current_user: TokenUserPayload = Depends(get_current_user)
):
    """
    Retrieves a list of all cosmetic items (backgrounds, skins, effects, icons)
    that a given user has purchased or been provisioned with.
    """
    logger.info(f"Received request for all cosmetics owned by User ID: {current_user.user_id}")

    cosmetic_service = UserCosmeticsService(db)

    try:
        cosmetics_list = await cosmetic_service.get_all_user_cosmetics(current_user.user_id)

        # Format the response to include the user_id and the list of cosmetics
        return UserCosmeticsListRead(
            user_id=current_user.user_id,
            cosmetics=cosmetics_list
        )

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Unhandled Server Error fetching cosmetics for User ID {current_user.user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while retrieving user cosmetics."
        )


@user_controller.post(
    "/login/",
    response_model=Token,  # Response model changed to return the token
    status_code=status.HTTP_200_OK,
    summary="Authenticate a user and return a JWT access token.",
    response_description="Access token upon successful authentication."
)
async def login_user_endpoint(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        db: DBSession = Depends(get_session),
):
    """
    Authenticates a user using a username/email and password. Returns a JWT access token on success.
    """
    logger.info(f"Received request for authentication with username: {form_data.username}")

    user_service = UserService(db)

    try:
        # The service returns the JWT string
        access_token = await user_service.login_user(form_data)

        # Format the response according to the Token schema
        return Token(access_token=access_token, token_type="bearer")
    except HTTPException as e:
        # Re-raise explicit HTTP exceptions (e.g., 401 Unauthorized)
        raise e
    except Exception as e:
        logger.error(f"Unhandled Server Error during login attempt for {form_data.username}: {e}",
                     exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during login."
        )

@user_controller.get(
    "/me/",
    response_model=TokenUserPayload,
    summary="Get details of the currently authenticated user.",
)
async def read_users_me(
    db: DBSession = Depends(get_session),
    current_user: TokenUserPayload = Depends(get_current_user)
):
    """
    Retrieves the payload data from the validated JWT token for the current user.
    This is a protected endpoint.
    """
    return await UserService(db).get_user_by_id(current_user.user_id)


@user_controller.get(
    "/config/",
    response_model=UserConfigRead,
    summary="Retrieve the current user's cosmetic configuration.",
)
async def get_user_config_endpoint(
        db: DBSession = Depends(get_session),
        current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Retrieves the enabled background, skin, colors, and other cosmetic settings for the authenticated user.
    """
    user_config_service = UserConfigService(db)

    return await user_config_service.get_full_user_config_by_user_id(current_user.user_id)


@user_controller.put(
    "/config/",
    response_model=UserConfigRead,
    summary="Update the current user's cosmetic configuration.",
)
async def update_user_config_endpoint(
        update_data: UserConfigUpdate,
        db: DBSession = Depends(get_session),
        current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Updates the cosmetic configuration for the authenticated user.
    Requires cosmetic ownership validation for 'enabled_' fields.
    """
    logger.info(f"Received config update request from user: {current_user.user_id}")

    user_config_service = UserConfigService(db)

    await user_config_service.update_user_config(
        user_id=current_user.user_id,
        update_data=update_data
    )

    full_user_config = await user_config_service.get_full_user_config_by_user_id(current_user.user_id)

    return full_user_config


@user_controller.put(
    "/coins/",
    response_model=UserRead,
    summary="Add coins to a specific user")
async def add_coins_endpoint(
        coins_add_request: CoinAddRequest,
        db: DBSession = Depends(get_session),
        current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Adds a specified amount of coins to a user's account.
    """
    user_service = UserService(db)

    logger.info(f"User {current_user.user_id} executing coin addition: {coins_add_request.amount}")

    return await user_service.add_coins(
        current_user.user_id,
        coins_add_request.amount
    )

@user_controller.get(
    "/cards/",
    response_model=CardListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get all cards owned by the authenticated user.",
    response_description="A list of all card items owned by the user."
)
async def get_all_user_cards_endpoint(
        db: DBSession = Depends(get_session),
        current_user: TokenUserPayload = Depends(get_current_user)
):
    """
    Retrieves a list of all card items
    that the authenticated user has purchased.
    """
    logger.info(f"Received request for all cards owned by User ID: {current_user.user_id}")

    user_card_service = UserCardsService(db)

    try:
        cards_list = await user_card_service.get_all_user_cards(current_user.user_id)

        return CardListResponse(
            cards=cards_list
        )

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Unhandled Server Error fetching cards for User ID {current_user.user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while retrieving user cards."
        )
