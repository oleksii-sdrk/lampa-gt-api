from typing import Annotated

from fastapi import Depends
from supabase import AsyncClient, create_async_client

from app.core.config import Settings, make_settings


async def get_supabase_client(
    settings: Annotated[Settings, Depends(make_settings)],
) -> AsyncClient:
    # A fresh client per request — supabase-py's auth client keeps its
    # "current session" as mutable instance state, so sharing one client
    # across concurrent requests would let one user's session leak into
    # another's. Every auth call below passes tokens explicitly instead
    # of relying on that internal state.
    return await create_async_client(settings.supabase_url, settings.supabase_publishable_key)


SupabaseClientDep = Annotated[AsyncClient, Depends(get_supabase_client)]
