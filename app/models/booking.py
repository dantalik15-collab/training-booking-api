import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class Booking(Base):
    """
    Модель записи на тренировку — таблица 'bookings' в базе данных.

    Это таблица-связка (junction table): она соединяет клиента с временным слотом.
    Без неё нам пришлось бы хранить client_id прямо в time_slots,
    что сломало бы нормализацию и не позволило бы легко отменять/переносить записи.
    """

    __tablename__ = "bookings"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    client_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE"),
        nullable=False,
    )
    time_slot_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("time_slots.id", ondelete="CASCADE"),
        nullable=False,
    )

    client: Mapped["Client"] = relationship(back_populates="bookings")
    time_slot: Mapped["TimeSlot"] = relationship(back_populates="bookings")
