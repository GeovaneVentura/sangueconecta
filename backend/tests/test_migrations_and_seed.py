"""Testes automatizados para migrations Alembic, seeds idempotentes e constraints."""

from datetime import UTC, datetime
from pathlib import Path

import bcrypt
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, event, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db.seed import executar_seed
from app.modules.auth.models import Hemocentro, Usuario
from app.modules.bolsas.models import BolsaSangue, TriagemSorologica
from app.modules.doadores.models import Doador

BACKEND_ROOT = Path(__file__).resolve().parents[1]
SENHA_TESTE = "SenhaFicticia123!"


def _criar_alembic_config(db_url: str) -> Config:
    cfg = Config(str(BACKEND_ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_ROOT / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def _criar_engine_sqlite(db_path: Path) -> Engine:
    engine = create_engine(f"sqlite:///{db_path}")

    @event.listens_for(engine, "connect")
    def _ativar_foreign_keys(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


def test_migrations_rodando_do_zero_e_reversao(tmp_path: Path) -> None:
    """Valida upgrade head, downgrade base e novo upgrade em banco vazio."""
    db_path = tmp_path / "migrations.sqlite"
    db_url = f"sqlite:///{db_path}"
    cfg = _criar_alembic_config(db_url)

    command.upgrade(cfg, "head")
    engine = _criar_engine_sqlite(db_path)
    tabelas_criadas = set(inspect(engine).get_table_names())
    esperadas = {
        "hemocentros",
        "usuarios",
        "doadores",
        "parametros_estoque",
        "bolsas_sangue",
        "triagens_sorologicas",
        "eventos_rastreabilidade",
    }
    assert esperadas.issubset(tabelas_criadas)

    command.downgrade(cfg, "base")
    tabelas_apos_downgrade = set(inspect(engine).get_table_names()) - {"alembic_version"}
    assert tabelas_apos_downgrade == set()

    command.upgrade(cfg, "head")
    assert esperadas.issubset(set(inspect(engine).get_table_names()))
    engine.dispose()


def test_seed_popula_tabelas_e_eh_idempotente(tmp_path: Path) -> None:
    """Valida criação dos registros fictícios, hash bcrypt e idempotência."""
    db_path = tmp_path / "seed.sqlite"
    cfg = _criar_alembic_config(f"sqlite:///{db_path}")
    command.upgrade(cfg, "head")

    engine = _criar_engine_sqlite(db_path)
    session_factory = sessionmaker(bind=engine)

    with session_factory() as db, db.begin():
        primeira_execucao = executar_seed(db, SENHA_TESTE)

    assert primeira_execucao == {
        "hemocentros": 1,
        "usuarios": 2,
        "doadores": 8,
        "parametros_estoque": 8,
        "bolsas_sangue": 10,
        "triagens_sorologicas": 8,
        "eventos_rastreabilidade": 18,
    }

    with session_factory() as db, db.begin():
        segunda_execucao = executar_seed(db, SENHA_TESTE)
        operador = db.query(Usuario).filter_by(email="operador@hemocentro.local").one()
        assert bcrypt.checkpw(SENHA_TESTE.encode("utf-8"), operador.senha_hash.encode("utf-8"))

    assert segunda_execucao == primeira_execucao
    engine.dispose()


def _preparar_banco_com_seed(tmp_path: Path) -> tuple[Engine, sessionmaker[Session]]:
    db_path = tmp_path / "constraints.sqlite"
    cfg = _criar_alembic_config(f"sqlite:///{db_path}")
    command.upgrade(cfg, "head")
    engine = _criar_engine_sqlite(db_path)
    session_factory = sessionmaker(bind=engine)
    with session_factory() as db, db.begin():
        executar_seed(db, SENHA_TESTE)
    return engine, session_factory


def test_constraints_rejeitam_dados_invalidos(tmp_path: Path) -> None:
    """Valida CHECKs de volume e bloqueio e UNIQUE de triagem por bolsa."""
    engine, session_factory = _preparar_banco_com_seed(tmp_path)

    try:
        with session_factory() as db:
            doador = db.query(Doador).first()
            hemocentro = db.query(Hemocentro).first()
            operador = db.query(Usuario).filter_by(perfil="OPERADOR").one()
            assert doador is not None and hemocentro is not None

            bolsa_volume_invalido = BolsaSangue(
                codigo_unico="SC-20261130-INV01",
                doador_id=doador.id,
                hemocentro_id=hemocentro.id,
                registrado_por_id=operador.id,
                tipo_sanguineo=doador.tipo_sanguineo,
                volume_ml=250,
                data_coleta=datetime.now(UTC),
                responsavel_coleta="Teste",
            )
            db.add(bolsa_volume_invalido)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()

            bolsa_descartada_desbloqueada = BolsaSangue(
                codigo_unico="SC-20261130-INV02",
                doador_id=doador.id,
                hemocentro_id=hemocentro.id,
                registrado_por_id=operador.id,
                tipo_sanguineo=doador.tipo_sanguineo,
                volume_ml=450,
                data_coleta=datetime.now(UTC),
                responsavel_coleta="Teste",
                status="DESCARTADA",
                bloqueada=False,
            )
            db.add(bolsa_descartada_desbloqueada)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()

            bolsa_ja_triada = db.query(BolsaSangue).filter_by(status="APTA").first()
            assert bolsa_ja_triada is not None
            triagem_duplicada = TriagemSorologica(
                bolsa_id=bolsa_ja_triada.id,
                operador_id=operador.id,
                hiv="NEGATIVO",
                hepatite_b="NEGATIVO",
                hepatite_c="NEGATIVO",
                sifilis="NEGATIVO",
                chagas="NEGATIVO",
                resultado_final="APTA",
            )
            db.add(triagem_duplicada)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()
    finally:
        engine.dispose()
