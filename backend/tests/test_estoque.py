"""Testes automatizados para o painel de estoque por tipo sanguíneo (US15)."""

from fastapi import status
from fastapi.testclient import TestClient

from tests.conftest import SENHA_SEED_TESTE, fazer_login, headers_auth

TOTAL_TIPOS_SANGUINEOS = 8
TOTAL_APTAS_SEED = 7
TIPOS_CRITICOS_SEED = 6
TOTAL_APTAS_APOS_APROVACAO = 8
QUANTIDADE_APOS_SEED_A_POS = 5
QUANTIDADE_APOS_SEED_B_MENOS = 2
MARCADORES_NEGATIVOS = {
    "hiv": "NEGATIVO",
    "hepatite_b": "NEGATIVO",
    "hepatite_c": "NEGATIVO",
    "sifilis": "NEGATIVO",
    "chagas": "NEGATIVO",
}
MARCADORES_REAGENTES = {
    "hiv": "POSITIVO",
    "hepatite_b": "NEGATIVO",
    "hepatite_c": "NEGATIVO",
    "sifilis": "NEGATIVO",
    "chagas": "NEGATIVO",
}


def _obter_bolsa_id(client: TestClient, token: str, codigo: str) -> int:
    resp = client.get("/api/v1/bolsas", params={"codigo": codigo}, headers=headers_auth(token))
    assert resp.status_code == status.HTTP_200_OK
    return int(resp.json()["items"][0]["id"])


def test_painel_estoque_caminho_feliz_com_dados_seed(client: TestClient) -> None:
    """Valida retorno dos 8 tipos sanguíneos com contagens e níveis exatos do seed."""
    token_gestor = fazer_login(client, "gestor@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    resp = client.get("/api/v1/estoque", headers=headers_auth(token_gestor))
    assert resp.status_code == status.HTTP_200_OK, resp.text

    corpo = resp.json()
    assert corpo["hemocentro_nome"] == "Hemocentro Central"
    assert corpo["resumo"] == {
        "total_bolsas_aptas": TOTAL_APTAS_SEED,
        "tipos_criticos": TIPOS_CRITICOS_SEED,
        "tipos_baixos": 1,
        "tipos_normais": 1,
    }
    assert len(corpo["itens"]) == TOTAL_TIPOS_SANGUINEOS

    por_tipo = {item["tipo_sanguineo"]: item for item in corpo["itens"]}
    assert por_tipo["A+"]["quantidade_apta"] == QUANTIDADE_APOS_SEED_A_POS
    assert por_tipo["A+"]["nivel"] == "NORMAL"
    assert por_tipo["B-"]["quantidade_apta"] == QUANTIDADE_APOS_SEED_B_MENOS
    assert por_tipo["B-"]["nivel"] == "BAIXO"
    assert por_tipo["O-"]["quantidade_apta"] == 0
    assert por_tipo["O-"]["nivel"] == "CRITICO"
    assert por_tipo["A-"]["quantidade_apta"] == 0
    assert por_tipo["A-"]["nivel"] == "CRITICO"


def test_painel_estoque_atualiza_apos_triagem_aprovada_e_ignora_descarte(
    client: TestClient,
) -> None:
    """Valida incremento imediato após bolsa APTA e não contagem de bolsa DESCARTADA."""
    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    token_gestor = fazer_login(client, "gestor@hemocentro.local", SENHA_SEED_TESTE)["access_token"]

    bolsa_o_neg = _obter_bolsa_id(client, token_op, "SEED08")
    resp_aprova = client.post(
        f"/api/v1/bolsas/{bolsa_o_neg}/triagem",
        json=MARCADORES_NEGATIVOS,
        headers=headers_auth(token_op),
    )
    assert resp_aprova.status_code == status.HTTP_201_CREATED

    bolsa_ab_pos = _obter_bolsa_id(client, token_op, "SEED09")
    resp_reprova = client.post(
        f"/api/v1/bolsas/{bolsa_ab_pos}/triagem",
        json=MARCADORES_REAGENTES,
        headers=headers_auth(token_op),
    )
    assert resp_reprova.status_code == status.HTTP_201_CREATED

    painel = client.get("/api/v1/estoque", headers=headers_auth(token_gestor)).json()
    assert painel["resumo"]["total_bolsas_aptas"] == TOTAL_APTAS_APOS_APROVACAO
    por_tipo = {item["tipo_sanguineo"]: item for item in painel["itens"]}
    assert por_tipo["O-"]["quantidade_apta"] == 1
    assert por_tipo["O-"]["nivel"] == "CRITICO"
    assert por_tipo["AB+"]["quantidade_apta"] == 0


def test_painel_estoque_rbac_401_e_403(client: TestClient) -> None:
    """Valida 401 sem token e 403 quando OPERADOR tenta acessar o painel de estoque."""
    resp_401 = client.get("/api/v1/estoque")
    assert resp_401.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp_401.json()["error"]["code"] == "UNAUTHORIZED"

    token_op = fazer_login(client, "operador@hemocentro.local", SENHA_SEED_TESTE)["access_token"]
    resp_403 = client.get("/api/v1/estoque", headers=headers_auth(token_op))
    assert resp_403.status_code == status.HTTP_403_FORBIDDEN
    assert resp_403.json()["error"]["code"] == "FORBIDDEN"
