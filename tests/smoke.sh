#!/usr/bin/env bash
# Solo en el entorno efímero de CI. Interrumpe MySQL brevemente.
set -euo pipefail
base=http://127.0.0.1:8080
curl -fsS "$base/" | grep -q 'Lista de Deseos'
curl -fsS "$base/health/ready" | grep -q 'ready'
migration_time() {
  docker compose exec -T backend python manage.py shell --verbosity 0 -c "from django.db.migrations.recorder import MigrationRecorder; print(MigrationRecorder.Migration.objects.get(app='accounts', name='0001_initial').applied.isoformat())"
}
before=$(migration_time)
docker compose stop db
curl -fsS "$base/health/live" | grep -q 'ok'
test "$(curl -sS -o /dev/null -w '%{http_code}' "$base/health/ready")" = 503
docker compose up -d --wait --wait-timeout 160
curl -fsS "$base/health/ready" | grep -q 'ready'
docker compose exec -T backend python manage.py migrate --noinput
test "$before" = "$(migration_time)"
