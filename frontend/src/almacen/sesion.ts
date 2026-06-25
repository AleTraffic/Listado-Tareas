// Estado global de sesión (Zustand) persistido en localStorage.
// Mantiene sincronizado el token con el cliente HTTP.

import { create } from "zustand";
import { persist } from "zustand/middleware";
import { establecerToken } from "../api/cliente";
import type { Usuario } from "../api/tipos";

interface EstadoSesion {
  token: string | null;
  usuario: Usuario | null;
  ingresar: (token: string, usuario: Usuario) => void;
  salir: () => void;
}

export const useSesion = create<EstadoSesion>()(
  persist(
    (set) => ({
      token: null,
      usuario: null,
      ingresar: (token, usuario) => {
        establecerToken(token);
        set({ token, usuario });
      },
      salir: () => {
        establecerToken(null);
        set({ token: null, usuario: null });
      },
    }),
    {
      name: "taskmaster-sesion",
      onRehydrateStorage: () => (estado) => {
        // Al recargar, reinyecta el token guardado al cliente HTTP.
        if (estado?.token) establecerToken(estado.token);
      },
    },
  ),
);

export const estaAutenticado = (): boolean => Boolean(useSesion.getState().token);
