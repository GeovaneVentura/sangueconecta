"""Testes automatizados para listagem de doadores (apoio US09)."""

from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.doadores.models import Doador
from tests.conftest import SENHA_SEED_TESTE, fazer_login, headers_auth

TOTAL_DOADORES_SEED = 8
TOTAL_ESPERADO_APOS_DESATIVAR = 7


def test_listar_doadores_caminho_feliz_e_filtros(
    client: TestClient,
    db_session: Session,
) -> None:
    """Valida listagem completa e filtros por busca e tipo sanguíneo para ambos os perfis."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    resp_todos = client.get("/api/v1/doadores", headers=headers_auth(token_op))
    assert resp_todos.status_code == status.HTTP_200_OK
    assert resp_todos.json()["total"] == TOTAL_DOADORES_SEED

    resp_tipo = client.get(
        "/api/v1/doadores",
        params={"tipo_sanguineo": "O-"},
        headers=headers_auth(token_op),
    )
    assert resp_tipo.status_code == status.HTTP_200_OK
    assert resp_tipo.json()["total"] == 1
    assert resp_tipo.json()["items"][0]["codigo_doador"] == "DOA-0001"

    token_gestor = fazer_login(client, "gestor@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    resp_busca = client.get(
        "/api/v1/doadores",
        params={"busca": "maria"},
        headers=headers_auth(token_gestor),
    )
    assert resp_busca.status_code == status.HTTP_200_OK
    assert resp_busca.json()["total"] == 1

    doador = db_session.query(Doador).filter_by(codigo_doador="DOA-0008").one()
    doador.ativo = False
    db_session.commit()

    resp_ativos = client.get("/api/v1/doadores", headers=headers_auth(token_op))
    assert resp_ativos.json()["total"] == TOTAL_ESPERADO_APOS_DESATIVAR


def test_listar_doadores_validacao_e_autenticacao(client: TestClient) -> None:
    """Valida 401 sem token e 422 quando tipo sanguíneo é inválido."""
    resp_sem_token = client.get("/api/v1/doadores")
    assert resp_sem_token.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_sem_token.json()["error"]["code"] == "UNAUTHORIZED"

    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    resp_invalido = client.get(
        "/api/v1/doadores",
        params={"tipo_sanguineo": "X+"},
        headers=headers_auth(token_op),
    )
    assert resp_invalido.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert resp_invalido.json()["error"]["code"] == "VALIDATION_ERROR"
