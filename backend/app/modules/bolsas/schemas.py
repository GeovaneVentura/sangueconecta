"""Schemas Pydantic v2 e filtros do módulo de bolsas de sangue."""

from dataclasses import dataclass
from datetime import UTC, datetime

from pydantic import BaseModel, Field, field_validator

from app.core.constants import (
    VOLUME_MAXIMO_ML,
    VOLUME_MINIMO_ML,
    StatusBolsaLiteral,
    TipoSanguineoLiteral,
    garantir_utc,
)

TAMANHO_MINIMO_RESPONSAVEL = 3


@dataclass
class FiltrosBolsa:
    """Parâmetros opcionais de filtro na listagem de bolsas."""

    status: StatusBolsaLiteral | None = None
    tipo_sanguineo: TipoSanguineoLiteral | None = None
    codigo: str | None = None


class BolsaCreateRequest(BaseModel):
    """Payload de entrada para registro de nova bolsa coletada (US09)."""

    doador_id: int = Field(gt=0)
    data_coleta: datetime
    volume_ml: int = Field(ge=VOLUME_MINIMO_ML, le=VOLUME_MAXIMO_ML)
    responsavel_coleta: str = Field(min_length=TAMANHO_MINIMO_RESPONSAVEL, max_length=120)

    @field_validator("data_coleta")
    @classmethod
    def validar_data_coleta(cls, valor: datetime) -> datetime:
        """Normaliza para UTC e impede registro de coleta com data futura."""
        valor_utc = garantir_utc(valor)
        if valor_utc > datetime.now(UTC):
            raise ValueError("A data da coleta não pode ser futura.")
        return valor_utc

    @field_validator("responsavel_coleta")
    @classmethod
    def validar_responsavel(cls, valor: str) -> str:
        """Remove espaços extras e garante nome mínimo do responsável pela coleta."""
        limpo = valor.strip()
        if len(limpo) < TAMANHO_MINIMO_RESPONSAVEL:
            raise ValueError("O responsável pela coleta deve ter ao menos 3 caracteres.")
        return limpo


class BolsaCreateResponse(BaseModel):
    """Resposta ao criar ou detalhar uma bolsa de sangue."""

    id: int
    codigo_unico: str
    doador_id: int
    doador_nome: str
    hemocentro_id: int
    tipo_sanguineo: str
    volume_ml: int
    data_coleta: datetime
    responsavel_coleta: str
    status: str
    bloqueada: bool
    criado_em: datetime


class BolsaResumoResponse(BaseModel):
    """Resumo de bolsa utilizado na listagem."""

    id: int
    codigo_unico: str
    doador_id: int
    doador_nome: str
    tipo_sanguineo: str
    volume_ml: int
    data_coleta: datetime
    status: str
    bloqueada: bool


class BolsaListResponse(BaseModel):
    """Envelope de listagem de bolsas."""

    items: list[BolsaResumoResponse]
    total: int


class TriagemDetalheResponse(BaseModel):
    """Dados da triagem sorológica associada a uma bolsa."""

    id: int
    hiv: str
    hepatite_b: str
    hepatite_c: str
    sifilis: str
    chagas: str
    resultado_final: str
    observacoes: str | None
    realizada_em: datetime
    operador_nome: str


class BolsaDetalheResponse(BolsaCreateResponse):
    """Detalhes completos da bolsa, incluindo triagem quando já realizada."""

    triagem: TriagemDetalheResponse | None = None
