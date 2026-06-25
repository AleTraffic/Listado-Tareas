import { solicitar } from "./cliente";
import type {
  ConteoEstado,
  Estadisticas,
  NuevaTarea,
  Pagina,
  Subtarea,
  Tarea,
  TareaDetalle,
} from "./tipos";

export function listarTareas(params: {
  filtro?: string;
  busqueda?: string;
}): Promise<Pagina<Tarea>> {
  const qs = new URLSearchParams();
  if (params.filtro && params.filtro !== "todas") qs.set("filtro", params.filtro);
  if (params.busqueda) qs.set("busqueda", params.busqueda);
  const cola = qs.toString();
  return solicitar<Pagina<Tarea>>(`/tareas${cola ? `?${cola}` : ""}`);
}

export function obtenerConteos(): Promise<ConteoEstado> {
  return solicitar<ConteoEstado>("/tareas/conteos");
}

export function obtenerTarea(id: string): Promise<TareaDetalle> {
  return solicitar<TareaDetalle>(`/tareas/${id}`);
}

export function crearTarea(datos: NuevaTarea): Promise<TareaDetalle> {
  return solicitar<TareaDetalle>("/tareas", { metodo: "POST", cuerpo: datos });
}

export function completarTarea(id: string): Promise<TareaDetalle> {
  return solicitar<TareaDetalle>(`/tareas/${id}/completar`, { metodo: "POST" });
}

export function eliminarTarea(id: string): Promise<{ eliminada: boolean }> {
  return solicitar<{ eliminada: boolean }>(`/tareas/${id}`, { metodo: "DELETE" });
}

export function alternarSubtarea(id: string): Promise<Subtarea> {
  return solicitar<Subtarea>(`/tareas/subtareas/${id}/alternar`, { metodo: "POST" });
}

export function comentar(id: string, texto: string): Promise<unknown> {
  return solicitar(`/tareas/${id}/comentarios`, { metodo: "POST", cuerpo: { texto } });
}

export function obtenerEstadisticas(): Promise<Estadisticas> {
  return solicitar<Estadisticas>("/estadisticas");
}
