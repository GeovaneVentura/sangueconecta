"""Regras de negócio de coleta, triagem, descarte automático, timeline e estoque."""

import secrets
import string
from datetime import UTC, datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.constants import garantir_utc
from app.core.exceptions import ConflitoEstadoError, RecursoNaoEncontradoError
from app.modules.auth.schemas import UsuarioResponse
from app.modules.auth.service import obter_nome_usuario_por_id
from app.modules.bolsas.models import BolsaSangue, EventoRastreabilidade, TriagemSorologica
from app.modules.bolsas.repository import (
    buscar_bolsa_por_id,
    buscar_triagem_por_bolsa_id,
    contar_bolsas_aptas_por_tipo_no_hemocentro,
    existe_codigo_unico,
    listar_bolsas_por_hemocentro,
    listar_eventos_por_bolsa_id,
    salvar_bolsa_e_evento_inicial,
    salvar_triagem_e_evento,
)
from app.modules.bolsas.schemas import (
    BolsaCreateRequest,
    BolsaCreateResponse,
    BolsaDetalheResponse,
    BolsaListResponse,
    BolsaResumoResponse,
    EventoTimelineResponse,
    FiltrosBolsa,
    TimelineBolsaResponse,
    TriagemCreateRequest,
    TriagemDetalheResponse,
    TriagemRegistroResponse,
    TriagemResumoResponse,
)
from app.modules.doadores.service import mapear_nomes_doadores, obter_doador_ativo_por_id

ALFABETO_CODIGO = string.ascii_uppercase + string.digits
TENTATIVAS_CODIGO = 5
MARCADORES_SOROLOGICOS: tuple[str, ...] = ("hiv", "hepatite_b", "hepatite_c", "sifilis", "chagas")


def _gerar_codigo_unico(db: Session, data_coleta: datetime) -> str:
    prefixo = f"SC-{data_coleta.strftime('%Y%m%d')}-"
    for _ in range(TENTATIVAS_CODIGO):
        sufixo = "".join(secrets.choice(ALFABETO_CODIGO) for _ in range(6))
        candidato = f"{prefixo}{sufixo}"
        if not existe_codigo_unico(db, candidato):
            return candidato
    raise ConflitoEstadoError("Não foi possível gerar código único para a bolsa.")


def _montar_triagem_resumo(triagem: TriagemSorologica) -> TriagemResumoResponse:
    return TriagemResumoResponse(
        id=triagem.id,
        hiv=triagem.hiv,
        hepatite_b=triagem.hepatite_b,
        hepatite_c=triagem.hepatite_c,
        sifilis=triagem.sifilis,
        chagas=triagem.chagas,
        resultado_final=triagem.resultado_final,
        observacoes=triagem.observacoes,
        realizada_em=garantir_utc(triagem.realizada_em),
    )


def _montar_triagem_detalhe(db: Session, triagem: TriagemSorologica) -> TriagemDetalheResponse:
    operador_nome = obter_nome_usuario_por_id(db, triagem.operador_id)
    resumo = _montar_triagem_resumo(triagem)
    return TriagemDetalheResponse(**resumo.model_dump(), operador_nome=operador_nome)


def _para_create_response(bolsa: BolsaSangue, doador_nome: str) -> BolsaCreateResponse:
    return BolsaCreateResponse(
        id=bolsa.id,
        codigo_unico=bolsa.codigo_unico,
        doador_id=bolsa.doador_id,
        doador_nome=doador_nome,
        hemocentro_id=bolsa.hemocentro_id,
        tipo_sanguineo=bolsa.tipo_sanguineo,
        volume_ml=bolsa.volume_ml,
        data_coleta=garantir_utc(bolsa.data_coleta),
        responsavel_coleta=bolsa.responsavel_coleta,
        status=bolsa.status,
        bloqueada=bolsa.bloqueada,
        criado_em=garantir_utc(bolsa.criado_em),
    )


def _extrair_marcadores_positivos(payload: TriagemCreateRequest) -> list[str]:
    return [
        marcador for marcador in MARCADORES_SOROLOGICOS if getattr(payload, marcador) == "POSITIVO"
    ]


def _construir_evento_triagem(
    bolsa_id: int,
    marcadores_positivos: list[str],
    operador: UsuarioResponse,
    instante: datetime,
) -> EventoRastreabilidade:
    reagente = bool(marcadores_positivos)
    tipo_evento = "DESCARTE_AUTOMATICO" if reagente else "TRIAGEM_APROVADA"
    descricao = (
        "Bolsa descartada e bloqueada automaticamente após triagem sorológica reagente."
        if reagente
        else "Triagem sorológica concluída com marcadores não reagentes."
    )
    return EventoRastreabilidade(
        bolsa_id=bolsa_id,
        tipo_evento=tipo_evento,
        descricao=descricao,
        detalhes_json={"marcadores_positivos": marcadores_positivos},
        ator_id=operador.id,
        ator_nome=operador.nome,
        ocorrido_em=instante,
    )


def registrar_bolsa_coletada(
    db: Session,
    payload: BolsaCreateRequest,
    operador: UsuarioResponse,
) -> BolsaCreateResponse:
    """Registra coleta de nova bolsa com código único e evento inicial imutável (US09/US10)."""
    doador = obter_doador_ativo_por_id(db, payload.doador_id)
    codigo_unico = _gerar_codigo_unico(db, payload.data_coleta)

    bolsa = BolsaSangue(
        codigo_unico=codigo_unico,
        doador_id=doador.id,
        hemocentro_id=operador.hemocentro_id,
        registrado_por_id=operador.id,
        tipo_sanguineo=doador.tipo_sanguineo,
        volume_ml=payload.volume_ml,
        data_coleta=payload.data_coleta,
        responsavel_coleta=payload.responsavel_coleta,
        status="COLETADA",
        bloqueada=False,
    )
    evento = EventoRastreabilidade(
        bolsa_id=0,
        tipo_evento="COLETA_REGISTRADA",
        descricao=f"Coleta de {payload.volume_ml} ml registrada por {payload.responsavel_coleta}.",
        detalhes_json={"volume_ml": payload.volume_ml, "tipo_sanguineo": doador.tipo_sanguineo},
        ator_id=operador.id,
        ator_nome=operador.nome,
        ocorrido_em=payload.data_coleta,
    )
    bolsa_salva = salvar_bolsa_e_evento_inicial(db, bolsa, evento)
    return _para_create_response(bolsa_salva, doador.nome)


def listar_bolsas(
    db: Session,
    usuario: UsuarioResponse,
    filtros: FiltrosBolsa,
) -> BolsaListResponse:
    """Lista bolsas do hemocentro do usuário aplicando filtros opcionais."""
    bolsas = listar_bolsas_por_hemocentro(db, usuario.hemocentro_id, filtros)
    nomes_doadores = mapear_nomes_doadores(db, {bolsa.doador_id for bolsa in bolsas})

    itens = [
        BolsaResumoResponse(
            id=bolsa.id,
            codigo_unico=bolsa.codigo_unico,
            doador_id=bolsa.doador_id,
            doador_nome=nomes_doadores.get(bolsa.doador_id, "Doador não identificado"),
            tipo_sanguineo=bolsa.tipo_sanguineo,
            volume_ml=bolsa.volume_ml,
            data_coleta=garantir_utc(bolsa.data_coleta),
            status=bolsa.status,
            bloqueada=bolsa.bloqueada,
        )
        for bolsa in bolsas
    ]
    return BolsaListResponse(items=itens, total=len(itens))


def obter_detalhe_bolsa(
    db: Session,
    bolsa_id: int,
    usuario: UsuarioResponse,
) -> BolsaDetalheResponse:
    """Retorna detalhes completos de uma bolsa do hemocentro, com triagem se existir."""
    bolsa = buscar_bolsa_por_id(db, bolsa_id, usuario.hemocentro_id)
    if bolsa is None:
        raise RecursoNaoEncontradoError("Bolsa de sangue não encontrada.", code="BOLSA_NOT_FOUND")

    nomes_doadores = mapear_nomes_doadores(db, {bolsa.doador_id})
    doador_nome = nomes_doadores.get(bolsa.doador_id, "Doador não identificado")
    base = _para_create_response(bolsa, doador_nome)

    triagem = buscar_triagem_por_bolsa_id(db, bolsa.id)
    triagem_response = _montar_triagem_detalhe(db, triagem) if triagem is not None else None

    return BolsaDetalheResponse(**base.model_dump(), triagem=triagem_response)


def registrar_triagem_sorologica(
    db: Session,
    bolsa_id: int,
    payload: TriagemCreateRequest,
    operador: UsuarioResponse,
) -> TriagemRegistroResponse:
    """Registra triagem sorológica e aprova ou descarta/bloqueia a bolsa (US11/US13)."""
    bolsa = buscar_bolsa_por_id(db, bolsa_id, operador.hemocentro_id)
    if bolsa is None:
        raise RecursoNaoEncontradoError("Bolsa de sangue não encontrada.", code="BOLSA_NOT_FOUND")

    if bolsa.bloqueada or bolsa.status != "COLETADA":
        raise ConflitoEstadoError(
            "A bolsa já foi triada ou está bloqueada para novas operações.",
            code="BOLSA_BLOQUEADA_OU_JA_TRIADA",
        )

    marcadores_positivos = _extrair_marcadores_positivos(payload)
    reagente = bool(marcadores_positivos)
    novo_status = "DESCARTADA" if reagente else "APTA"
    instante = datetime.now(UTC)

    bolsa.status = novo_status
    bolsa.bloqueada = reagente
    bolsa.atualizado_em = instante

    triagem = TriagemSorologica(
        bolsa_id=bolsa.id,
        operador_id=operador.id,
        hiv=payload.hiv,
        hepatite_b=payload.hepatite_b,
        hepatite_c=payload.hepatite_c,
        sifilis=payload.sifilis,
        chagas=payload.chagas,
        resultado_final=novo_status,
        observacoes=payload.observacoes,
        realizada_em=instante,
    )
    evento = _construir_evento_triagem(bolsa.id, marcadores_positivos, operador, instante)

    try:
        triagem_salva = salvar_triagem_e_evento(db, bolsa, triagem, evento)
    except IntegrityError as exc:
        raise ConflitoEstadoError(
            "A bolsa já foi triada ou está bloqueada para novas operações.",
            code="BOLSA_BLOQUEADA_OU_JA_TRIADA",
        ) from exc

    return TriagemRegistroResponse(
        bolsa_id=bolsa.id,
        codigo_unico=bolsa.codigo_unico,
        status_bolsa=bolsa.status,
        bloqueada=bolsa.bloqueada,
        triagem=_montar_triagem_resumo(triagem_salva),
    )


def obter_timeline_bolsa(
    db: Session,
    bolsa_id: int,
    usuario: UsuarioResponse,
) -> TimelineBolsaResponse:
    """Retorna a linha do tempo cronológica e imutável de uma bolsa (US12)."""
    bolsa = buscar_bolsa_por_id(db, bolsa_id, usuario.hemocentro_id)
    if bolsa is None:
        raise RecursoNaoEncontradoError("Bolsa de sangue não encontrada.", code="BOLSA_NOT_FOUND")

    eventos = listar_eventos_por_bolsa_id(db, bolsa.id)
    itens = [
        EventoTimelineResponse(
            id=evento.id,
            tipo_evento=evento.tipo_evento,
            descricao=evento.descricao,
            detalhes=dict(evento.detalhes_json or {}),
            ator_nome=evento.ator_nome,
            ocorrido_em=garantir_utc(evento.ocorrido_em),
        )
        for evento in eventos
    ]
    return TimelineBolsaResponse(
        bolsa_id=bolsa.id,
        codigo_unico=bolsa.codigo_unico,
        status_atual=bolsa.status,
        bloqueada=bolsa.bloqueada,
        eventos=itens,
    )


def contar_bolsas_aptas_por_tipo(db: Session, hemocentro_id: int) -> dict[str, int]:
    """Interface pública para o módulo estoque consultar bolsas aptas por tipo sanguíneo."""
    return contar_bolsas_aptas_por_tipo_no_hemocentro(db, hemocentro_id)
