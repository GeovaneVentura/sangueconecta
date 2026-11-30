"""Modelos ORM do módulo de parâmetros e monitoramento de estoque."""

from datetime import UTC, datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import TIPOS_SANGUINEOS, format_sql_in
from app.core.database import Base


def _agora_utc() -> datetime:
    return datetime.now(UTC)


class ParametroEstoque(Base):
    """Limiares de nível crítico e baixo por hemocentro e tipo sanguíneo."""

    __tablename__ = "parametros_estoque"
    __table_args__ = (
        CheckConstraint(
            f"tipo_sanguineo IN ({format_sql_in(TIPOS_SANGUINEOS)})",
            name="tipo_sanguineo_valido",
        ),
        CheckConstraint("nivel_critico >= 0", name="nivel_critico_nao_negativo"),
        CheckConstraint("nivel_baixo > nivel_critico", name="nivel_baixo_maior_critico"),
        UniqueConstraint("hemocentro_id", "tipo_sanguineo", name="hemocentro_tipo"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hemocentro_id: Mapped[int] = mapped_column(
        ForeignKey("hemocentros.id", ondelete="RESTRICT"), nullable=False
    )
    tipo_sanguineo: Mapped[str] = mapped_column(String(3), nullable=False)
    nivel_critico: Mapped[int] = mapped_column(Integer, nullable=False)
    nivel_baixo: Mapped[int] = mapped_column(Integer, nullable=False)
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc, onupdate=_agora_utc
    )
