"""Script de população inicial (seeds) idempotente com dados 100% fictícios."""

import os
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import bcrypt
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.constants import TIPOS_SANGUINEOS
from app.core.database import get_session_factory
from app.modules.auth.models import Hemocentro, Usuario
from app.modules.bolsas.models import BolsaSangue, EventoRastreabilidade, TriagemSorologica
from app.modules.doadores.models import Doador
from app.modules.estoque.models import ParametroEstoque

TAMANHO_MINIMO_SENHA = 8
TIPOS_RAROS = frozenset({"O-", "A-", "B-", "AB+", "AB-"})

DOADORES_SEED: tuple[tuple[str, str, str], ...] = (
    ("DOA-0001", "Maria Silva (Fictício)", "O-"),
    ("DOA-0002", "Carlos Souza (Fictício)", "O+"),
    ("DOA-0003", "Beatriz Lima (Fictício)", "A+"),
    ("DOA-0004", "Rafael Alves (Fictício)", "A-"),
    ("DOA-0005", "Fernanda Rocha (Fictício)", "B+"),
    ("DOA-0006", "Lucas Pereira (Fictício)", "B-"),
    ("DOA-0007", "Juliana Melo (Fictício)", "AB+"),
    ("DOA-0008", "Mateus Gomes (Fictício)", "AB-"),
)

# (codigo_unico, tipo_sanguineo, volume_ml, status_objetivo, horas_atras)
BOLSAS_SEED: tuple[tuple[str, str, int, str, int], ...] = (
    ("SC-20261130-SEED01", "A+", 450, "APTA", 48),
    ("SC-20261130-SEED02", "A+", 460, "APTA", 44),
    ("SC-20261130-SEED03", "A+", 440, "APTA", 40),
    ("SC-20261130-SEED04", "A+", 470, "APTA", 36),
    ("SC-20261130-SEED05", "A+", 430, "APTA", 32),
    ("SC-20261130-SEED06", "B-", 450, "APTA", 28),
    ("SC-20261130-SEED07", "B-", 420, "APTA", 24),
    ("SC-20261130-SEED08", "O-", 450, "COLETADA", 6),
    ("SC-20261130-SEED09", "AB+", 410, "COLETADA", 4),
    ("SC-20261130-SEED10", "A-", 455, "DESCARTADA", 18),
)


@dataclass(frozen=True)
class ContextoSeed:
    """Agrupa entidades-base para manter assinaturas curtas nas rotinas de seed."""

    db: Session
    hemocentro: Hemocentro
    operador: Usuario
    doadores_por_tipo: dict[str, Doador]


def gerar_hash_senha(senha: str) -> str:
    """Gera hash bcrypt seguro para armazenar credenciais sem texto plano."""
    if len(senha) < TAMANHO_MINIMO_SENHA:
        raise ValueError("SEED_USER_PASSWORD deve possuir no mínimo 8 caracteres.")
    return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _obter_ou_criar_hemocentro(db: Session) -> Hemocentro:
    hemocentro = db.scalar(select(Hemocentro).where(Hemocentro.nome == "Hemocentro Central"))
    if hemocentro is None:
        hemocentro = Hemocentro(nome="Hemocentro Central", cidade="Maceió - AL", ativo=True)
        db.add(hemocentro)
        db.flush()
    return hemocentro


def _obter_ou_criar_usuarios(db: Session, hemocentro_id: int, senha_padrao: str) -> Usuario:
    senha_hash = gerar_hash_senha(senha_padrao)
    definicoes = (
        ("Técnico João (Fictício)", "operador@hemocentro.local", "OPERADOR"),
        ("Dra. Ana Costa (Fictício)", "gestor@hemocentro.local", "GESTOR"),
    )
    operador: Usuario | None = None
    for nome, email, perfil in definicoes:
        usuario = db.scalar(select(Usuario).where(Usuario.email == email))
        if usuario is None:
            usuario = Usuario(
                hemocentro_id=hemocentro_id,
                nome=nome,
                email=email,
                senha_hash=senha_hash,
                perfil=perfil,
                ativo=True,
            )
            db.add(usuario)
            db.flush()
        if perfil == "OPERADOR":
            operador = usuario
    if operador is None:
        raise RuntimeError("Falha ao localizar usuário OPERADOR do seed.")
    return operador


def _garantir_parametros_estoque(db: Session, hemocentro_id: int) -> None:
    for tipo in TIPOS_SANGUINEOS:
        existente = db.scalar(
            select(ParametroEstoque).where(
                ParametroEstoque.hemocentro_id == hemocentro_id,
                ParametroEstoque.tipo_sanguineo == tipo,
            )
        )
        if existente is None:
            nivel_critico = 1 if tipo in TIPOS_RAROS else 2
            nivel_baixo = 3 if tipo in TIPOS_RAROS else 4
            db.add(
                ParametroEstoque(
                    hemocentro_id=hemocentro_id,
                    tipo_sanguineo=tipo,
                    nivel_critico=nivel_critico,
                    nivel_baixo=nivel_baixo,
                )
            )
    db.flush()


def _garantir_doadores(db: Session) -> dict[str, Doador]:
    por_tipo: dict[str, Doador] = {}
    for codigo, nome, tipo in DOADORES_SEED:
        doador = db.scalar(select(Doador).where(Doador.codigo_doador == codigo))
        if doador is None:
            doador = Doador(codigo_doador=codigo, nome=nome, tipo_sanguineo=tipo, ativo=True)
            db.add(doador)
            db.flush()
        por_tipo[tipo] = doador
    return por_tipo


def _registrar_triagem_seed(
    ctx: ContextoSeed,
    bolsa: BolsaSangue,
    status_objetivo: str,
    instante_triagem: datetime,
) -> None:
    reagente = status_objetivo == "DESCARTADA"
    triagem = TriagemSorologica(
        bolsa_id=bolsa.id,
        operador_id=ctx.operador.id,
        hiv="NEGATIVO",
        hepatite_b="POSITIVO" if reagente else "NEGATIVO",
        hepatite_c="NEGATIVO",
        sifilis="NEGATIVO",
        chagas="NEGATIVO",
        resultado_final=status_objetivo,
        observacoes="Amostra de demonstração (seed).",
        realizada_em=instante_triagem,
    )
    ctx.db.add(triagem)
    tipo_evento = "DESCARTE_AUTOMATICO" if reagente else "TRIAGEM_APROVADA"
    descricao = (
        "Bolsa descartada e bloqueada automaticamente após triagem sorológica reagente."
        if reagente
        else "Triagem sorológica concluída com marcadores não reagentes."
    )
    detalhes = (
        {"marcadores_positivos": ["hepatite_b"]} if reagente else {"marcadores_positivos": []}
    )
    ctx.db.add(
        EventoRastreabilidade(
            bolsa_id=bolsa.id,
            tipo_evento=tipo_evento,
            descricao=descricao,
            detalhes_json=detalhes,
            ator_id=ctx.operador.id,
            ator_nome=ctx.operador.nome,
            ocorrido_em=instante_triagem,
        )
    )


def _garantir_bolsa_seed(ctx: ContextoSeed, item: tuple[str, str, int, str, int]) -> None:
    codigo, tipo, volume_ml, status_objetivo, horas_atras = item
    if ctx.db.scalar(select(BolsaSangue).where(BolsaSangue.codigo_unico == codigo)) is not None:
        return

    agora = datetime.now(UTC)
    instante_coleta = agora - timedelta(hours=horas_atras)
    doador = ctx.doadores_por_tipo[tipo]
    bolsa = BolsaSangue(
        codigo_unico=codigo,
        doador_id=doador.id,
        hemocentro_id=ctx.hemocentro.id,
        registrado_por_id=ctx.operador.id,
        tipo_sanguineo=tipo,
        volume_ml=volume_ml,
        data_coleta=instante_coleta,
        responsavel_coleta="Enf. Carla Souza (Fictício)",
        status=status_objetivo,
        bloqueada=status_objetivo == "DESCARTADA",
        criado_em=instante_coleta,
        atualizado_em=instante_coleta,
    )
    ctx.db.add(bolsa)
    ctx.db.flush()

    ctx.db.add(
        EventoRastreabilidade(
            bolsa_id=bolsa.id,
            tipo_evento="COLETA_REGISTRADA",
            descricao=f"Coleta de {volume_ml} ml registrada por Enf. Carla Souza (Fictício).",
            detalhes_json={"volume_ml": volume_ml, "tipo_sanguineo": tipo},
            ator_id=ctx.operador.id,
            ator_nome=ctx.operador.nome,
            ocorrido_em=instante_coleta,
        )
    )
    if status_objetivo != "COLETADA":
        _registrar_triagem_seed(ctx, bolsa, status_objetivo, instante_coleta + timedelta(hours=2))


def _contar_registros(db: Session) -> dict[str, int]:
    modelos = (
        ("hemocentros", Hemocentro),
        ("usuarios", Usuario),
        ("doadores", Doador),
        ("parametros_estoque", ParametroEstoque),
        ("bolsas_sangue", BolsaSangue),
        ("triagens_sorologicas", TriagemSorologica),
        ("eventos_rastreabilidade", EventoRastreabilidade),
    )
    return {
        nome: int(db.scalar(select(func.count()).select_from(modelo)) or 0)
        for nome, modelo in modelos
    }


def executar_seed(db: Session, senha_padrao: str) -> dict[str, int]:
    """Popula todas as tabelas de forma idempotente com dados fictícios de demonstração."""
    hemocentro = _obter_ou_criar_hemocentro(db)
    operador = _obter_ou_criar_usuarios(db, hemocentro.id, senha_padrao)
    _garantir_parametros_estoque(db, hemocentro.id)
    doadores = _garantir_doadores(db)

    ctx = ContextoSeed(
        db=db,
        hemocentro=hemocentro,
        operador=operador,
        doadores_por_tipo=doadores,
    )
    for item in BOLSAS_SEED:
        _garantir_bolsa_seed(ctx, item)
    db.flush()
    return _contar_registros(db)


def main() -> None:
    """Ponto de entrada CLI para aplicar o seed usando SEED_USER_PASSWORD do ambiente."""
    senha_padrao = os.environ.get("SEED_USER_PASSWORD") or settings.seed_user_password
    session_factory = get_session_factory()
    with session_factory() as db, db.begin():
        totais = executar_seed(db, senha_padrao)
    print("Seed concluído com sucesso:", totais)


if __name__ == "__main__":
    main()
