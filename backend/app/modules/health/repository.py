"""Camada de acesso a dados para verificação de saúde do banco."""

from sqlalchemy import text
from sqlalchemy.orm import Session


def execute_health_query(db: Session) -> int:
    """Executa SELECT 1 no PostgreSQL para validar conectividade."""
    return int(db.execute(text("SELECT 1")).scalar_one())
