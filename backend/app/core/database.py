"""Gerenciamento lazy de engine, sessões e Base declarativa SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import Engine, MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Classe base para todos os modelos ORM do SangueConecta."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def reset_engine() -> None:
    """Descarta engine e fábrica de sessões em cache (útil em testes)."""
    global _engine, _session_factory

    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None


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


def get_session_factory() -> sessionmaker[Session]:
    """Retorna a fábrica de sessões garantindo que a engine esteja inicializada."""
    get_engine()
    if _session_factory is None:
        raise RuntimeError("Fábrica de sessões não inicializada.")
    return _session_factory


def get_db() -> Generator[Session, None, None]:
    """Fornece uma sessão de banco por requisição e garante seu fechamento."""
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()
