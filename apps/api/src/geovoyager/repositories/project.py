import uuid
from sqlalchemy import func, select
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

    async def list_projects(
            self,
            owner_id: uuid.UUID,
            name_contains: str | None = None,
            limit: int = 10,
            offset: int = 0
    ) -> list[Project]:
        """根据条件动态查询项目列表"""
        # 1.基础查询语句
        stmt = select(self.model).where(self.model.owner_id == owner_id)

        if name_contains is not None:
            stmt = stmt.where(self.model.name.like(f"%{name_contains}%"))

        stmt = stmt.limit(limit).offset(offset)

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_projects(self, owner_id: uuid.UUID, name_contains: str | None = None) -> int:
        """根据条件查询总数"""
        stmt = select(func.count(self.model.id)).where(self.model.owner_id == owner_id)

        if name_contains:
            stmt = stmt.where(self.model.name.ilike(f"%{name_contains}%"))

        result = await self.session.execute(stmt)
        return result.scalar_one()
