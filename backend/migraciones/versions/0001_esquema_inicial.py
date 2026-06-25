"""Esquema inicial de TaskMaster.

Aplica el DDL de `base-de-datos/esquema.sql` (tipos enum, tablas, índices,
triggers y la vista `v_tareas`) que Alembic no puede autogenerar. Mantener este
archivo y `esquema.sql` como una sola fuente: la migración lee ese SQL.

Revision ID: 0001
Revises:
Create Date: 2026-06-25
"""

from pathlib import Path

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def _leer_esquema() -> str:
    # parents[3] == raíz del repo en local y /app dentro del contenedor.
    candidatos = [
        Path(__file__).resolve().parents[3] / "base-de-datos" / "esquema.sql",
        Path("/app/base-de-datos/esquema.sql"),
    ]
    for ruta in candidatos:
        if ruta.exists():
            return ruta.read_text(encoding="utf-8")
    raise FileNotFoundError(
        "No se encontró base-de-datos/esquema.sql para la migración inicial."
    )


def _dividir_sentencias(sql: str) -> list[str]:
    """Divide el SQL en sentencias individuales.

    El driver asyncpg no acepta varios comandos en una sola ejecución, así que
    separamos por ';' al nivel superior, respetando los literales con comillas
    simples y los cuerpos con dollar-quoting ($$...$$ o $tag$...$tag$) que sí
    contienen ';' internos (p. ej. la función set_actualizado_en).
    """
    sentencias: list[str] = []
    buffer: list[str] = []
    i = 0
    n = len(sql)
    en_comilla = False  # dentro de '...'
    etiqueta_dolar: str | None = None  # tag activo de dollar-quoting, sin los '$'

    while i < n:
        ch = sql[i]

        if etiqueta_dolar is not None:
            cierre = f"${etiqueta_dolar}$"
            if sql.startswith(cierre, i):
                buffer.append(cierre)
                i += len(cierre)
                etiqueta_dolar = None
                continue
            buffer.append(ch)
            i += 1
            continue

        if en_comilla:
            buffer.append(ch)
            if ch == "'":
                en_comilla = False
            i += 1
            continue

        # Comentario de línea: lo conservamos pero sin que afecte el corte.
        if ch == "-" and sql.startswith("--", i):
            fin = sql.find("\n", i)
            if fin == -1:
                fin = n
            buffer.append(sql[i:fin])
            i = fin
            continue

        if ch == "'":
            en_comilla = True
            buffer.append(ch)
            i += 1
            continue

        if ch == "$":
            cierre_tag = sql.find("$", i + 1)
            if cierre_tag != -1:
                posible = sql[i + 1 : cierre_tag]
                if posible == "" or posible.isidentifier():
                    etiqueta_dolar = posible
                    buffer.append(sql[i : cierre_tag + 1])
                    i = cierre_tag + 1
                    continue

        if ch == ";":
            sentencia = "".join(buffer).strip()
            if sentencia:
                sentencias.append(sentencia)
            buffer = []
            i += 1
            continue

        buffer.append(ch)
        i += 1

    resto = "".join(buffer).strip()
    if resto:
        sentencias.append(resto)
    return sentencias


def upgrade() -> None:
    for sentencia in _dividir_sentencias(_leer_esquema()):
        op.execute(sentencia)


def downgrade() -> None:
    op.execute(
        """
        DROP VIEW IF EXISTS v_tareas;
        DROP TABLE IF EXISTS notificaciones;
        DROP TABLE IF EXISTS comentarios;
        DROP TABLE IF EXISTS subtareas;
        DROP TABLE IF EXISTS tareas;
        DROP TABLE IF EXISTS proyecto_miembros;
        DROP TABLE IF EXISTS proyectos;
        DROP TABLE IF EXISTS restablecimientos_contrasena;
        DROP TABLE IF EXISTS intentos_login;
        DROP TABLE IF EXISTS sesiones;
        DROP TABLE IF EXISTS usuarios;
        DROP FUNCTION IF EXISTS set_actualizado_en();
        DROP TYPE IF EXISTS tipo_notificacion;
        DROP TYPE IF EXISTS rol_proyecto;
        DROP TYPE IF EXISTS rol_usuario;
        DROP TYPE IF EXISTS estado_tarea;
        DROP TYPE IF EXISTS prioridad_tarea;
        """
    )
