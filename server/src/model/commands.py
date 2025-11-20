from pydantic import BaseModel

from src.model.models import ShipOrientation


class Command(BaseModel):
    class Config:
        from_attributes = True


class CreateMatchRequest(Command):
    room_name: str
    password: str | None = None
    is_private: bool = False


class CreateMatch(Command):
    user_id: str
    room_name: str
    password: str | None = None
    is_private: bool = False


class JoinMatchRequest(Command):
    match_id: str
    password: str | None = None


class JoinMatch(Command):
    user_id: str
    match_id: str
    password: str | None = None


class StartShipPlacement(Command):
    match_id: str


class PlaceShip(Command):
    ship_id: str
    head_coord_x: int
    head_coord_y: int
    orientation: ShipOrientation


class PlaceFleetRequest(Command):
    fleet: list[PlaceShip]


class PlaceFleet(Command):
    match_id: str
    user_id: str
    fleet: list[PlaceShip]


class PickCardsRequest(Command):
    card_ids: list[str]


class PickCards(Command):
    match_id: str
    user_id: str
    card_ids: list[str]


class ShootBoardCellRequest(Command):
    coord_x: int
    coord_y: int


class ShootBoardCell(Command):
    match_id: str
    user_id: str
    coord_x: int
    coord_y: int


class SkipTurn(Command):
    match_id: str


class PlayCardRequest(Command):
    card_id: str
    coord_x: int | None = None
    coord_y: int | None = None


class PlayCard(Command):
    match_id: str
    user_id: str
    card_id: str
    coord_x: int | None = None
    coord_y: int | None = None
