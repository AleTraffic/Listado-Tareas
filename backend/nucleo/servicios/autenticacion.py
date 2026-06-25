"""Lógica de autenticación: login por contraseña, bloqueo tras N fallos,
bitácora de intentos y registro de sesión.
"""

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nucleo.base_datos.modelos import IntentoLogin, Sesion, Usuario
from nucleo.configuracion import obtener_configuracion
from nucleo.errores import CredencialesInvalidas, CuentaBloqueada
from nucleo.esquemas.autenticacion import LoginEntrada, TokenSalida
from nucleo.esquemas.usuario import UsuarioSalida
from nucleo.seguridad.contrasenas import hashear_token, verificar_contrasena
from nucleo.seguridad.jwt import crear_token_acceso

_config = obtener_configuracion()


async def _obtener_usuario_activo(sesion: AsyncSession, correo: str) -> Usuario | None:
    resultado = await sesion.execute(
        select(Usuario).where(Usuario.correo == correo, Usuario.activo.is_(True))
    )
    return resultado.scalar_one_or_none()


async def autenticar(
    sesion: AsyncSession,
    datos: LoginEntrada,
    ip: str | None = None,
    user_agent: str | None = None,
) -> TokenSalida:
    """Valida correo+contraseña y entrega un JWT. Aplica bloqueo tras
    `max_intentos_fallidos` fallos en la ventana de bloqueo."""
    ahora = datetime.now(timezone.utc)
    usuario = await _obtener_usuario_activo(sesion, datos.correo)

    # Bitácora del intento (se registra exista o no el usuario).
    def _registrar(exito: bool) -> None:
        sesion.add(
            IntentoLogin(
                correo=datos.correo,
                usuario_id=usuario.id if usuario else None,
                exito=exito,
                ip=ip,
            )
        )

    if usuario is None:
        _registrar(False)
        await sesion.commit()
        raise CredencialesInvalidas("Correo o contraseña incorrectos.")

    if usuario.bloqueado_hasta and usuario.bloqueado_hasta > ahora:
        _registrar(False)
        await sesion.commit()
        raise CuentaBloqueada(
            "Cuenta bloqueada temporalmente por intentos fallidos. "
            "Intenta de nuevo más tarde."
        )

    if not verificar_contrasena(datos.contrasena, usuario.hash_contrasena):
        usuario.intentos_fallidos += 1
        if usuario.intentos_fallidos >= _config.max_intentos_fallidos:
            usuario.bloqueado_hasta = ahora + timedelta(
                minutes=_config.bloqueo_minutos
            )
            usuario.intentos_fallidos = 0
        _registrar(False)
        await sesion.commit()
        raise CredencialesInvalidas("Correo o contraseña incorrectos.")

    # Éxito
    usuario.intentos_fallidos = 0
    usuario.bloqueado_hasta = None
    usuario.ultimo_acceso = ahora
    _registrar(True)

    token = crear_token_acceso(usuario.id, recordarme=datos.recordarme)
    minutos = (
        _config.jwt_minutos_expiracion_recordar
        if datos.recordarme
        else _config.jwt_minutos_expiracion
    )
    sesion.add(
        Sesion(
            usuario_id=usuario.id,
            token_hash=hashear_token(token),
            recordarme=datos.recordarme,
            user_agent=user_agent,
            ip=ip,
            expira_en=ahora + timedelta(minutes=minutos),
        )
    )
    await sesion.commit()

    return TokenSalida(
        token_acceso=token,
        usuario=UsuarioSalida.model_validate(usuario),
    )


async def obtener_usuario(sesion: AsyncSession, usuario_id: uuid.UUID) -> Usuario | None:
    resultado = await sesion.execute(
        select(Usuario).where(Usuario.id == usuario_id, Usuario.activo.is_(True))
    )
    return resultado.scalar_one_or_none()
