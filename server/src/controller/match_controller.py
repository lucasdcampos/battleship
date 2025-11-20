import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.config.auth_config import get_current_user
from src.model import commands, queries
from src.schemas.schemas import (
    MatchListRead,
    MatchRead,
    ShipRead,
    TokenUserPayload,
)
from src.service.match_service import MatchService
from src.service.unit_of_work import UoWDep

logger = logging.getLogger(__name__)


match_controller = APIRouter(
    prefix="/match",
    tags=["Match Management"],
)


@match_controller.get(
    "/{match_id}/",
    response_model=MatchRead,
    status_code=status.HTTP_200_OK,
    summary="Get match by its ID",
    response_description="Details about a match from the store",
)
async def get_match_by_id(
    match_id: str,
    uow: UoWDep,
):
    """
    Retrieves a match by its ID.
    """
    logger.info(f"Received request to get match by ID: {match_id}")

    match_service = MatchService(uow)

    return await match_service.get_match_by_id(match_id)


@match_controller.post(
    "/",
    response_model=MatchRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new match",
    response_description="Details about the newly created match",
)
async def create_match(
    request: commands.CreateMatchRequest,
    uow: UoWDep,
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Creates a new match.
    """
    logger.info("Received request to create a new match")

    match_service = MatchService(uow)

    cmd = commands.CreateMatch(user_id=current_user.user_id, **request.model_dump())

    return await match_service.create_match(cmd)


@match_controller.get("/", response_model=MatchListRead)
async def list_games(
    request: Annotated[queries.ListMatchesInLobby, Query()],
    uow: UoWDep,
):
    match_service = MatchService(uow)
    return await match_service.list_matches_in_lobby(request)


@match_controller.get("/list/all/", response_model=MatchListRead)
async def list_all_games(
    request: Annotated[queries.ListMatches, Query()],
    uow: UoWDep,
):
    match_service = MatchService(uow)
    return await match_service.list_matches(request)


@match_controller.put("/join/", response_model=MatchRead)
async def join_match(
    request: commands.JoinMatchRequest,
    uow: UoWDep,
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Join a match as a player.
    """
    logger.info("Received request to join a match")

    match_service = MatchService(uow)

    cmd = commands.JoinMatch(user_id=current_user.user_id, **request.model_dump())

    return await match_service.join_match(cmd)


@match_controller.patch(
    "/{match_id}/start/", response_model=MatchRead, status_code=status.HTTP_200_OK
)
async def start_ship_placement(
    match_id: str,
    uow: UoWDep,
):
    """
    Start the ship placement phase.
    """
    logger.info(f"Received request to start ship placement for match {match_id}")

    match_service = MatchService(uow)

    cmd = commands.StartShipPlacement(match_id=match_id)

    return await match_service.start_ship_placement(cmd)


@match_controller.patch(
    "/{match_id}/skip_turn/", response_model=MatchRead, status_code=status.HTTP_200_OK
)
async def skip_turn(
    match_id: str,
    uow: UoWDep,
):
    """
    Skip player turn.
    """
    logger.info(f"Received request to skip player turn for match {match_id}")

    match_service = MatchService(uow)

    cmd = commands.SkipTurn(match_id=match_id)

    return await match_service.skip_player_turn(cmd)


@match_controller.post(
    "/{match_id}/place_fleet/", response_model=MatchRead, status_code=status.HTTP_200_OK
)
async def place_fleet(
    match_id: str,
    request: commands.PlaceFleetRequest,
    uow: UoWDep,
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Place a fleet of ships in the match.
    """
    logger.info(f"Received request to place a fleet for match {match_id}")

    match_service = MatchService(uow)

    cmd = commands.PlaceFleet(
        match_id=match_id,
        user_id=current_user.user_id,
        fleet=request.fleet,
    )

    return await match_service.place_fleet(cmd)


@match_controller.get(
    "/definitions/ships/", response_model=list[ShipRead], status_code=status.HTTP_200_OK
)
async def get_ships(uow: UoWDep):
    """
    Retrieves all ships.
    """
    logger.info("Received request to get ships")

    match_service = MatchService(uow)

    return await match_service.list_all_ships()


@match_controller.post(
    "/{match_id}/shoot/", response_model=MatchRead, status_code=status.HTTP_200_OK
)
async def shoot(
    match_id: str,
    request: commands.ShootBoardCellRequest,
    uow: UoWDep,
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Player shoots at a coordinate in the match.
    """
    logger.info(
        f"Received request to shoot at coordinate {request.coord_x}, {request.coord_y} for match {match_id}"
    )

    match_service = MatchService(uow)

    cmd = commands.ShootBoardCell(
        match_id=match_id,
        user_id=current_user.user_id,
        coord_x=request.coord_x,
        coord_y=request.coord_y,
    )

    return await match_service.shoot(cmd)


@match_controller.post(
    "/{match_id}/play_card/", response_model=MatchRead, status_code=status.HTTP_200_OK
)
async def play_card(
    match_id: str,
    request: commands.PlayCardRequest,
    uow: UoWDep,
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Player plays a card in the match.
    """
    logger.info(
        f"Received request to play a card {request.card_id} for match {match_id}"
    )

    match_service = MatchService(uow)

    cmd = commands.PlayCard(
        match_id=match_id, user_id=current_user.user_id, **request.model_dump()
    )

    return await match_service.play_card(cmd)


@match_controller.post(
    "/{match_id}/pick_cards/", response_model=MatchRead, status_code=status.HTTP_200_OK
)
async def pick_cards(
    match_id: str,
    request: commands.PickCardsRequest,
    uow: UoWDep,
    current_user: TokenUserPayload = Depends(get_current_user),
):
    """
    Player picks cards in the match.
    """
    logger.info(
        f"Received request to pick cards for deck {request} for match {match_id}"
    )

    match_service = MatchService(uow)

    cmd = commands.PickCards(
        match_id=match_id,
        user_id=current_user.user_id,
        card_ids=request.card_ids,
    )

    return await match_service.pick_cards(cmd)
