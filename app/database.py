from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

db_url = (
    f"postgresql+asyncpg://{settings.db_name}:"
    f"{settings.db_secret.get_secret_value()}"
    f"@{settings.db_host}:"
    f"{settings.db_port}"
    f"/{settings.db_name}"
)
# db_url = (
#     "postgresql+asyncpg://whoami:f5e6195f1f579e512fcb54e0800dec07@localhost:5432/whoami"
# )

engine = create_async_engine(url=db_url)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
