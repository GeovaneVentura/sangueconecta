"""Regras de negócio e interfaces de domínio do módulo de doadores."""

from sqlalchemy.orm import Session

from app.core.exceptions import RecursoNaoEncontradoError
from app.modules.doadores.models import Doador
from app.modules.doadores.repository import (
    buscar_doador_por_id,
    buscar_doadores_por_ids,
    listar_doadores_ativos,
)
from app.modules.doadores.schemas import DoadorItemResponse, DoadorListResponse, FiltrosDoador


def _para_item_response(doador: Doador) -> DoadorItemResponse:
    return DoadorItemResponse(
        id=doador.id,
        codigo_doador=doador.codigo_doador,
        nome=doador.nome,
        tipo_sanguineo=doador.tipo_sanguineo,
    )


def listar_doadores(db: Session, filtros: FiltrosDoador) -> DoadorListResponse:
    """Retorna todos os doadores ativos compatíveis com os filtros informados."""
    doadores = listar_doadores_ativos(db, filtros)
    itens = [_para_item_response(doador) for doador in doadores]
    return DoadorListResponse(items=itens, total=len(itens))


def obter_doador_ativo_por_id(db: Session, doador_id: int) -> DoadorItemResponse:
    """Interface para outros módulos validarem e lerem um doador ativo."""
    doador = buscar_doador_por_id(db, doador_id)
    if doador is None or not doador.ativo:
        raise RecursoNaoEncontradoError("Doador não encontrado.", code="DOADOR_NOT_FOUND")
    return _para_item_response(doador)


def mapear_nomes_doadores(db: Session, doador_ids: set[int]) -> dict[int, str]:
    """Interface para outros módulos resolverem nomes de doadores em lote."""
    doadores = buscar_doadores_por_ids(db, doador_ids)
    return {doador.id: doador.nome for doador in doadores}
