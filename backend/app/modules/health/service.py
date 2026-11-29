"""Camada de serviço para verificação de saúde da API e do banco."""

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.modules.health.repository import execute_health_query


class DatabaseUnavailableError(Exception):
    """Erro de domínio lançado quando o banco de dados não responde."""


def check_system_health(db: Session | None) -> dict[str, str]:
    """Verifica a conectividade com o banco e retorna o status padronizado."""
    if db is None:
        raise DatabaseUnavailableError("Banco de dados indisponível.")

    try:
        result = execute_health_query(db)
    except SQLAlchemyError as exc:
        raise DatabaseUnavailableError("Banco de dados indisponível.") from exc

    if result != 1:
        raise DatabaseUnavailableError("Banco de dados indisponível.")

    return {
        "status": "ok",
        "api": "ok",
        "database": "ok",
    }
