// Pantalla 05 · Calendario mensual. Coloca las tareas por su día de vencimiento.

import { useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { useTareas } from "../consultas/tareas";
import { colorEstado } from "../componentes/etiquetas";

const DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"];

export function Calendario() {
  const navegar = useNavigate();
  const { data } = useTareas("todas", "");
  const hoy = new Date();

  // Mes que se está visualizando (arranca en el mes actual).
  const [vista, setVista] = useState(() => ({
    anio: hoy.getFullYear(),
    mes: hoy.getMonth(),
  }));
  const { anio, mes } = vista;

  const cambiarMes = (delta: number) => {
    const ref = new Date(anio, mes + delta, 1);
    setVista({ anio: ref.getFullYear(), mes: ref.getMonth() });
  };

  const irHoy = () => setVista({ anio: hoy.getFullYear(), mes: hoy.getMonth() });

  const celdas = useMemo(() => {
    const primero = new Date(anio, mes, 1);
    const diasMes = new Date(anio, mes + 1, 0).getDate();
    const desplazamiento = (primero.getDay() + 6) % 7; // lunes = 0
    const lista: (number | null)[] = Array.from({ length: desplazamiento }, () => null);
    for (let d = 1; d <= diasMes; d++) lista.push(d);
    return lista;
  }, [anio, mes]);

  const tareasDelDia = (dia: number) => {
    const iso = `${anio}-${String(mes + 1).padStart(2, "0")}-${String(dia).padStart(2, "0")}`;
    return (data?.items ?? []).filter((t) => t.vence_el === iso);
  };

  // "Hoy" solo se resalta cuando vemos el mes actual real.
  const esMesActual = anio === hoy.getFullYear() && mes === hoy.getMonth();

  const titulo = new Date(anio, mes, 1).toLocaleDateString("es-MX", {
    month: "long",
    year: "numeric",
  });

  return (
    <div className="p-[22px_26px] overflow-auto h-full">
      <div className="flex items-center gap-3 mb-4">
        <h2 className="text-[21px] font-bold tracking-tight capitalize">{titulo}</h2>
        <div className="flex items-center gap-1.5 ml-auto">
          <button
            onClick={() => cambiarMes(-1)}
            aria-label="Mes anterior"
            className="w-9 h-9 rounded-lg border border-borde-fuerte text-fg2 grid place-items-center hover:bg-surface"
          >
            ‹
          </button>
          <button
            onClick={irHoy}
            className="h-9 px-3 rounded-lg border border-borde-fuerte text-sm font-medium hover:bg-surface"
          >
            Hoy
          </button>
          <button
            onClick={() => cambiarMes(1)}
            aria-label="Mes siguiente"
            className="w-9 h-9 rounded-lg border border-borde-fuerte text-fg2 grid place-items-center hover:bg-surface"
          >
            ›
          </button>
        </div>
      </div>

      <div className="grid grid-cols-7 gap-1.5 mb-1.5">
        {DIAS.map((d) => (
          <span key={d} className="text-center text-[11px] uppercase tracking-wide text-fg3">
            {d}
          </span>
        ))}
      </div>

      <div className="grid grid-cols-7 gap-1.5 auto-rows-[88px]">
        {celdas.map((dia, i) => {
          if (dia === null) return <div key={`v-${i}`} />;
          const tareas = tareasDelDia(dia);
          const esHoy = esMesActual && dia === hoy.getDate();
          return (
            <div
              key={dia}
              className="border rounded-lg p-1.5 text-xs overflow-hidden"
              style={{ borderColor: esHoy ? "var(--color-magenta)" : "var(--color-borde)" }}
            >
              <span className={esHoy ? "font-bold text-magenta" : "text-fg2"}>{dia}</span>
              <div className="mt-1 flex flex-col gap-1">
                {tareas.slice(0, 2).map((t) => (
                  <button
                    key={t.id}
                    onClick={() => navegar(`/app/tarea/${t.id}`)}
                    className="text-[10px] rounded px-1.5 py-0.5 truncate text-left text-white"
                    style={{ background: colorEstado(t.estado_efectivo) }}
                  >
                    {t.titulo}
                  </button>
                ))}
                {tareas.length > 2 && (
                  <span className="text-[10px] text-fg3">+{tareas.length - 2} más</span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
