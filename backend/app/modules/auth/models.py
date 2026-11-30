"""Modelos ORM do módulo de autenticação, perfis e hemocentros."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import PERFIS_USUARIO, format_sql_in
from app.core.database import Base


def _agora_utc() -> datetime:
    return datetime.now(UTC)


class Hemocentro(Base):
    """Unidade de hemocentro da rede SangueConecta."""

    __tablename__ = "hemocentros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    cidade: Mapped[str] = mapped_column(String(100), nullable=False)
    ativo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc
    )


class Usuario(Base):
    """Usuário autenticado com perfil RBAC vinculado a um hemocentro."""

    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint(f"perfil IN ({format_sql_in(PERFIS_USUARIO)})", name="perfil_valido"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hemocentro_id: Mapped[int] = mapped_column(
        ForeignKey("hemocentros.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    perfil: Mapped[str] = mapped_column(String(20), nullable=False)
    ativo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_agora_utc
    )
