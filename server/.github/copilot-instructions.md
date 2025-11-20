# AI Coding Agent Instructions - Match System

## Overview
Match management system for a multiplayer Battleship game. Focus on the `Match` domain model and its supporting layers (service, controller, repository, commands/queries, schemas).

## Architecture: Rich Domain Model Pattern

### Core Principle
**Business logic lives in the domain model** (`src/model/models.py`), NOT in services:
- `Match` class: contains game state machine, player management, ship placement, hit validation
- Related entities: `Player`, `PlayerShip`, `MatchGridCell`, `Ship`
- Services orchestrate transactions but delegate all business logic to models

**Critical**: When adding match features, put logic in `Match` methods, not `MatchService`.

## Match Domain Model (`src/model/models.py`)

### State Machine
Matches follow strict state transitions via `MatchState` enum:
```python
LOBBY → SHIP_PLACEMENT → ACTIVE → FINISHED
```

**State Transition Methods**:
- `start_ship_placement()`: LOBBY → SHIP_PLACEMENT (validates 2+ players, initializes empty grids)
- `start_game()`: SHIP_PLACEMENT → ACTIVE (validates all ships placed, sets first player turn)
- `finish_game()`: Any → FINISHED (idempotent)
- `declare_winner(player)`: Sets winner, calls `finish_game()`

All transitions validate current state and raise `InvalidMatchStateError` if illegal.

### Player Management
```python
match.add_player(player: Player)     # Only in LOBBY state
match.remove_player(player: Player)  # Auto-declares winner if 1 player remains
match.get_player(user_id: str)       # Raises PlayerNotFoundError
```

**Validation**:
- `MaxPlayersReachedError`: Cannot exceed `match.max_players` (default: 2)
- `PlayerAlreadyExistsError`: Same `user_id` already in match
- `InvalidMatchStateError`: Player operations only in LOBBY

### Ship Placement
```python
match.add_ship(ship: PlayerShip)  # Only in SHIP_PLACEMENT state
```

**Auto-advancement**: When all players place 5 ships (hardcoded `REQUIRED_SHIPS`), automatically calls `start_game()`.

**Validation** (via `Player.add_ship()`):
- `ShipPlacementError`: Overlaps existing ship or hit cell
- `ShipAlreadyPlacedError`: Ship already placed
- `OutOfBoundsError`: Ship coordinates exceed `board_size` (default: 10)

### Hit/Attack System
```python
match.add_hits(shots: list[Coord], user_id: str)
```

**Validation**:
- Must be `ACTIVE` state
- `NotPlayerTurnError`: `user_id != match.current_user_id`
- Coordinates checked via `match.within_bounds(coord)`

**Flow**:
1. Get opponent via `_get_opponent(user_id)`
2. For each coord: `opponent.add_hit(coord)` (marks grid cell, updates ship hits)
3. Check if all opponent ships sunk → declare winner and finish
4. Else: switch turn to opponent

### Coordinate System
```python
@dataclass(frozen=True)
class Coord:
    x: int
    y: int
    def __add__(self, other: Vector) -> Coord: ...
```

**Ship Orientation**:
```python
class ShipOrientation(enum.StrEnum):
    HORIZONTAL = "HORIZONTAL"  # vector: (1, 0)
    VERTICAL = "VERTICAL"      # vector: (0, 1)
```

**Ship Coordinates**: `PlayerShip.occupied_coords` calculates all positions:
```python
[head_coord + (orientation.vector * d) for d in range(ship.length)]
```

### Domain Exceptions
All extend `MatchError(HTTPException)` in `models.py`:
- `InvalidMatchStateError` (409 CONFLICT): Illegal operation for current state
- `NotPlayerTurnError` (403 FORBIDDEN): Wrong player attempting action
- `PlayerNotFoundError` (404 NOT_FOUND): User not in match
- `OutOfBoundsError` (403 FORBIDDEN): Coord outside board
- `MaxPlayersReachedError` (403 FORBIDDEN): Cannot add more players
- `PlayerAlreadyExistsError` (409 CONFLICT): Duplicate user_id
- `ShipPlacementError` (403 FORBIDDEN): Invalid ship placement
- `ShipAlreadyPlacedError` (403 FORBIDDEN): Ship already on board
- `InvalidPlayerShipError` (403 FORBIDDEN): Ship not found
- `InvalidGridCellError` (403 FORBIDDEN): Grid cell not found

**Pattern**: Models raise these directly; services let them propagate to controllers.

## Match Service Layer (`src/service/match_service.py`)

### Responsibilities
- Open/close Unit of Work transactions
- Fetch entities from repositories
- Call domain model methods
- Convert domain models to Pydantic schemas
- Handle `MatchNotFoundError` (service-level exception)

### Unit of Work Pattern
```python
async with self.uow as uow:
    match = await uow.matches.get(match_id)
    match.add_player(player)  # Domain logic
    await uow.commit()        # Commits or auto-rolls back on exception
```

**Type Hint**: Use `UoWDep` for FastAPI dependency injection in controllers.

### Key Methods
- `create_match(cmd: CreateMatch)`: Creates `Match` with first `Player`, commits, returns `MatchRead`
- `join_match(cmd: JoinMatch)`: Fetches match, calls `match.add_player()`, commits
- `start_ship_placement(cmd: StartShipPlacement)`: Calls `match.start_ship_placement()`, commits
- `place_fleet(cmd: PlaceFleet)`: Loops ships, creates `PlayerShip`, calls `match.add_ship()` for each
- `list_matches_in_lobby(query: ListMatchesInLobby)`: Returns filtered lobby matches as `MatchListRead`
- `list_all_ships()`: Returns all `Ship` definitions as `list[ShipRead]`

## Match Controller (`src/controller/match_controller.py`)

### Endpoint Pattern
1. Receive `*Request` schema (HTTP body) or `Query` (query params)
2. Extract `user_id` from `TokenUserPayload` (auth dependency)
3. Build `Command` or `Query` object
4. Pass to `MatchService` method
5. Return `MatchRead` or `MatchListRead` schema

### Router Config
```python
match_controller = APIRouter(
    prefix="/match",
    tags=["Match Management"],
)
```
**Auth**: Applied at router registration in `main.py`: `dependencies=[Depends(get_current_user)]`

### Endpoints
- `POST /match/`: Create match (takes `CreateMatchRequest`, auth adds `user_id`)
- `GET /match/`: List lobby matches (query filter: `username_or_room_name`)
- `GET /match/{match_id}/`: Get match details
- `PUT /match/join/`: Join match (takes `JoinMatchRequest`, auth adds `user_id`)
- `PATCH /match/{match_id}/start/`: Start ship placement phase
- `POST /match/{match_id}/place_fleet/`: Place ships (takes `PlaceFleetRequest`, auth adds `user_id`)
- `GET /match/definitions/ships/`: List all ship definitions

## Commands & Queries (`src/model/`)

### Commands (`commands.py`) - State Changes
```python
class CreateMatchRequest(Command):  # HTTP input
    room_name: str
    password: str | None
    is_private: bool

class CreateMatch(Command):  # Service layer
    user_id: str  # Added by controller from auth
    room_name: str
    password: str | None
    is_private: bool
```

**Pattern**: `*Request` classes for HTTP, plain Command classes with `user_id` for service layer.

**Other Commands**: `JoinMatch`, `StartShipPlacement`, `PlaceFleet`, `PlaceShip`

### Queries (`queries.py`) - Read Operations
```python
class ListMatchesInLobby(Query):
    username_or_room_name: str | None = None
```

Use `Annotated[QueryClass, Query()]` in FastAPI for query parameters.

## Match Repository (`src/repository/base_repository.py`)

### MatchRepository
Extends `AbstractSqlAlchemyRepository[models.Match]`:

**Methods**:
- `get(match_id: str)`: Fetch single match by ID
- `add(match: Match)`: Add match to session (no commit)
- `list_all_lobby(username_or_room_name: str | None)`: Query LOBBY matches with optional filter (joins User, filters on `room_name` or `username` with `ilike`)
- `list_all_ships()`: Returns all `Ship` definitions

**Pattern**: Repositories return domain models, not ORM result proxies.

## Schemas (`src/schemas/schemas.py`)

### Match Output Schemas
```python
class MatchRead(BaseModel):
    match_id: str
    room_name: str
    max_players: int
    board_size: int
    state: MatchState
    player: list[PlayerRead]
    # ... other fields
    
    class Config:
        from_attributes = True  # Enables ORM conversion

class MatchListRead(BaseModel):
    matches: list[MatchRead]  # Lists wrapped in parent object
```

**Pattern**: All `*Read` schemas use `from_attributes = True` for SQLAlchemy model conversion.

### Match-Related Schemas
- `PlayerRead`: Player details with nested `user` and `player_ship`
- `PlayerShipRead`: Ship placement with orientation and hit tracking
- `ShipRead`: Ship definitions (name, length, ship_id)
- `MatchGridCellRead`: Grid cell state (coordinates, hit status, ship_id)

## Development Workflow

### Docker Commands
```powershell
docker compose build  # Build image
docker compose up     # Run on port 80
```
Health check: `http://localhost/health`

### Code Quality
- **Ruff**: Strict linting, E501 ignored, 88 char line length
- **Type hints required**: MyPy enabled
- Use double quotes for strings

### Key Files
- **Domain**: `src/model/models.py` (Match, Player, PlayerShip, MatchGridCell, Ship + exceptions)
- **Service**: `src/service/match_service.py` + `src/service/unit_of_work.py`
- **Controller**: `src/controller/match_controller.py`
- **Repository**: `src/repository/base_repository.py` (MatchRepository)
- **DTOs**: `src/model/commands.py`, `src/model/queries.py`, `src/schemas/schemas.py`
