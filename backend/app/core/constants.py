"""Constantes de domínio compartilhadas do sistema SangueConecta."""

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
