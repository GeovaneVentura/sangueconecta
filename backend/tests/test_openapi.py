"""Testes de consistência entre OpenAPI gerado pelo código e docs/contrato-api.md."""

import json
from pathlib import Path

from fastapi import status
from fastapi.testclient import TestClient

from app.main import app

REPO_ROOT = Path(__file__).resolve().parents[2]
OPENAPI_EXPORTADO = REPO_ROOT / "docs" / "openapi.json"

ENDPOINTS_CONTRATO: tuple[tuple[str, str], ...] = (
    ("/health", "get"),
    ("/api/v1/auth/login", "post"),
    ("/api/v1/auth/me", "get"),
    ("/api/v1/doadores", "get"),
    ("/api/v1/bolsas", "post"),
    ("/api/v1/bolsas", "get"),
    ("/api/v1/bolsas/{bolsa_id}", "get"),
    ("/api/v1/bolsas/{bolsa_id}/triagem", "post"),
    ("/api/v1/bolsas/{bolsa_id}/timeline", "get"),
    ("/api/v1/estoque", "get"),
)


def test_openapi_cobre_todos_endpoints_do_contrato_e_esta_sincronizado(
    client: TestClient,
) -> None:
    """Confere presença dos 10 endpoints do contrato e sincronia com docs/openapi.json."""
    resp = client.get("/openapi.json")
    assert resp.status_code == status.HTTP_200_OK
    esquema_vivo = resp.json()

    paths = esquema_vivo["paths"]
    for rota, metodo in ENDPOINTS_CONTRATO:
        assert rota in paths, f"Rota ausente no OpenAPI: {rota}"
        assert metodo in paths[rota], f"Método {metodo.upper()} ausente em {rota}"

    assert OPENAPI_EXPORTADO.exists(), "Arquivo docs/openapi.json não encontrado."
    esquema_exportado = json.loads(OPENAPI_EXPORTADO.read_text(encoding="utf-8"))
    assert esquema_exportado == app.openapi()
