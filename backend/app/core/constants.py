"""Constantes de domínio e utilitários compartilhados do sistema SangueConecta."""

from datetime import UTC, datetime
from typing import Literal

TipoSanguineoLiteral = Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
StatusBolsaLiteral = Literal["COLETADA", "APTA", "DESCARTADA"]
ResultadoMarcadorLiteral = Literal["NEGATIVO", "POSITIVO"]

TIPOS_SANGUINEOS: tuple[str, ...] = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")
PERFIS_USUARIO: tuple[str, ...] = ("OPERADOR", "GESTOR")
STATUS_BOLSA: tuple[str, ...] = ("COLETADA", "APTA", "DESCARTADA")
RESULTADOS_MARCADOR: tuple[str, ...] = ("NEGATIVO", "POSITIVO")
TIPOS_EVENTO: tuple[str, ...] = (
    "COLETA_REGISTRADA",
    "TRIAGEM_APROVADA",
    "DESCARTE_AUTOMATICO",
)

# Intervalo normativo padrão para bolsa de sangue total coletada (história US09).
VOLUME_MINIMO_ML = 350
VOLUME_MAXIMO_ML = 500


def format_sql_in(valores: tuple[str, ...]) -> str:
    """Formata uma tupla de strings constantes para cláusula SQL IN (...)."""
    return ", ".join(f"'{valor}'" for valor in valores)


def garantir_utc(dt: datetime) -> datetime:
    """Normaliza um datetime para UTC (corrige datetimes naive retornados pelo SQLite)."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)
