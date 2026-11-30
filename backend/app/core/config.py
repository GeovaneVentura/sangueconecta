"""Configurações da aplicação carregadas a partir de variáveis de ambiente."""

from pydantic_settings import BaseSettings, SettingsConfigDict


def normalizar_database_url(raw_url: str) -> str:
    """Normaliza URLs postgres/postgresql do Neon para o driver psycopg."""
    cleaned = raw_url.strip()
    if not cleaned:
        return ""
    if cleaned.startswith("postgres://"):
        return cleaned.replace("postgres://", "postgresql+psycopg://", 1)
    if cleaned.startswith("postgresql://"):
        return cleaned.replace("postgresql://", "postgresql+psycopg://", 1)
    return cleaned


class Settings(BaseSettings):
    """Parâmetros de ambiente da API SangueConecta."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    database_url: str = ""
    cors_origins: str = "http://localhost:5173"
    seed_user_password: str = ""
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 480

    @property
    def sqlalchemy_database_url(self) -> str:
        """Retorna a URL de conexão normalizada para SQLAlchemy 2.0 + psycopg."""
        return normalizar_database_url(self.database_url)

    @property
    def cors_origin_list(self) -> list[str]:
        """Retorna a lista limpa de origens permitidas no CORS."""
        return [
            origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()
        ]


settings = Settings()
