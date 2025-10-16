from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Boiler Market"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    RELOAD: bool = True

app_settings = Settings()
