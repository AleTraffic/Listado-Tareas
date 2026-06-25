// Pantalla 04 · Detalle de tarea: subtareas, comentarios y acciones.

import { useState } from "react";
import { useNavigate, useParams } from "react-router";
import {
  useAlternarSubtarea,
  useComentar,
  useCompletar,
  useEliminar,
  useTarea,
} from "../consultas/tareas";
import { colorEstado, etiquetaEstado, etiquetaPrioridad, formatoVence } from "../componentes/etiquetas";

export function Detalle() {
  const { id = "" } = useParams();
  const navegar = useNavigate();
  const { data: t, isLoading } = useTarea(id);
  const completar = useCompletar();
  const eliminar = useEliminar();
  const alternarSub = useAlternarSubtarea(id);
  const comentar = useComentar(id);
  const [comentario, setComentario] = useState("");

  if (isLoading) return <p className="p-8 text-fg3">Cargando…</p>;
  if (!t) return <p className="p-8 text-fg3">Tarea no encontrada.</p>;

  const hecha = t.estado === "completada";
  const est = etiquetaEstado(t.estado_efectivo);
  const prio = etiquetaPrioridad(t.prioridad);
  const subHechas = t.subtareas.filter((s) => s.hecha).length;

  const borrar = async () => {
    await eliminar.mutateAsync(t.id);
    navegar("/app");
  };

  const enviarComentario = async () => {
    if (!comentario.trim()) return;
    await comentar.mutateAsync(comentario.trim());
    setComentario("");
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[1.6fr_1fr] h-full overflow-hidden">
      {/* Columna principal */}
      <div className="p-[28px_30px] border-r border-borde overflow-auto">
        <div className="flex items-center gap-2.5 mb-4 text-xs text-fg3">
          <button onClick={() => navegar("/app")} className="hover:text-fg1">
            Panel
          </button>
          <span>›</span>
          <span className="text-fg2">Tarea</span>
          <span className={`ml-auto inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-[11px] font-medium ${est.clase}`}>
            {est.punto && (
              <span className="w-1.5 h-1.5 rounded-full" style={{ background: colorEstado(t.estado_efectivo) }} />
            )}
            {est.texto}
          </span>
        </div>

        <h2
          className="text-[26px] font-bold tracking-tight leading-tight mb-2"
          style={{ textDecoration: hecha ? "line-through" : "none" }}
        >
          {t.titulo}
        </h2>
        <div className="flex gap-2 mb-6">
          <span className={`px-2.5 py-1 rounded-full border text-[11px] font-medium ${prio.clase}`}>
            Prioridad {prio.texto.toLowerCase()}
          </span>
          <span className="px-2.5 py-1 rounded-full border border-borde-fuerte text-[11px] font-medium text-fg2">
            {t.proyecto_nombre ?? "Sin proyecto"}
          </span>
        </div>

        <div className="text-[11px] uppercase tracking-wide text-fg3 mb-2">Descripción</div>
        <p className="text-[15px] leading-relaxed text-fg2 mb-6">
          {t.descripcion || "Sin descripción."}
        </p>

        <div className="text-[11px] uppercase tracking-wide text-fg3 mb-3">
          Subtareas · {subHechas} de {t.subtareas.length}
        </div>
        <div className="flex flex-col gap-2 mb-6">
          {t.subtareas.length === 0 && <span className="text-[13px] text-fg3">Sin subtareas.</span>}
          {t.subtareas.map((s) => (
            <button
              key={s.id}
              onClick={() => alternarSub.mutate(s.id)}
              className="flex items-center gap-3 text-sm text-left"
            >
              <span
                className="w-5 h-5 shrink-0 rounded-md grid place-items-center border-[1.5px] text-white"
                style={{
                  background: s.hecha ? "var(--color-rose)" : "transparent",
                  borderColor: s.hecha ? "var(--color-rose)" : "var(--color-borde-fuerte)",
                }}
              >
                {s.hecha ? "✓" : ""}
              </span>
              <span style={{ color: s.hecha ? "var(--color-fg3)" : "var(--color-fg1)", textDecoration: s.hecha ? "line-through" : "none" }}>
                {s.titulo}
              </span>
            </button>
          ))}
        </div>

        <div className="text-[11px] uppercase tracking-wide text-fg3 mb-3">Comentarios</div>
        <div className="flex flex-col gap-3 mb-4">
          {t.comentarios.map((c) => (
            <div key={c.id} className="bg-canvas border border-borde rounded-[10px] px-3.5 py-2.5 text-[13.5px] text-fg2">
              {c.texto}
            </div>
          ))}
        </div>
        <div className="flex gap-2">
          <input
            value={comentario}
            onChange={(e) => setComentario(e.target.value)}
            placeholder="Escribe un comentario…"
            className="flex-1 h-10 px-3.5 rounded-lg bg-surface border border-borde-fuerte text-sm outline-none focus:border-magenta"
          />
          <button onClick={enviarComentario} className="h-10 px-4 rounded-lg bg-surface-2 text-fg1 text-sm font-medium">
            Enviar
          </button>
        </div>
      </div>

      {/* Columna lateral */}
      <div className="p-[28px_24px] bg-surface-2 flex flex-col gap-6">
        <button
          onClick={() => completar.mutate(t.id)}
          className="w-full h-[42px] rounded-lg bg-rose text-white text-sm font-medium"
        >
          {hecha ? "Reabrir tarea" : "Marcar completada"}
        </button>

        <div>
          <div className="text-[11px] uppercase tracking-wide text-fg3 mb-2">Responsable</div>
          <div className="text-sm font-semibold">{t.responsable_nombre ?? "—"}</div>
        </div>
        <div>
          <div className="text-[11px] uppercase tracking-wide text-fg3 mb-2">Vencimiento</div>
          <div className="text-sm">{formatoVence(t.vence_el)}</div>
        </div>
        <div>
          <div className="text-[11px] uppercase tracking-wide text-fg3 mb-2">Proyecto</div>
          <div className="text-sm">{t.proyecto_nombre ?? "—"}</div>
        </div>

        <button
          onClick={borrar}
          className="mt-auto h-10 rounded-lg border border-peligro/40 text-peligro text-sm font-medium"
        >
          Eliminar tarea
        </button>
      </div>
    </div>
  );
}
