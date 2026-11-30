"""Regras de negócio de autenticação JWT e autorização por perfil (US28)."""

from sqlalchemy.orm import Session

from app.core.exceptions import (
    AcessoNegadoError,
    CredenciaisInvalidasError,
    NaoAutenticadoError,
)
from app.core.security import criar_access_token, decodificar_access_token, verificar_senha
from app.modules.auth.models import Hemocentro, Usuario
from app.modules.auth.repository import buscar_usuario_por_email, buscar_usuario_por_id
from app.modules.auth.schemas import LoginResponse, UsuarioResponse


def _montar_usuario_response(usuario: Usuario, hemocentro: Hemocentro) -> UsuarioResponse:
    return UsuarioResponse(
        id=usuario.id,
        nome=usuario.nome,
        email=usuario.email,
        perfil=usuario.perfil,
        hemocentro_id=hemocentro.id,
        hemocentro_nome=hemocentro.nome,
    )


def autenticar_usuario(db: Session, email: str, senha: str) -> LoginResponse:
    """Valida credenciais, checa status ativo do usuário/hemocentro e emite JWT."""
    registro = buscar_usuario_por_email(db, email)
    if registro is None:
        raise CredenciaisInvalidasError("E-mail ou senha inválidos.")

    usuario, hemocentro = registro
    if not usuario.ativo or not hemocentro.ativo:
        raise CredenciaisInvalidasError("E-mail ou senha inválidos.")

    if not verificar_senha(senha, usuario.senha_hash):
        raise CredenciaisInvalidasError("E-mail ou senha inválidos.")

    token = criar_access_token(
        sub=usuario.id,
        perfil=usuario.perfil,
        hemocentro_id=hemocentro.id,
    )
    return LoginResponse(
        access_token=token,
        usuario=_montar_usuario_response(usuario, hemocentro),
    )


def obter_usuario_do_token(db: Session, token: str) -> UsuarioResponse:
    """Decodifica o token Bearer e carrega o usuário ativo correspondente."""
    payload = decodificar_access_token(token)
    sub_bruto = payload.get("sub")
    try:
        usuario_id = int(str(sub_bruto))
    except ValueError as exc:
        raise NaoAutenticadoError("Token de autenticação inválido.") from exc

    if usuario_id <= 0:
        raise NaoAutenticadoError("Token de autenticação inválido.")

    registro = buscar_usuario_por_id(db, usuario_id)
    if registro is None:
        raise NaoAutenticadoError("Usuário autenticado não encontrado.")

    usuario, hemocentro = registro
    if not usuario.ativo or not hemocentro.ativo:
        raise NaoAutenticadoError("Usuário ou hemocentro inativo.")

    return _montar_usuario_response(usuario, hemocentro)


def validar_perfil_autorizado(
    usuario: UsuarioResponse, perfis_permitidos: tuple[str, ...]
) -> UsuarioResponse:
    """Garante que o usuário autenticado possua um dos perfis exigidos pela rota."""
    if usuario.perfil not in perfis_permitidos:
        raise AcessoNegadoError("Perfil sem permissão para esta operação.")
    return usuario


def obter_nome_usuario_por_id(db: Session, usuario_id: int) -> str:
    """Interface pública para outros módulos consultarem o nome de um usuário."""
    registro = buscar_usuario_por_id(db, usuario_id)
    if registro is None:
        return "Usuário não identificado"
    return registro[0].nome
