import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from geovoyager.models.project import Project
from geovoyager.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Project)

    async def increment_view_count(self, id: uuid.UUID) -> None:
        """原子性增加浏览次数"""
        project = await self.get_by_id(id)
        if project is None:
            return
        project.view_count += 1
        await self.session.flush()