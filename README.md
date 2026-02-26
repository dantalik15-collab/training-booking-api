# Training Booking API

REST API для записи клиентов на тренировки в фитнес-клубе.
Позволяет управлять расписанием, тренерами и записями клиентов.

## Стек технологий

- **Python 3.14**
- **FastAPI** — асинхронный веб-фреймворк
- **SQLAlchemy 2.0** — ORM с поддержкой async (asyncpg)
- **PostgreSQL** — база данных
- **Pydantic v2** — валидация данных
- **UUID** — идентификация записей

## Возможности

- Просмотр доступных и занятых слотов для тренировок
- Запись клиента на тренировку с проверкой доступности слота
- Отмена записи с автоматическим освобождением слота
- Управление тренерами (создание, просмотр)
- Назначение тренера на временной слот
- Валидация данных (возраст, формат полей)

## Структура проекта

```
training_booking/
├── kira.py                          # Точка входа
├── .env.example                     # Шаблон переменных окружения
├── requirements.txt                 # Зависимости
└── app/
    ├── main.py                      # FastAPI приложение + lifespan
    ├── core/
    │   ├── config.py                # Настройки (читает .env)
    │   └── database.py              # Подключение к БД + сессия
    ├── models/
    │   ├── base.py                  # Базовый класс моделей
    │   ├── client.py                # Таблица clients
    │   ├── trainer.py               # Таблица trainers
    │   ├── time_slot.py             # Таблица time_slots
    │   └── booking.py               # Таблица bookings
    ├── schemas/
    │   └── booking_schema.py        # Pydantic-схемы валидации
    └── routers/
        ├── booking_router.py        # Эндпоинты записей
        └── trainer_router.py        # Эндпоинты тренеров
```

## Схема базы данных

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   clients    │     │   bookings   │     │  time_slots   │     │   trainers   │
├──────────────┤     ├──────────────┤     ├──────────────┤     ├──────────────┤
│ id (UUID PK) │◄────│ client_id FK │     │ id (UUID PK) │◄────│ id (UUID PK) │
│ name         │     │ time_slot_id─│────►│ time          │     │ name         │
│ age          │     │ id (UUID PK) │     │ is_available  │     │ age          │
└──────────────┘     └──────────────┘     │ trainer_id FK─│────►│ gender       │
                                          └──────────────┘     │ experience   │
                                                               └──────────────┘
```

## API эндпоинты

### Bookings

| Метод    | URL                       | Описание                          |
|----------|---------------------------|-----------------------------------|
| `GET`    | `/bookings/slots`         | Список свободных слотов           |
| `GET`    | `/bookings/all_slots`     | Все слоты (свободные и занятые)   |
| `GET`    | `/bookings/occupied_slots`| Все текущие записи                |
| `POST`   | `/bookings/`              | Записать клиента на тренировку    |
| `DELETE` | `/bookings/{booking_id}`  | Отменить запись                   |

### Trainers

| Метод    | URL                                     | Описание                      |
|----------|-----------------------------------------|-------------------------------|
| `GET`    | `/trainers/`                            | Список всех тренеров          |
| `GET`    | `/trainers/{trainer_id}`                | Информация о тренере          |
| `POST`   | `/trainers/`                            | Добавить тренера              |
| `POST`   | `/trainers/{trainer_id}/assign_slot`    | Назначить тренера на слот     |

## Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone https://github.com/YOUR_USERNAME/training-booking-api.git
cd training-booking-api
```

### 2. Создать виртуальное окружение

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить базу данных

Создать базу данных в PostgreSQL:

```sql
CREATE DATABASE training_booking;
```

Скопировать файл окружения и заполнить своими данными:

```bash
cp .env.example .env
```

### 5. Запустить сервер

```bash
python kira.py
```

Сервер запустится на `http://localhost:8002`

### 6. Открыть документацию API

Swagger UI: `http://localhost:8002/docs`

## Пример использования

### Создать тренера

```bash
curl -X POST http://localhost:8002/trainers/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Алексей", "age": 30, "gender": "male", "experience_years": 5}'
```

### Посмотреть доступные слоты

```bash
curl http://localhost:8002/bookings/slots
```

### Записаться на тренировку

```bash
curl -X POST http://localhost:8002/bookings/ \
  -H "Content-Type: application/json" \
  -d '{"client_name": "Кира", "client_age": 25, "time_slot_id": "<UUID слота>"}'
```