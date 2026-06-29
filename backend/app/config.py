from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SecureDoc Vault"
    environment: str = "local"
    api_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    database_url: str = "postgresql+psycopg://securedoc:securedocpass@localhost:5432/securedocdb"
    jwt_secret: str = "change-this-long-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120

    aws_region: str = "ap-southeast-1"
    s3_bucket_name: str | None = None
    use_local_storage: bool = True
    local_storage_dir: str = "local_storage"

    max_upload_mb: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.api_cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
