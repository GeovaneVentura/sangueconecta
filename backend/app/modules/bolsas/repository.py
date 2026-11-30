"""Camada de acesso a dados do módulo de bolsas de sangue."""

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.modules.bolsas.models import BolsaSangue, EventoRastreabilidade, TriagemSorologica
from app.modules.bolsas.schemas import FiltrosBolsa


def existe_codigo_unico(db: Session, codigo_unico: str) -> bool:
    """Verifica se um código único de bolsa já foi persistido."""
    stmt = select(BolsaSangue.id).where(BolsaSangue.codigo_unico == codigo_unico)
    return db.scalar(stmt) is not None


def salvar_bolsa_e_evento_inicial(
    db: Session,
    bolsa: BolsaSangue,
    evento: EventoRastreabilidade,
) -> BolsaSangue:
    """Persiste bolsa coletada e seu evento inicial em transação ACID única."""
    try:
        db.add(bolsa)
        db.flush()
        evento.bolsa_id = bolsa.id
        db.add(evento)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise
    db.refresh(bolsa)
    return bolsa


def salvar_triagem_e_evento(
    db: Session,
    bolsa: BolsaSangue,
    triagem: TriagemSorologica,
    evento: EventoRastreabilidade,
) -> TriagemSorologica:
    """Persiste triagem, atualização de estado da bolsa e evento de auditoria atomicamente."""
    try:
        db.add(triagem)
        db.add(evento)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise
    db.refresh(triagem)
    db.refresh(bolsa)
    return triagem


def listar_bolsas_por_hemocentro(
    db: Session,
    hemocentro_id: int,
    filtros: FiltrosBolsa,
) -> list[BolsaSangue]:
    """Lista bolsas de um hemocentro aplicando filtros opcionais."""
    stmt = select(BolsaSangue).where(BolsaSangue.hemocentro_id == hemocentro_id)

    if filtros.status:
        stmt = stmt.where(BolsaSangue.status == filtros.status)
    if filtros.tipo_sanguineo:
        stmt = stmt.where(BolsaSangue.tipo_sanguineo == filtros.tipo_sanguineo)
    if filtros.codigo and filtros.codigo.strip():
        stmt = stmt.where(BolsaSangue.codigo_unico.ilike(f"%{filtros.codigo.strip()}%"))

    stmt = stmt.order_by(BolsaSangue.criado_em.desc(), BolsaSangue.id.desc())
    return list(db.scalars(stmt).all())


def buscar_bolsa_por_id(
    db: Session,
    bolsa_id: int,
    hemocentro_id: int,
) -> BolsaSangue | None:
    """Busca bolsa pelo ID garantindo pertencimento ao hemocentro do usuário."""
    stmt = select(BolsaSangue).where(
        BolsaSangue.id == bolsa_id,
        BolsaSangue.hemocentro_id == hemocentro_id,
    )
    return db.scalar(stmt)


def buscar_triagem_por_bolsa_id(db: Session, bolsa_id: int) -> TriagemSorologica | None:
    """Busca o registro único de triagem sorológica vinculado à bolsa."""
    stmt = select(TriagemSorologica).where(TriagemSorologica.bolsa_id == bolsa_id)
    return db.scalar(stmt)


def listar_eventos_por_bolsa_id(db: Session, bolsa_id: int) -> list[EventoRastreabilidade]:
    """Lista eventos da bolsa em ordem cronológica crescente (append-only)."""
    stmt = (
        select(EventoRastreabilidade)
        .where(EventoRastreabilidade.bolsa_id == bolsa_id)
        .order_by(EventoRastreabilidade.ocorrido_em.asc(), EventoRastreabilidade.id.asc())
    )
    return list(db.scalars(stmt).all())


def contar_bolsas_aptas_por_tipo_no_hemocentro(
    db: Session,
    hemocentro_id: int,
) -> dict[str, int]:
    """Agrega contagem de bolsas APTA não bloqueadas por tipo sanguíneo."""
    stmt = (
        select(BolsaSangue.tipo_sanguineo, func.count(BolsaSangue.id))
        .where(
            BolsaSangue.hemocentro_id == hemocentro_id,
            BolsaSangue.status == "APTA",
            BolsaSangue.bloqueada.is_(False),
        )
        .group_by(BolsaSangue.tipo_sanguineo)
    )
    return {str(tipo): int(qtd) for tipo, qtd in db.execute(stmt).all()}
