"""Rutas de autenticación. `/login` es pública; `/yo` requiere token."""

from fastapi import APIRouter, Request

from app.dependencias import SesionDep, UsuarioDep
from nucleo.esquemas.autenticacion import LoginEntrada, TokenSalida
from nucleo.esquemas.comun import Respuesta, exito
from nucleo.esquemas.usuario import UsuarioSalida
from nucleo.servicios import autenticacion as svc

router = APIRouter(prefix="/auth", tags=["autenticación"])


@router.post("/login")
async def login(
    datos: LoginEntrada, request: Request, sesion: SesionDep
) -> Respuesta[TokenSalida]:
    ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    token = await svc.autenticar(sesion, datos, ip=ip, user_agent=user_agent)
    return exito(token)


@router.get("/yo")
async def yo(usuario: UsuarioDep) -> Respuesta[UsuarioSalida]:
    return exito(UsuarioSalida.model_validate(usuario))
