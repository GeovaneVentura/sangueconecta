"""Testes automatizados para triagem sorológica, descarte automático e timeline (US11–US13)."""

from fastapi import status
from fastapi.testclient import TestClient

from tests.conftest import SENHA_SEED_TESTE, fazer_login, headers_auth

ID_INEXISTENTE = 999999
MARCADORES_NEGATIVOS = {
    "hiv": "NEGATIVO",
    "hepatite_b": "NEGATIVO",
    "hepatite_c": "NEGATIVO",
    "sifilis": "NEGATIVO",
    "chagas": "NEGATIVO",
    "observacoes": "Amostra não reagente para todos os marcadores.",
}


def _obter_id_bolsa_por_codigo(client: TestClient, token: str, codigo: str) -> int:
    resp = client.get("/api/v1/bolsas", params={"codigo": codigo}, headers=headers_auth(token))
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["total"] == 1
    return int(resp.json()["items"][0]["id"])


def test_triagem_aprovada_e_timeline_cronologica(client: TestClient) -> None:
    """Valida aprovação para APTA e sequência cronológica na linha do tempo."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    bolsa_id = _obter_id_bolsa_por_codigo(client, token_op, "SEED08")

    resp = client.post(
        f"/api/v1/bolsas/{bolsa_id}/triagem",
        json=MARCADORES_NEGATIVOS,
        headers=headers_auth(token_op),
    )
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    corpo = resp.json()
    assert corpo["status_bolsa"] == "APTA"
    assert corpo["bloqueada"] is False
    assert corpo["triagem"]["resultado_final"] == "APTA"

    timeline = client.get(f"/api/v1/bolsas/{bolsa_id}/timeline", headers=headers_auth(token_op))
    assert timeline.status_code == status.HTTP_200_OK
    eventos = timeline.json()["eventos"]
    assert [ev["tipo_evento"] for ev in eventos] == ["COLETA_REGISTRADA", "TRIAGEM_APROVADA"]
    assert eventos[0]["ocorrido_em"] <= eventos[1]["ocorrido_em"]


def test_triagem_reagente_descarte_automatico_e_auditoria(client: TestClient) -> None:
    """Valida descarte automático, bloqueio e registro de marcadores positivos na timeline."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    bolsa_id = _obter_id_bolsa_por_codigo(client, token_op, "SEED09")

    resp = client.post(
        f"/api/v1/bolsas/{bolsa_id}/triagem",
        json={
            "hiv": "POSITIVO",
            "hepatite_b": "NEGATIVO",
            "hepatite_c": "NEGATIVO",
            "sifilis": "NEGATIVO",
            "chagas": "POSITIVO",
            "observacoes": "Reagente em duplicata.",
        },
        headers=headers_auth(token_op),
    )
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    corpo = resp.json()
    assert corpo["status_bolsa"] == "DESCARTADA"
    assert corpo["bloqueada"] is True
    assert corpo["triagem"]["resultado_final"] == "DESCARTADA"

    timeline = client.get(f"/api/v1/bolsas/{bolsa_id}/timeline", headers=headers_auth(token_op))
    assert timeline.status_code == status.HTTP_200_OK
    eventos = timeline.json()["eventos"]
    assert [ev["tipo_evento"] for ev in eventos] == ["COLETA_REGISTRADA", "DESCARTE_AUTOMATICO"]
    assert eventos[1]["detalhes"]["marcadores_positivos"] == ["hiv", "chagas"]


def test_triagem_conflito_409_em_bolsa_apta_ou_descartada(client: TestClient) -> None:
    """Valida bloqueio 409 Conflict sem alterar histórico ao tentar re-triar bolsa."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]

    for codigo in ("SEED01", "SEED10"):
        bolsa_id = _obter_id_bolsa_por_codigo(client, token_op, codigo)
        antes = client.get(f"/api/v1/bolsas/{bolsa_id}/timeline", headers=headers_auth(token_op))
        qtd_antes = len(antes.json()["eventos"])

        conflito = client.post(
            f"/api/v1/bolsas/{bolsa_id}/triagem",
            json=MARCADORES_NEGATIVOS,
            headers=headers_auth(token_op),
        )
        assert conflito.status_code == status.HTTP_409_CONFLICT
        assert conflito.json()["error"]["code"] == "BOLSA_BLOQUEADA_OU_JA_TRIADA"

        depois = client.get(f"/api/v1/bolsas/{bolsa_id}/timeline", headers=headers_auth(token_op))
        assert len(depois.json()["eventos"]) == qtd_antes


def test_triagem_e_timeline_validacoes_422_e_404(client: TestClient) -> None:
    """Valida 422 para marcador inválido e 404 para bolsa inexistente."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    bolsa_id = _obter_id_bolsa_por_codigo(client, token_op, "SEED08")

    invalido = dict(MARCADORES_NEGATIVOS)
    invalido["hiv"] = "INCONCLUSIVO"
    resp_422 = client.post(
        f"/api/v1/bolsas/{bolsa_id}/triagem",
        json=invalido,
        headers=headers_auth(token_op),
    )
    assert resp_422.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert resp_422.json()["error"]["code"] == "VALIDATION_ERROR"

    resp_triagem_404 = client.post(
        f"/api/v1/bolsas/{ID_INEXISTENTE}/triagem",
        json=MARCADORES_NEGATIVOS,
        headers=headers_auth(token_op),
    )
    assert resp_triagem_404.status_code == status.HTTP_404_NOT_FOUND
    assert resp_triagem_404.json()["error"]["code"] == "BOLSA_NOT_FOUND"

    resp_timeline_404 = client.get(
        f"/api/v1/bolsas/{ID_INEXISTENTE}/timeline",
        headers=headers_auth(token_op),
    )
    assert resp_timeline_404.status_code == status.HTTP_404_NOT_FOUND
    assert resp_timeline_404.json()["error"]["code"] == "BOLSA_NOT_FOUND"


def test_triagem_e_timeline_rbac_401_e_403(client: TestClient) -> None:
    """Valida 401 sem token, 403 para GESTOR em /triagem e 200 para GESTOR em /timeline."""
    token_gestor = fazer_login(client, "gestor@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    bolsa_coletada_id = _obter_id_bolsa_por_codigo(client, token_gestor, "SEED08")
    bolsa_descartada_id = _obter_id_bolsa_por_codigo(client, token_gestor, "SEED10")

    assert (
        client.post(
            f"/api/v1/bolsas/{bolsa_coletada_id}/triagem", json=MARCADORES_NEGATIVOS
        ).status_code
        == status.HTTP_401_UNAUTHORIZED
    )
    assert (
        client.get(f"/api/v1/bolsas/{bolsa_descartada_id}/timeline").status_code
        == status.HTTP_401_UNAUTHORIZED
    )

    resp_403 = client.post(
        f"/api/v1/bolsas/{bolsa_coletada_id}/triagem",
        json=MARCADORES_NEGATIVOS,
        headers=headers_auth(token_gestor),
    )
    assert resp_403.status_code == status.HTTP_403_FORBIDDEN
    assert resp_403.json()["error"]["code"] == "FORBIDDEN"

    resp_timeline_gestor = client.get(
        f"/api/v1/bolsas/{bolsa_descartada_id}/timeline",
        headers=headers_auth(token_gestor),
    )
    assert resp_timeline_gestor.status_code == status.HTTP_200_OK
    assert resp_timeline_gestor.json()["status_atual"] == "DESCARTADA"
    assert resp_timeline_gestor.json()["bloqueada"] is True
