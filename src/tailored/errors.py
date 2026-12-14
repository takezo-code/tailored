from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

PROBLEM_JSON = "application/problem+json"

FIELD_MESSAGES = {
    "missing": "Campo obrigatório",
    "string_too_short": "Não pode ficar vazio",
    "string_too_long": "Texto longo demais",
    "literal_error": "Valor inválido",
    "enum": "Valor inválido",
    "int_parsing": "Informe um número inteiro",
    "date_from_datetime_parsing": "Informe uma data válida",
    "value_error": "Valor inválido",
    "extra_forbidden": "Campo desconhecido",
    "list_type": "Informe uma lista",
}


class AppError(Exception):
    status = 500
    title = "Erro interno"

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class NotFoundError(AppError):
    status = 404
    title = "Registro não encontrado"


class BusinessRuleError(AppError):
    status = 409
    title = "Regra de negócio violada"


class InvalidRequestError(AppError):
    status = 400
    title = "Requisição inválida"


def problem(status: int, title: str, detail: str, **extra: Any) -> JSONResponse:
    body = {"type": "about:blank", "title": title, "status": status, "detail": detail, **extra}
    return JSONResponse(body, status_code=status, media_type=PROBLEM_JSON)


def field_path(location: tuple[int | str, ...]) -> str:
    parts = location[1:] if location and location[0] in ("body", "query", "path", "form") else location
    return ".".join(str(part) for part in parts) or "request"


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, error: AppError) -> JSONResponse:
        return problem(error.status, error.title, error.detail)

    @app.exception_handler(RequestValidationError)
    async def handle_validation(request: Request, error: RequestValidationError) -> JSONResponse:
        errors: dict[str, str] = {}
        for item in error.errors():
            errors.setdefault(field_path(tuple(item["loc"])), FIELD_MESSAGES.get(item["type"], item["msg"]))
        return problem(400, "Dados inválidos", "Um ou mais campos são inválidos", errors=errors)
