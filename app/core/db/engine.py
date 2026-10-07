from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings

engine = create_async_engine(
    settings.database_url,
    connect_args={
        "ssl": "require"
    },  # Aiven requires TLS; matches sslmode=require
    pool_pre_ping=True,  # free tier drops idle connections — revalidate before use
    pool_recycle=300,
)
