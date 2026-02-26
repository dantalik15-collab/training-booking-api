import uuid
from pydantic import BaseModel, Field, field_validator


class ClientCreate(BaseModel):
    """Схема для создания клиента. Только то, что приходит в POST-запросе."""

    name: str = Field(min_length=1, max_length=100, examples=["Иван"])

    age: int = Field(ge=14, le=100, examples=[25])


class ClientResponse(BaseModel):
    """Схема для ответа. Включает id, который сгенерировала БД."""

    id: uuid.UUID
    name: str
    age: int

    model_config = {"from_attributes": True}


class TrainerCreate(BaseModel):
    """Схема для создания тренера."""

    name: str = Field(min_length=1, max_length=100, examples=["Алексей"])
    age: int = Field(ge=18, le=70, examples=[30])
    gender: str = Field(examples=["male"])
    experience_years: int = Field(ge=0, le=50, examples=[5])

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, gender: str) -> str:
        allowed = ["male", "female"]
        if gender.lower() not in allowed:
            raise ValueError("Пол должен быть 'male' или 'female'")
        return gender.lower()


class TrainerResponse(BaseModel):
    """Ответ с данными тренера."""

    id: uuid.UUID
    name: str
    age: int
    gender: str
    experience_years: int

    model_config = {"from_attributes": True}


class TimeSlotResponse(BaseModel):
    """Ответ со слотом. Клиент видит id (чтобы отправить его при записи), время и статус."""

    id: uuid.UUID
    time: str
    is_available: bool
    trainer: TrainerResponse | None = None

    model_config = {"from_attributes": True}


class BookingCreate(BaseModel):
    """
    Данные для записи на тренировку.
    Клиент отправляет своё имя, возраст и UUID слота, на который хочет записаться.
    """

    client_name: str = Field(min_length=1, max_length=100, examples=["Иван"])
    client_age: int = Field(ge=14, le=100, examples=[25])
    time_slot_id: uuid.UUID

    @field_validator("client_age")
    @classmethod
    def validate_age(cls, client_age: int) -> int:
        if client_age < 18:
            raise ValueError("Возраст должен быть не менее 18 лет")
        return client_age


class BookingResponse(BaseModel):
    """
    Ответ после записи. Включает вложенные объекты client и time_slot,
    чтобы клиент сразу видел все детали своей записи одним запросом.
    """

    id: uuid.UUID
    client: ClientResponse
    time_slot: TimeSlotResponse

    model_config = {"from_attributes": True}
