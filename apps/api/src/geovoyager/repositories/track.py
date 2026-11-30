import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from geovoyager.models.track import Track
from geovoyager.repositories.base import BaseRepository


class TrackRepository(BaseRepository[Track]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Track)

    async def get_by_id(self, id: uuid.UUID) -> Track | None:
        """根据 ID 查询轨迹"""
        stmt = select(self.model).where(self.model.id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_project(self, project_id: uuid.UUID) -> list[Track]:
        """查询项目下的所有轨迹"""
        stmt = select(self.model).where(self.model.project_id == project_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())