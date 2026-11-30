"""Rotas HTTP do módulo de doadores (apoio à US09)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import exigir_perfis
from app.modules.auth.schemas import UsuarioResponse
from app.modules.doadores.schemas import DoadorListResponse, FiltrosDoador
from app.modules.doadores.service import listar_doadores

router = APIRouter(prefix="/api/v1/doadores", tags=["Doadores"])


@router.get("", response_model=DoadorListResponse, status_code=status.HTTP_200_OK)
def listar(
    filtros: Annotated[FiltrosDoador, Depends()],
    _usuario: Annotated[UsuarioResponse, Depends(exigir_perfis("OPERADOR", "GESTOR"))],
    db: Annotated[Session, Depends(get_db)],
) -> DoadorListResponse:
    """Lista doadores fictícios pré-cadastrados para seleção na coleta."""
    return listar_doadores(db, filtros)
