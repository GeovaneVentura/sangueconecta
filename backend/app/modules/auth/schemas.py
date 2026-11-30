"""Schemas Pydantic v2 do módulo de autenticação e perfis de acesso."""

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class LoginRequest(BaseModel):
    """Payload de entrada para autenticação com e-mail e senha."""

    email: str
    senha: str = Field(min_length=6, max_length=128)

    @field_validator("email")
    @classmethod
    def validar_e_normalizar_email(cls, valor: str) -> str:
        """Valida formato básico de e-mail (incluindo domínios .local) e normaliza."""
        normalizado = valor.strip().lower()
        if not EMAIL_REGEX.match(normalizado):
            raise ValueError("Formato de e-mail inválido.")
        return normalizado


class UsuarioResponse(BaseModel):
    """Representação pública dos dados do usuário autenticado."""

    id: int
    nome: str
    email: str
    perfil: str
    hemocentro_id: int
    hemocentro_nome: str


class LoginResponse(BaseModel):
    """Resposta do endpoint de login contendo token JWT e dados do usuário."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    usuario: UsuarioResponse
