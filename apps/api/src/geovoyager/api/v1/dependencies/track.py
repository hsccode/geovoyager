from collections.abc import AsyncIterator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from geovoyager.db.session import get_session
from geovoyager.repositories.track import TrackRepository
from geovoyager.services.track import TrackService


async def get_track_repo(session: AsyncSession = Depends(get_session)) -> AsyncIterator[TrackRepository]:
    yield TrackRepository(session)


async def get_track_service(repo: TrackRepository = Depends(get_track_repo)) -> AsyncIterator[TrackService]:
    yield TrackService(repo)