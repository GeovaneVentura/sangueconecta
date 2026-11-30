"""Rotas HTTP do módulo de bolsas de sangue (coleta e consulta)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import exigir_perfis
from app.modules.auth.schemas import UsuarioResponse
from app.modules.bolsas.schemas import (
    BolsaCreateRequest,
    BolsaCreateResponse,
    BolsaDetalheResponse,
    BolsaListResponse,
    FiltrosBolsa,
)
from app.modules.bolsas.service import (
    listar_bolsas,
    obter_detalhe_bolsa,
    registrar_bolsa_coletada,
)

router = APIRouter(prefix="/api/v1/bolsas", tags=["Bolsas"])


@router.post("", response_model=BolsaCreateResponse, status_code=http_status.HTTP_201_CREATED)
def criar_bolsa(
    payload: BolsaCreateRequest,
    operador: Annotated[UsuarioResponse, Depends(exigir_perfis("OPERADOR"))],
    db: Annotated[Session, Depends(get_db)],
) -> BolsaCreateResponse:
    """Registra uma nova bolsa coletada vinculada ao doador (US09 e US10)."""
    return registrar_bolsa_coletada(db, payload, operador)


@router.get("", response_model=BolsaListResponse, status_code=http_status.HTTP_200_OK)
def listar(
    filtros: Annotated[FiltrosBolsa, Depends()],
    usuario: Annotated[UsuarioResponse, Depends(exigir_perfis("OPERADOR", "GESTOR"))],
    db: Annotated[Session, Depends(get_db)],
) -> BolsaListResponse:
    """Lista bolsas de sangue do hemocentro com filtros opcionais."""
    return listar_bolsas(db, usuario, filtros)


@router.get("/{bolsa_id}", response_model=BolsaDetalheResponse, status_code=http_status.HTTP_200_OK)
def detalhar(
    bolsa_id: Annotated[int, Path(gt=0)],
    usuario: Annotated[UsuarioResponse, Depends(exigir_perfis("OPERADOR", "GESTOR"))],
    db: Annotated[Session, Depends(get_db)],
) -> BolsaDetalheResponse:
    """Retorna os detalhes de uma bolsa específica e sua triagem sorológica."""
    return obter_detalhe_bolsa(db, bolsa_id, usuario)
