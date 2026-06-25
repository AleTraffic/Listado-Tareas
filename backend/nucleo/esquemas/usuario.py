"""Esquemas Pydantic de usuario. `hash_contrasena` nunca se serializa."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from nucleo.base_datos.base import RolUsuario


class UsuarioCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=120)
    correo: EmailStr
    contrasena: str = Field(min_length=8, max_length=128)


class UsuarioSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre: str
    correo: EmailStr
    avatar_url: str | None = None
    rol: RolUsuario
    creado_en: datetime

    @property
    def iniciales(self) -> str:
        partes = [p for p in self.nombre.split() if p]
        return "".join(p[0] for p in partes[:2]).upper() or "?"
