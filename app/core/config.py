from pydantic_settings import BaseSettings ,SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL:str

    JWT_SECRET_KEY:str

    JWT_ALGORITHM:str="HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES:int=60

    GROQ_API_KEY:str

    GROQ_MODEL:str="gemma2-9b-it"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
