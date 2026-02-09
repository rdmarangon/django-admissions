#!/usr/bin/env bash
set -euo pipefail

# Load .env if present
if [[ -f .env ]]; then
  set -o allexport  # Automatically export all variables defined
  # shellcheck disable=SC1091
  source .env
  set +o allexport  # Turn off auto-export
fi

: "${DB_HOST:=localhost}"
: "${DB_PORT:=5432}"
: "${DB_SUPERUSER:=postgres}"
: "${DB_NAME:=appdb}"
: "${DB_APP_USER:=appuser}"
: "${DB_APP_PASSWORD:=}"
: "${SCHEMA_FILE:=schema.sql}"

if [[ -z "${DB_APP_PASSWORD}" ]]; then
  read -r -s -p "Enter password for DB user '${DB_APP_USER}': " DB_APP_PASSWORD
  echo
fi

echo "Creating database '${DB_NAME}' and user '${DB_APP_USER}' on ${DB_HOST}:${DB_PORT}..."

# Escape single quotes for SQL string literal
DB_APP_PASSWORD_SQL="${DB_APP_PASSWORD//\'/\'\'}"

# 1) Ensure role exists
psql -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_SUPERUSER}" -v ON_ERROR_STOP=1 <<SQL
DO \$\$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '${DB_APP_USER}') THEN
    CREATE ROLE ${DB_APP_USER} LOGIN PASSWORD '${DB_APP_PASSWORD_SQL}';
  ELSE
    ALTER ROLE ${DB_APP_USER} WITH LOGIN PASSWORD '${DB_APP_PASSWORD_SQL}';
  END IF;
END
\$\$;
SQL

# 2) Ensure database exists (MUST NOT be inside DO)
#    Use a conditional CREATE DATABASE via SELECT ... \gexec
psql -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_SUPERUSER}" -v ON_ERROR_STOP=1 <<SQL
SELECT
  format('CREATE DATABASE %I OWNER %I', '${DB_NAME}', '${DB_APP_USER}')
WHERE NOT EXISTS (
  SELECT 1 FROM pg_database WHERE datname = '${DB_NAME}'
)
\\gexec
SQL

echo "Applying schema..."

# 3) Ensure DB owner (idempotent)
psql -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_SUPERUSER}" -d "${DB_NAME}" -v ON_ERROR_STOP=1 <<SQL
ALTER DATABASE "${DB_NAME}" OWNER TO "${DB_APP_USER}";
SQL

# 4) Delete default schema and create a 'django' one
psql -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_SUPERUSER}" -d "${DB_NAME}" -v ON_ERROR_STOP=1 <<SQL
DROP SCHEMA public CASCADE;
CREATE SCHEMA django;
ALTER SCHEMA django OWNER TO "${DB_APP_USER}";
SQL

# 5) Apply schema as user
psql -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_APP_USER}" -d "${DB_NAME}" -v ON_ERROR_STOP=1 -f "${SCHEMA_FILE}"

echo "Done. You must migrate django data!"
