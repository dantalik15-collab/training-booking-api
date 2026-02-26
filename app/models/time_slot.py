import uuid

from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class TimeSlot(Base):
    """
    Модель временного слота — таблица 'time_slots' в базе данных.

    Каждая строка — одно доступное время для тренировки (например, "11:00").
    Поле is_available отвечает за то, свободен слот или занят.
    Каждый слот привязан к конкретному тренеру через trainer_id.
    """

    __tablename__ = "time_slots"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    time: Mapped[str] = mapped_column(String(5), nullable=False)

    is_available: Mapped[bool] = mapped_column(Boolean, default=True)

    trainer_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("trainers.id", ondelete="SET NULL"),
        nullable=True,
    )

    trainer: Mapped["Trainer"] = relationship(back_populates="time_slots")

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="time_slot",
        lazy="selectin",
    )
