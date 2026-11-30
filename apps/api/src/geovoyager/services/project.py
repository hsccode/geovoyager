import uuid

from geovoyager.core.errors import NotFoundError, PermissionDeniedError
from geovoyager.models.project import Project
from geovoyager.repositories.project import ProjectRepository
from geovoyager.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate


class ProjectService:
    def __init__(self, repo: ProjectRepository) -> None:
        self.repo = repo

    async def create(self, data: ProjectCreate, owner_id: uuid.UUID) -> ProjectRead:
        project = Project(
            owner_id=owner_id,  # ← 绑定所有者
            name=data.name,
            description=data.description,
            map_style=data.map_style,
            is_public=data.is_public,
        )
        created = await self.repo.create(project)
        return ProjectRead.model_validate(created)

    async def get_by_id(self, id: uuid.UUID) -> ProjectRead:
        project = await self.repo.get_by_id(id)
        if project is None:
            raise NotFoundError("项目不存在", details={"project_id": str(id)})
        return ProjectRead.model_validate(project)

    async def list_projects(
            self,
            name_contains: str | None = None,
            limit: int = 10,
            offset: int = 0
    ) -> tuple[list[ProjectRead], int]:
        """查询列表和总数"""
        # 1. 调用 Repository 查数据
        items = await self.repo.list_projects(name_contains, limit, offset)

        # 2. 调用 Repository 查总数
        total = await self.repo.count_projects(name_contains)

        # 3. 把 ORM 对象转换成 Pydantic 模型返回
        return [ProjectRead.model_validate(p) for p in items], total

    async def list_my_projects(
            self,
            owner_id: uuid.UUID,  # ← 只查我的
            name_contains: str | None = None,
            limit: int = 10,
            offset: int = 0
    ) -> tuple[list[ProjectRead], int]:
        items = await self.repo.list_projects(owner_id, name_contains, limit, offset)
        total = await self.repo.count_projects(owner_id, name_contains)
        return [ProjectRead.model_validate(p) for p in items], total

    async def update(self, id: uuid.UUID, data: ProjectUpdate, current_user_id: uuid.UUID) -> ProjectRead:
        project = await self.repo.get_by_id(id)
        if project is None:
            raise NotFoundError("项目不存在")

        if project.owner_id != current_user_id:  # ← 权限校验
            raise PermissionDeniedError("只有项目所有者才能修改")

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)

        await self.repo.session.flush()
        await self.repo.session.refresh(project)
        return ProjectRead.model_validate(project)

    async def delete(self, id: uuid.UUID, current_user_id: uuid.UUID) -> None:
        project = await self.repo.get_by_id(id)
        if project is None:
            raise NotFoundError("项目不存在")

        if project.owner_id != current_user_id:  # ← 权限校验
            raise PermissionDeniedError("只有项目所有者才能删除")

        await self.repo.soft_delete(id)

    async def increment_view(self, id: uuid.UUID) -> None:
        await self.repo.increment_view_count(id)
