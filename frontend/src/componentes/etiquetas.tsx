// Helpers de presentación: etiquetas de prioridad/estado y formato de fechas.
// Reproducen los PriorityTag / StatusTag del diseño.

import type { EstadoEfectivo, Prioridad } from "../api/tipos";

export function etiquetaPrioridad(p: Prioridad): { texto: string; clase: string } {
  const mapa: Record<Prioridad, { texto: string; clase: string }> = {
    alta: { texto: "Alta", clase: "text-magenta border-magenta/40" },
    media: { texto: "Media", clase: "text-fg2 border-borde-fuerte" },
    baja: { texto: "Baja", clase: "text-fg3 border-borde-fuerte" },
  };
  return mapa[p];
}

export function etiquetaEstado(
  e: EstadoEfectivo,
): { texto: string; clase: string; punto: boolean } {
  const mapa: Record<EstadoEfectivo, { texto: string; clase: string; punto: boolean }> = {
    pendiente: { texto: "Pendiente", clase: "text-aviso border-aviso/40", punto: true },
    en_progreso: { texto: "En progreso", clase: "text-info border-info/40", punto: true },
    completada: { texto: "Completada", clase: "text-rose border-rose/50", punto: true },
    vencida: { texto: "Vencida", clase: "text-peligro border-peligro/50", punto: false },
  };
  return mapa[e];
}

export function colorEstado(e: EstadoEfectivo): string {
  return {
    pendiente: "var(--color-aviso)",
    en_progreso: "var(--color-info)",
    completada: "var(--color-rose)",
    vencida: "var(--color-peligro)",
  }[e];
}

export function formatoVence(fecha: string | null): string {
  if (!fecha) return "—";
  const d = new Date(`${fecha}T00:00:00`);
  const hoy = new Date();
  hoy.setHours(0, 0, 0, 0);
  if (d.getTime() === hoy.getTime()) return "Hoy";
  return d.toLocaleDateString("es-MX", { day: "2-digit", month: "short" });
}

export function iniciales(nombre: string | null): string {
  if (!nombre) return "?";
  const partes = nombre.split(" ").filter(Boolean);
  return (partes.slice(0, 2).map((p) => p[0]).join("") || "?").toUpperCase();
}
