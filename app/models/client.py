import uuid

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base


class Client(Base):
    """
    Модель клиента — таблица 'clients' в базе данных.

    Mapped[тип] — современный синтаксис SQLAlchemy 2.0 для объявления типа колонки.
    mapped_column() — настройка колонки (primary key, nullable, default и т.д.).
    """

    __tablename__ = "clients"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="client",
        lazy="selectin",
    )
