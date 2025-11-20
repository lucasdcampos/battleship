from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from src.model.models import MatchState, ShipOrientation


# --- Input Schema ---


class UserCreate(BaseModel):
    """Schema for user creation request."""

    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """Schema for user login request."""

    username_or_email: str  # Can be either username or email
    password: str


class CoinAddRequest(BaseModel):
    """
    Schema for adding coins to a user's account.
    Amount must be a positive integer.
    """

    amount: int = Field(
        ..., gt=0, description="The amount of coins to add to the user's balance."
    )


class UserConfigUpdate(BaseModel):
    """Schema for updating UserConfig. All fields are optional."""

    enabled_background: int | None = None
    enabled_effect: int | None = None
    enabled_icon: int | None = None
    enabled_destroyer_1: int | None = None
    enabled_destroyer_2: int | None = None
    enabled_aircraft: int | None = None
    enabled_battleship: int | None = None
    enabled_submarine: int | None = None
    primary_color: str | None = None
    secondary_color: str | None = None
    tertiary_color: str | None = None
    font_color: str | None = None


class CosmeticPurchase(BaseModel):
    """Schema for a cosmetic purchase request."""

    cosmetic_id: int

class CardPurchase(BaseModel):
    """Schema for a card purchase request."""

    card_id: str


# --- Output Schemas (Base/Read) ---


# NEW: Schema for successful login response (returns the JWT token)
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

    class Config:
        from_attributes = True


class TokenUserPayload(BaseModel):
    """
    Schema representing the full user data stored in the JWT payload.
    It contains all fields from UserBase.
    """

    user_id: str
    username: str
    email: EmailStr
    coins: int
    user_config_id: int

    class Config:
        from_attributes = True


# --- Output Schemas (Base/Read) ---


# Cosmetic Schemas (used for config)
class CosmeticBase(BaseModel):
    cosmetic_id: int
    description: str
    type: str
    price: int
    link: str  # Include link for asset display

    class Config:
        from_attributes = True


class CosmeticRead(BaseModel):
    """Schema for reading cosmetic details (used for the store)."""

    cosmetic_id: int
    description: str
    type: str
    price: int  # Include price for store display
    link: str  # Include link for asset display

    class Config:
        from_attributes = True


class CosmeticsListResponse(BaseModel):
    cosmetics: Sequence[CosmeticRead]

    class Config:
        from_attributes = True


class UserConfigRead(BaseModel):
    user_config_id: int
    enabled_background: CosmeticBase
    enabled_destroyer_1: CosmeticBase
    enabled_destroyer_2: CosmeticBase
    enabled_battleship: CosmeticBase
    enabled_aircraft: CosmeticBase
    enabled_submarine: CosmeticBase
    enabled_effect: CosmeticBase
    enabled_icon: CosmeticBase
    primary_color: str
    secondary_color: str
    tertiary_color: str
    font_color: str

    class Config:
        from_attributes = True


class UserCosmeticsListRead(BaseModel):
    user_id: str
    cosmetics: Sequence[CosmeticBase]

    class Config:
        from_attributes = True


# User Schemas
class UserBase(BaseModel):
    user_id: str
    username: str
    email: EmailStr
    coins: int
    user_config_id: int

    class Config:
        from_attributes = True


class UserRead(UserBase):
    """Schema for successful user registration response."""

    # This can be extended if more details are returned upon successful registration
    pass


class ShipRead(BaseModel):
    ship_id: str
    name: str
    length: int

    class Config:
        from_attributes = True


class PlayerShipRead(BaseModel):
    match_id: str
    user_id: str
    ship_id: str
    head_coord_x: int
    head_coord_y: int
    orientation: ShipOrientation
    hits: int
    is_sunk: bool

    ship: ShipRead

    class Config:
        from_attributes = True


class MatchGridCellRead(BaseModel):
    match_id: str
    user_id: str
    x: int
    y: int
    is_hit: bool
    ship_id: str | None

    class Config:
        from_attributes = True


class PlayerRead(BaseModel):
    user_id: str
    user: UserRead
    match_id: str
    player_ship: list[PlayerShipRead]
    grid_cell: list[MatchGridCellRead]
    deck: list[DeckRead]

    class Config:
        from_attributes = True


class MatchRead(BaseModel):
    match_id: str
    max_players: int
    board_size: int
    state: MatchState
    is_private: bool
    creator: UserRead
    current_user_id: str | None
    winner_user_id: str | None
    room_name: str | None
    created_at: datetime | None

    player: list[PlayerRead]

    class Config:
        from_attributes = True


class MatchListRead(BaseModel):
    matches: list[MatchRead]

    class Config:
        from_attributes = True


class CardRead(BaseModel):
    card_id: str
    card_name: str
    description: str
    price: int
    link: str

    class Config:
        from_attributes = True


class DeckRead(BaseModel):
    match_id: str
    user_id: str
    card_id: str
    is_used: bool

    card: CardRead

    class Config:
        from_attributes = True


class CardListResponse(BaseModel):
    cards: Sequence[CardRead]

    class Config:
        from_attributes = True