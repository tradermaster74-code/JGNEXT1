from pydantic import BaseSettings

class Settings(BaseSettings):
    app_name: str = "JGNEXT API"
    environment: str = "development"
    database_url: str = "sqlite:///jgnext.db"

settings = Settings()
