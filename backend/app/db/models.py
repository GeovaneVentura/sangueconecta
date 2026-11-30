"""Registro central de modelos ORM para descoberta do Alembic e testes."""

from app.core.database import Base
from app.modules.auth.models import Hemocentro, Usuario
from app.modules.bolsas.models import BolsaSangue, EventoRastreabilidade, TriagemSorologica
from app.modules.doadores.models import Doador
from app.modules.estoque.models import ParametroEstoque

__all__ = [
    "Base",
    "BolsaSangue",
    "Doador",
    "EventoRastreabilidade",
    "Hemocentro",
    "ParametroEstoque",
    "TriagemSorologica",
    "Usuario",
]
