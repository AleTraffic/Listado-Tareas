// Pantalla 02 · Panel "Mis tareas": chips de filtro con conteos, búsqueda,
// lista de tareas (toggle completar, abrir detalle) y modal de nueva tarea.

import { useState } from "react";
import { useNavigate } from "react-router";
import { useCompletar, useConteos, useTareas } from "../consultas/tareas";
import type { Tarea } from "../api/tipos";
import { colorEstado, etiquetaEstado, etiquetaPrioridad, formatoVence, iniciales } from "../componentes/etiquetas";
import { ModalNuevaTarea } from "../componentes/ModalNuevaTarea";

const FILTROS = [
  { clave: "todas", texto: "Todas" },
  { clave: "pendiente", texto: "Pendientes" },
  { clave: "en_progreso", texto: "En progreso" },
  { clave: "completada", texto: "Completadas" },
] as const;

export function Panel() {
  const navegar = useNavigate();
  const [filtro, setFiltro] = useState<string>("todas");
  const [busqueda, setBusqueda] = useState("");
  const [modal, setModal] = useState(false);

  const { data: pagina, isLoading } = useTareas(filtro, busqueda);
  const { data: conteos } = useConteos();
  const completar = useCompletar();

  const numero = (clave: string): number => {
    if (!conteos) return 0;
    if (clave === "todas") return conteos.total;
    return conteos[clave as "pendiente" | "en_progreso" | "completada"] ?? 0;
  };

  return (
    <div className="flex flex-col h-full">
      {/* Encabezado */}
      <div className="flex items-center gap-4 px-[26px] py-[18px] border-b border-borde">
        <div>
          <h2 className="text-[21px] font-bold tracking-tight">Mis tareas</h2>
          <span className="text-xs text-fg3">
            {conteos?.total ?? 0} tareas · {conteos?.pendiente ?? 0} pendientes
          </span>
        </div>
        <input
          value={busqueda}
          onChange={(e) => setBusqueda(e.target.value)}
          placeholder="Buscar tarea…"
          className="ml-auto w-[230px] h-[38px] px-3.5 rounded-lg bg-surface border border-borde-fuerte text-[13px] outline-none focus:border-magenta"
        />
        <button
          onClick={() => setModal(true)}
          className="h-10 px-[18px] rounded-lg bg-magenta text-white text-sm font-medium"
        >
          + Nueva tarea
        </button>
      </div>

      {/* Chips de filtro */}
      <div className="flex items-center gap-2.5 px-[26px] pt-4 pb-1.5">
        {FILTROS.map((f) => {
          const activo = filtro === f.clave;
          return (
            <button
              key={f.clave}
              onClick={() => setFiltro(f.clave)}
              className={[
                "px-3.5 py-1.5 rounded-full text-[12.5px] font-medium border",
                activo
                  ? "bg-rose text-white border-rose"
                  : "bg-surface text-fg2 border-borde-fuerte",
              ].join(" ")}
            >
              {f.texto} · {numero(f.clave)}
            </button>
          );
        })}
      </div>

      {/* Lista */}
      <div className="px-4 py-4 flex flex-col gap-2 overflow-auto">
        {isLoading && <p className="px-3 text-fg3 text-sm">Cargando…</p>}
        {!isLoading && pagina?.items.length === 0 && (
          <p className="px-3 text-fg3 text-sm">No hay tareas para este filtro.</p>
        )}
        {pagina?.items.map((t) => (
          <FilaTarea
            key={t.id}
            tarea={t}
            onAbrir={() => navegar(`/app/tarea/${t.id}`)}
            onCompletar={() => completar.mutate(t.id)}
          />
        ))}
      </div>

      {modal && <ModalNuevaTarea onCerrar={() => setModal(false)} />}
    </div>
  );
}

function FilaTarea({
  tarea,
  onAbrir,
  onCompletar,
}: {
  tarea: Tarea;
  onAbrir: () => void;
  onCompletar: () => void;
}) {
  const hecha = tarea.estado === "completada";
  const prio = etiquetaPrioridad(tarea.prioridad);
  const est = etiquetaEstado(tarea.estado_efectivo);

  return (
    <div
      onClick={onAbrir}
      className="flex items-center gap-3.5 p-3.5 rounded-[11px] border border-borde bg-surface cursor-pointer hover:bg-surface-2 transition-colors"
      style={{ opacity: hecha ? 0.62 : 1 }}
    >
      <button
        onClick={(e) => {
          e.stopPropagation();
          onCompletar();
        }}
        className="w-5 h-5 shrink-0 rounded-md grid place-items-center border-[1.5px]"
        style={{
          background: hecha ? "var(--color-rose)" : "transparent",
          borderColor: hecha ? "var(--color-rose)" : "var(--color-borde-fuerte)",
          color: "#fff",
        }}
      >
        {hecha ? "✓" : ""}
      </button>

      <div className="flex-1 min-w-0">
        <div
          className="text-[15px] font-semibold text-fg1"
          style={{ textDecoration: hecha ? "line-through" : "none" }}
        >
          {tarea.titulo}
        </div>
        <div className="text-xs text-fg3 mt-0.5">
          Proyecto · {tarea.proyecto_nombre ?? "—"}
        </div>
      </div>

      <span className={`px-2.5 py-1 rounded-full bg-surface border text-[11px] font-medium whitespace-nowrap ${prio.clase}`}>
        {prio.texto}
      </span>
      <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-surface border text-[11px] font-medium whitespace-nowrap ${est.clase}`}>
        {est.punto && (
          <span className="w-1.5 h-1.5 rounded-full" style={{ background: colorEstado(tarea.estado_efectivo) }} />
        )}
        {est.texto}
      </span>
      <span
        className="text-[12.5px] w-[74px] text-right"
        style={{ color: tarea.estado_efectivo === "vencida" ? "var(--color-peligro)" : "var(--color-fg2)" }}
      >
        {formatoVence(tarea.vence_el)}
      </span>
      <span className="w-7 h-7 rounded-full bg-surface-2 grid place-items-center text-[11px] font-semibold text-fg2">
        {iniciales(tarea.responsable_nombre)}
      </span>
    </div>
  );
}
