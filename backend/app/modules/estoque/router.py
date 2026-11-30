"""Rotas HTTP do módulo de estoque (US15)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import exigir_perfis
from app.modules.auth.schemas import UsuarioResponse
from app.modules.estoque.schemas import EstoquePainelResponse
from app.modules.estoque.service import obter_painel_estoque

router = APIRouter(prefix="/api/v1/estoque", tags=["Estoque"])


@router.get("", response_model=EstoquePainelResponse, status_code=status.HTTP_200_OK)
def painel_estoque(
    gestor: Annotated[UsuarioResponse, Depends(exigir_perfis("GESTOR"))],
    db: Annotated[Session, Depends(get_db)],
) -> EstoquePainelResponse:
    """Retorna o estoque atual de bolsas aptas por tipo sanguíneo do hemocentro."""
    return obter_painel_estoque(db, gestor)
