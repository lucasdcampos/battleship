from pydantic import BaseModel

from src.model.models import MatchState


class Query(BaseModel):
    class Config:
        from_attributes = True


class GetMatchByMatchID(Query):
    match_id: str


class ListMatchesInLobby(Query):
    username_or_room_name: str | None = None


class ListMatches(Query):
    match_state: MatchState | None = None
    user_id: str | None = None


class ListCards(Query):
    user_id: str
