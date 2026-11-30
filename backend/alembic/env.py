"""Ambiente de execução de migrations do Alembic para o SangueConecta."""

import os
import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import create_engine, pool

# Garante que a raiz /backend esteja no PYTHONPATH ao executar alembic CLI.
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import normalizar_database_url, settings  # noqa: E402
from app.db.models import Base  # noqa: E402

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _obter_database_url() -> str:
    """Resolve a URL do banco via opção Alembic, variável de ambiente ou .env."""
    url_config = config.get_main_option("sqlalchemy.url") or ""
    url_env = os.environ.get("DATABASE_URL") or settings.database_url
    url = normalizar_database_url(url_config or url_env)
    if not url:
        raise RuntimeError("DATABASE_URL não configurada para executar o Alembic.")
    return url


def run_migrations_offline() -> None:
    """Executa migrations em modo offline gerando SQL DDL sem conectar ao banco."""
    url = _obter_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Executa migrations em modo online usando conexão direta sem pool persistente."""
    connectable = create_engine(_obter_database_url(), poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
