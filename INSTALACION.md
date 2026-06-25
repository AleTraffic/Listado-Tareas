# Guía de instalación — TaskMaster

Pasos para dejar el proyecto corriendo desde cero en una compu nueva.
Pensado para **Linux (Pop!_OS / Ubuntu)**. Al final hay notas para macOS/Windows.

Al terminar tendrás:
- **Frontend** (la app web) en http://localhost:5173
- **API** en http://localhost:8000/api
- **Base de datos** PostgreSQL corriendo dentro de Docker
- Usuario de prueba: `maria@empresa.mx` / `TaskMaster123`

---

## 1. Requisitos previos (instalar una sola vez)

Necesitas estas herramientas en la compu. Para comprobar si ya las tienes,
corre cada comando; si te da una versión, ya está instalado.

| Herramienta | Comprobar | Versión mínima |
|---|---|---|
| Git | `git --version` | cualquiera |
| Docker | `docker --version` | 20+ |
| Docker Compose | `docker-compose version` | v2+ |
| Node.js | `node --version` | 20+ |
| pnpm | `pnpm --version` | 8+ |

### Cómo instalar lo que falte (Pop!_OS / Ubuntu)

```bash
# Git
sudo apt update && sudo apt install -y git

# Docker + Docker Compose
sudo apt install -y docker.io docker-compose

# Node.js 20 (vía nvm, recomendado)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
# cierra y reabre la terminal, luego:
nvm install 20

# pnpm
npm install -g pnpm
```

### Paso clave de Docker en Linux (¡no te lo saltes!)

Para usar Docker **sin escribir `sudo` cada vez**, agrega tu usuario al grupo `docker`:

```bash
sudo usermod -aG docker $USER
```

Luego **cierra sesión por completo y vuelve a entrar** (o reinicia la compu).
Esto es obligatorio: el cambio no aplica hasta que reinicias la sesión.

Para confirmar que quedó, abre una terminal y corre `groups` — debe aparecer `docker`.

> Si no quieres cerrar sesión todavía, puedes usar `sudo docker-compose ...` mientras tanto.

---

## 2. Clonar el proyecto

```bash
git clone <URL-DEL-REPOSITORIO> listadoTareas
cd listadoTareas
```

(Pídele a tu compañero la URL del repo, o cópiala desde GitHub/GitLab.)

---

## 3. Configurar las variables de entorno

El proyecto necesita dos archivos `.env`. **No vienen en el repo** (son secretos),
hay que crearlos a partir de los ejemplos.

### 3a. Backend — `infra/.env`

```bash
cp infra/.env.example infra/.env
```

Abre `infra/.env` y rellena:

```
DB_PASSWORD=elige_una_contraseña
JWT_SECRET=pega_aquí_un_secreto_largo
ORIGENES_CORS=http://localhost:5173
```

Para generar un `JWT_SECRET` seguro:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copia el resultado y pégalo en `JWT_SECRET=`.

### 3b. Frontend — `frontend/.env`

```bash
cp frontend/.env.example frontend/.env
```

Por defecto ya viene bien (`VITE_API_URL=http://localhost:8000/api`), no hace
falta tocarlo.

---

## 4. Levantar el backend (base de datos + API)

En una terminal, desde la carpeta `infra/`:

```bash
cd infra
docker-compose up --build
```

Esto levanta 3 servicios en orden automático:
**db** (PostgreSQL) → **migrate** (crea las tablas y siembra datos) → **api**.

La **primera vez tarda varios minutos** (descarga imágenes e instala todo).

Está listo cuando veas:
```
api-1  | INFO:     Uvicorn running on http://0.0.0.0:8000
```

⚠️ **Deja esta terminal abierta.** Mientras esté abierta, el backend sigue vivo.

---

## 5. Levantar el frontend

Abre una **SEGUNDA terminal** (deja la anterior corriendo) y:

```bash
cd listadoTareas/frontend
pnpm install      # solo la primera vez
pnpm dev
```

Está listo cuando veas:
```
➜  Local:   http://localhost:5173/
```

---

## 6. Abrir la app

En el navegador: **http://localhost:5173**

Entra con el usuario de prueba:
- Correo: `maria@empresa.mx`
- Contraseña: `TaskMaster123`

(La documentación de la API está en http://localhost:8000/api/docs)

---

## Uso diario (ya instalado)

Después de la primera vez, arrancar es solo:

```bash
# Terminal 1 — backend
cd listadoTareas/infra && docker-compose up

# Terminal 2 — frontend
cd listadoTareas/frontend && pnpm dev
```

Para apagar: `Ctrl + C` en cada terminal.

---

## Ver la base de datos (opcional)

La base corre dentro de Docker. Para inspeccionarla:

```bash
docker exec -it taskmaster-db-1 psql -U taskmaster -d taskmaster
```

Dentro de PostgreSQL:
```sql
\dt                      -- listar tablas
SELECT * FROM usuarios;  -- ver usuarios
SELECT * FROM tareas;    -- ver tareas
\q                       -- salir
```

Si prefieres interfaz gráfica, instala **DBeaver** y conéctate con:
Host `localhost` · Puerto `5432` · Base `taskmaster` · Usuario `taskmaster` ·
Contraseña: la que pusiste en `DB_PASSWORD`.

---

## Problemas comunes (los que ya nos pasaron)

| Error | Causa | Solución |
|---|---|---|
| `permission denied ... docker.sock` | Tu usuario no está en el grupo `docker` (o no reiniciaste sesión) | Haz el paso de `usermod` (sección 1) y **cierra sesión / reinicia**. Parche temporal: usa `sudo`. |
| `unknown flag: --build` o `docker: 'compose' is not a command` | Tienes el comando con guion, no el plugin | Usa `docker-compose` (con guion), no `docker compose` (con espacio) |
| `vite: not found` | Faltó instalar dependencias | Corre `pnpm install` antes de `pnpm dev` |
| `ERR_PNPM_NO_IMPORTER_MANIFEST_FOUND` | Estás en la carpeta equivocada | El frontend se corre **dentro de** `frontend/`, no en la raíz |
| `jwt_secret Field required` | Falta `JWT_SECRET` en `infra/.env` | Rellena `JWT_SECRET` (sección 3a) |

### Empezar la base desde cero
Si algo quedó a medias en la base de datos:
```bash
cd infra
docker-compose down -v      # borra el volumen de la base
docker-compose up --build
```

---

## Notas para macOS / Windows

- **Docker:** instala **Docker Desktop** (incluye `docker compose` con espacio,
  no con guion — usa `docker compose up --build`).
- **El paso del grupo `docker` (usermod) NO aplica** en macOS/Windows; Docker
  Desktop ya maneja los permisos.
- **Node y pnpm:** instala Node 20 desde https://nodejs.org y luego
  `npm install -g pnpm`.
- El resto de los pasos (3 en adelante) son idénticos.
