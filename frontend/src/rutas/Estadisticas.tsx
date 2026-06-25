// Pantalla 06 · Estadísticas. KPIs del responsable autenticado.

import { useEstadisticas } from "../consultas/tareas";

function Tarjeta({ titulo, valor, color, sub }: { titulo: string; valor: string; color?: string; sub?: string }) {
  return (
    <div className="bg-surface border border-borde rounded-2xl p-[18px]">
      <div className="text-[11px] uppercase tracking-wide text-fg3 mb-2.5">{titulo}</div>
      <div className="text-[30px] font-bold leading-none" style={{ color: color ?? "var(--color-fg1)" }}>
        {valor}
      </div>
      {sub && <div className="text-[11px] text-fg3 mt-1">{sub}</div>}
    </div>
  );
}

const ALTURA_GRAFICA = 160;

function GraficaBarras({ barras }: { barras: { etiqueta: string; valor: number; color: string }[] }) {
  const max = Math.max(1, ...barras.map((b) => b.valor));
  return (
    <div className="bg-surface border border-borde rounded-2xl p-[20px]">
      <div className="text-[11px] uppercase tracking-wide text-fg3 mb-5">
        Distribución de tareas
      </div>
      <div className="flex items-end gap-4" style={{ height: ALTURA_GRAFICA + 24 }}>
        {barras.map((b) => (
          <div key={b.etiqueta} className="flex-1 flex flex-col items-center justify-end gap-2">
            <span className="text-sm font-bold" style={{ color: b.color }}>
              {b.valor}
            </span>
            <div
              className="w-full rounded-t-md transition-[height] duration-500"
              style={{
                height: (b.valor / max) * ALTURA_GRAFICA,
                minHeight: b.valor > 0 ? 4 : 0,
                background: b.color,
              }}
            />
          </div>
        ))}
      </div>
      <div className="flex gap-4 mt-2">
        {barras.map((b) => (
          <span
            key={b.etiqueta}
            className="flex-1 text-center text-[10px] uppercase tracking-wide text-fg3"
          >
            {b.etiqueta}
          </span>
        ))}
      </div>
    </div>
  );
}

export function Estadisticas() {
  const { data, isLoading } = useEstadisticas();

  return (
    <div className="p-[24px_26px] overflow-auto h-full">
      <div className="mb-5">
        <h2 className="text-[21px] font-bold tracking-tight">Tu desempeño</h2>
        <span className="text-xs text-fg3">Resumen de tus tareas</span>
      </div>

      {isLoading && <p className="text-fg3">Cargando…</p>}

      {data && (
        <div className="flex flex-col gap-5">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5">
            <Tarjeta titulo="Completadas" valor={String(data.completadas)} color="var(--color-rose)" />
            <Tarjeta titulo="Pendientes" valor={String(data.pendientes)} sub="por hacer" />
            <Tarjeta titulo="En progreso" valor={String(data.en_progreso)} color="var(--color-teal)" />
            <Tarjeta titulo="Vencidas" valor={String(data.vencidas)} color="var(--color-peligro)" sub="requieren atención" />
            <Tarjeta
              titulo="Cumplimiento"
              valor={data.cumplimiento_pct === null ? "—" : `${data.cumplimiento_pct}%`}
              color="var(--color-magenta)"
              sub="a tiempo"
            />
          </div>

          <GraficaBarras
            barras={[
              { etiqueta: "Completadas", valor: data.completadas, color: "var(--color-rose)" },
              { etiqueta: "Pendientes", valor: data.pendientes, color: "var(--color-fg2)" },
              { etiqueta: "En progreso", valor: data.en_progreso, color: "var(--color-teal)" },
              { etiqueta: "Vencidas", valor: data.vencidas, color: "var(--color-peligro)" },
            ]}
          />
        </div>
      )}
    </div>
  );
}
