from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
COMPOSE_FILE = ROOT / "infra" / "docker-compose.yml"


def _compose() -> dict:
    return yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8"))


def test_backend_image_runs_migrations_before_the_server() -> None:
    dockerfile = (BACKEND / "Dockerfile").read_text(encoding="utf-8")
    entrypoint = (BACKEND / "docker-entrypoint.sh").read_text(encoding="utf-8")

    assert "COPY alembic.ini ./" in dockerfile
    assert "COPY alembic ./alembic" in dockerfile
    assert "COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh" in dockerfile
    assert "RUN chmod +x /usr/local/bin/docker-entrypoint.sh" in dockerfile
    assert 'ENTRYPOINT ["docker-entrypoint.sh"]' in dockerfile
    assert "alembic upgrade head" in entrypoint
    assert 'exec "$@"' in entrypoint
    assert entrypoint.index("alembic upgrade head") < entrypoint.index('exec "$@"')


def test_compose_waits_for_api_health_and_passes_a_build_time_url() -> None:
    services = _compose()["services"]
    api = services["api"]
    web = services["web"]

    assert "healthcheck" in api
    assert "api/v1/health" in " ".join(api["healthcheck"]["test"])
    assert web["depends_on"]["api"]["condition"] == "service_healthy"
    assert web["build"]["args"]["NEXT_PUBLIC_API_URL"] == "http://localhost:8000/api/v1"


def test_frontend_bakes_the_api_url_during_the_build() -> None:
    dockerfile = (FRONTEND / "Dockerfile").read_text(encoding="utf-8")
    build_arg = "ARG NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1"

    assert build_arg in dockerfile
    assert "ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}" in dockerfile
    assert dockerfile.index(build_arg) < dockerfile.index("RUN npm run build")


def test_dockerignore_excludes_local_secrets_and_runtime_data() -> None:
    backend_patterns = set(
        (BACKEND / ".dockerignore").read_text(encoding="utf-8").splitlines()
    )
    frontend_patterns = set(
        (FRONTEND / ".dockerignore").read_text(encoding="utf-8").splitlines()
    )

    assert {".env", ".env.*", "!.env.example", "*.enc", "runtime"} <= backend_patterns
    assert {".env", ".env.*", "!.env.example", "runtime"} <= frontend_patterns
