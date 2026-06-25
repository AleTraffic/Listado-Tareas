"""Punto de entrada de la API de TaskMaster (FastAPI).

- Todas las rutas de negocio cuelgan de /api y exigen token Bearer.
- /api/health y /api/ready quedan sin auth para orquestadores.
- Toda respuesta usa el envelope { ok, datos, error }.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.enrutadores import autenticacion, estadisticas, sistema, tareas
from app.manejo_errores import registrar_manejadores
from nucleo.configuracion import obtener_configuracion

config = obtener_configuracion()

app = FastAPI(
    title=config.nombre_app,
    version="0.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.lista_origenes_cors,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registrar_manejadores(app)

app.include_router(sistema.router, prefix="/api")
app.include_router(autenticacion.router, prefix="/api")
app.include_router(tareas.router, prefix="/api")
app.include_router(estadisticas.router, prefix="/api")
