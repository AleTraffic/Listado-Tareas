"""Declarative Base, mixins, enums (espejo de los TYPE de Postgres) y helpers.

Los `enum` de Postgres se reutilizan vía `enum.Enum` de Python con
`create_type=False`: Alembic gobierna su creación (no el ORM al emitir DDL).
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum as PgEnum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base declarativa común de todos los modelos ORM."""


class TimestampMixin:
    """Columnas `creado_en` / `actualizado_en` para entidades mutables."""

    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


# ---------- Enums (mismos valores que los TYPE de Postgres) ----------
class Prioridad(str, enum.Enum):
    alta = "alta"
    media = "media"
    baja = "baja"


class Estado(str, enum.Enum):
    pendiente = "pendiente"
    en_progreso = "en_progreso"
    completada = "completada"


class RolUsuario(str, enum.Enum):
    admin = "admin"
    miembro = "miembro"


class RolProyecto(str, enum.Enum):
    propietario = "propietario"
    editor = "editor"
    lector = "lector"


class TipoNotificacion(str, enum.Enum):
    tarea_asignada = "tarea_asignada"
    comentario_nuevo = "comentario_nuevo"
    vencimiento_proximo = "vencimiento_proximo"
    tarea_vencida = "tarea_vencida"
    tarea_completada = "tarea_completada"


# Se enlazan a los TYPE ya existentes en la base (create_type=False).
prioridad_enum = PgEnum(Prioridad, name="prioridad_tarea", create_type=False)
estado_enum = PgEnum(Estado, name="estado_tarea", create_type=False)
rol_usr_enum = PgEnum(RolUsuario, name="rol_usuario", create_type=False)
rol_proy_enum = PgEnum(RolProyecto, name="rol_proyecto", create_type=False)
notif_enum = PgEnum(TipoNotificacion, name="tipo_notificacion", create_type=False)


def pk() -> Mapped[uuid.UUID]:
    """Clave primaria UUID generada por la base (`gen_random_uuid()`)."""
    return mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
