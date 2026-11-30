"""Utilitários criptográficos para verificação de senha (bcrypt) e JWT (PyJWT)."""

import os
from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
import jwt

from app.core.config import settings
from app.core.exceptions import ErroConfiguracaoError, NaoAutenticadoError

TAMANHO_MINIMO_CHAVE_JWT = 16


def verificar_senha(senha_plana: str, senha_hash: str) -> bool:
    """Compara senha em texto plano contra hash bcrypt armazenado."""
    try:
        return bcrypt.checkpw(senha_plana.encode("utf-8"), senha_hash.encode("utf-8"))
    except ValueError:
        return False


def _obter_chave_jwt() -> str:
    chave = (os.environ.get("JWT_SECRET_KEY") or settings.jwt_secret_key).strip()
    if len(chave) < TAMANHO_MINIMO_CHAVE_JWT:
        raise ErroConfiguracaoError("Chave JWT não configurada ou muito curta no ambiente.")
    return chave


def criar_access_token(sub: int, perfil: str, hemocentro_id: int) -> str:
    """Gera token JWT assinado contendo apenas identificação, perfil e hemocentro."""
    agora = datetime.now(UTC)
    expiracao = agora + timedelta(minutes=settings.jwt_expires_minutes)
    payload: dict[str, Any] = {
        "sub": str(sub),
        "perfil": perfil,
        "hemocentro_id": hemocentro_id,
        "iat": agora,
        "exp": expiracao,
    }
    return jwt.encode(payload, _obter_chave_jwt(), algorithm=settings.jwt_algorithm)


def decodificar_access_token(token: str) -> dict[str, Any]:
    """Valida assinatura e expiração de um token JWT retornando seu payload."""
    try:
        payload = jwt.decode(
            token,
            _obter_chave_jwt(),
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.InvalidTokenError as exc:
        raise NaoAutenticadoError("Token de autenticação inválido ou expirado.") from exc
    return dict(payload)
