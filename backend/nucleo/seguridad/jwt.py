"""Emisión y verificación de JSON Web Tokens (acceso a la API)."""

import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from nucleo.configuracion import obtener_configuracion

_config = obtener_configuracion()


def crear_token_acceso(usuario_id: uuid.UUID, recordarme: bool = False) -> str:
    """Genera un JWT firmado cuyo `sub` es el id del usuario."""
    minutos = (
        _config.jwt_minutos_expiracion_recordar
        if recordarme
        else _config.jwt_minutos_expiracion
    )
    ahora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario_id),
        "iat": ahora,
        "exp": ahora + timedelta(minutes=minutos),
    }
    return jwt.encode(payload, _config.jwt_secret, algorithm=_config.jwt_algoritmo)


def decodificar_token(token: str) -> uuid.UUID | None:
    """Devuelve el id del usuario si el token es válido; si no, None."""
    try:
        payload = jwt.decode(
            token, _config.jwt_secret, algorithms=[_config.jwt_algoritmo]
        )
        sub = payload.get("sub")
        return uuid.UUID(sub) if sub else None
    except (JWTError, ValueError):
        return None
