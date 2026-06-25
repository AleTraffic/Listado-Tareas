// Definición de rutas (React Router v7, data router).

import { createBrowserRouter, Navigate, RouterProvider } from "react-router";
import { Layout } from "./componentes/Layout";
import { ProtegerRuta } from "./componentes/ProtegerRuta";
import { Login } from "./rutas/Login";
import { Panel } from "./rutas/Panel";
import { Detalle } from "./rutas/Detalle";
import { Calendario } from "./rutas/Calendario";
import { Estadisticas } from "./rutas/Estadisticas";

const router = createBrowserRouter([
  { path: "/", element: <Navigate to="/app" replace /> },
  { path: "/login", element: <Login /> },
  {
    path: "/app",
    element: (
      <ProtegerRuta>
        <Layout />
      </ProtegerRuta>
    ),
    children: [
      { index: true, element: <Panel /> },
      { path: "tarea/:id", element: <Detalle /> },
      { path: "calendario", element: <Calendario /> },
      { path: "estadisticas", element: <Estadisticas /> },
    ],
  },
  { path: "*", element: <Navigate to="/app" replace /> },
]);

export function App() {
  return <RouterProvider router={router} />;
}
