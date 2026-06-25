-- Se ejecuta SOLO en el primer arranque del volumen de Postgres
-- (docker-entrypoint-initdb.d). Deja listas las extensiones que el
-- esquema necesita; Alembic se encarga de tablas, tipos y vistas.
CREATE EXTENSION IF NOT EXISTS citext;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
