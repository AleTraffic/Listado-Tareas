"""Envelope estándar de respuestas y utilidades de paginación.

Toda la API responde con la misma forma:

    éxito  -> { "ok": true,  "datos": <payload>, "error": null }
    error  -> { "ok": false, "datos": null,      "error": {"codigo","mensaje"} }

El frontend siempre lee `datos` en éxito y `error.mensaje` en fallo.
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class DetalleError(BaseModel):
    codigo: str
    mensaje: str


class Respuesta(BaseModel, Generic[T]):
    ok: bool = True
    datos: T | None = None
    error: DetalleError | None = None


def exito(datos: T) -> Respuesta[T]:
    return Respuesta(ok=True, datos=datos, error=None)


def fallo(codigo: str, mensaje: str) -> Respuesta[None]:
    return Respuesta(ok=False, datos=None, error=DetalleError(codigo=codigo, mensaje=mensaje))


class Pagina(BaseModel, Generic[T]):
    """Lista paginada. Se envuelve en `Respuesta[Pagina[...]]`."""

    items: list[T]
    total: int
    pagina: int = Field(ge=1)
    por_pagina: int = Field(ge=1)
