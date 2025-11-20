import logging
from typing import Optional

from fastapi import APIRouter, status, HTTPException, Depends, Query

from src.config.auth_config import get_current_user
from src.config.database_config import DBSession, get_session
from src.schemas.schemas import CosmeticPurchase, TokenUserPayload, UserCosmeticsListRead, \
    CosmeticsListResponse, CosmeticRead
from src.service.cosmetic_service import CosmeticService
from src.service.user_cosmetics_service import UserCosmeticsService

logger = logging.getLogger(__name__)

cosmetic_controller = APIRouter(
    prefix="/cosmetics",
    tags=["Cosmetic Store"],
)

@cosmetic_controller.get(
    "/{cosmetic_id}/",
    response_model=CosmeticRead,
    status_code=status.HTTP_200_OK,
    summary="Get cosmetic by its ID",
    response_description="Details about a cosmetic from the store"
)
async def get_cosmetic_by_id(
    cosmetic_id: int,
    db: DBSession = Depends(get_session),
    current_user: TokenUserPayload = Depends(get_current_user)
):
    """
    Retrieves a cosmetic by its ID.
    """
    logger.info("Received request to get cosmetic by ID")

    cosmetic_service = CosmeticService(db)

    try:
        return await cosmetic_service.get_cosmetic_by_id(cosmetic_id)
    except HTTPException as e:
        # Re-raise explicit HTTP exceptions from the service layer (e.g., uniqueness errors)
        raise e
    except Exception as e:
        logger.error(f"Unhandled Server Error fetching all cosmetics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while retrieving cosmetic."
        )

@cosmetic_controller.get(
    "/",
    response_model=CosmeticsListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get all available cosmetic items.",
    response_description="A list of all cosmetic items in the store."
)
async def get_all_cosmetics(
    db: DBSession = Depends(get_session),
    c_type: Optional[str] = Query(
        None,
        description="Filter cosmetics by type (e.g., 'Background', 'Skin')."
    ),
    current_user: TokenUserPayload = Depends(get_current_user)
):
    """
    Retrieves a list of all cosmetic items (backgrounds, skins, effects, icons)
    that are available in the game store.
    """
    logger.info("Received request for all cosmetics in the store.")

    cosmetic_service = CosmeticService(db)

    try:
        cosmetics = await cosmetic_service.get_all_cosmetics(c_type)

        # Returns HTTP 200 OK with the list (which may be empty)
        return CosmeticsListResponse(cosmetics=cosmetics)

    except Exception as e:
        logger.error(f"Unhandled Server Error fetching all cosmetics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while retrieving all cosmetics."
        )

@cosmetic_controller.post(
    "/purchase/",
    response_model=UserCosmeticsListRead,
    status_code=status.HTTP_200_OK,
    summary="Allow the authenticated user to purchase a cosmetic item.",
)
async def purchase_cosmetic_endpoint(
    purchase_data: CosmeticPurchase,
    db: DBSession = Depends(get_session),
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Handles the purchase of a cosmetic item.
    Validations include:
    1. Cosmetic ID must exist.
    2. User must not already own the item.
    3. User must have sufficient coins.
    """
    logger.info(f"Received purchase request from user {current_user.user_id} for cosmetic {purchase_data.cosmetic_id}")

    user_cosmetics_service = UserCosmeticsService(db)

    cosmetics = await user_cosmetics_service.purchase_cosmetic(
        user_id=current_user.user_id,
        cosmetic_id=purchase_data.cosmetic_id
    )

    return UserCosmeticsListRead(
        user_id=current_user.user_id,
        cosmetics=cosmetics
    )
