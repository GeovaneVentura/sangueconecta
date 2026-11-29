"""Gerenciamento lazy de engine e sessões SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def get_engine() -> Engine:
    """Obtém ou cria a engine SQLAlchemy com pool_pre_ping habilitado."""
    global _engine, _session_factory

    if _engine is not None:
        return _engine

    database_url = settings.sqlalchemy_database_url
    if not database_url:
        raise RuntimeError("DATABASE_URL não configurada.")

    _engine = create_engine(database_url, pool_pre_ping=True)
    _session_factory = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    return _engine


def get_db() -> Generator[Session, None, None]:
    """Fornece uma sessão de banco por requisição e garante seu fechamento."""
    get_engine()
    if _session_factory is None:
        raise RuntimeError("Fábrica de sessões não inicializada.")

    db = _session_factory()
    try:
        yield db
    finally:
        db.close()
