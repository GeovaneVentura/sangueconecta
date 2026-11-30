"""Schemas Pydantic v2 do módulo de monitoramento de estoque."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

NivelEstoqueLiteral = Literal["CRITICO", "BAIXO", "NORMAL"]


class EstoqueResumoResponse(BaseModel):
    """Contadores agregados dos níveis de estoque do hemocentro."""

    total_bolsas_aptas: int
    tipos_criticos: int
    tipos_baixos: int
    tipos_normais: int


class EstoqueItemResponse(BaseModel):
    """Situação atual de um tipo sanguíneo frente aos limiares configurados."""

    tipo_sanguineo: str
    quantidade_apta: int
    nivel_critico: int
    nivel_baixo: int
    nivel: NivelEstoqueLiteral


class EstoquePainelResponse(BaseModel):
    """Resposta completa do painel de estoque por tipo sanguíneo (US15)."""

    hemocentro_id: int
    hemocentro_nome: str
    atualizado_em: datetime
    resumo: EstoqueResumoResponse
    itens: list[EstoqueItemResponse]
