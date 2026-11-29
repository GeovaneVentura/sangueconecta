"""Rotas HTTP do módulo de health check."""

from collections.abc import Generator
from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.health.service import DatabaseUnavailableError, check_system_health

router = APIRouter(tags=["Health"])


def get_optional_db() -> Generator[Session | None, None, None]:
    """Tenta abrir sessão de banco sem falhar caso DATABASE_URL esteja ausente."""
    db_generator = get_db()
    try:
        db = next(db_generator)
    except (RuntimeError, SQLAlchemyError):
        yield None
        return

    try:
        yield db
    finally:
        db_generator.close()


@router.get("/health")
def health_check(db: Annotated[Session | None, Depends(get_optional_db)]) -> JSONResponse:
    """Retorna saúde da API e do banco de dados executando SELECT 1."""
    try:
        payload = check_system_health(db)
    except DatabaseUnavailableError as exc:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "error": {
                    "code": "DATABASE_UNAVAILABLE",
                    "message": str(exc),
                    "details": [],
                }
            },
        )

    return JSONResponse(status_code=status.HTTP_200_OK, content=payload)
