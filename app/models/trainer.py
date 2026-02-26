import uuid

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class Trainer(Base):
    """
    Модель тренера — таблица 'trainers' в базе данных.

    Каждый тренер имеет имя, возраст, пол и стаж работы.
    Связан с таблицей time_slots — у тренера может быть несколько слотов.
    """

    __tablename__ = "trainers"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)

    gender: Mapped[str] = mapped_column(String(10), nullable=False)

    experience_years: Mapped[int] = mapped_column(Integer, nullable=False)

    time_slots: Mapped[list["TimeSlot"]] = relationship(
        back_populates="trainer",
        lazy="selectin",
    )
