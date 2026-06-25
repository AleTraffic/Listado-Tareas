"""Contratos de autenticación (login por contraseña → JWT)."""

from pydantic import BaseModel, EmailStr, Field

from nucleo.esquemas.usuario import UsuarioSalida


class LoginEntrada(BaseModel):
    correo: EmailStr
    contrasena: str = Field(min_length=1)
    recordarme: bool = False


class TokenSalida(BaseModel):
    token_acceso: str
    tipo: str = "bearer"
    usuario: UsuarioSalida
