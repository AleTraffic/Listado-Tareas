"""Siembra datos de demo para poder entrar de inmediato.

Crea (si no existen) un usuario y unas tareas. Idempotente.
Uso:  python sembrar.py   (con DATABASE_URL definido)

Credenciales demo:
    correo:     maria@empresa.mx
    contraseña: TaskMaster123
"""

import asyncio
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select

from nucleo.base_datos.base import Estado, Prioridad
from nucleo.base_datos.modelos import Proyecto, Tarea, Usuario
from nucleo.base_datos.sesion import FabricaSesion
from nucleo.seguridad.contrasenas import hashear_contrasena

CORREO = "maria@empresa.mx"
CONTRASENA = "TaskMaster123"


async def sembrar() -> None:
    async with FabricaSesion() as sesion:
        existe = await sesion.scalar(select(Usuario).where(Usuario.correo == CORREO))
        if existe:
            print(f"El usuario {CORREO} ya existe; nada que sembrar.")
            return

        usuario = Usuario(
            nombre="María Robles",
            correo=CORREO,
            hash_contrasena=hashear_contrasena(CONTRASENA),
            correo_verificado=True,
        )
        sesion.add(usuario)
        await sesion.flush()

        proyecto = Proyecto(nombre="Ventas Q3", color="magenta", creado_por=usuario.id)
        sesion.add(proyecto)
        await sesion.flush()

        hoy = date.today()
        ahora = datetime.now(timezone.utc)
        tareas = [
            Tarea(titulo="Revisar propuesta de cliente Aurora", prioridad=Prioridad.alta,
                  estado=Estado.pendiente, vence_el=hoy,
                  proyecto_id=proyecto.id, responsable_id=usuario.id, creado_por=usuario.id),
            Tarea(titulo="Diseñar pantalla de onboarding", prioridad=Prioridad.media,
                  estado=Estado.en_progreso, vence_el=hoy + timedelta(days=4),
                  proyecto_id=proyecto.id, responsable_id=usuario.id, creado_por=usuario.id),
            Tarea(titulo="Enviar reporte semanal", prioridad=Prioridad.baja,
                  estado=Estado.completada, vence_el=hoy - timedelta(days=2),
                  completada_en=ahora - timedelta(days=2),
                  proyecto_id=proyecto.id, responsable_id=usuario.id, creado_por=usuario.id),
            Tarea(titulo="Preparar demo para inversionistas", prioridad=Prioridad.alta,
                  estado=Estado.pendiente, vence_el=hoy - timedelta(days=4),
                  proyecto_id=proyecto.id, responsable_id=usuario.id, creado_por=usuario.id),
        ]
        sesion.add_all(tareas)
        await sesion.commit()
        print(f"Sembrado: usuario {CORREO} (contraseña: {CONTRASENA}) + {len(tareas)} tareas.")


if __name__ == "__main__":
    asyncio.run(sembrar())
