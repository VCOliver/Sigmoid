from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    sigaa_username: str
    sigaa_password: str

    class Config:
        env_file = ".env"  # Load from the .env file

settings = Settings()
