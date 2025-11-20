import abc
import logging
from typing import TypeVar

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.model import models

T = TypeVar("T")
logger = logging.getLogger(__name__)


class AbstractSqlAlchemyRepository[T](abc.ABC):
    def __init__(self, session: AsyncSession, model_class: type[T]):
        super().__init__()
        self.session = session
        self.model_class = model_class

    def add(self, aggregate: T):
        self.session.add(aggregate)

    @abc.abstractmethod
    def get(self, aggregate_id: str) -> T | None:
        raise NotImplementedError


class MatchRepository(AbstractSqlAlchemyRepository[models.Match]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, models.Match)

    async def get(self, match_id: str) -> models.Match | None:
        stmt = select(models.Match).where(models.Match.match_id == match_id)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def add(self, match: models.Match) -> models.Match:
        self.session.add(match)
        return match

    async def list_all_lobby(
        self,
        username_or_room_name: str | None = None,
    ) -> list[models.Match]:
        state = models.MatchState.LOBBY

        statement = select(models.Match).filter_by(state=state)

        if username_or_room_name:
            statement = statement.join(
                models.User, models.User.user_id == models.Match.creator_user_id
            )

            statement = statement.filter(
                or_(
                    models.Match.room_name.ilike(f"%{username_or_room_name}%"),
                    models.User.username.ilike(f"%{username_or_room_name}%"),
                )
            )

        result = await self.session.execute(statement)
        result = list(result.scalars().unique().all())
        result.sort(key=lambda m: m.created_at, reverse=True)  # type: ignore[arg-type]
        return result

    async def list_matches(
        self,
        match_state: models.MatchState | None = None,
        user_id: str | None = None,
    ) -> list[models.Match]:
        statement = select(models.Match)

        if match_state:
            statement = statement.filter_by(state=match_state)

        if user_id:
            statement = statement.filter(
                models.Match.player.any(models.Player.user_id == user_id)
            )

        result = await self.session.execute(statement)
        result = list(result.scalars().unique().all())
        result.sort(key=lambda m: m.created_at, reverse=True)  # type: ignore[arg-type]
        return result

    async def list_all_ships(self) -> list[models.Ship]:
        stmt = select(models.Ship)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def list_user_cards(
        self,
        user_id: str,
    ) -> list[models.Deck]:
        statement = select(models.Deck).filter_by(user_id=user_id)
        result = await self.session.execute(statement)

        return list(result.scalars().all())
