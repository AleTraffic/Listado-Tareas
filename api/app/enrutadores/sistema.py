"""Probes de salud (sin autenticación): liveness y readiness."""

from fastapi import APIRouter
from sqlalchemy import text

from app.dependencias import SesionDep
from nucleo.esquemas.comun import exito

router = APIRouter(tags=["sistema"])


@router.get("/health")
async def health() -> dict:
    """Liveness: el proceso responde. No toca la base de datos."""
    return exito({"estado": "vivo"}).model_dump()


@router.get("/ready")
async def ready(sesion: SesionDep) -> dict:
    """Readiness: además verifica la conexión a la base de datos."""
    await sesion.execute(text("SELECT 1"))
    return exito({"estado": "listo", "base_datos": "ok"}).model_dump()
