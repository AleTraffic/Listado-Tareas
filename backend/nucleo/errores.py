"""Excepciones de dominio. La capa `api/` las traduce al envelope de error
con el código HTTP correcto (ver `api/app/manejo_errores.py`).
"""


class ErrorDominio(Exception):
    codigo = "error"
    http = 400

    def __init__(self, mensaje: str):
        self.mensaje = mensaje
        super().__init__(mensaje)


class CredencialesInvalidas(ErrorDominio):
    codigo = "credenciales_invalidas"
    http = 401


class CuentaBloqueada(ErrorDominio):
    codigo = "cuenta_bloqueada"
    http = 423


class NoAutenticado(ErrorDominio):
    codigo = "no_autenticado"
    http = 401


class NoEncontrado(ErrorDominio):
    codigo = "no_encontrado"
    http = 404


class SinPermiso(ErrorDominio):
    codigo = "sin_permiso"
    http = 403
