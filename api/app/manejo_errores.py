"""Traduce excepciones a respuestas con el envelope estándar de error."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from nucleo.errores import ErrorDominio
from nucleo.esquemas.comun import fallo


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(ErrorDominio)
    async def _dominio(_: Request, exc: ErrorDominio) -> JSONResponse:
        return JSONResponse(
            status_code=exc.http,
            content=fallo(exc.codigo, exc.mensaje).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def _validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
        primero = exc.errors()[0] if exc.errors() else {}
        mensaje = primero.get("msg", "Datos inválidos.")
        return JSONResponse(
            status_code=422,
            content=fallo("validacion", mensaje).model_dump(),
        )

    @app.exception_handler(Exception)
    async def _inesperado(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content=fallo("error_interno", "Ocurrió un error inesperado.").model_dump(),
        )
