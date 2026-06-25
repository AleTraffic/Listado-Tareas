"""Rutas del dominio de tareas. Todas requieren token (UsuarioDep)."""

import uuid

from fastapi import APIRouter, Query, status

from app.dependencias import SesionDep, UsuarioDep
from nucleo.esquemas.comun import Pagina, Respuesta, exito
from nucleo.esquemas.tarea import (
    ComentarioCrear,
    ComentarioSalida,
    ConteoEstado,
    SubtareaCrear,
    SubtareaSalida,
    TareaCrear,
    TareaDetalleSalida,
    TareaEditar,
    TareaSalida,
)
from nucleo.servicios import tareas as svc

router = APIRouter(prefix="/tareas", tags=["tareas"])


@router.get("")
async def listar(
    usuario: UsuarioDep,
    sesion: SesionDep,
    filtro: str | None = Query(default=None, description="todas|pendiente|en_progreso|completada|vencida"),
    busqueda: str | None = None,
    pagina: int = Query(default=1, ge=1),
    por_pagina: int = Query(default=50, ge=1, le=100),
) -> Respuesta[Pagina[TareaSalida]]:
    datos = await svc.listar_tareas(
        sesion, usuario.id, filtro=filtro, busqueda=busqueda,
        pagina=pagina, por_pagina=por_pagina,
    )
    return exito(datos)


@router.get("/conteos")
async def conteos(usuario: UsuarioDep, sesion: SesionDep) -> Respuesta[ConteoEstado]:
    return exito(await svc.contar_por_estado(sesion, usuario.id))


@router.post("", status_code=status.HTTP_201_CREATED)
async def crear(
    datos: TareaCrear, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[TareaDetalleSalida]:
    return exito(await svc.crear_tarea(sesion, datos, creado_por=usuario.id))


@router.get("/{tarea_id}")
async def detalle(
    tarea_id: uuid.UUID, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[TareaDetalleSalida]:
    return exito(await svc.obtener_detalle(sesion, tarea_id))


@router.patch("/{tarea_id}")
async def editar(
    tarea_id: uuid.UUID, datos: TareaEditar, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[TareaDetalleSalida]:
    return exito(await svc.editar_tarea(sesion, tarea_id, datos))


@router.post("/{tarea_id}/completar")
async def completar(
    tarea_id: uuid.UUID, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[TareaDetalleSalida]:
    return exito(await svc.alternar_completada(sesion, tarea_id))


@router.delete("/{tarea_id}", status_code=status.HTTP_200_OK)
async def eliminar(
    tarea_id: uuid.UUID, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[dict]:
    await svc.eliminar_tarea(sesion, tarea_id)
    return exito({"eliminada": True})


# ---------- Subtareas y comentarios ----------
@router.post("/{tarea_id}/subtareas", status_code=status.HTTP_201_CREATED)
async def crear_subtarea(
    tarea_id: uuid.UUID, datos: SubtareaCrear, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[SubtareaSalida]:
    return exito(await svc.agregar_subtarea(sesion, tarea_id, datos))


@router.post("/subtareas/{subtarea_id}/alternar")
async def alternar_subtarea(
    subtarea_id: uuid.UUID, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[SubtareaSalida]:
    return exito(await svc.alternar_subtarea(sesion, subtarea_id))


@router.post("/{tarea_id}/comentarios", status_code=status.HTTP_201_CREATED)
async def crear_comentario(
    tarea_id: uuid.UUID, datos: ComentarioCrear, usuario: UsuarioDep, sesion: SesionDep
) -> Respuesta[ComentarioSalida]:
    return exito(await svc.agregar_comentario(sesion, tarea_id, usuario.id, datos))
