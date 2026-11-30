"""Camada de acesso a dados do módulo de parâmetros de estoque."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.estoque.models import ParametroEstoque


def listar_parametros_por_hemocentro(db: Session, hemocentro_id: int) -> list[ParametroEstoque]:
    """Retorna os parâmetros de nível crítico e baixo configurados para o hemocentro."""
    stmt = select(ParametroEstoque).where(ParametroEstoque.hemocentro_id == hemocentro_id)
    return list(db.scalars(stmt).all())
