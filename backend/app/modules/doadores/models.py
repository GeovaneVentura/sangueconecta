"""Modelos ORM do módulo de doadores (minimização de dados conforme LGPD)."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import TIPOS_SANGUINEOS, format_sql_in
from app.core.database import Base


def _agora_utc() -> datetime:
    return datetime.now(UTC)


class Doador(Base):
    """Doador fictício pré-cadastrado para vínculo de bolsas coletadas."""

    __tablename__ = "doadores"
    __table_args__ = (
        CheckConstraint(
            f"tipo_sanguineo IN ({format_sql_in(TIPOS_SANGUINEOS)})",
            name="tipo_sanguineo_valido",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo_doador: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    tipo_sanguineo: Mapped[str] = mapped_column(String(3), nullable=False, index=True)
    ativo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc
    )
