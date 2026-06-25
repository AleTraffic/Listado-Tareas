// Hooks de datos con TanStack Query. Centralizan caché e invalidación.

import {
  useMutation,
  useQuery,
  useQueryClient,
  type QueryClient,
} from "@tanstack/react-query";
import * as api from "../api/tareas";
import type { NuevaTarea } from "../api/tipos";

const refrescarTareas = (qc: QueryClient) => {
  void qc.invalidateQueries({ queryKey: ["tareas"] });
  void qc.invalidateQueries({ queryKey: ["conteos"] });
  void qc.invalidateQueries({ queryKey: ["estadisticas"] });
};

export function useTareas(filtro: string, busqueda: string) {
  return useQuery({
    queryKey: ["tareas", filtro, busqueda],
    queryFn: () => api.listarTareas({ filtro, busqueda }),
  });
}

export function useConteos() {
  return useQuery({ queryKey: ["conteos"], queryFn: api.obtenerConteos });
}

export function useTarea(id: string) {
  return useQuery({
    queryKey: ["tarea", id],
    queryFn: () => api.obtenerTarea(id),
    enabled: Boolean(id),
  });
}

export function useEstadisticas() {
  return useQuery({ queryKey: ["estadisticas"], queryFn: api.obtenerEstadisticas });
}

export function useCrearTarea() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (datos: NuevaTarea) => api.crearTarea(datos),
    onSuccess: () => refrescarTareas(qc),
  });
}

export function useCompletar() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.completarTarea(id),
    onSuccess: (tarea) => {
      refrescarTareas(qc);
      void qc.invalidateQueries({ queryKey: ["tarea", tarea.id] });
    },
  });
}

export function useEliminar() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.eliminarTarea(id),
    onSuccess: () => refrescarTareas(qc),
  });
}

export function useAlternarSubtarea(tareaId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (subtareaId: string) => api.alternarSubtarea(subtareaId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["tarea", tareaId] }),
  });
}

export function useComentar(tareaId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (texto: string) => api.comentar(tareaId, texto),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["tarea", tareaId] }),
  });
}
