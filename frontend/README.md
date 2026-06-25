# frontend/

SPA de TaskMaster · **React 19 · Vite · TypeScript (strict) · React Router v7 ·
TanStack Query · Zustand · Tailwind v4**.

## Arrancar

```bash
cp .env.example .env        # VITE_API_URL=http://localhost:8000/api
npm install
npm run dev                 # http://localhost:5173
```

Requiere la API corriendo (ver `../infra/`). Login demo:
`maria@empresa.mx` / `TaskMaster123`.

## Estructura

```
src/
├── api/           # cliente HTTP (envelope) + funciones por recurso + tipos
├── almacen/       # estado global con Zustand (sesión persistida)
├── consultas/     # hooks de datos con TanStack Query (caché + invalidación)
├── componentes/   # Layout, guard de rutas, etiquetas, modal
├── rutas/         # pantallas: Login, Panel, Detalle, Calendario, Estadísticas
├── estilos.css    # Tailwind v4 + tokens de diseño (@theme)
├── App.tsx        # router (React Router v7)
└── main.tsx       # punto de entrada (QueryClient + Router)
```

## Comandos

```bash
npm run dev         # desarrollo
npm run build       # tsc -b + build de producción
npm run typecheck   # solo verificación de tipos
```

Los tokens de color/tipografía salen de `design-source`; viven en
`src/estilos.css` (`@theme`) y se exponen como utilidades Tailwind
(`bg-magenta`, `text-fg2`, `bg-surface`…).
