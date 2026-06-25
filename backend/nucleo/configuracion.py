"""Configuración de la aplicación leída del entorno (12-factor).

Usa pydantic-settings: las variables se toman de variables de entorno o de un
archivo `.env`. Nunca se ponen secretos por defecto en código.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Identidad de la app ---
    nombre_app: str = "TaskMaster API"
    entorno: str = "desarrollo"  # desarrollo | produccion
    debug: bool = False

    # --- Base de datos (async, asyncpg) ---
    # Ej: postgresql+asyncpg://taskmaster:clave@db:5432/taskmaster
    database_url: str

    # --- JWT ---
    jwt_secret: str
    jwt_algoritmo: str = "HS256"
    jwt_minutos_expiracion: int = 60          # token normal
    jwt_minutos_expiracion_recordar: int = 60 * 24 * 30  # "Recordarme" (30 días)

    # --- Seguridad de login ---
    max_intentos_fallidos: int = 5
    bloqueo_minutos: int = 15

    # --- CORS (orígenes del frontend separados por coma) ---
    origenes_cors: str = "http://localhost:5173"

    @property
    def lista_origenes_cors(self) -> list[str]:
        return [o.strip() for o in self.origenes_cors.split(",") if o.strip()]


@lru_cache
def obtener_configuracion() -> Configuracion:
    """Singleton cacheado de la configuración."""
    return Configuracion()  # type: ignore[call-arg]
