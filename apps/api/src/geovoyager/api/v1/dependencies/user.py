from collections.abc import AsyncIterator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from geovoyager.db.session import get_session
from geovoyager.repositories.user import UserRepository
from geovoyager.services.auth import AuthService

async def get_user_repo(session: AsyncSession = Depends(get_session)) -> AsyncIterator[UserRepository]:
    yield UserRepository(session)

async def get_auth_service(repo: UserRepository = Depends(get_user_repo)) -> AsyncIterator[AuthService]:
    yield AuthService(repo)