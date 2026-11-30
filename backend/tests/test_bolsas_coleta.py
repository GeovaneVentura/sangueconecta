"""Testes automatizados para coleta e consulta de bolsas de sangue (US09 e US10)."""

import re
from datetime import UTC, datetime, timedelta

from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.bolsas.models import EventoRastreabilidade
from app.modules.doadores.models import Doador
from tests.conftest import SENHA_SEED_TESTE, fazer_login, headers_auth

PADRAO_CODIGO_UNICO = re.compile(r"^SC-\d{8}-[A-Z0-9]{6}$")
TOTAL_BOLSAS_SEED = 10
TOTAL_COLETADAS_SEED = 2
ID_INEXISTENTE = 999999
VOLUME_TESTE_ML = 450


def test_criar_bolsa_caminho_feliz_e_evento_inicial(
    client: TestClient,
    db_session: Session,
) -> None:
    """Valida criação de bolsa por OPERADOR com código único e evento COLETA_REGISTRADA."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    doador = db_session.query(Doador).filter_by(codigo_doador="DOA-0001").one()
    data_coleta = (datetime.now(UTC) - timedelta(minutes=15)).isoformat()

    resposta = client.post(
        "/api/v1/bolsas",
        json={
            "doador_id": doador.id,
            "data_coleta": data_coleta,
            "volume_ml": VOLUME_TESTE_ML,
            "responsavel_coleta": "Enf. Carla Souza (Fictício)",
        },
        headers=headers_auth(token_op),
    )
    assert resposta.status_code == status.HTTP_201_CREATED, resposta.text
    corpo = resposta.json()
    assert PADRAO_CODIGO_UNICO.match(corpo["codigo_unico"])
    assert corpo["tipo_sanguineo"] == doador.tipo_sanguineo
    assert corpo["status"] == "COLETADA"
    assert corpo["bloqueada"] is False
    assert corpo["doador_nome"] == doador.nome

    eventos = (
        db_session.query(EventoRastreabilidade)
        .filter_by(bolsa_id=corpo["id"])
        .order_by(EventoRastreabilidade.id.asc())
        .all()
    )
    assert len(eventos) == 1
    assert eventos[0].tipo_evento == "COLETA_REGISTRADA"


def test_listar_e_detalhar_bolsas_com_e_sem_triagem(client: TestClient) -> None:
    """Valida listagem filtrada e detalhes de bolsa COLETADA vs. DESCARTADA."""
    token_gestor = fazer_login(client, "gestor@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    resp_todas = client.get("/api/v1/bolsas", headers=headers_auth(token_gestor))
    assert resp_todas.status_code == status.HTTP_200_OK
    assert resp_todas.json()["total"] == TOTAL_BOLSAS_SEED

    resp_coletadas = client.get(
        "/api/v1/bolsas",
        params={"status": "COLETADA"},
        headers=headers_auth(token_gestor),
    )
    assert resp_coletadas.status_code == status.HTTP_200_OK
    assert resp_coletadas.json()["total"] == TOTAL_COLETADAS_SEED
    bolsa_coletada_id = resp_coletadas.json()["items"][0]["id"]

    det_coletada = client.get(
        f"/api/v1/bolsas/{bolsa_coletada_id}",
        headers=headers_auth(token_gestor),
    )
    assert det_coletada.status_code == status.HTTP_200_OK
    assert det_coletada.json()["triagem"] is None

    resp_descartada = client.get(
        "/api/v1/bolsas",
        params={"codigo": "SEED10"},
        headers=headers_auth(token_gestor),
    )
    assert resp_descartada.json()["total"] == 1
    bolsa_descartada_id = resp_descartada.json()["items"][0]["id"]

    det_descartada = client.get(
        f"/api/v1/bolsas/{bolsa_descartada_id}",
        headers=headers_auth(token_gestor),
    )
    assert det_descartada.status_code == status.HTTP_200_OK
    assert det_descartada.json()["triagem"]["hepatite_b"] == "POSITIVO"
    assert det_descartada.json()["triagem"]["operador_nome"] == "Técnico João (Fictício)"


def test_criar_bolsa_validacoes_422_e_erros_404(
    client: TestClient,
    db_session: Session,
) -> None:
    """Valida rejeição 422 para volume/data inválidos e 404 para doador/bolsa inexistente."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    doador = db_session.query(Doador).filter_by(codigo_doador="DOA-0002").one()
    agora = datetime.now(UTC)

    resp_vol_baixo = client.post(
        "/api/v1/bolsas",
        json={
            "doador_id": doador.id,
            "data_coleta": agora.isoformat(),
            "volume_ml": 300,
            "responsavel_coleta": "Enf. Carla",
        },
        headers=headers_auth(token_op),
    )
    assert resp_vol_baixo.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert resp_vol_baixo.json()["error"]["code"] == "VALIDATION_ERROR"

    resp_futura = client.post(
        "/api/v1/bolsas",
        json={
            "doador_id": doador.id,
            "data_coleta": (agora + timedelta(hours=2)).isoformat(),
            "volume_ml": VOLUME_TESTE_ML,
            "responsavel_coleta": "Enf. Carla",
        },
        headers=headers_auth(token_op),
    )
    assert resp_futura.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    resp_doador_404 = client.post(
        "/api/v1/bolsas",
        json={
            "doador_id": ID_INEXISTENTE,
            "data_coleta": agora.isoformat(),
            "volume_ml": VOLUME_TESTE_ML,
            "responsavel_coleta": "Enf. Carla",
        },
        headers=headers_auth(token_op),
    )
    assert resp_doador_404.status_code == status.HTTP_404_NOT_FOUND
    assert resp_doador_404.json()["error"]["code"] == "DOADOR_NOT_FOUND"

    doador.ativo = False
    db_session.commit()
    resp_doador_inativo = client.post(
        "/api/v1/bolsas",
        json={
            "doador_id": doador.id,
            "data_coleta": agora.isoformat(),
            "volume_ml": VOLUME_TESTE_ML,
            "responsavel_coleta": "Enf. Carla",
        },
        headers=headers_auth(token_op),
    )
    assert resp_doador_inativo.status_code == status.HTTP_404_NOT_FOUND

    resp_bolsa_404 = client.get(f"/api/v1/bolsas/{ID_INEXISTENTE}", headers=headers_auth(token_op))
    assert resp_bolsa_404.status_code == status.HTTP_404_NOT_FOUND
    assert resp_bolsa_404.json()["error"]["code"] == "BOLSA_NOT_FOUND"


def test_bolsas_rbac_401_e_403(client: TestClient, db_session: Session) -> None:
    """Valida 401 sem token e 403 quando GESTOR tenta registrar coleta de bolsa."""
    doador = db_session.query(Doador).filter_by(codigo_doador="DOA-0001").one()
    payload = {
        "doador_id": doador.id,
        "data_coleta": datetime.now(UTC).isoformat(),
        "volume_ml": VOLUME_TESTE_ML,
        "responsavel_coleta": "Enf. Carla",
    }

    assert client.post("/api/v1/bolsas", json=payload).status_code == status.HTTP_401_UNAUTHORIZED
    assert client.get("/api/v1/bolsas").status_code == status.HTTP_401_UNAUTHORIZED

    token_gestor = fazer_login(client, "gestor@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    resp_gestor = client.post("/api/v1/bolsas", json=payload, headers=headers_auth(token_gestor))
    assert resp_gestor.status_code == status.HTTP_403_FORBIDDEN
    assert resp_gestor.json()["error"]["code"] == "FORBIDDEN"
