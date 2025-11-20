import logging

from fastapi import HTTPException, status

from src.model import commands, models, queries
from src.schemas.schemas import CardRead, MatchListRead, MatchRead, ShipRead
from src.service import unit_of_work

logger = logging.getLogger(__name__)


class BaseError(HTTPException):
    pass


class MatchNotFoundError(BaseError):
    """Match with the given ID was not found."""

    def __init__(self, match_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {match_id} not found.",
        )


class OutOfBoundsError(BaseError):
    """Coord is out of the board's bounds."""

    pass


class InvalidHitError(BaseError):
    """Hit does not belong to the player or match."""

    pass


class ShipPlacementError(BaseError):
    """Ship placement is invalid."""

    pass


class ShipAlreadyPlacedError(BaseError):
    """Ship with the same ID has already been placed on the board."""

    pass


class InvalidPlayerShipError(BaseError):
    """PlayerShip does not belong to the player or match."""

    pass


class MaxPlayersReachedError(BaseError):
    """Cannot add more players to the match."""

    pass


class PlayerAlreadyExistsError(BaseError):
    """Player with the same user ID already exists in the match."""

    pass


class InvalidGameStateError(BaseError):
    """Operation not allowed in the current match state."""

    pass


class PlayerNotFoundError(BaseError):
    """Player with the given user ID was not found in the match."""

    pass


class InvalidGridCellError(BaseError):
    """Grid cell does not belong to the player or match."""

    pass


class NotPlayerTurnError(BaseError):
    """It's not the player's turn."""

    pass


class MatchService:
    """Handles business logic related to Match operations."""

    def __init__(self, uow: unit_of_work.AbstractUnitOfWork):
        self.uow = uow

    async def get_match_by_id(self, match_id: str) -> MatchRead:
        """Retrieve a match by its ID."""
        async with self.uow as uow:
            match = await self._get_match_or_404(uow, match_id)

            return MatchRead.model_validate(match)

    async def create_match(self, cmd: commands.CreateMatch) -> MatchRead:
        """Create a new match."""
        async with self.uow as uow:
            player = models.Player(user_id=cmd.user_id)
            match = models.Match(
                state=models.MatchState.LOBBY,
                max_players=2,
                board_size=10,
                player=[player],
                room_name=cmd.room_name,
                password=cmd.password,
                is_private=cmd.is_private,
                creator_user_id=cmd.user_id,
            )
            await uow.matches.add(match)

            await uow.commit()
            logger.info(f"Created new match with ID {match.match_id}.")
            return await self.get_match_by_id(match.match_id)

    async def list_matches_in_lobby(
        self,
        query: queries.ListMatchesInLobby,
    ) -> MatchListRead:
        """List matches in the lobby state, optionally filtered by room name and username."""
        async with self.uow as uow:
            matches = await uow.matches.list_all_lobby(
                username_or_room_name=query.username_or_room_name
            )

            return MatchListRead.model_validate({"matches": matches})

    async def list_matches(
        self,
        query: queries.ListMatches,
    ) -> MatchListRead:
        """List matches, optionally filtered by state, username, and room name."""
        async with self.uow as uow:
            matches = await uow.matches.list_matches(
                match_state=query.match_state,
                user_id=query.user_id,
            )

            return MatchListRead.model_validate({"matches": matches})

    async def join_match(self, cmd: commands.JoinMatch) -> MatchRead:
        """Join a match as a player."""
        async with self.uow as uow:
            match = await self._get_match_or_404(uow, cmd.match_id)

            new_player = models.Player(user_id=cmd.user_id)
            match.add_player(new_player, cmd.password)

            await uow.commit()
            logger.info(
                f"Player with user ID {cmd.user_id} joined match {cmd.match_id}."
            )
            return await self.get_match_by_id(cmd.match_id)

    async def start_ship_placement(self, cmd: commands.StartShipPlacement) -> MatchRead:
        """Start the ship placement phase."""
        async with self.uow as uow:
            match = await self._get_match_or_404(uow, cmd.match_id)

            match.start_ship_placement()

            await uow.commit()
            logger.info(f"Match with ID {cmd.match_id} started ship placement phase.")

            return await self.get_match_by_id(cmd.match_id)

    async def skip_player_turn(self, cmd: commands.SkipTurn) -> MatchRead:
        """Skip player turn."""
        async with self.uow as uow:
            match = await self._get_match_or_404(uow, cmd.match_id)

            match.skip_player_turn()

            await uow.commit()

            return await self.get_match_by_id(cmd.match_id)

    async def place_fleet(self, cmd: commands.PlaceFleet) -> MatchRead:
        """Place a fleet of ships for a player in a match."""

        async with self.uow as uow:
            match = await self._get_match_or_404(uow, cmd.match_id)

            ships = await uow.matches.list_all_ships()

            ships = await uow.matches.list_all_ships()
            ship_dict = {ship.ship_id: ship for ship in ships}
            for ship_location in cmd.fleet:
                player_ship = models.PlayerShip(
                    ship_id=ship_location.ship_id,
                    ship=ship_dict.get(ship_location.ship_id),
                    head_coord_x=ship_location.head_coord_x,
                    head_coord_y=ship_location.head_coord_y,
                    orientation=ship_location.orientation,
                    user_id=cmd.user_id,
                    match_id=cmd.match_id,
                )
                match.add_ship(player_ship)
            await uow.commit()
            logger.info(
                f"Player with user ID {cmd.user_id} placed fleet in match {cmd.match_id}."
            )
            return await self.get_match_by_id(cmd.match_id)

    async def pick_cards(self, cmd: commands.PickCards) -> MatchRead:
        """Pick cards for a player in a match."""
        async with self.uow as uow:
            match = await self._get_match_or_404(uow, cmd.match_id)

            if len(cmd.card_ids) != 3:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Exactly 3 cards must be picked.",
                )

            for card_id in cmd.card_ids:
                deck = models.Deck(
                    user_id=cmd.user_id,
                    match_id=cmd.match_id,
                    card_id=card_id,
                )
                match.add_deck(deck)

            await uow.commit()
            logger.info(
                f"Player with user ID {cmd.user_id} picked cards in match {cmd.match_id}."
            )
            return await self.get_match_by_id(cmd.match_id)

    async def list_all_ships(self) -> list[ShipRead]:
        async with self.uow as uow:
            ships = await uow.matches.list_all_ships()
            return [ShipRead.model_validate(ship) for ship in ships]

    async def shoot(self, cmd: commands.ShootBoardCell) -> MatchRead:
        """Shoot a cell on the opponent's board."""
        async with self.uow as uow:
            match = await self._get_match_or_404(uow, cmd.match_id)

            hits = [models.Coord(x=cmd.coord_x, y=cmd.coord_y)]

            match.add_hits(hits, cmd.user_id)

            await uow.commit()
            logger.info(
                f"Player with user ID {cmd.user_id} shot the enemy at ({cmd.coord_x}, {cmd.coord_y}) in match {cmd.match_id}."
            )
            return await self.get_match_by_id(cmd.match_id)

    async def play_card(self, cmd: commands.PlayCard) -> MatchRead:
        """Play a card in the match."""
        async with self.uow as uow:
            match = await self._get_match_or_404(uow, cmd.match_id)

            coord = (
                models.Coord(x=cmd.coord_x, y=cmd.coord_y)
                if cmd.coord_x is not None and cmd.coord_y is not None
                else None
            )

            match.play_card(cmd.user_id, cmd.card_id, coord)

            await uow.commit()
            logger.info(
                f"Player with user ID {cmd.user_id} played card {cmd.card_id} in match {cmd.match_id}."
            )
            return await self.get_match_by_id(cmd.match_id)

    async def list_cards(self, query: queries.ListCards) -> list[CardRead]:
        async with self.uow as uow:
            decks = await uow.matches.list_user_cards(
                user_id=query.user_id,
            )
            return [CardRead.model_validate(deck) for deck in decks]

    async def _get_match_or_404(
        self, uow: unit_of_work.AbstractUnitOfWork, match_id: str
    ) -> models.Match:
        """Helper method to retrieve a match or raise MatchNotFoundError."""
        match = await uow.matches.get(match_id)
        if not match:
            logger.warning(f"Match with ID {match_id} not found.")
            raise MatchNotFoundError(match_id)
        return match
