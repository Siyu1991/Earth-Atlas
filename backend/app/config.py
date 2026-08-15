from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+pymysql://root:earthatlas123@localhost:3306/earth_atlas"
    REMOTE_DATABASE_URL: str = ""
    REDIS_URL: str = "redis://localhost:6379/0"
    WIKIPEDIA_USER_AGENT: str = "EarthAtlas/1.0 (https://github.com/Siyu1991/Earth-Atlas; biodiversity research project)"
    BHL_API_KEY: str = ""
    SECRET_KEY: str = "earth-atlas-super-secret-key-2024-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    API_V1_PREFIX: str = "/api/v1"

    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
