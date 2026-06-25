"""Dependencias compartidas de FastAPI: sesión de BD y usuario autenticado."""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from nucleo.base_datos.modelos import Usuario
from nucleo.base_datos.sesion import obtener_sesion
from nucleo.errores import NoAutenticado
from nucleo.seguridad.jwt import decodificar_token
from nucleo.servicios import autenticacion as svc_auth

_esquema_bearer = HTTPBearer(auto_error=False)

SesionDep = Annotated[AsyncSession, Depends(obtener_sesion)]


async def usuario_actual(
    sesion: SesionDep,
    credenciales: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_esquema_bearer)
    ],
) -> Usuario:
    """Resuelve el usuario del token Bearer. Protege toda ruta que la use."""
    if credenciales is None:
        raise NoAutenticado("Falta el token de acceso.")
    usuario_id = decodificar_token(credenciales.credentials)
    if usuario_id is None:
        raise NoAutenticado("Token inválido o expirado.")
    usuario = await svc_auth.obtener_usuario(sesion, usuario_id)
    if usuario is None:
        raise NoAutenticado("El usuario ya no existe.")
    return usuario


UsuarioDep = Annotated[Usuario, Depends(usuario_actual)]
