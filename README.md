# TaskMaster

Gestor de tareas de equipo. Monorepo con el frontend, la API, el núcleo de
dominio, la base de datos y la orquestación, **organizado por capas y en
español**.

## Estructura del proyecto

```
listadoTareas/
├── frontend/        # SPA · React 19 · Vite · TS · React Router v7 · TanStack Query · Zustand · Tailwind v4
├── api/             # Capa HTTP · FastAPI: enrutadores, dependencias, manejo de errores
├── backend/         # Núcleo Python · modelos, esquemas, seguridad y servicios (lo que invoca la api)
├── base-de-datos/   # Esquema PostgreSQL (DDL) + init de extensiones
├── infra/           # "Composer": Docker Compose, Dockerfile y variables de entorno
└── design-source/   # Fuente de diseño (HTML de referencia, tokens)
```

> **api/ vs backend/** — `api/` expone los endpoints HTTP (FastAPI); `backend/`
> es el paquete instalable `taskmaster-nucleo` con la lógica, los modelos ORM y
> los esquemas. La API depende del núcleo, no al revés.

## Stack

| Capa | Tecnología |
|---|---|
| Frontend | React 19 · Vite · TypeScript strict · React Router v7 · TanStack Query · Zustand · Tailwind v4 |
| API | FastAPI · Uvicorn |
| Núcleo | SQLAlchemy 2.0 (async, asyncpg) · Pydantic v2 · python-jose (JWT) · passlib (argon2) |
| Base de datos | PostgreSQL 16 · Alembic |
| Orquestación | Docker Compose |

## Arranque rápido

### 1) Backend + base de datos (Docker)

```bash
cd infra
cp .env.example .env        # define DB_PASSWORD y JWT_SECRET
docker compose up --build
```

Esto levanta `db → migrate (alembic + siembra) → api`.
- API:     http://localhost:8000/api
- Swagger: http://localhost:8000/api/docs
- Login demo: `maria@empresa.mx` / `TaskMaster123`

### 2) Frontend (desarrollo)

```bash
cd frontend
cp .env.example .env        # VITE_API_URL=http://localhost:8000/api
npm install
npm run dev                 # http://localhost:5173
```

## Contrato de la API

Toda respuesta usa el **envelope estándar**:

```jsonc
// éxito
{ "ok": true,  "datos": { /* ... */ }, "error": null }
// error
{ "ok": false, "datos": null, "error": { "codigo": "...", "mensaje": "..." } }
```

Toda ruta de negocio exige `Authorization: Bearer <token>`. Públicas:
`/api/auth/login`, `/api/health`, `/api/ready`.

### Endpoints principales

| Método | Ruta | Pantalla |
|---|---|---|
| POST | `/api/auth/login` | 01 Login |
| GET | `/api/auth/yo` | sesión actual |
| GET | `/api/tareas?filtro=&busqueda=` | 02 Panel (lista) |
| GET | `/api/tareas/conteos` | 02 Panel (chips) |
| POST | `/api/tareas` | 03 Modal (crear) |
| GET | `/api/tareas/{id}` | 04 Detalle |
| PATCH | `/api/tareas/{id}` | editar |
| POST | `/api/tareas/{id}/completar` | completar / reabrir |
| DELETE | `/api/tareas/{id}` | eliminar |
| POST | `/api/tareas/{id}/subtareas` · `/api/tareas/subtareas/{id}/alternar` | subtareas |
| POST | `/api/tareas/{id}/comentarios` | comentarios |
| GET | `/api/estadisticas` | 06 Estadísticas |

## Desarrollo del backend sin Docker

```bash
cd backend && pip install -e . && cd ../api && pip install -e .
export DATABASE_URL=postgresql+asyncpg://taskmaster:clave@localhost:5432/taskmaster
export JWT_SECRET=$(python -c "import secrets;print(secrets.token_urlsafe(48))")
cd ../backend && alembic upgrade head && python sembrar.py
cd ../api && uvicorn app.main:app --reload
```

## Estado

- ✅ Esquema PostgreSQL completo (identidad, tareas, subtareas, comentarios, notificaciones, vista `v_tareas`).
- ✅ API: auth JWT con bloqueo por intentos, CRUD de tareas, filtros/conteos, subtareas, comentarios, estadísticas, probes `/health` y `/ready`.
- ✅ Frontend: 6 pantallas (Login, Panel, Detalle, Calendario, Estadísticas, Modal) cableadas a la API.
- ⏭️ Pendiente opcional: notificaciones, proyectos/equipos en UI, restablecimiento de contraseña, tests.
