import { solicitar } from "./cliente";
import type { TokenSalida, Usuario } from "./tipos";

export function iniciarSesion(datos: {
  correo: string;
  contrasena: string;
  recordarme: boolean;
}): Promise<TokenSalida> {
  return solicitar<TokenSalida>("/auth/login", { metodo: "POST", cuerpo: datos });
}

export function obtenerYo(): Promise<Usuario> {
  return solicitar<Usuario>("/auth/yo");
}
