"""Handlers globais para padronizar todas as respostas de erro da API."""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import DominioError

HTTP_CODE_MAP: dict[int, str] = {
    status.HTTP_400_BAD_REQUEST: "BAD_REQUEST",
    status.HTTP_401_UNAUTHORIZED: "UNAUTHORIZED",
    status.HTTP_403_FORBIDDEN: "FORBIDDEN",
    status.HTTP_404_NOT_FOUND: "NOT_FOUND",
    status.HTTP_405_METHOD_NOT_ALLOWED: "METHOD_NOT_ALLOWED",
    status.HTTP_409_CONFLICT: "CONFLICT",
}


def _envelope_erro(
    status_code: int,
    code: str,
    message: str,
    details: list[dict[str, str]] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or [],
            }
        },
    )


def _handle_dominio_error(_request: Request, exc: DominioError) -> JSONResponse:
    return _envelope_erro(exc.status_code, exc.code, exc.message, exc.details)


def _handle_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    detalhes = [
        {
            "field": ".".join(str(parte) for parte in erro.get("loc", ()) if parte != "body"),
            "reason": str(erro.get("msg", "Valor inválido.")),
        }
        for erro in exc.errors()
    ]
    return _envelope_erro(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "VALIDATION_ERROR",
        "Dados de entrada inválidos.",
        detalhes,
    )


def _handle_http_exception(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    code = HTTP_CODE_MAP.get(exc.status_code, "HTTP_ERROR")
    message = str(exc.detail) if exc.detail else "Erro ao processar a requisição."
    return _envelope_erro(exc.status_code, code, message)


def registrar_error_handlers(app: FastAPI) -> None:
    """Registra conversores padronizados de exceções na aplicação FastAPI."""
    app.add_exception_handler(DominioError, _handle_dominio_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_exception)
