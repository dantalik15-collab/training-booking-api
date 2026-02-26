import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models.trainer import Trainer
from app.models.time_slot import TimeSlot
from app.schemas.booking_schema import TrainerCreate, TrainerResponse, TimeSlotResponse

router = APIRouter(prefix="/trainers", tags=["Trainers"])


@router.get("/", response_model=list[TrainerResponse])
async def get_all_trainers(session: AsyncSession = Depends(get_session)):
    """GET /trainers/ — список всех тренеров."""
    query = select(Trainer)
    result = await session.execute(query)
    return result.scalars().all()


@router.post("/", response_model=TrainerResponse, status_code=status.HTTP_201_CREATED)
async def create_trainer(
    data: TrainerCreate,
    session: AsyncSession = Depends(get_session),
):
    """POST /trainers/ — добавить нового тренера."""
    trainer = Trainer(
        name=data.name,
        age=data.age,
        gender=data.gender,
        experience_years=data.experience_years,
    )
    session.add(trainer)
    await session.commit()
    await session.refresh(trainer)
    return trainer


@router.get("/{trainer_id}", response_model=TrainerResponse)
async def get_trainer(
    trainer_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    """GET /trainers/{trainer_id} — информация о конкретном тренере."""
    query = select(Trainer).where(Trainer.id == trainer_id)
    result = await session.execute(query)
    trainer = result.scalar_one_or_none()

    if trainer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trainer not found",
        )
    return trainer


@router.post(
    "/{trainer_id}/assign_slot",
    response_model=TimeSlotResponse,
    status_code=status.HTTP_200_OK,
)
async def assign_trainer_to_slot(
    trainer_id: uuid.UUID,
    time_slot_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    """
    POST /trainers/{trainer_id}/assign_slot — назначить тренера на слот.

    Привязывает конкретного тренера к временному слоту.
    После этого клиент при записи увидит, какой тренер ведёт занятие.
    """
    trainer_query = select(Trainer).where(Trainer.id == trainer_id)
    trainer_result = await session.execute(trainer_query)
    trainer = trainer_result.scalar_one_or_none()

    if trainer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trainer not found",
        )

    slot_query = select(TimeSlot).where(TimeSlot.id == time_slot_id)
    slot_result = await session.execute(slot_query)
    time_slot = slot_result.scalar_one_or_none()

    if time_slot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Time slot not found",
        )

    time_slot.trainer_id = trainer.id

    await session.commit()
    await session.refresh(time_slot, ["trainer"])
    return time_slot
