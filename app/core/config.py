from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Настройки приложения.
    pydantic-settings автоматически читает переменные из .env файла
    и подставляет их сюда. Если переменной нет в .env — используется значение по умолчанию.
    """

    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000

    DB_USER: str = "postgres"
    DB_PASS: str = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "training_booking"

    @property
    def database_url(self) -> str:
        """
        Формирует строку подключения к БД.
        Формат: драйвер://пользователь:пароль@хост:порт/имя_базы

        postgresql+asyncpg — означает, что мы используем PostgreSQL
        через асинхронный драйвер asyncpg (для работы с async/await).
        Для синхронной версии было бы postgresql+psycopg2.
        """
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    class Config:
        env_file = ".env"


settings = Settings()
