import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_session
from app.models.client import Client
from app.models.time_slot import TimeSlot
from app.models.booking import Booking
from app.schemas.booking_schema import (
    BookingCreate,
    BookingResponse,
    TimeSlotResponse,
)

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.get("/slots", response_model=list[TimeSlotResponse])
async def get_available_slots(session: AsyncSession = Depends(get_session)):
    """
    GET /bookings/slots — возвращает список свободных слотов.

    Клиент вызывает этот эндпоинт первым, чтобы узнать,
    на какое время можно записаться, и получить UUID нужного слота.
    """

    query = (
        select(TimeSlot)
        .where(TimeSlot.is_available == True)
        .options(
            selectinload(TimeSlot.trainer),
        )
    )

    result = await session.execute(query)
    return result.scalars().all()


@router.get("/all_slots", response_model=list[TimeSlotResponse])
async def get_all_slots(session: AsyncSession = Depends(get_session)):

    query = select(TimeSlot).options(
        selectinload(TimeSlot.trainer),
    )

    result = await session.execute(query)
    return result.scalars().all()


@router.get("/occupied_slots", response_model=list[BookingResponse])
async def get_occupied_slots(session: AsyncSession = Depends(get_session)):
    query = select(Booking).options(
        selectinload(Booking.client),
        selectinload(Booking.time_slot).selectinload(TimeSlot.trainer),
    )
    result = await session.execute(query)
    return result.scalars().all()


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    data: BookingCreate,
    session: AsyncSession = Depends(get_session),
):
    """
    POST /bookings/ — записывает клиента на тренировку.

    Порядок действий:
    1. Ищем слот по time_slot_id
    2. Проверяем, что слот существует (если нет → 404)
    3. Проверяем, что слот свободен (если нет → 400)
    4. Создаём клиента в таблице clients
    5. Создаём запись (booking) в таблице bookings
    6. Помечаем слот как занятый (is_available = False)
    7. Сохраняем всё одним commit (транзакция — атомарность)
    """

    query = select(TimeSlot).where(TimeSlot.id == data.time_slot_id)
    result = await session.execute(query)
    time_slot = result.scalar_one_or_none()

    if time_slot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Time slot not found",
        )

    if not time_slot.is_available:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Time slot {time_slot.time} is already booked",
        )

    client = Client(name=data.client_name, age=data.client_age)
    session.add(client)

    await session.flush()

    booking = Booking(client_id=client.id, time_slot_id=time_slot.id)
    session.add(booking)

    time_slot.is_available = False

    await session.commit()

    await session.refresh(booking, ["client", "time_slot"])
    await session.refresh(booking.time_slot, ["trainer"])

    return booking


@router.delete(
    "/{booking_id}", response_model=TimeSlotResponse, status_code=status.HTTP_200_OK
)
async def cancel_booking(
    booking_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    """
    DELETE /bookings/{booking_id} — отменяет запись.

    Находит booking по UUID, освобождает слот (is_available = True),
    удаляет запись. Код ответа 204 — "успешно, но тело ответа пустое".
    """
    query = select(Booking).where(Booking.id == booking_id)
    result = await session.execute(query)
    booking = result.scalar_one_or_none()

    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )

    slot_query = select(TimeSlot).where(TimeSlot.id == booking.time_slot_id)
    slot_result = await session.execute(slot_query)
    time_slot = slot_result.scalar_one_or_none()

    if time_slot:
        time_slot.is_available = True

    await session.delete(booking)
    await session.commit()
    await session.refresh(time_slot, ["trainer"])
    return time_slot
