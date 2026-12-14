import os


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./addresses.db")
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()


settings = Settings()
