"""Dependências FastAPI reutilizáveis para autenticação e controle de acesso (RBAC)."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import NaoAutenticadoError
from app.modules.auth.schemas import UsuarioResponse
from app.modules.auth.service import obter_usuario_do_token, validar_perfil_autorizado

bearer_scheme = HTTPBearer(auto_error=False)


def obter_usuario_atual(
    credenciais: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> UsuarioResponse:
    """Extrai e valida o token Bearer da requisição retornando o usuário autenticado."""
    if credenciais is None or credenciais.scheme.lower() != "bearer":
        raise NaoAutenticadoError("Token de autenticação ausente.")
    return obter_usuario_do_token(db, credenciais.credentials)


def exigir_perfis(*perfis_permitidos: str) -> Callable[..., UsuarioResponse]:
    """Cria uma dependência RBAC exigindo que o usuário tenha um dos perfis informados."""

    def _verificar_perfil(
        usuario: Annotated[UsuarioResponse, Depends(obter_usuario_atual)],
    ) -> UsuarioResponse:
        return validar_perfil_autorizado(usuario, perfis_permitidos)

    return _verificar_perfil
