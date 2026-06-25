"""Esquemas de tareas, subtareas, comentarios y estadísticas.

`estado_efectivo` (incluye el derivado `vencida`) se calcula aquí, no se
almacena. Reproduce la lógica de la vista `v_tareas`.
"""

import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from nucleo.base_datos.base import Estado, Prioridad


# ---------- Subtareas ----------
class SubtareaCrear(BaseModel):
    titulo: str = Field(min_length=1, max_length=200)


class SubtareaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    titulo: str
    hecha: bool
    posicion: int


# ---------- Comentarios ----------
class ComentarioCrear(BaseModel):
    texto: str = Field(min_length=1, max_length=2000)


class ComentarioSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    texto: str
    autor_id: uuid.UUID | None
    creado_en: datetime
    editado_en: datetime | None = None


# ---------- Tareas ----------
class TareaCrear(BaseModel):
    titulo: str = Field(min_length=1, max_length=200)  # obligatorio (modal 03)
    descripcion: str | None = None
    prioridad: Prioridad = Prioridad.media
    vence_el: date | None = None
    proyecto_id: uuid.UUID | None = None
    responsable_id: uuid.UUID | None = None

    @field_validator("vence_el")
    @classmethod
    def no_fecha_pasada(cls, v: date | None) -> date | None:
        if v and v < date.today():
            raise ValueError("El vencimiento no puede ser una fecha pasada")
        return v


class TareaEditar(BaseModel):
    titulo: str | None = Field(default=None, min_length=1, max_length=200)
    descripcion: str | None = None
    prioridad: Prioridad | None = None
    estado: Estado | None = None
    vence_el: date | None = None
    proyecto_id: uuid.UUID | None = None
    responsable_id: uuid.UUID | None = None


class TareaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    titulo: str
    descripcion: str | None = None
    prioridad: Prioridad
    estado: Estado
    vence_el: date | None = None
    proyecto_id: uuid.UUID | None = None
    responsable_id: uuid.UUID | None = None
    completada_en: datetime | None = None
    creado_en: datetime

    # Nombres desnormalizados para la lista del panel (los rellena el servicio).
    proyecto_nombre: str | None = None
    responsable_nombre: str | None = None

    @computed_field
    @property
    def estado_efectivo(self) -> str:
        """Estado mostrado en el `StatusTag` del frontend (incluye 'vencida')."""
        if self.estado == Estado.completada:
            return "completada"
        if self.vence_el and self.vence_el < date.today():
            return "vencida"
        return self.estado.value


class TareaDetalleSalida(TareaSalida):
    subtareas: list[SubtareaSalida] = []
    comentarios: list[ComentarioSalida] = []


# ---------- Estadísticas ----------
class EstadisticasSalida(BaseModel):
    completadas: int
    pendientes: int
    vencidas: int
    en_progreso: int
    cumplimiento_pct: int | None = None


class ConteoEstado(BaseModel):
    """Conteo por estado efectivo para los chips de filtro del panel."""

    total: int
    pendiente: int
    en_progreso: int
    completada: int
    vencida: int
