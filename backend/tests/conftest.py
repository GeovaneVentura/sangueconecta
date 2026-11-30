"""Fixtures compartilhadas e helpers para testes de endpoints da API."""

from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest
from alembic import command
from alembic.config import Config
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import get_db
from app.db.seed import executar_seed
from app.main import app

BACKEND_ROOT = Path(__file__).resolve().parents[1]
SENHA_SEED_TESTE = "SenhaFicticia123!"
JWT_SECRET_TESTE = "chave-jwt-apenas-para-testes-automatizados-32chars"


@pytest.fixture()
def db_session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[Session, None, None]:
    """Cria banco SQLite isolado, aplica migrations e popula seeds fictícios."""
    monkeypatch.setenv("JWT_SECRET_KEY", JWT_SECRET_TESTE)
    db_path = tmp_path / "api_test.sqlite"
    db_url = f"sqlite:///{db_path}"

    alembic_cfg = Config(str(BACKEND_ROOT / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(BACKEND_ROOT / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", db_url)
    command.upgrade(alembic_cfg, "head")

    engine = create_engine(db_url, connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def _ativar_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    with session_factory() as seed_db, seed_db.begin():
        executar_seed(seed_db, SENHA_SEED_TESTE)

    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Entrega TestClient FastAPI conectado à sessão de teste isolada."""

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def fazer_login(client: TestClient, email: str, senha: str) -> dict[str, Any]:
    """Realiza login via API e retorna o corpo JSON autenticado."""
    resposta = client.post("/api/v1/auth/login", json={"email": email, "senha": senha})
    assert resposta.status_code == status.HTTP_200_OK, resposta.text
    return dict(resposta.json())


def headers_auth(token: str) -> dict[str, str]:
    """Monta cabeçalho Authorization Bearer para chamadas autenticadas."""
    return {"Authorization": f"Bearer {token}"}
