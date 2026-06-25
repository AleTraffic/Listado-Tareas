// Envuelve las rutas privadas: si no hay sesión, redirige a /login.

import type { ReactNode } from "react";
import { Navigate } from "react-router";
import { useSesion } from "../almacen/sesion";

export function ProtegerRuta({ children }: { children: ReactNode }) {
  const token = useSesion((s) => s.token);
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}
