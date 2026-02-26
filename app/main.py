from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from app.core.database import engine, async_session
from app.models import Base, TimeSlot
from app.routers.booking_router import router as booking_router
from app.routers.trainer_router import router as trainer_router

DEFAULT_SLOTS = ["11:00", "13:00", "17:00"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan — жизненный цикл приложения.

    Код ДО yield выполняется при запуске сервера (startup):
    - Создаёт таблицы в БД, если их нет
    - Заполняет time_slots начальными данными

    Код ПОСЛЕ yield выполняется при остановке сервера (shutdown):
    - Закрывает все подключения к БД

    Это замена устаревших @app.on_event("startup") / @app.on_event("shutdown").
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        result = await session.execute(select(TimeSlot))
        if not result.scalars().all():
            for time_value in DEFAULT_SLOTS:
                session.add(TimeSlot(time=time_value, is_available=True))
            await session.commit()

    yield

    await engine.dispose()


app = FastAPI(
    title="Training Booking API",
    description="API для записи клиентов на тренировку",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(booking_router)
app.include_router(trainer_router)
