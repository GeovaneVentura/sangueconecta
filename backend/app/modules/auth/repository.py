"""Camada de acesso a dados para autenticação e consulta de usuários."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import Hemocentro, Usuario


def buscar_usuario_por_email(db: Session, email: str) -> tuple[Usuario, Hemocentro] | None:
    """Busca usuário e seu hemocentro vinculado pelo e-mail normalizado."""
    stmt = (
        select(Usuario, Hemocentro)
        .join(Hemocentro, Usuario.hemocentro_id == Hemocentro.id)
        .where(Usuario.email == email)
    )
    row = db.execute(stmt).first()
    return (row[0], row[1]) if row is not None else None


def buscar_usuario_por_id(db: Session, usuario_id: int) -> tuple[Usuario, Hemocentro] | None:
    """Busca usuário e seu hemocentro vinculado pelo identificador único."""
    stmt = (
        select(Usuario, Hemocentro)
        .join(Hemocentro, Usuario.hemocentro_id == Hemocentro.id)
        .where(Usuario.id == usuario_id)
    )
    row = db.execute(stmt).first()
    return (row[0], row[1]) if row is not None else None
