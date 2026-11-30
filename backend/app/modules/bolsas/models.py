"""Modelos ORM do módulo de rastreabilidade de bolsas, triagem e eventos."""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import (
    RESULTADOS_MARCADOR,
    STATUS_BOLSA,
    TIPOS_EVENTO,
    TIPOS_SANGUINEOS,
    VOLUME_MAXIMO_ML,
    VOLUME_MINIMO_ML,
    format_sql_in,
)
from app.core.database import Base


def _agora_utc() -> datetime:
    return datetime.now(UTC)


def _marcador_check(coluna: str) -> CheckConstraint:
    return CheckConstraint(
        f"{coluna} IN ({format_sql_in(RESULTADOS_MARCADOR)})",
        name=f"{coluna}_valido",
    )


class BolsaSangue(Base):
    """Bolsa de sangue coletada com controle de status e bloqueio de segurança."""

    __tablename__ = "bolsas_sangue"
    __table_args__ = (
        CheckConstraint(
            f"tipo_sanguineo IN ({format_sql_in(TIPOS_SANGUINEOS)})",
            name="tipo_sanguineo_valido",
        ),
        CheckConstraint(
            f"volume_ml >= {VOLUME_MINIMO_ML} AND volume_ml <= {VOLUME_MAXIMO_ML}",
            name="volume_ml_valido",
        ),
        CheckConstraint(f"status IN ({format_sql_in(STATUS_BOLSA)})", name="status_valido"),
        # Invariante transfusional: bolsa descartada deve estar obrigatoriamente bloqueada.
        CheckConstraint("status <> 'DESCARTADA' OR bloqueada = true", name="descarte_bloqueado"),
        Index(
            "ix_bolsas_estoque",
            "hemocentro_id",
            "status",
            "bloqueada",
            "tipo_sanguineo",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo_unico: Mapped[str] = mapped_column(String(24), nullable=False, unique=True)
    doador_id: Mapped[int] = mapped_column(
        ForeignKey("doadores.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    hemocentro_id: Mapped[int] = mapped_column(
        ForeignKey("hemocentros.id", ondelete="RESTRICT"), nullable=False
    )
    registrado_por_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    tipo_sanguineo: Mapped[str] = mapped_column(String(3), nullable=False)
    volume_ml: Mapped[int] = mapped_column(Integer, nullable=False)
    data_coleta: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    responsavel_coleta: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="COLETADA")
    bloqueada: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc, onupdate=_agora_utc
    )


class TriagemSorologica(Base):
    """Resultado da triagem sorológica de uma bolsa (relação 1:1 com bolsas_sangue)."""

    __tablename__ = "triagens_sorologicas"
    __table_args__ = (
        _marcador_check("hiv"),
        _marcador_check("hepatite_b"),
        _marcador_check("hepatite_c"),
        _marcador_check("sifilis"),
        _marcador_check("chagas"),
        CheckConstraint(
            "resultado_final IN ('APTA', 'DESCARTADA')",
            name="resultado_final_valido",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bolsa_id: Mapped[int] = mapped_column(
        ForeignKey("bolsas_sangue.id", ondelete="RESTRICT"), nullable=False, unique=True
    )
    operador_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    hiv: Mapped[str] = mapped_column(String(10), nullable=False)
    hepatite_b: Mapped[str] = mapped_column(String(10), nullable=False)
    hepatite_c: Mapped[str] = mapped_column(String(10), nullable=False)
    sifilis: Mapped[str] = mapped_column(String(10), nullable=False)
    chagas: Mapped[str] = mapped_column(String(10), nullable=False)
    resultado_final: Mapped[str] = mapped_column(String(20), nullable=False)
    observacoes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    realizada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc
    )


class EventoRastreabilidade(Base):
    """Log append-only e imutável de eventos da linha do tempo de uma bolsa."""

    __tablename__ = "eventos_rastreabilidade"
    __table_args__ = (
        CheckConstraint(
            f"tipo_evento IN ({format_sql_in(TIPOS_EVENTO)})",
            name="tipo_evento_valido",
        ),
        Index("ix_eventos_bolsa_cronologico", "bolsa_id", "ocorrido_em", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bolsa_id: Mapped[int] = mapped_column(
        ForeignKey("bolsas_sangue.id", ondelete="RESTRICT"), nullable=False
    )
    tipo_evento: Mapped[str] = mapped_column(String(40), nullable=False)
    descricao: Mapped[str] = mapped_column(String(300), nullable=False)
    detalhes_json: Mapped[dict[str, Any]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
        default=dict,
    )
    ator_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    ator_nome: Mapped[str] = mapped_column(String(120), nullable=False)
    ocorrido_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc
    )
