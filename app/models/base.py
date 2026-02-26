from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Базовый класс для всех моделей (таблиц).

    Все наши модели (Client, TimeSlot, Booking) наследуются от Base.
    Благодаря этому SQLAlchemy знает обо всех таблицах и может:
    - Создать их в БД через Base.metadata.create_all()
    - Отслеживать связи между таблицами (Foreign Keys)
    """
    pass
