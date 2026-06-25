-- ============================================================
-- TaskMaster · esquema relacional (PostgreSQL 15+)
-- Fuente de verdad del dominio. Alembic aplica este DDL en la
-- migración inicial (backend/migraciones/versions/0001_*).
-- ============================================================

CREATE EXTENSION IF NOT EXISTS citext;
CREATE EXTENSION IF NOT EXISTS pgcrypto;   -- gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- búsqueda por similitud (ILIKE)

-- ---------- Tipos enumerados ----------
CREATE TYPE prioridad_tarea   AS ENUM ('alta','media','baja');
CREATE TYPE estado_tarea      AS ENUM ('pendiente','en_progreso','completada');
CREATE TYPE rol_usuario       AS ENUM ('admin','miembro');
CREATE TYPE rol_proyecto      AS ENUM ('propietario','editor','lector');
CREATE TYPE tipo_notificacion AS ENUM
  ('tarea_asignada','comentario_nuevo','vencimiento_proximo','tarea_vencida','tarea_completada');

-- ---------- Trigger genérico de actualizado_en ----------
CREATE OR REPLACE FUNCTION set_actualizado_en() RETURNS trigger AS $$
BEGIN NEW.actualizado_en := now(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- Identidad y acceso
-- ============================================================
CREATE TABLE usuarios (
  id                uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  nombre            text        NOT NULL,
  correo            citext      NOT NULL UNIQUE,
  hash_contrasena   text        NOT NULL,
  avatar_url        text,
  rol               rol_usuario NOT NULL DEFAULT 'miembro',
  correo_verificado boolean     NOT NULL DEFAULT false,
  activo            boolean     NOT NULL DEFAULT true,
  intentos_fallidos smallint    NOT NULL DEFAULT 0,
  bloqueado_hasta   timestamptz,
  ultimo_acceso     timestamptz,
  creado_en         timestamptz NOT NULL DEFAULT now(),
  actualizado_en    timestamptz NOT NULL DEFAULT now()
);
CREATE TRIGGER trg_usuarios_upd BEFORE UPDATE ON usuarios
  FOR EACH ROW EXECUTE FUNCTION set_actualizado_en();

CREATE TABLE sesiones (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  usuario_id  uuid NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
  token_hash  text NOT NULL,
  recordarme  boolean NOT NULL DEFAULT false,
  user_agent  text,
  ip          inet,
  expira_en   timestamptz NOT NULL,
  revocada_en timestamptz,
  creado_en   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_sesiones_usuario ON sesiones(usuario_id);
CREATE INDEX idx_sesiones_token   ON sesiones(token_hash);

CREATE TABLE intentos_login (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  correo     citext NOT NULL,
  usuario_id uuid REFERENCES usuarios(id) ON DELETE SET NULL,
  exito      boolean NOT NULL,
  ip         inet,
  creado_en  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_intentos_correo_fecha ON intentos_login(correo, creado_en DESC);

CREATE TABLE restablecimientos_contrasena (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  usuario_id uuid NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
  token_hash text NOT NULL,
  expira_en  timestamptz NOT NULL,
  usado_en   timestamptz,
  creado_en  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_reset_usuario ON restablecimientos_contrasena(usuario_id);

-- ============================================================
-- Dominio de tareas
-- ============================================================
CREATE TABLE proyectos (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  nombre         text NOT NULL,
  descripcion    text,
  color          text,
  archivado      boolean NOT NULL DEFAULT false,
  creado_por     uuid REFERENCES usuarios(id) ON DELETE SET NULL,
  creado_en      timestamptz NOT NULL DEFAULT now(),
  actualizado_en timestamptz NOT NULL DEFAULT now()
);
CREATE TRIGGER trg_proyectos_upd BEFORE UPDATE ON proyectos
  FOR EACH ROW EXECUTE FUNCTION set_actualizado_en();

CREATE TABLE proyecto_miembros (
  proyecto_id uuid NOT NULL REFERENCES proyectos(id) ON DELETE CASCADE,
  usuario_id  uuid NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
  rol         rol_proyecto NOT NULL DEFAULT 'editor',
  creado_en   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (proyecto_id, usuario_id)
);
CREATE INDEX idx_miembros_usuario ON proyecto_miembros(usuario_id);

CREATE TABLE tareas (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  titulo         text NOT NULL CHECK (length(btrim(titulo)) > 0),
  descripcion    text,
  prioridad      prioridad_tarea NOT NULL DEFAULT 'media',
  estado         estado_tarea    NOT NULL DEFAULT 'pendiente',
  vence_el       date,
  proyecto_id    uuid REFERENCES proyectos(id) ON DELETE SET NULL,
  responsable_id uuid REFERENCES usuarios(id)  ON DELETE SET NULL,
  creado_por     uuid REFERENCES usuarios(id)  ON DELETE SET NULL,
  completada_en  timestamptz,
  posicion       integer NOT NULL DEFAULT 0,
  creado_en      timestamptz NOT NULL DEFAULT now(),
  actualizado_en timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT chk_completada CHECK (
    (estado =  'completada' AND completada_en IS NOT NULL) OR
    (estado <> 'completada' AND completada_en IS NULL)
  )
);
CREATE INDEX idx_tareas_responsable ON tareas(responsable_id);
CREATE INDEX idx_tareas_proyecto    ON tareas(proyecto_id);
CREATE INDEX idx_tareas_estado      ON tareas(estado);
CREATE INDEX idx_tareas_vence       ON tareas(vence_el);
CREATE INDEX idx_tareas_titulo_trgm ON tareas USING gin (titulo gin_trgm_ops);
CREATE TRIGGER trg_tareas_upd BEFORE UPDATE ON tareas
  FOR EACH ROW EXECUTE FUNCTION set_actualizado_en();

CREATE TABLE subtareas (
  id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tarea_id  uuid NOT NULL REFERENCES tareas(id) ON DELETE CASCADE,
  titulo    text NOT NULL,
  hecha     boolean NOT NULL DEFAULT false,
  posicion  integer NOT NULL DEFAULT 0,
  creado_en timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_subtareas_tarea ON subtareas(tarea_id);

CREATE TABLE comentarios (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tarea_id   uuid NOT NULL REFERENCES tareas(id) ON DELETE CASCADE,
  autor_id   uuid REFERENCES usuarios(id) ON DELETE SET NULL,
  texto      text NOT NULL CHECK (length(btrim(texto)) > 0),
  creado_en  timestamptz NOT NULL DEFAULT now(),
  editado_en timestamptz
);
CREATE INDEX idx_comentarios_tarea ON comentarios(tarea_id, creado_en);

CREATE TABLE notificaciones (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  usuario_id uuid NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
  tipo       tipo_notificacion NOT NULL,
  titulo     text NOT NULL,
  cuerpo     text,
  tarea_id   uuid REFERENCES tareas(id) ON DELETE CASCADE,
  leida_en   timestamptz,
  creado_en  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX idx_notif_usuario_noleida ON notificaciones(usuario_id) WHERE leida_en IS NULL;

-- ============================================================
-- Vista derivada: estado efectivo (incluye 'vencida')
-- ============================================================
CREATE VIEW v_tareas AS
SELECT t.*,
  CASE
    WHEN t.estado = 'completada' THEN 'completada'
    WHEN t.vence_el IS NOT NULL AND t.vence_el < current_date THEN 'vencida'
    ELSE t.estado::text
  END AS estado_efectivo
FROM tareas t;
