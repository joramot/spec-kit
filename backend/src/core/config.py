from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "postgresql+asyncpg://eam:eam_dev_password@localhost:5432/eam_db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT
    jwt_secret: str = "change-me"
    jwt_expire_seconds: int = 3600

    # Email
    mail_server: str = "smtp.example.com"
    mail_port: int = 587
    mail_username: str = ""
    mail_password: str = ""
    mail_from: str = "alerts@example.com"
    mail_tls: bool = True
    mail_ssl: bool = False

    # CORS
    cors_origins: list[str] = ["http://localhost:5173"]

    # App
    app_env: str = "development"

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


settings = Settings()
