from __future__ import annotations

import enum
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass

from fastapi import HTTPException, status
from sqlalchemy import (
    BigInteger,
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


class Base(DeclarativeBase):
    """Base class which provides automated table name
    and represents the declarative mapping root."""

    pass


class User(Base):
    __tablename__ = "user"

    user_id: Mapped[str] = mapped_column(String(36), primary_key=True, unique=True)
    username: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(62), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    coins: Mapped[int] = mapped_column(BigInteger, nullable=False)

    user_config_id: Mapped[int] = mapped_column(
        ForeignKey("user_config.user_config_id", ondelete="RESTRICT"), nullable=False
    )


class Deck(Base):
    __tablename__ = "deck"

    match_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )
    card_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("card.card_id"),
        primary_key=True,
    )

    card: Mapped[Card] = relationship(lazy="joined")

    is_used: Mapped[bool] = mapped_column(nullable=False, default=False)

    __table_args__ = (
        ForeignKeyConstraint(
            ["match_id", "user_id"],
            ["player.match_id", "player.user_id"],
        ),
    )


class Card(Base):
    __tablename__ = "card"

    card_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        unique=True,
    )
    card_name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    link: Mapped[str] = mapped_column(String(255), nullable=False)
    price: Mapped[int] = mapped_column(BigInteger, nullable=False)

    def get_effect_visitor(self) -> CardEffectVisitor:
        """Factory method to get the appropriate visitor"""
        visitor_map = {
            "dano_cruz1": DanoCruz1Visitor(),
            "dano_cruz2": DanoCruz2Visitor(),
            "dano_vertical1": DanoVertical1Visitor(),
            "dano_vertical2": DanoVertical2Visitor(),
            "dano_horizontal1": DanoHorizontal1Visitor(),
            "dano_horizontal2": DanoHorizontal2Visitor(),
            "dano_quadrado": DanoQuadradoVisitor(),
            "dano_aleatorio": RandomHitVisitor(),
            "hit_kill": ShipDestroyerVisitor(),
        }
        return visitor_map[self.card_name]


class UserCard(Base):
    __tablename__ = "user_card"

    user_id: Mapped[str] = mapped_column(
        ForeignKey("user.user_id", ondelete="CASCADE"), primary_key=True
    )
    card_id: Mapped[str] = mapped_column(
        ForeignKey("card.card_id", ondelete="CASCADE"), primary_key=True
    )


class Cosmetic(Base):
    __tablename__ = "cosmetic"

    class CosmeticType(enum.Enum):
        """Enum for cosmetic types as defined by your schema."""

        BACKGROUND = "BACKGROUND"
        EFFECT = "EFFECT"
        ICON = "ICON"
        DESTROYER = "DESTROYER"
        BATTLESHIP = "BATTLESHIP"
        AIRCRAFT = "AIRCRAFT"
        SUBMARINE = "SUBMARINE"

    cosmetic_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True, unique=True
    )
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    price: Mapped[int] = mapped_column(BigInteger, nullable=False)
    type: Mapped[str] = mapped_column(String(10), nullable=False)
    link: Mapped[str] = mapped_column(String(255), nullable=False)


class UserCosmetics(Base):
    __tablename__ = "user_cosmetics"

    user_id: Mapped[str] = mapped_column(
        ForeignKey("user.user_id", ondelete="CASCADE"), primary_key=True
    )
    cosmetic_id: Mapped[int] = mapped_column(
        ForeignKey("cosmetic.cosmetic_id", ondelete="CASCADE"), primary_key=True
    )

    __table_args__ = (
        UniqueConstraint("cosmetic_id", name="uq_user_cosmetics_cosmetic_id"),
    )


class UserConfig(Base):
    __tablename__ = "user_config"

    user_config_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True, unique=True
    )

    user_id: Mapped[str] = mapped_column(
        ForeignKey("user.user_id", ondelete="CASCADE"), unique=True, nullable=False
    )

    enabled_background: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )

    enabled_effect: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )
    enabled_icon: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )

    enabled_destroyer_1: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )

    enabled_destroyer_2: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )

    enabled_battleship: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )

    enabled_aircraft: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )

    enabled_submarine: Mapped[int] = mapped_column(
        ForeignKey("user_cosmetics.cosmetic_id", ondelete="RESTRICT"), nullable=False
    )

    primary_color: Mapped[str] = mapped_column(
        String(6), nullable=False, default="#423d3d"
    )
    secondary_color: Mapped[str] = mapped_column(
        String(6), nullable=False, default="#4369db"
    )
    tertiary_color: Mapped[str] = mapped_column(
        String(6), nullable=False, default="#c27d2e"
    )
    font_color: Mapped[str] = mapped_column(
        String(6), nullable=False, default="#ffffff"
    )


@dataclass(frozen=True)
class Vector:
    x_vector: int
    y_vector: int

    def __mul__(self, d: int) -> Vector:
        return Vector(self.x_vector * d, self.y_vector * d)

    def __rmul__(self, d: int) -> Vector:
        return self.__mul__(d)


class ShipOrientation(enum.StrEnum):
    HORIZONTAL = "HORIZONTAL"
    VERTICAL = "VERTICAL"

    @property
    def vector(self) -> Vector:
        if self == ShipOrientation.HORIZONTAL:
            return Vector(1, 0)
        elif self == ShipOrientation.VERTICAL:
            return Vector(0, 1)
        raise ValueError(f"Unknown orientation: {self}")


@dataclass(frozen=True)
class Coord:
    x: int
    y: int

    def __add__(self, other) -> Coord:
        if isinstance(other, Vector):
            return Coord(self.x + other.x_vector, self.y + other.y_vector)
        raise NotImplementedError

    def __str__(self) -> str:
        return str((self.x, self.y))

    def distance(self, other: Coord) -> int:
        return abs(self.x - other.x) + abs(self.y - other.y)


class Ship(Base):
    __tablename__ = "ship"
    ship_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        unique=True,
        server_default=text("gen_random_uuid()"),
    )
    name: Mapped[str] = mapped_column(String(255))
    length: Mapped[int] = mapped_column(Integer)

    def __eq__(self, other) -> bool:
        if isinstance(other, Ship):
            return self.ship_id == other.ship_id
        else:
            return False

    def __hash__(self) -> int:
        return hash(self.ship_id)


class MatchState(enum.StrEnum):
    LOBBY = "LOBBY"
    CARD_PICKING = "CARD_PICKING"
    SHIP_PLACEMENT = "SHIP_PLACEMENT"
    ACTIVE = "ACTIVE"
    FINISHED = "FINISHED"


class MatchError(HTTPException):
    pass


class InvalidMatchStateError(MatchError):
    """Operation not allowed in the current match state."""

    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
        )


class NotPlayerTurnError(MatchError):
    def __init__(self, user_id: str):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"It is not the turn of player with ID {user_id}.",
        )


class PlayerNotFoundError(MatchError):
    def __init__(self, user_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player with ID {user_id} not found in the match.",
        )


class OutOfBoundsError(MatchError):
    def __init__(self, coord: Coord):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Coordinate {coord} is out of the board's bounds.",
        )


class MaxPlayersReachedError(MatchError):
    """Cannot add more players to the match."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Max number of players reached. Cannot add more players to the match.",
        )


class PlayerAlreadyExistsError(MatchError):
    """Player with the same user ID already exists in the match."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail="Player with the same user ID already exists in the match.",
        )


class Match(Base):
    __tablename__ = "match"

    match_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        unique=True,
        server_default=text("gen_random_uuid()"),
    )

    max_players: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default="2",
        default=2,
    )
    board_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default="10",
        default=10,
    )
    state: Mapped[MatchState] = mapped_column(
        Enum(MatchState),
        nullable=False,
        server_default="LOBBY",
        default=MatchState.LOBBY,
    )

    current_user_id: Mapped[str | None] = mapped_column(
        ForeignKey("user.user_id"),
        nullable=True,
    )
    winner_user_id: Mapped[str | None] = mapped_column(
        ForeignKey("user.user_id"),
        nullable=True,
    )

    password: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    room_name: Mapped[str] = mapped_column(String(50), nullable=False)

    is_private: Mapped[bool] = mapped_column(
        nullable=False,
        server_default="false",
        default=False,
    )

    creator_user_id: Mapped[str] = mapped_column(
        ForeignKey("user.user_id"),
        nullable=False,
    )

    player: Mapped[list[Player]] = relationship(
        cascade="all, delete-orphan",
        lazy="joined",
    )

    creator: Mapped[User] = relationship(
        lazy="joined", foreign_keys="[Match.creator_user_id]"
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime, server_default=text("now()"), nullable=False
    )

    def __eq__(self, other) -> bool:
        if not isinstance(other, Match):
            return False
        return self.match_id == other.match_id

    def __hash__(self) -> int:
        return hash(self.match_id)

    def declare_winner(self, player: Player) -> None:
        self.winner_user_id = player.user_id
        self.finish_game()

    def transition_state(self, new_state: MatchState):
        self.state = new_state

    def finish_game(self):
        if self.state == MatchState.FINISHED:
            return
        self.transition_state(MatchState.FINISHED)

    def skip_player_turn(self):
        if self.state != MatchState.ACTIVE:
            raise InvalidMatchStateError(
                f"Cannot change turn in the current state: {self.state}"
            )
        if self.current_user_id:
            self.skip_turn(self.current_user_id)

    def start_ship_placement(self):
        if len(self.player) < 2:
            raise InvalidMatchStateError(
                "Cannot start ship placement with less than 2 players."
            )
        if self.state != MatchState.LOBBY:
            raise InvalidMatchStateError(
                f"Cannot start ship placement from the current state: {self.state}"
            )
        for player in self.player:
            empty_grid_cell = [
                MatchGridCell(
                    user_id=player.user_id,
                    match_id=self.match_id,
                    x=x,
                    y=y,
                )
                for x in range(self.board_size)
                for y in range(self.board_size)
            ]

            player.grid_cell = empty_grid_cell
        self.transition_state(MatchState.SHIP_PLACEMENT)

    def get_player(self, user_id: str) -> Player:
        try:
            return next(player for player in self.player if player.user_id == user_id)
        except StopIteration as exc:
            raise PlayerNotFoundError(user_id) from exc

    def get_remaining_opponents(self, player: Player) -> list[Player]:
        return [p for p in self.player if p != player]

    def add_player(self, new_player: Player, password: str | None = None) -> None:
        self._validate_game_state_for_player_addition()
        self._validate_match_password(password)

        if len(self.player) >= self.max_players:
            raise MaxPlayersReachedError()

        if new_player in self.player:
            raise PlayerAlreadyExistsError()

        self.player.append(new_player)

    def remove_player(self, player: Player) -> None:
        self.player.remove(player)

        if self.state in {MatchState.SHIP_PLACEMENT, MatchState.ACTIVE}:
            remaining_players = self.get_remaining_opponents(player)
            if len(remaining_players) == 1:
                self.declare_winner(remaining_players[0])
        elif self.state == MatchState.LOBBY:
            if len(self.player) == 0:
                self.finish_game()

    def _validate_game_state_for_player_addition(self):
        if self.state != MatchState.LOBBY:
            raise InvalidMatchStateError(
                f"Cannot add players in the current game state: {self.state}"
            )

    def _validate_match_password(self, password: str | None):
        if not self.is_private:
            return
        if self.password is None:
            return
        if self.password != password:
            raise MatchError(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Incorrect match password.",
            )

    def add_ship(self, ship: PlayerShip):
        self._validate_game_state_for_ship_placement()
        self._validate_coordinates_boundaries(ship.occupied_coords)
        self.get_player(ship.user_id).add_ship(ship)

        # Automatically advance to ACTIVE state if all players placed all ships
        if self._all_ships_placed():
            self.advance_to_card_picking()

    def _all_ships_placed(self) -> bool:
        REQUIRED_SHIPS = 5  # TODO: make dynamic  # noqa: N806
        if len(self.player) < self.max_players:
            return False
        return all(len(player.player_ship) == REQUIRED_SHIPS for player in self.player)

    def advance_to_card_picking(self):
        if self.state != MatchState.SHIP_PLACEMENT:
            raise InvalidMatchStateError(
                f"Cannot advance to card picking from the current state: {self.state}"
            )
        if not all(player.player_ship for player in self.player):
            raise InvalidMatchStateError("Not all players have placed their ships.")
        self.transition_state(MatchState.CARD_PICKING)

    def add_deck(self, deck: Deck):
        if self.state != MatchState.CARD_PICKING:
            raise InvalidMatchStateError(
                f"Cannot add deck in the current game state: {self.state}"
            )
        player = self.get_player(deck.user_id)
        player.deck.append(deck)

        # Automatically start the game if all players picked their cards
        if self._all_players_picked_cards():
            self.start_game()

    def _all_players_picked_cards(self) -> bool:
        REQUIRED_CARDS = 3  # TODO: make dynamic  # noqa: N806
        if len(self.player) < self.max_players:
            return False
        return all(len(player.deck) == REQUIRED_CARDS for player in self.player)

    def start_game(self):
        if self.state != MatchState.CARD_PICKING:
            raise InvalidMatchStateError(
                f"Cannot start game from the current state: {self.state}"
            )
        if not all(player.deck for player in self.player):
            raise InvalidMatchStateError("Not all players have picked their cards.")
        self.current_user_id = next(iter(self.player)).user_id
        self.transition_state(MatchState.ACTIVE)

    def _validate_game_state_for_ship_placement(self):
        if self.state != MatchState.SHIP_PLACEMENT:
            raise InvalidMatchStateError(
                f"Cannot place ships in the current game state: {self.state}"
            )

    def add_hits(self, shots: list[Coord], user_id: str):
        if self.state != MatchState.ACTIVE:
            raise InvalidMatchStateError(
                f"Cannot make a move in the current state: {self.state}"
            )
        if user_id != self.current_user_id:
            raise NotPlayerTurnError(user_id)

        opponent: Player = self._get_opponent(user_id)

        events = []
        for coord in shots:
            if self.within_bounds(coord):
                events.extend(opponent.add_hit(coord))
            else:
                events.append(MissEvent())

        if self._all_ships_are_sunk(opponent):
            self.winner_user_id = user_id
            self.transition_state(MatchState.FINISHED)

        if not any(isinstance(event, HitShipEvent) for event in events):
            self.skip_turn(user_id)

    def _all_ships_are_sunk(self, player: Player) -> bool:
        return all(ship.is_sunk for ship in player.player_ship)

    def skip_turn(self, user_id: str):
        opponent = self._get_opponent(user_id)
        self.current_user_id = opponent.user_id

    def _get_opponent(self, user_id: str) -> Player:
        try:
            return next(player for player in self.player if player.user_id != user_id)
        except StopIteration as exc:
            raise PlayerNotFoundError("Opponent not found.") from exc

    def _validate_coordinates_boundaries(self, coords: list[Coord]):
        for coord in coords:
            if not self.within_bounds(coord):
                raise OutOfBoundsError(coord)

    def within_bounds(self, coord: Coord) -> bool:
        return (0 <= coord.x < self.board_size) and (0 <= coord.y < self.board_size)

    def accept_card_effect(
        self, visitor: CardEffectVisitor, user_id: str, coord: Coord | None
    ):
        """
        Accept a card effect visitor.
        Match controls all validation and state changes.
        """
        # Validate match state
        if self.state != MatchState.ACTIVE:
            raise InvalidMatchStateError("Can only play cards during active game")

        # Validate turn
        if user_id != self.current_user_id:
            raise NotPlayerTurnError(user_id)

        # Get player through aggregate
        player = self.get_player(user_id)

        # Let visitor operate on the aggregate
        visitor.visit_match(self, player, coord)

    def play_card(self, user_id: str, card_id: str, coord: Coord | None):
        """
        Play a card - orchestrates through aggregate root.
        """
        player = self.get_player(user_id)

        # Verify card in deck
        card_in_deck = next(
            (deck for deck in player.deck if deck.card_id == card_id), None
        )
        if not card_in_deck:
            raise MatchError(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Card not in player's deck",
            )

        # Get visitor for this card
        visitor = card_in_deck.card.get_effect_visitor()

        # Execute through aggregate root

        self.accept_card_effect(visitor, user_id, coord)

        card_in_deck.is_used = True


@dataclass
class Event:
    pass


@dataclass
class HitShipEvent(Event):
    pass


@dataclass
class MissEvent(Event):
    pass


@dataclass
class ShipSunkEvent(Event):
    pass


class CardEffectVisitor(ABC):
    """Visitor that operates on Match aggregate"""

    @abstractmethod
    def visit_match(self, match: Match, player: Player, coord: Coord | None) -> dict:
        """Visit the match to execute card effect"""
        pass


class RandomHitVisitor(CardEffectVisitor):
    """Shoots a random occupied cell"""

    def visit_match(self, match: Match, player: Player, _coord: Coord | None):
        opponent = match._get_opponent(player.user_id)
        # Find occupied, unhit cells
        occupied_cells: list[MatchGridCell] = [
            cell
            for cell in opponent.grid_cell
            if cell.ship_id is not None and not cell.is_hit
        ]

        if not occupied_cells:
            raise MatchError(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No occupied cells available to hit.",
            )

        target_cell = random.choice(occupied_cells)

        # Match controls the operation
        match.add_hits([target_cell.coord], player.user_id)


class MultiShotVisitor(CardEffectVisitor, ABC):
    """Shoots multiple cells"""

    @abstractmethod
    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        pass

    def visit_match(self, match: Match, player: Player, coord: Coord | None):
        if not coord:
            raise MatchError(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coordinate is required for this card.",
            )
        shots = self.apply_shot_formatting(coord)

        # Execute through match aggregate
        match.add_hits(shots, player.user_id)


class DanoCruz1Visitor(MultiShotVisitor):
    """Shoots in a cross pattern"""

    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        return [
            coord,
            Coord(coord.x + 1, coord.y),
            Coord(coord.x - 1, coord.y),
            Coord(coord.x, coord.y + 1),
            Coord(coord.x, coord.y - 1),
        ]


class DanoCruz2Visitor(MultiShotVisitor):
    """Shoots in a larger cross pattern"""

    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        return [
            coord,
            Coord(coord.x + 1, coord.y),
            Coord(coord.x + 2, coord.y),
            Coord(coord.x - 1, coord.y),
            Coord(coord.x - 2, coord.y),
            Coord(coord.x, coord.y + 1),
            Coord(coord.x, coord.y + 2),
            Coord(coord.x, coord.y - 1),
            Coord(coord.x, coord.y - 2),
        ]


class DanoVertical1Visitor(MultiShotVisitor):
    """Shoots in a vertical line"""

    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        return [
            coord,
            Coord(coord.x, coord.y + 1),
            Coord(coord.x, coord.y + 2),
        ]


class DanoVertical2Visitor(MultiShotVisitor):
    """Shoots in a longer vertical line"""

    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        return [
            coord,
            Coord(coord.x, coord.y + 1),
            Coord(coord.x, coord.y + 2),
            Coord(coord.x, coord.y + 3),
            Coord(coord.x, coord.y + 4),
        ]


class DanoHorizontal1Visitor(MultiShotVisitor):
    """Shoots in a horizontal line"""

    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        return [
            coord,
            Coord(coord.x + 1, coord.y),
            Coord(coord.x + 2, coord.y),
        ]


class DanoHorizontal2Visitor(MultiShotVisitor):
    """Shoots in a longer horizontal line"""

    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        return [
            coord,
            Coord(coord.x + 1, coord.y),
            Coord(coord.x + 2, coord.y),
            Coord(coord.x + 3, coord.y),
            Coord(coord.x + 4, coord.y),
        ]


class DanoQuadradoVisitor(MultiShotVisitor):
    """Shoots in a square pattern"""

    def apply_shot_formatting(self, coord: Coord) -> list[Coord]:
        return [
            coord,
            Coord(coord.x + 1, coord.y),
            Coord(coord.x, coord.y + 1),
            Coord(coord.x + 1, coord.y + 1),
        ]


class ShipDestroyerVisitor(CardEffectVisitor):
    """If it hits a ship, destroys it entirely"""

    def visit_match(self, match: Match, player: Player, coord: Coord | None):
        if not coord:
            raise MatchError(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coordinate is required for this card.",
            )
        opponent = match._get_opponent(player.user_id)

        if not match.within_bounds(coord):
            raise OutOfBoundsError(coord)

        cell = opponent.get_grid_cell(coord)

        if cell.ship_id:
            ship = opponent.get_player_ship(cell.ship_id)

            # Destroy entire ship through match
            all_ship_coords = ship.occupied_coords
            match.add_hits(all_ship_coords, player.user_id)
        else:
            # Just a regular hit
            match.add_hits([coord], player.user_id)


class InvalidGridCellError(MatchError):
    def __init__(self, coord: Coord):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Grid cell at coordinate {coord} is invalid.",
        )


class InvalidPlayerShipError(MatchError):
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )


class ShipPlacementError(MatchError):
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )


class ShipAlreadyPlacedError(MatchError):
    def __init__(self, ship: PlayerShip):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Ship with ID {ship.ship_id} has already been placed on the board.",
        )


class Player(Base):
    __tablename__ = "player"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("user.user_id"),
        primary_key=True,
    )

    match_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("match.match_id"),
        primary_key=True,
    )

    player_ship: Mapped[list[PlayerShip]] = relationship(
        cascade="all, delete-orphan",
        lazy="selectin",
        foreign_keys="[PlayerShip.match_id, PlayerShip.user_id]",
    )
    grid_cell: Mapped[list[MatchGridCell]] = relationship(
        cascade="all, delete-orphan",
        lazy="selectin",
        foreign_keys="[MatchGridCell.match_id, MatchGridCell.user_id]",
    )

    user: Mapped[User] = relationship(lazy="joined")

    deck: Mapped[list[Deck]] = relationship(
        cascade="all, delete-orphan",
        lazy="selectin",
        foreign_keys="[Deck.match_id, Deck.user_id]",
    )

    def __hash__(self) -> int:
        return hash((self.match_id, self.user_id))

    def __eq__(self, other):
        if isinstance(other, Player):
            return (self.user_id == other.user_id) and (self.match_id == other.match_id)
        else:
            return False

    def get_player_ship(self, ship_id: str) -> PlayerShip:
        try:
            return next(ship for ship in self.player_ship if ship.ship_id == ship_id)
        except StopIteration as exc:
            raise InvalidPlayerShipError(f"Ship with ID {ship_id} not found.") from exc

    def get_grid_cell(self, coord: Coord) -> MatchGridCell:
        try:
            return next(cell for cell in self.grid_cell if cell.coord == coord)
        except StopIteration as exc:
            raise InvalidGridCellError(coord) from exc

    def add_ship(self, ship: PlayerShip):
        if self.can_add_ship(ship):
            self.player_ship.append(ship)
            for coord in ship.occupied_coords:
                grid_cell = self.get_grid_cell(coord)
                grid_cell.ship_id = ship.ship_id
            return ship.ship_id

    def can_add_ship(self, ship: PlayerShip) -> bool:
        if ship in self.player_ship:
            raise ShipAlreadyPlacedError(ship)
        for coord in ship.occupied_coords:
            grid_cell = self.get_grid_cell(coord)
            if (grid_cell.ship_id is not None) or grid_cell.is_hit:
                raise ShipPlacementError(
                    "Ship placement overlaps with existing ship or hit cell."
                )

        return True

    def add_hit(self, coord: Coord) -> list[Event]:
        grid_cell = self.get_grid_cell(coord)

        if grid_cell.is_hit:
            return [MissEvent()]

        grid_cell.is_hit = True

        if grid_cell.ship_id is not None:
            ship = self.get_player_ship(grid_cell.ship_id)
            events = ship.add_hit()
            return events
        else:
            return [MissEvent()]


class PlayerShip(Base):
    __tablename__ = "player_ship"

    match_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )
    ship_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("ship.ship_id"),
        primary_key=True,
    )

    head_coord_x: Mapped[int]
    head_coord_y: Mapped[int]
    orientation: Mapped[ShipOrientation] = mapped_column(
        Enum(ShipOrientation), nullable=False
    )
    hits: Mapped[int] = mapped_column(server_default="0")
    is_sunk: Mapped[bool] = mapped_column(server_default="false")

    __table_args__ = (
        ForeignKeyConstraint(
            ["match_id", "user_id"],
            ["player.match_id", "player.user_id"],
        ),
    )

    ship: Mapped[Ship] = relationship(lazy="joined")

    def __hash__(self) -> int:
        return hash((self.match_id, self.user_id, self.ship_id))

    def __eq__(self, other) -> bool:
        if isinstance(other, PlayerShip):
            return (
                (self.match_id == other.match_id)
                and (self.user_id == other.user_id)
                and (self.ship_id == other.ship_id)
            )
        else:
            return False

    @property
    def head_coord(self) -> Coord:
        return Coord(self.head_coord_x, self.head_coord_y)

    @property
    def occupied_coords(self) -> list[Coord]:
        points = [
            self.head_coord + (self.orientation.vector * d)
            for d in range(self.ship.length)
        ]

        return points

    def add_hit(self) -> list[Event]:
        if self.is_sunk:
            return [MissEvent()]
        events = []
        self.hits += 1
        events.append(HitShipEvent())
        if self.hits >= self.ship.length:
            self.is_sunk = True
            events.append(ShipSunkEvent())
        return events


class MatchGridCell(Base):
    __tablename__ = "match_grid_cell"

    match_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )
    x: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )
    y: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    is_hit: Mapped[bool] = mapped_column(server_default="false")

    ship_id: Mapped[str | None] = mapped_column(ForeignKey("ship.ship_id"))

    __table_args__ = (
        ForeignKeyConstraint(
            ["match_id", "user_id"],
            ["player.match_id", "player.user_id"],
        ),
    )

    @property
    def coord(self) -> Coord:
        return Coord(self.x, self.y)
