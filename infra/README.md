# infra/ — Orquestación (Docker Compose)

Esto es lo que el prompt llamó "composer": la capa que **compone** los servicios.

## Servicios

| Servicio | Rol |
|---|---|
| `db` | PostgreSQL 16. Crea las extensiones (`citext`, `pgcrypto`, `pg_trgm`) al inicializar el volumen. |
| `migrate` | Job de un solo disparo: `alembic upgrade head` + siembra demo. Corre cuando `db` está sano. |
| `api` | FastAPI (Uvicorn) en `:8000`. Arranca tras `migrate`. |

El frontend se corre aparte en desarrollo (`cd frontend && npm run dev`),
apuntando a `http://localhost:8000`.

## Arrancar

```bash
cp .env.example .env       # define DB_PASSWORD y JWT_SECRET
docker compose up --build
```

- API:        http://localhost:8000/api
- Swagger:    http://localhost:8000/api/docs
- Liveness:   http://localhost:8000/api/health
- Readiness:  http://localhost:8000/api/ready

Login demo: `maria@empresa.mx` / `TaskMaster123`.

## Parar / limpiar

```bash
docker compose down          # detiene contenedores
docker compose down -v       # + borra el volumen de datos (empieza de cero)
```
