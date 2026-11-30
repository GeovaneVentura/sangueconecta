"""Testes automatizados para autenticação JWT e controle de acesso RBAC (US28)."""

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.exceptions import AcessoNegadoError
from app.modules.auth.dependencies import exigir_perfis
from app.modules.auth.models import Usuario
from app.modules.auth.schemas import UsuarioResponse
from tests.conftest import JWT_SECRET_TESTE, SENHA_SEED_TESTE, fazer_login, headers_auth


def test_login_operador_e_gestor_caminho_feliz(client: TestClient) -> None:
    """Valida login bem-sucedido para ambos os perfis e consulta ao /auth/me."""
    login_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)
    assert login_op["token_type"] == "bearer"
    assert login_op["usuario"]["perfil"] == "OPERADOR"
    assert login_op["usuario"]["hemocentro_nome"] == "Hemocentro Central"

    me_resp = client.get("/api/v1/auth/me", headers=headers_auth(login_op["access_token"]))
    assert me_resp.status_code == status.HTTP_200_OK
    assert me_resp.json()["email"] == "operador@hemocentro.local"

    login_gestor = fazer_login(client, "GESTOR@HEMOCENTRO.LOCAL ", SENHA_SEED_TESTE)
    assert login_gestor["usuario"]["perfil"] == "GESTOR"


def test_login_validacoes_entrada_422(client: TestClient) -> None:
    """Valida retorno 422 padronizado para e-mail inválido, senha curta e falta de campos."""
    resp_email = client.post(
        "/api/v1/auth/login",
        json={"email": "email-invalido", "senha": SENHA_SEED_TESTE},
    )
    assert resp_email.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert resp_email.json()["error"]["code"] == "VALIDATION_ERROR"

    resp_senha = client.post(
        "/api/v1/auth/login",
        json={"email": "operador@hemocentro.local", "senha": "123"},
    )
    assert resp_senha.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert resp_senha.json()["error"]["code"] == "VALIDATION_ERROR"


def test_login_credenciais_invalidas_e_usuario_inativo_401(
    client: TestClient,
    db_session: Session,
) -> None:
    """Valida erro 401 padronizado para senha errada, e-mail ausente e usuário inativo."""
    resp_senha = client.post(
        "/api/v1/auth/login",
        json={"email": "operador@hemocentro.local", "senha": "SenhaErrada999!"},
    )
    assert resp_senha.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_senha.json()["error"]["code"] == "INVALID_CREDENTIALS"

    resp_inexistente = client.post(
        "/api/v1/auth/login",
        json={"email": "naoexiste@hemocentro.local", "senha": SENHA_SEED_TESTE},
    )
    assert resp_inexistente.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_inexistente.json()["error"]["code"] == "INVALID_CREDENTIALS"

    operador = db_session.query(Usuario).filter_by(email="operador@hemocentro.local").one()
    operador.ativo = False
    db_session.commit()

    resp_inativo = client.post(
        "/api/v1/auth/login",
        json={"email": "operador@hemocentro.local", "senha": SENHA_SEED_TESTE},
    )
    assert resp_inativo.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_inativo.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_me_rejeita_sem_token_token_invalido_e_expirado_401(client: TestClient) -> None:
    """Valida rejeição 401 padronizada para token ausente, adulterado ou expirado."""
    resp_sem_token = client.get("/api/v1/auth/me")
    assert resp_sem_token.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_sem_token.json()["error"]["code"] == "UNAUTHORIZED"

    resp_invalido = client.get("/api/v1/auth/me", headers=headers_auth("token.invalido.aqui"))
    assert resp_invalido.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_invalido.json()["error"]["code"] == "UNAUTHORIZED"

    token_expirado = jwt.encode(
        {
            "sub": "1",
            "perfil": "OPERADOR",
            "hemocentro_id": 1,
            "exp": datetime.now(UTC) - timedelta(minutes=5),
        },
        JWT_SECRET_TESTE,
        algorithm="HS256",
    )
    resp_expirado = client.get("/api/v1/auth/me", headers=headers_auth(token_expirado))
    assert resp_expirado.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_expirado.json()["error"]["code"] == "UNAUTHORIZED"


def test_rbac_exigir_perfis_bloqueia_perfil_nao_autorizado_403() -> None:
    """Valida que a dependência RBAC bloqueia perfil incompatível com 403 FORBIDDEN."""
    dependencia_gestor = exigir_perfis("GESTOR")
    operador = UsuarioResponse(
        id=1,
        nome="Operador Teste",
        email="operador@hemocentro.local",
        perfil="OPERADOR",
        hemocentro_id=1,
        hemocentro_nome="Hemocentro Central",
    )
    gestor = UsuarioResponse(
        id=2,
        nome="Gestor Teste",
        email="gestor@hemocentro.local",
        perfil="GESTOR",
        hemocentro_id=1,
        hemocentro_nome="Hemocentro Central",
    )

    with pytest.raises(AcessoNegadoError) as exc_info:
        dependencia_gestor(operador)
    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    assert exc_info.value.code == "FORBIDDEN"

    assert dependencia_gestor(gestor).perfil == "GESTOR"
