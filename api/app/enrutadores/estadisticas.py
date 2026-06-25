"""Rutas de estadísticas (pantalla 06). Requieren token."""

from datetime import date

from fastapi import APIRouter

from app.dependencias import SesionDep, UsuarioDep
from nucleo.esquemas.comun import Respuesta, exito
from nucleo.esquemas.tarea import EstadisticasSalida
from nucleo.servicios import tareas as svc

router = APIRouter(prefix="/estadisticas", tags=["estadísticas"])


@router.get("")
async def resumen(
    usuario: UsuarioDep, sesion: SesionDep, desde: date | None = None
) -> Respuesta[EstadisticasSalida]:
    return exito(await svc.estadisticas(sesion, usuario.id, desde=desde))
