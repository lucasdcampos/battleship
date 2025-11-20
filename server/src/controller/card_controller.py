import logging

from fastapi import APIRouter, status, HTTPException, Depends

from src.config.auth_config import get_current_user
from src.config.database_config import DBSession, get_session
from src.schemas.schemas import TokenUserPayload, CardRead, CardListResponse, CardPurchase
from src.service.card_service import CardService
from src.service.user_card_service import UserCardsService

logger = logging.getLogger(__name__)

card_controller = APIRouter(
    prefix="/cards",
    tags=["Cards Store"],
)

@card_controller.get(
    "/{card_id}/",
    response_model=CardRead,
    status_code=status.HTTP_200_OK,
    summary="Get card by its ID",
    response_description="Details about a card from the store"
)
async def get_card_by_id(
    card_id: str,
    db: DBSession = Depends(get_session)
):
    """
    Retrieves a card by its ID.
    """
    logger.info("Received request to get card by ID")

    card_service = CardService(db)

    try:
        return await card_service.get_card_by_id(card_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Unhandled Server Error fetching all card: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while retrieving cosmetic."
        )

@card_controller.get(
    "/",
    response_model=CardListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get all available card items.",
    response_description="A list of all card items in the store."
)
async def get_all_cards(
    db: DBSession = Depends(get_session),
):
    """
    Retrieves a list of all card items
    that are available in the game store.
    """
    logger.info("Received request for all cards in the store.")

    card_service = CardService(db)

    try:
        cards = await card_service.get_all_cards()

        return CardListResponse(cards=cards)

    except Exception as e:
        logger.error(f"Unhandled Server Error fetching all cosmetics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while retrieving all cards."
        )

@card_controller.post(
    "/purchase/",
    response_model=CardListResponse,
    status_code=status.HTTP_200_OK,
    summary="Allow the authenticated user to purchase a card item.",
)
async def purchase_card_endpoint(
    purchase_data: CardPurchase,
    db: DBSession = Depends(get_session),
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Handles the purchase of a card item.
    Validations include:
    1. Card ID must exist.
    2. User must not already own the item.
    3. User must have sufficient coins.
    """
    logger.info(f"Received purchase request from user {current_user.user_id} for card {purchase_data.card_id}")

    user_cards_service = UserCardsService(db)

    cards = await user_cards_service.purchase_card(
        user_id=current_user.user_id,
        card_id=purchase_data.card_id
    )

    return CardListResponse(
        cards=cards
    )
