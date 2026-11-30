"""Rotas HTTP do módulo de autenticação (US28)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import obter_usuario_atual
from app.modules.auth.schemas import LoginRequest, LoginResponse, UsuarioResponse
from app.modules.auth.service import autenticar_usuario

router = APIRouter(prefix="/api/v1/auth", tags=["Autenticação"])


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> LoginResponse:
    """Autentica operador ou gestor e retorna token JWT."""
    return autenticar_usuario(db, payload.email, payload.senha)


@router.get("/me", response_model=UsuarioResponse, status_code=status.HTTP_200_OK)
def me(
    usuario: Annotated[UsuarioResponse, Depends(obter_usuario_atual)],
) -> UsuarioResponse:
    """Retorna os dados do usuário autenticado pelo token JWT."""
    return usuario
