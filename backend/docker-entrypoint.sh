#!/bin/sh
set -eu

command -v alembic >/dev/null 2>&1 || {
  echo "alembic is not installed; cannot migrate the database." >&2
  exit 127
}

attempt=1
while ! alembic upgrade head; do
  if [ "$attempt" -ge "${DB_MIGRATION_MAX_ATTEMPTS:-30}" ]; then
    echo "Database migration failed after ${attempt} attempt(s)." >&2
    exit 1
  fi
  echo "Database migration failed; retrying (${attempt}/${DB_MIGRATION_MAX_ATTEMPTS:-30})." >&2
  attempt=$((attempt + 1))
  sleep "${DB_MIGRATION_RETRY_SECONDS:-2}"
done

exec "$@"
