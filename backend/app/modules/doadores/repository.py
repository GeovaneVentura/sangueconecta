"""Camada de acesso a dados do módulo de doadores."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.doadores.models import Doador
from app.modules.doadores.schemas import FiltrosDoador


def listar_doadores_ativos(db: Session, filtros: FiltrosDoador) -> list[Doador]:
    """Consulta doadores ativos aplicando filtros opcionais de busca e tipo sanguíneo."""
    stmt = select(Doador).where(Doador.ativo.is_(True))

    if filtros.tipo_sanguineo:
        stmt = stmt.where(Doador.tipo_sanguineo == filtros.tipo_sanguineo)

    if filtros.busca and filtros.busca.strip():
        termo = f"%{filtros.busca.strip()}%"
        stmt = stmt.where(or_(Doador.nome.ilike(termo), Doador.codigo_doador.ilike(termo)))

    stmt = stmt.order_by(Doador.nome.asc(), Doador.id.asc())
    return list(db.scalars(stmt).all())


def buscar_doador_por_id(db: Session, doador_id: int) -> Doador | None:
    """Busca um doador pelo identificador único."""
    return db.scalar(select(Doador).where(Doador.id == doador_id))


def buscar_doadores_por_ids(db: Session, doador_ids: set[int]) -> list[Doador]:
    """Busca múltiplos doadores em lote para evitar consultas N+1."""
    if not doador_ids:
        return []
    return list(db.scalars(select(Doador).where(Doador.id.in_(doador_ids))).all())
