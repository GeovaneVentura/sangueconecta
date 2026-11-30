"""Schemas e filtros do módulo de doadores."""

from dataclasses import dataclass

from pydantic import BaseModel

from app.core.constants import TipoSanguineoLiteral


@dataclass
class FiltrosDoador:
    """Parâmetros opcionais de filtro na listagem de doadores."""

    busca: str | None = None
    tipo_sanguineo: TipoSanguineoLiteral | None = None


class DoadorItemResponse(BaseModel):
    """Representação pública de um doador ativo para seleção na coleta."""

    id: int
    codigo_doador: str
    nome: str
    tipo_sanguineo: str


class DoadorListResponse(BaseModel):
    """Envelope de listagem paginável/totalizada de doadores."""

    items: list[DoadorItemResponse]
    total: int
