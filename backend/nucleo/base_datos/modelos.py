"""Modelos ORM (SQLAlchemy 2.0) que reflejan el esquema de `base-de-datos/`.

Naming físico exacto del SQL (snake_case, tablas en plural). La vista
`v_tareas` y el estado derivado `vencida` NO son columnas: se calculan en la
capa Pydantic (`esquemas/tarea.py`).
"""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import CITEXT, INET, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nucleo.base_datos.base import (
    Base,
    Estado,
    Prioridad,
    RolProyecto,
    RolUsuario,
    TimestampMixin,
    TipoNotificacion,
    estado_enum,
    notif_enum,
    pk,
    prioridad_enum,
    rol_proy_enum,
    rol_usr_enum,
)


# ============================================================
# Identidad y acceso
# ============================================================
class Usuario(Base, TimestampMixin):
    __tablename__ = "usuarios"

    id: Mapped[uuid.UUID] = pk()
    nombre: Mapped[str] = mapped_column(Text)
    correo: Mapped[str] = mapped_column(CITEXT, unique=True)
    hash_contrasena: Mapped[str] = mapped_column(Text)
    avatar_url: Mapped[str | None] = mapped_column(Text)
    rol: Mapped[RolUsuario] = mapped_column(rol_usr_enum, default=RolUsuario.miembro)
    correo_verificado: Mapped[bool] = mapped_column(Boolean, default=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    intentos_fallidos: Mapped[int] = mapped_column(SmallInteger, default=0)
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ultimo_acceso: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    tareas: Mapped[list["Tarea"]] = relationship(
        back_populates="responsable", foreign_keys="Tarea.responsable_id"
    )


class Sesion(Base):
    __tablename__ = "sesiones"

    id: Mapped[uuid.UUID] = pk()
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE")
    )
    token_hash: Mapped[str] = mapped_column(Text)
    recordarme: Mapped[bool] = mapped_column(Boolean, default=False)
    user_agent: Mapped[str | None] = mapped_column(Text)
    ip: Mapped[str | None] = mapped_column(INET)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revocada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class IntentoLogin(Base):
    __tablename__ = "intentos_login"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    correo: Mapped[str] = mapped_column(CITEXT)
    usuario_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL")
    )
    exito: Mapped[bool] = mapped_column(Boolean)
    ip: Mapped[str | None] = mapped_column(INET)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class RestablecimientoContrasena(Base):
    __tablename__ = "restablecimientos_contrasena"

    id: Mapped[uuid.UUID] = pk()
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE")
    )
    token_hash: Mapped[str] = mapped_column(Text)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


# ============================================================
# Dominio de tareas
# ============================================================
class Proyecto(Base, TimestampMixin):
    __tablename__ = "proyectos"

    id: Mapped[uuid.UUID] = pk()
    nombre: Mapped[str] = mapped_column(Text)
    descripcion: Mapped[str | None] = mapped_column(Text)
    color: Mapped[str | None] = mapped_column(Text)
    archivado: Mapped[bool] = mapped_column(Boolean, default=False)
    creado_por: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL")
    )

    tareas: Mapped[list["Tarea"]] = relationship(back_populates="proyecto")


class ProyectoMiembro(Base):
    __tablename__ = "proyecto_miembros"

    proyecto_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("proyectos.id", ondelete="CASCADE"), primary_key=True
    )
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True
    )
    rol: Mapped[RolProyecto] = mapped_column(rol_proy_enum, default=RolProyecto.editor)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Tarea(Base, TimestampMixin):
    __tablename__ = "tareas"
    __table_args__ = (
        CheckConstraint("length(btrim(titulo)) > 0", name="chk_titulo"),
        CheckConstraint(
            "(estado = 'completada' AND completada_en IS NOT NULL) OR "
            "(estado <> 'completada' AND completada_en IS NULL)",
            name="chk_completada",
        ),
    )

    id: Mapped[uuid.UUID] = pk()
    titulo: Mapped[str] = mapped_column(Text)
    descripcion: Mapped[str | None] = mapped_column(Text)
    prioridad: Mapped[Prioridad] = mapped_column(
        prioridad_enum, default=Prioridad.media
    )
    estado: Mapped[Estado] = mapped_column(estado_enum, default=Estado.pendiente)
    vence_el: Mapped[date | None] = mapped_column(Date)
    proyecto_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("proyectos.id", ondelete="SET NULL")
    )
    responsable_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL")
    )
    creado_por: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL")
    )
    completada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    posicion: Mapped[int] = mapped_column(Integer, default=0)

    proyecto: Mapped["Proyecto"] = relationship(back_populates="tareas")
    responsable: Mapped["Usuario"] = relationship(
        back_populates="tareas", foreign_keys=[responsable_id]
    )
    subtareas: Mapped[list["Subtarea"]] = relationship(
        back_populates="tarea", cascade="all, delete-orphan", order_by="Subtarea.posicion"
    )
    comentarios: Mapped[list["Comentario"]] = relationship(
        back_populates="tarea", cascade="all, delete-orphan", order_by="Comentario.creado_en"
    )


class Subtarea(Base):
    __tablename__ = "subtareas"

    id: Mapped[uuid.UUID] = pk()
    tarea_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tareas.id", ondelete="CASCADE")
    )
    titulo: Mapped[str] = mapped_column(Text)
    hecha: Mapped[bool] = mapped_column(Boolean, default=False)
    posicion: Mapped[int] = mapped_column(Integer, default=0)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    tarea: Mapped["Tarea"] = relationship(back_populates="subtareas")


class Comentario(Base):
    __tablename__ = "comentarios"
    __table_args__ = (CheckConstraint("length(btrim(texto)) > 0", name="chk_texto"),)

    id: Mapped[uuid.UUID] = pk()
    tarea_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tareas.id", ondelete="CASCADE")
    )
    autor_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL")
    )
    texto: Mapped[str] = mapped_column(Text)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    editado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    tarea: Mapped["Tarea"] = relationship(back_populates="comentarios")


class Notificacion(Base):
    __tablename__ = "notificaciones"

    id: Mapped[uuid.UUID] = pk()
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE")
    )
    tipo: Mapped[TipoNotificacion] = mapped_column(notif_enum)
    titulo: Mapped[str] = mapped_column(Text)
    cuerpo: Mapped[str | None] = mapped_column(Text)
    tarea_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tareas.id", ondelete="CASCADE")
    )
    leida_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
