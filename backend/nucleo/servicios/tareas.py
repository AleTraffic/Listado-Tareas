"""Lógica del dominio de tareas: listado con filtros, conteos para los chips,
CRUD, subtareas, comentarios y estadísticas.
"""

import uuid
from datetime import date, datetime, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from nucleo.base_datos.base import Estado
from nucleo.base_datos.modelos import Comentario, Proyecto, Subtarea, Tarea, Usuario
from nucleo.errores import NoEncontrado
from nucleo.esquemas.comun import Pagina
from nucleo.esquemas.tarea import (
    ComentarioCrear,
    ComentarioSalida,
    ConteoEstado,
    EstadisticasSalida,
    SubtareaCrear,
    SubtareaSalida,
    TareaCrear,
    TareaDetalleSalida,
    TareaEditar,
    TareaSalida,
)


def _a_salida(t: Tarea) -> TareaSalida:
    salida = TareaSalida.model_validate(t)
    salida.responsable_nombre = t.responsable.nombre if t.responsable else None
    salida.proyecto_nombre = t.proyecto.nombre if t.proyecto else None
    return salida


def _filtro_estado(consulta, filtro: str | None, hoy: date):
    """Aplica el filtro de los chips usando la lógica de `estado_efectivo`."""
    if not filtro or filtro == "todas":
        return consulta
    no_vencida = or_(Tarea.vence_el.is_(None), Tarea.vence_el >= hoy)
    if filtro == "completada":
        return consulta.where(Tarea.estado == Estado.completada)
    if filtro == "vencida":
        return consulta.where(Tarea.estado != Estado.completada, Tarea.vence_el < hoy)
    if filtro == "pendiente":
        return consulta.where(Tarea.estado == Estado.pendiente, no_vencida)
    if filtro == "en_progreso":
        return consulta.where(Tarea.estado == Estado.en_progreso, no_vencida)
    return consulta


async def listar_tareas(
    sesion: AsyncSession,
    responsable_id: uuid.UUID,
    filtro: str | None = None,
    busqueda: str | None = None,
    pagina: int = 1,
    por_pagina: int = 50,
) -> Pagina[TareaSalida]:
    hoy = date.today()
    base = select(Tarea).where(Tarea.responsable_id == responsable_id)
    base = _filtro_estado(base, filtro, hoy)
    if busqueda:
        base = base.where(Tarea.titulo.ilike(f"%{busqueda}%"))

    total = await sesion.scalar(
        select(func.count()).select_from(base.subquery())
    )

    consulta = (
        base.options(
            selectinload(Tarea.responsable), selectinload(Tarea.proyecto)
        )
        .order_by(Tarea.vence_el.nulls_last(), Tarea.posicion)
        .offset((pagina - 1) * por_pagina)
        .limit(por_pagina)
    )
    filas = (await sesion.execute(consulta)).scalars().all()
    return Pagina(
        items=[_a_salida(t) for t in filas],
        total=total or 0,
        pagina=pagina,
        por_pagina=por_pagina,
    )


async def contar_por_estado(
    sesion: AsyncSession, responsable_id: uuid.UUID
) -> ConteoEstado:
    hoy = date.today()
    filas = (
        await sesion.execute(
            select(Tarea.estado, Tarea.vence_el).where(
                Tarea.responsable_id == responsable_id
            )
        )
    ).all()
    total = pend = prog = comp = venc = 0
    for estado, vence_el in filas:
        total += 1
        if estado == Estado.completada:
            comp += 1
        elif vence_el is not None and vence_el < hoy:
            venc += 1
        elif estado == Estado.pendiente:
            pend += 1
        elif estado == Estado.en_progreso:
            prog += 1
    return ConteoEstado(
        total=total, pendiente=pend, en_progreso=prog, completada=comp, vencida=venc
    )


async def crear_tarea(
    sesion: AsyncSession, datos: TareaCrear, creado_por: uuid.UUID
) -> TareaSalida:
    tarea = Tarea(
        titulo=datos.titulo.strip(),
        descripcion=datos.descripcion,
        prioridad=datos.prioridad,
        vence_el=datos.vence_el,
        proyecto_id=datos.proyecto_id,
        responsable_id=datos.responsable_id or creado_por,
        creado_por=creado_por,
    )
    sesion.add(tarea)
    await sesion.commit()
    return await obtener_detalle(sesion, tarea.id)


async def _cargar_tarea(sesion: AsyncSession, tarea_id: uuid.UUID) -> Tarea:
    consulta = (
        select(Tarea)
        .where(Tarea.id == tarea_id)
        .options(
            selectinload(Tarea.responsable),
            selectinload(Tarea.proyecto),
            selectinload(Tarea.subtareas),
            selectinload(Tarea.comentarios),
        )
    )
    tarea = (await sesion.execute(consulta)).scalar_one_or_none()
    if tarea is None:
        raise NoEncontrado("La tarea no existe.")
    return tarea


async def obtener_detalle(
    sesion: AsyncSession, tarea_id: uuid.UUID
) -> TareaDetalleSalida:
    tarea = await _cargar_tarea(sesion, tarea_id)
    detalle = TareaDetalleSalida.model_validate(tarea)
    detalle.responsable_nombre = tarea.responsable.nombre if tarea.responsable else None
    detalle.proyecto_nombre = tarea.proyecto.nombre if tarea.proyecto else None
    detalle.subtareas = [SubtareaSalida.model_validate(s) for s in tarea.subtareas]
    detalle.comentarios = [ComentarioSalida.model_validate(c) for c in tarea.comentarios]
    return detalle


async def editar_tarea(
    sesion: AsyncSession, tarea_id: uuid.UUID, datos: TareaEditar
) -> TareaDetalleSalida:
    tarea = await _cargar_tarea(sesion, tarea_id)
    cambios = datos.model_dump(exclude_unset=True)
    nuevo_estado = cambios.pop("estado", None)
    for campo, valor in cambios.items():
        setattr(tarea, campo, valor)
    if nuevo_estado is not None:
        _aplicar_estado(tarea, nuevo_estado)
    await sesion.commit()
    return await obtener_detalle(sesion, tarea_id)


def _aplicar_estado(tarea: Tarea, estado: Estado) -> None:
    """Mantiene la coherencia del CHECK `chk_completada`."""
    tarea.estado = estado
    if estado == Estado.completada:
        tarea.completada_en = tarea.completada_en or datetime.now(timezone.utc)
    else:
        tarea.completada_en = None


async def alternar_completada(
    sesion: AsyncSession, tarea_id: uuid.UUID
) -> TareaDetalleSalida:
    tarea = await _cargar_tarea(sesion, tarea_id)
    if tarea.estado == Estado.completada:
        _aplicar_estado(tarea, Estado.pendiente)
    else:
        _aplicar_estado(tarea, Estado.completada)
    await sesion.commit()
    return await obtener_detalle(sesion, tarea_id)


async def eliminar_tarea(sesion: AsyncSession, tarea_id: uuid.UUID) -> None:
    tarea = await _cargar_tarea(sesion, tarea_id)
    await sesion.delete(tarea)
    await sesion.commit()


# ---------- Subtareas ----------
async def agregar_subtarea(
    sesion: AsyncSession, tarea_id: uuid.UUID, datos: SubtareaCrear
) -> SubtareaSalida:
    await _cargar_tarea(sesion, tarea_id)  # valida existencia
    sub = Subtarea(tarea_id=tarea_id, titulo=datos.titulo.strip())
    sesion.add(sub)
    await sesion.commit()
    return SubtareaSalida.model_validate(sub)


async def alternar_subtarea(
    sesion: AsyncSession, subtarea_id: uuid.UUID
) -> SubtareaSalida:
    sub = await sesion.get(Subtarea, subtarea_id)
    if sub is None:
        raise NoEncontrado("La subtarea no existe.")
    sub.hecha = not sub.hecha
    await sesion.commit()
    return SubtareaSalida.model_validate(sub)


# ---------- Comentarios ----------
async def agregar_comentario(
    sesion: AsyncSession,
    tarea_id: uuid.UUID,
    autor_id: uuid.UUID,
    datos: ComentarioCrear,
) -> ComentarioSalida:
    await _cargar_tarea(sesion, tarea_id)
    com = Comentario(tarea_id=tarea_id, autor_id=autor_id, texto=datos.texto.strip())
    sesion.add(com)
    await sesion.commit()
    return ComentarioSalida.model_validate(com)


# ---------- Estadísticas ----------
async def estadisticas(
    sesion: AsyncSession, responsable_id: uuid.UUID, desde: date | None = None
) -> EstadisticasSalida:
    conteo = await contar_por_estado(sesion, responsable_id)

    consulta = select(Tarea.completada_en, Tarea.vence_el).where(
        Tarea.responsable_id == responsable_id,
        Tarea.estado == Estado.completada,
    )
    if desde:
        consulta = consulta.where(Tarea.completada_en >= datetime(desde.year, desde.month, desde.day, tzinfo=timezone.utc))
    completadas = (await sesion.execute(consulta)).all()

    a_tiempo = sum(
        1
        for completada_en, vence_el in completadas
        if vence_el is None or (completada_en and completada_en.date() <= vence_el)
    )
    total_comp = len(completadas)
    cumplimiento = round(100 * a_tiempo / total_comp) if total_comp else None

    return EstadisticasSalida(
        completadas=conteo.completada,
        pendientes=conteo.pendiente,
        vencidas=conteo.vencida,
        en_progreso=conteo.en_progreso,
        cumplimiento_pct=cumplimiento,
    )
