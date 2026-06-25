// Pantalla 01 · Login. Valida por contraseña contra la API y guarda la sesión.

import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router";
import { iniciarSesion } from "../api/autenticacion";
import { ErrorApi } from "../api/cliente";
import { useSesion } from "../almacen/sesion";

export function Login() {
  const navegar = useNavigate();
  const ingresar = useSesion((s) => s.ingresar);

  const [correo, setCorreo] = useState("maria@empresa.mx");
  const [contrasena, setContrasena] = useState("");
  const [recordarme, setRecordarme] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);

  const enviar = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setCargando(true);
    try {
      const r = await iniciarSesion({ correo, contrasena, recordarme });
      ingresar(r.token_acceso, r.usuario);
      navegar("/app", { replace: true });
    } catch (err) {
      setError(err instanceof ErrorApi ? err.mensaje : "No se pudo iniciar sesión.");
    } finally {
      setCargando(false);
    }
  };

  return (
    <div className="h-screen grid grid-cols-1 md:grid-cols-2 bg-surface">
      {/* Panel de marca */}
      <div className="relative hidden md:flex flex-col justify-between p-[52px_50px] overflow-hidden bg-rose-wash">
        <div className="flex items-center gap-3">
          <span className="grad-marca w-9 h-9 rounded-[11px] grid place-items-center text-white font-bold">
            ✓
          </span>
          <span className="font-bold text-xl tracking-tight">TaskMaster</span>
        </div>
        <div>
          <h1 className="text-[38px] font-bold leading-tight tracking-tight mb-4">
            Organiza tu trabajo
            <br />
            en un solo lugar.
          </h1>
          <p className="text-base leading-relaxed text-fg2 max-w-[340px]">
            Tareas, vencimientos y avances de tu equipo, protegidos detrás de tu sesión.
          </p>
        </div>
        <div className="text-xs text-fg3">Acceso cifrado · sesión protegida</div>
      </div>

      {/* Formulario */}
      <div className="p-[52px_40px] md:p-[52px_54px] flex flex-col justify-center border-l border-borde">
        <div className="text-[11px] uppercase tracking-wide text-fg3 mb-2">
          Bienvenida de vuelta
        </div>
        <h2 className="text-[26px] font-bold tracking-tight mb-6">Inicia sesión</h2>

        {error && (
          <div className="mb-4 rounded-lg border border-peligro/40 bg-peligro/10 text-peligro px-3.5 py-2.5 text-[13px]">
            {error}
          </div>
        )}

        <form onSubmit={enviar} className="flex flex-col gap-4">
          <label className="block">
            <span className="block text-[11px] uppercase tracking-wide text-fg3 mb-1.5">
              Correo electrónico
            </span>
            <input
              type="email"
              value={correo}
              onChange={(e) => setCorreo(e.target.value)}
              className="w-full h-11 px-3.5 rounded-lg bg-surface border border-borde-fuerte text-sm outline-none focus:border-magenta"
            />
          </label>

          <label className="block">
            <span className="block text-[11px] uppercase tracking-wide text-fg3 mb-1.5">
              Contraseña
            </span>
            <input
              type="password"
              value={contrasena}
              onChange={(e) => setContrasena(e.target.value)}
              placeholder="••••••••••"
              className="w-full h-11 px-3.5 rounded-lg bg-surface border border-borde-fuerte text-sm outline-none focus:border-magenta"
            />
          </label>

          <label className="flex items-center gap-2.5 text-[13px] text-fg2 select-none cursor-pointer">
            <input
              type="checkbox"
              checked={recordarme}
              onChange={(e) => setRecordarme(e.target.checked)}
              className="accent-magenta w-4 h-4"
            />
            Recordarme
          </label>

          <button
            type="submit"
            disabled={cargando}
            className="w-full h-[46px] mt-1 rounded-lg bg-magenta text-white text-[15px] font-medium disabled:opacity-60"
          >
            {cargando ? "Entrando…" : "Iniciar sesión"}
          </button>
        </form>

        <div className="text-center text-[13px] text-fg3 mt-5">
          Demo: <b className="text-fg1">maria@empresa.mx</b> / TaskMaster123
        </div>
      </div>
    </div>
  );
}
