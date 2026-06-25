# Migraciones (Alembic)

Alembic gobierna el esquema. La migración inicial `0001_esquema_inicial.py`
aplica `base-de-datos/esquema.sql` (tipos enum, tablas, índices, triggers y la
vista `v_tareas`) con `op.execute`, porque Alembic no autogenera esos objetos.

## Comandos (desde `backend/`, con `DATABASE_URL` definido)

```bash
alembic upgrade head          # aplica todas las migraciones
alembic downgrade base        # revierte todo
alembic revision --autogenerate -m "describe el cambio"   # nueva revisión
alembic current               # revisión aplicada
```

> Tras un `--autogenerate`, **revisa siempre** el script: cambios en `enum`,
> vistas o triggers hay que escribirlos a mano con `op.execute`.

## Siembra de datos demo

```bash
python sembrar.py             # usuario maria@empresa.mx / TaskMaster123 + tareas
```
