"""Regras de negócio do painel de estoque por tipo sanguíneo (US15)."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.constants import TIPOS_SANGUINEOS
from app.modules.auth.schemas import UsuarioResponse
from app.modules.bolsas.service import contar_bolsas_aptas_por_tipo
from app.modules.estoque.repository import listar_parametros_por_hemocentro
from app.modules.estoque.schemas import (
    EstoqueItemResponse,
    EstoquePainelResponse,
    EstoqueResumoResponse,
    NivelEstoqueLiteral,
)

NIVEL_CRITICO_PADRAO = 2
NIVEL_BAIXO_PADRAO = 4


def _classificar_nivel(
    quantidade_apta: int,
    nivel_critico: int,
    nivel_baixo: int,
) -> NivelEstoqueLiteral:
    if quantidade_apta <= nivel_critico:
        return "CRITICO"
    if quantidade_apta <= nivel_baixo:
        return "BAIXO"
    return "NORMAL"


def _calcular_resumo(itens: list[EstoqueItemResponse]) -> EstoqueResumoResponse:
    return EstoqueResumoResponse(
        total_bolsas_aptas=sum(item.quantidade_apta for item in itens),
        tipos_criticos=sum(1 for item in itens if item.nivel == "CRITICO"),
        tipos_baixos=sum(1 for item in itens if item.nivel == "BAIXO"),
        tipos_normais=sum(1 for item in itens if item.nivel == "NORMAL"),
    )


def obter_painel_estoque(db: Session, gestor: UsuarioResponse) -> EstoquePainelResponse:
    """Agrega bolsas aptas e classifica os 8 tipos sanguíneos do hemocentro (US15)."""
    parametros = {
        param.tipo_sanguineo: (param.nivel_critico, param.nivel_baixo)
        for param in listar_parametros_por_hemocentro(db, gestor.hemocentro_id)
    }
    contagens = contar_bolsas_aptas_por_tipo(db, gestor.hemocentro_id)

    itens: list[EstoqueItemResponse] = []
    for tipo in TIPOS_SANGUINEOS:
        nivel_critico, nivel_baixo = parametros.get(
            tipo, (NIVEL_CRITICO_PADRAO, NIVEL_BAIXO_PADRAO)
        )
        quantidade = contagens.get(tipo, 0)
        itens.append(
            EstoqueItemResponse(
                tipo_sanguineo=tipo,
                quantidade_apta=quantidade,
                nivel_critico=nivel_critico,
                nivel_baixo=nivel_baixo,
                nivel=_classificar_nivel(quantidade, nivel_critico, nivel_baixo),
            )
        )

    return EstoquePainelResponse(
        hemocentro_id=gestor.hemocentro_id,
        hemocentro_nome=gestor.hemocentro_nome,
        atualizado_em=datetime.now(UTC),
        resumo=_calcular_resumo(itens),
        itens=itens,
    )
