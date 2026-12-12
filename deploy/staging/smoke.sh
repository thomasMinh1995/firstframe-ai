#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."
scratch=$(mktemp -d)
compose=(docker compose -p "ff-staging-smoke-$$" -f compose.staging.yaml --env-file "$scratch/staging.env")
cleanup() {
  "${compose[@]}" down --volumes --remove-orphans >/dev/null 2>&1 || true
  rm -rf "$scratch"
}
trap cleanup EXIT

mkdir -m 0777 "$scratch/data"
cat > "$scratch/staging.env" <<CONFIG
STAGING_HOST=localhost
STAGING_HTTP_BIND=127.0.0.1::80
STAGING_HTTPS_BIND=127.0.0.1::443
STAGING_DATA_DIR=$scratch/data
FIRSTFRAME_SHA=$(printf "%040x" "$$")
FIREBASE_PROJECT_ID=fixture-project
FIREBASE_API_KEY=fixture-key
FIREBASE_AUTH_DOMAIN=fixture-project.firebaseapp.com
FIREBASE_APP_ID=fixture-app
CONFIG

export FIRSTFRAME_LANGFUSE_ENABLED=true LANGFUSE_BASE_URL=https://trace.example.invalid
export LANGFUSE_PUBLIC_KEY=offline-public LANGFUSE_SECRET_KEY=offline-secret
"${compose[@]}" config --quiet
"${compose[@]}" up --build --wait --wait-timeout 60
"${compose[@]}" exec -T backend python -c '
import os
import langfuse
from app.application.workflow_tracing import prepare_plan_trace
assert os.environ["LANGFUSE_SECRET_KEY"] == "offline-secret"
assert prepare_plan_trace().client is not None
from app.application.ai_provider import MissingProviderConfigurationError
from app.infrastructure.provider_factory import create_provider
assert os.environ["FIRSTFRAME_ENV"] == "staging"
assert os.environ["AI_PROVIDER"] == "disabled"
try:
    create_provider()
except MissingProviderConfigurationError as exc:
    assert "disabled" in str(exc)
else:
    raise AssertionError("Unexpected AI provider in the staging smoke test")
'
for service in proxy frontend; do
  "${compose[@]}" exec -T "$service" sh -c 'test -z "${LANGFUSE_SECRET_KEY:-}${LANGFUSE_PUBLIC_KEY:-}"'
done
tls_mapping=$("${compose[@]}" port proxy 443)
url="https://localhost:${tls_mapping##*:}"
for attempt in {1..10}; do
  if "${compose[@]}" cp proxy:/data/caddy/pki/authorities/local/root.crt "$scratch/ca.crt"; then break; fi
  sleep 1
done
test -s "$scratch/ca.crt"
curl -4 --fail --silent --show-error --retry 8 --retry-all-errors --cacert "$scratch/ca.crt" "$url/" >/dev/null
curl -4 --fail --silent --show-error --retry 8 --retry-all-errors --cacert "$scratch/ca.crt" "$url/health"
test "$(curl -4 --silent --show-error --retry 8 --retry-all-errors --cacert "$scratch/ca.crt" --output /dev/null --write-out '%{http_code}' "$url/api/auth/me")" = 401
"${compose[@]}" exec -T backend python -c 'from app.api.routes.projects import get_project_store; get_project_store().create({"id": "staging-smoke", "revision": 0})'
"${compose[@]}" up --wait --wait-timeout 30 --force-recreate --no-deps backend
"${compose[@]}" exec -T backend python -c 'from app.api.routes.projects import get_project_store; assert get_project_store().get("staging-smoke")["id"] == "staging-smoke"'
