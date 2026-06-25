// Pantalla 03 · Modal "Nueva tarea". Título obligatorio; crea vía API.

import { useState } from "react";
import { ErrorApi } from "../api/cliente";
import { useCrearTarea } from "../consultas/tareas";
import type { Prioridad } from "../api/tipos";

export function ModalNuevaTarea({ onCerrar }: { onCerrar: () => void }) {
  const crear = useCrearTarea();
  const [titulo, setTitulo] = useState("");
  const [descripcion, setDescripcion] = useState("");
  const [prioridad, setPrioridad] = useState<Prioridad>("alta");
  const [vence, setVence] = useState("");
  const [error, setError] = useState<string | null>(null);

  const guardar = async () => {
    if (!titulo.trim()) return;
    setError(null);
    try {
      await crear.mutateAsync({
        titulo: titulo.trim(),
        descripcion: descripcion || null,
        prioridad,
        vence_el: vence || null,
      });
      onCerrar();
    } catch (err) {
      setError(err instanceof ErrorApi ? err.mensaje : "No se pudo crear la tarea.");
    }
  };

  return (
    <div className="fixed inset-0 z-30 grid place-items-center p-9">
      <div className="absolute inset-0 bg-[rgba(120,40,80,0.18)]" onClick={onCerrar} />
      <div className="relative w-[560px] max-w-full bg-surface border border-borde-fuerte rounded-2xl shadow-xl overflow-hidden">
        <div className="flex items-center justify-between p-[22px_26px_0]">
          <div>
            <div className="text-[11px] uppercase tracking-wide text-magenta mb-1.5">
              Nueva tarea
            </div>
            <h3 className="text-[22px] font-bold tracking-tight">Crea una tarea</h3>
          </div>
          <button
            onClick={onCerrar}
            className="w-[34px] h-[34px] rounded-lg border border-borde text-fg2 grid place-items-center"
          >
            ✕
          </button>
        </div>

        <div className="p-[22px_26px_8px] flex flex-col gap-4">
          {error && (
            <div className="rounded-lg border border-peligro/40 bg-peligro/10 text-peligro px-3.5 py-2.5 text-[13px]">
              {error}
            </div>
          )}
          <label className="block">
            <span className="block text-[11px] uppercase tracking-wide text-fg3 mb-1.5">
              Título de la tarea *
            </span>
            <input
              value={titulo}
              onChange={(e) => setTitulo(e.target.value)}
              placeholder="Revisar propuesta de cliente Aurora"
              className="w-full h-[42px] px-3.5 rounded-lg bg-surface border text-sm outline-none"
              style={{ borderColor: titulo.trim() ? "var(--color-magenta)" : "var(--color-borde-fuerte)" }}
            />
          </label>

          <label className="block">
            <span className="block text-[11px] uppercase tracking-wide text-fg3 mb-1.5">
              Descripción
            </span>
            <textarea
              value={descripcion}
              onChange={(e) => setDescripcion(e.target.value)}
              rows={3}
              placeholder="Añade detalles…"
              className="w-full rounded-lg bg-surface border border-borde-fuerte text-[13.5px] px-3.5 py-2.5 outline-none resize-none"
            />
          </label>

          <div className="grid grid-cols-2 gap-3.5">
            <label className="block">
              <span className="block text-[11px] uppercase tracking-wide text-fg3 mb-1.5">
                Vencimiento
              </span>
              <input
                type="date"
                value={vence}
                onChange={(e) => setVence(e.target.value)}
                className="w-full h-[42px] px-3.5 rounded-lg bg-surface border border-borde-fuerte text-sm outline-none"
              />
            </label>
            <label className="block">
              <span className="block text-[11px] uppercase tracking-wide text-fg3 mb-1.5">
                Prioridad
              </span>
              <select
                value={prioridad}
                onChange={(e) => setPrioridad(e.target.value as Prioridad)}
                className="w-full h-[42px] px-3.5 rounded-lg bg-surface border border-borde-fuerte text-sm outline-none"
              >
                <option value="alta">Alta</option>
                <option value="media">Media</option>
                <option value="baja">Baja</option>
              </select>
            </label>
          </div>
        </div>

        <div className="flex items-center gap-3 p-[18px_26px] border-t border-borde mt-2">
          <span className="text-xs text-fg3 mr-auto">* Campo obligatorio</span>
          <button
            onClick={onCerrar}
            className="h-10 px-[18px] rounded-lg border border-borde-fuerte text-sm font-medium"
          >
            Cancelar
          </button>
          <button
            onClick={guardar}
            disabled={!titulo.trim() || crear.isPending}
            className="h-10 px-[18px] rounded-lg bg-magenta text-white text-sm font-medium disabled:opacity-50"
          >
            {crear.isPending ? "Guardando…" : "Guardar tarea"}
          </button>
        </div>
      </div>
    </div>
  );
}
