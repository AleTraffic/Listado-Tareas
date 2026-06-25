// Cliente HTTP mínimo: añade el token Bearer, desempaqueta el envelope
// { ok, datos, error } y lanza ErrorApi con un mensaje legible en fallo.

import type { Respuesta } from "./tipos";

const BASE: string = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";

let tokenActual: string | null = null;

export function establecerToken(token: string | null): void {
  tokenActual = token;
}

export class ErrorApi extends Error {
  mensaje: string;
  codigo: string;
  estado: number;
  constructor(mensaje: string, codigo: string, estado: number) {
    super(mensaje);
    this.mensaje = mensaje;
    this.codigo = codigo;
    this.estado = estado;
  }
}

interface Opciones {
  metodo?: string;
  cuerpo?: unknown;
}

export async function solicitar<T>(ruta: string, opciones: Opciones = {}): Promise<T> {
  const encabezados: Record<string, string> = { "Content-Type": "application/json" };
  if (tokenActual) encabezados["Authorization"] = `Bearer ${tokenActual}`;

  const respuesta = await fetch(`${BASE}${ruta}`, {
    method: opciones.metodo ?? "GET",
    headers: encabezados,
    body: opciones.cuerpo !== undefined ? JSON.stringify(opciones.cuerpo) : undefined,
  });

  let cuerpo: Respuesta<T> | null = null;
  try {
    cuerpo = (await respuesta.json()) as Respuesta<T>;
  } catch {
    throw new ErrorApi("Respuesta no válida del servidor.", "respuesta_invalida", respuesta.status);
  }

  if (!respuesta.ok || !cuerpo.ok) {
    const err = cuerpo.error;
    throw new ErrorApi(
      err?.mensaje ?? "Ocurrió un error.",
      err?.codigo ?? "error",
      respuesta.status,
    );
  }

  return cuerpo.datos as T;
}
