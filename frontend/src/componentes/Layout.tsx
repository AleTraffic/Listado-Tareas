// Shell de la app: sidebar de navegación + área de contenido (Outlet).

import { NavLink, Outlet, useNavigate } from "react-router";
import { useSesion } from "../almacen/sesion";
import { iniciales } from "./etiquetas";

const claseNav = ({ isActive }: { isActive: boolean }): string =>
  [
    "flex items-center gap-3 px-3.5 py-2.5 rounded-[9px] text-sm font-medium transition-colors",
    isActive ? "bg-surface text-fg1 shadow-sm" : "text-fg2 hover:bg-white/50",
  ].join(" ");

export function Layout() {
  const usuario = useSesion((s) => s.usuario);
  const salir = useSesion((s) => s.salir);
  const navegar = useNavigate();

  const cerrar = () => {
    salir();
    navegar("/login", { replace: true });
  };

  return (
    <div className="h-screen flex">
      <aside className="w-[230px] shrink-0 bg-surface-2 border-r border-borde p-[22px_16px] flex flex-col">
        <div className="flex items-center gap-2.5 px-2 pb-[22px]">
          <span className="grad-marca w-[30px] h-[30px] rounded-[9px] grid place-items-center text-white font-bold">
            ✓
          </span>
          <span className="font-bold text-[17px] tracking-tight">TaskMaster</span>
        </div>

        <div className="text-[11px] uppercase tracking-wide text-fg3 px-2.5 pb-2.5">
          Módulos
        </div>
        <nav className="flex flex-col gap-1">
          <NavLink to="/app" end className={claseNav}>
            Panel
          </NavLink>
          <NavLink to="/app/calendario" className={claseNav}>
            Calendario
          </NavLink>
          <NavLink to="/app/estadisticas" className={claseNav}>
            Estadísticas
          </NavLink>
        </nav>

        <div className="mt-auto pt-[18px] border-t border-borde">
          <div className="flex items-center gap-2.5 px-2 py-1.5">
            <span className="grad-marca w-8 h-8 rounded-full grid place-items-center text-white font-semibold text-[13px]">
              {iniciales(usuario?.nombre ?? null)}
            </span>
            <div className="min-w-0">
              <div className="text-[13px] font-semibold truncate">{usuario?.nombre}</div>
              <div className="text-[11px] text-fg3 truncate">{usuario?.correo}</div>
            </div>
          </div>
          <button
            onClick={cerrar}
            className="w-full text-left mt-1 px-3.5 py-2.5 rounded-[9px] text-fg3 text-sm font-medium hover:bg-white/50"
          >
            Cerrar sesión
          </button>
        </div>
      </aside>

      <main className="flex-1 min-w-0 flex flex-col overflow-hidden">
        <Outlet />
      </main>
    </div>
  );
}
