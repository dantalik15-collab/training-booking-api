from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession
from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=True)

async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncSession:
    """
    Dependency Injection для FastAPI.

    FastAPI вызывает эту функцию автоматически для каждого запроса:
    1. Создаёт новую сессию (async with открывает её)
    2. Передаёт сессию в эндпоинт через параметр Depends(get_session)
    3. После завершения запроса закрывает сессию (async with закрывает её)

    yield — превращает функцию в генератор. Всё до yield — setup,
    всё после yield (если бы было) — teardown.
    """
    async with async_session() as session:
        yield session
