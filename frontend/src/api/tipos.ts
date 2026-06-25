// Tipos que reflejan el contrato de la API (envelope { ok, datos, error }).

export type Prioridad = "alta" | "media" | "baja";
export type Estado = "pendiente" | "en_progreso" | "completada";
export type EstadoEfectivo = Estado | "vencida";

export interface DetalleError {
  codigo: string;
  mensaje: string;
}

export interface Respuesta<T> {
  ok: boolean;
  datos: T | null;
  error: DetalleError | null;
}

export interface Pagina<T> {
  items: T[];
  total: number;
  pagina: number;
  por_pagina: number;
}

export interface Usuario {
  id: string;
  nombre: string;
  correo: string;
  avatar_url: string | null;
  rol: "admin" | "miembro";
  creado_en: string;
}

export interface TokenSalida {
  token_acceso: string;
  tipo: string;
  usuario: Usuario;
}

export interface Tarea {
  id: string;
  titulo: string;
  descripcion: string | null;
  prioridad: Prioridad;
  estado: Estado;
  vence_el: string | null;
  proyecto_id: string | null;
  responsable_id: string | null;
  completada_en: string | null;
  creado_en: string;
  proyecto_nombre: string | null;
  responsable_nombre: string | null;
  estado_efectivo: EstadoEfectivo;
}

export interface Subtarea {
  id: string;
  titulo: string;
  hecha: boolean;
  posicion: number;
}

export interface Comentario {
  id: string;
  texto: string;
  autor_id: string | null;
  creado_en: string;
  editado_en: string | null;
}

export interface TareaDetalle extends Tarea {
  subtareas: Subtarea[];
  comentarios: Comentario[];
}

export interface ConteoEstado {
  total: number;
  pendiente: number;
  en_progreso: number;
  completada: number;
  vencida: number;
}

export interface Estadisticas {
  completadas: number;
  pendientes: number;
  vencidas: number;
  en_progreso: number;
  cumplimiento_pct: number | null;
}

export interface NuevaTarea {
  titulo: string;
  descripcion?: string | null;
  prioridad?: Prioridad;
  vence_el?: string | null;
}
