# base-de-datos/

Fuente de verdad del esquema relacional de **TaskMaster** (PostgreSQL 15+).

| Archivo | Para qué sirve |
|---|---|
| `esquema.sql` | DDL completo: extensiones, tipos `enum`, tablas, índices, triggers y la vista `v_tareas`. Documenta el modelo. |
| `init/00_extensiones.sql` | Se ejecuta una sola vez al crear el volumen de Postgres (vía `docker-entrypoint-initdb.d`). Crea las extensiones `citext`, `pgcrypto`, `pg_trgm`. |

## ¿Quién crea las tablas?

**Alembic**, no este SQL directamente. La migración inicial
(`backend/migraciones/versions/0001_esquema_inicial.py`) aplica exactamente el
contenido de `esquema.sql` con `op.execute(...)`. Así el arranque queda:

```
db (sano) → migrate (alembic upgrade head) → api
```

`esquema.sql` se mantiene como referencia legible y como fuente de la migración
inicial. Si cambias el esquema, genera una nueva revisión con
`alembic revision --autogenerate` (ver `backend/migraciones/README.md`).
