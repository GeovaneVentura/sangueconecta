"""Rotas HTTP do módulo de bolsas de sangue (coleta, triagem e rastreamento)."""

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
    TimelineBolsaResponse,
    TriagemCreateRequest,
    TriagemRegistroResponse,
)
from app.modules.bolsas.service import (
    listar_bolsas,
    obter_detalhe_bolsa,
    obter_timeline_bolsa,
    registrar_bolsa_coletada,
    registrar_triagem_sorologica,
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


@router.post(
    "/{bolsa_id}/triagem",
    response_model=TriagemRegistroResponse,
    status_code=http_status.HTTP_201_CREATED,
)
def registrar_triagem(
    bolsa_id: Annotated[int, Path(gt=0)],
    payload: TriagemCreateRequest,
    operador: Annotated[UsuarioResponse, Depends(exigir_perfis("OPERADOR"))],
    db: Annotated[Session, Depends(get_db)],
) -> TriagemRegistroResponse:
    """Registra resultado sorológico da bolsa com aprovação ou descarte automático (US11/US13)."""
    return registrar_triagem_sorologica(db, bolsa_id, payload, operador)


@router.get(
    "/{bolsa_id}/timeline",
    response_model=TimelineBolsaResponse,
    status_code=http_status.HTTP_200_OK,
)
def consultar_timeline(
    bolsa_id: Annotated[int, Path(gt=0)],
    usuario: Annotated[UsuarioResponse, Depends(exigir_perfis("OPERADOR", "GESTOR"))],
    db: Annotated[Session, Depends(get_db)],
) -> TimelineBolsaResponse:
    """Retorna a linha do tempo cronológica e imutável da bolsa (US12)."""
    return obter_timeline_bolsa(db, bolsa_id, usuario)
