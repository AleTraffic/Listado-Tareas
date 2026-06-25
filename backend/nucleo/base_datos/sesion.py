"""Engine async y fábrica de sesiones de SQLAlchemy 2.0."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from nucleo.configuracion import obtener_configuracion

_config = obtener_configuracion()

engine = create_async_engine(
    _config.database_url,
    echo=_config.debug,
    pool_pre_ping=True,
)

FabricaSesion = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def obtener_sesion() -> AsyncGenerator[AsyncSession, None]:
    """Dependencia de FastAPI: entrega una sesión por request y la cierra."""
    async with FabricaSesion() as sesion:
        yield sesion
