from collections.abc import AsyncIterator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from geovoyager.db.session import get_session
from geovoyager.repositories.project import ProjectRepository
from geovoyager.services.project import ProjectService


async def get_project_repo(session: AsyncSession = Depends(get_session)) -> AsyncIterator[ProjectRepository]:
    """Project 模块专属的 Repository 依赖"""
    yield ProjectRepository(session)


async def get_project_service(repo: ProjectRepository = Depends(get_project_repo)) -> AsyncIterator[ProjectService]:
    """Project 模块专属的 Service 依赖"""
    yield ProjectService(repo)