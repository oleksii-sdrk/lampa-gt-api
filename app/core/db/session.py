from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.db.engine import engine

AsyncSessionFactory = async_sessionmaker(engine, expire_on_commit=False)


async def get_db_session() -> AsyncGenerator[AsyncSession]:
    async with AsyncSessionFactory() as session:
        async with session.begin():
            yield session


type DBSessionDep = Annotated[AsyncSession, Depends(get_db_session)]

# Same session, but the commit (the exit of `session.begin()`) runs right after
# the endpoint returns and *before* the response is sent, so a failed commit
# reaches the caller as a 500 instead of a 200 whose data was never written.
# With the default request scope FastAPI runs that exit after the response has
# already gone out. Use it for endpoints whose success status must mean
# "committed" (cron jobs); dependencies sharing the session must use it too.
type DBSessionBeforeResponseDep = Annotated[
    AsyncSession, Depends(get_db_session, scope="function")
]
