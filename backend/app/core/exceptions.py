"""Exceções específicas de domínio mapeadas para o envelope HTTP padronizado."""

from fastapi import status


class DominioError(Exception):
    """Exceção base para violações de regra de negócio e autorização."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    default_code: str = "DOMINIO_ERROR"

    def __init__(
        self,
        message: str,
        code: str | None = None,
        details: list[dict[str, str]] | None = None,
    ) -> None:
        self.code = code or self.default_code
        self.message = message
        self.details = details or []
        super().__init__(message)


class CredenciaisInvalidasError(DominioError):
    """Lançada quando e-mail, senha ou status do usuário impedem login."""

    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "INVALID_CREDENTIALS"


class NaoAutenticadoError(DominioError):
    """Lançada quando o token Bearer está ausente, inválido ou expirado."""

    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "UNAUTHORIZED"


class AcessoNegadoError(DominioError):
    """Lançada quando o perfil autenticado não possui permissão para o recurso."""

    status_code = status.HTTP_403_FORBIDDEN
    default_code = "FORBIDDEN"


class RecursoNaoEncontradoError(DominioError):
    """Lançada quando uma entidade solicitada não existe na base."""

    status_code = status.HTTP_404_NOT_FOUND
    default_code = "NOT_FOUND"


class ConflitoEstadoError(DominioError):
    """Lançada quando o estado atual do recurso impede a operação."""

    status_code = status.HTTP_409_CONFLICT
    default_code = "CONFLICT"


class ErroConfiguracaoError(DominioError):
    """Lançada quando uma configuração obrigatória do ambiente está ausente."""

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_code = "INTERNAL_CONFIG_ERROR"
