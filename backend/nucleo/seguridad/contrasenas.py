"""Hashing de contraseñas y tokens con argon2id (vía passlib).

Nunca se almacena texto plano: solo el hash. El mismo mecanismo cubre los
`token_hash` de sesiones y restablecimientos.
"""

import hashlib

from passlib.context import CryptContext

_contexto = CryptContext(schemes=["argon2"], deprecated="auto")


def hashear_contrasena(contrasena: str) -> str:
    return _contexto.hash(contrasena)


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    try:
        return _contexto.verify(contrasena, hash_guardado)
    except ValueError:
        return False


def hashear_token(token: str) -> str:
    """Hash determinista (SHA-256) para buscar tokens de sesión por igualdad.

    A diferencia de las contraseñas, los tokens de refresh deben localizarse en
    la base por su hash, por lo que se usa un digest determinista, no argon2.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
