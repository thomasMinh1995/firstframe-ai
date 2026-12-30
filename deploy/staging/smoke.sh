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
STAGING_STREAMING_UI=true
NEXT_PUBLIC_SCREENPLAY_IMPORT=true
NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT=true
FIRSTFRAME_SCREENPLAY_IMPORT=true
FIRSTFRAME_SCREENPLAY_PDF_IMPORT=true
NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true
STAGING_HTTP_BIND=127.0.0.1::80
STAGING_HTTPS_BIND=127.0.0.1::443
STAGING_DATA_DIR=$scratch/data
FIRSTFRAME_SHA=$(printf "%040x" "$$")
FIREBASE_PROJECT_ID=fixture-project
FIREBASE_API_KEY=fixture-key
FIREBASE_AUTH_DOMAIN=fixture-project.firebaseapp.com
FIREBASE_APP_ID=fixture-app
CONFIG

unset STAGING_HOST STAGING_HTTP_BIND STAGING_HTTPS_BIND STAGING_DATA_DIR FIRSTFRAME_SHA
unset FIREBASE_PROJECT_ID FIREBASE_API_KEY FIREBASE_AUTH_DOMAIN FIREBASE_APP_ID
unset STAGING_STREAMING_UI FIRSTFRAME_STAGE_MODELS
unset NEXT_PUBLIC_SCREENPLAY_IMPORT FIRSTFRAME_SCREENPLAY_IMPORT
unset NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT FIRSTFRAME_SCREENPLAY_PDF_IMPORT
unset STAGING_AI_PROVIDER STAGING_GEMINI_API_KEY STAGING_GEMINI_BACKEND STAGING_VERTEX_PROJECT_ID STAGING_VERTEX_LOCATION
# Unprefixed values from a developer shell must not opt staging in.
export GEMINI_BACKEND=vertex VERTEX_PROJECT_ID="fixture-vertex-$$-$RANDOM" VERTEX_LOCATION=global
export GEMINI_API_KEY="fixture-only-$$-$RANDOM"
export FIRSTFRAME_LANGFUSE_ENABLED=true LANGFUSE_BASE_URL=https://trace.example.invalid
export LANGFUSE_PUBLIC_KEY=offline-public LANGFUSE_SECRET_KEY=offline-secret
"${compose[@]}" config --quiet
"${compose[@]}" up --build --detach --wait --wait-timeout 60
"${compose[@]}" exec -T frontend grep -rq 'import-raw' .next/static/chunks
"${compose[@]}" exec -T frontend grep -rq --include='*.js' 'data-pdf-preview' .next/static/chunks
"${compose[@]}" exec -T backend python -m scripts.workflow_readback --help >/dev/null
"${compose[@]}" exec -T backend python -c '
import os
import langfuse
from app.application.workflow_tracing import prepare_plan_trace
assert os.environ["LANGFUSE_SECRET_KEY"] == "offline-secret"
assert prepare_plan_trace().client is not None
from app.application.ai_provider import MissingProviderConfigurationError
from app.infrastructure.provider_factory import create_provider
assert os.environ["FIRSTFRAME_ENV"] == "staging"
for flag in ("STORY_STREAM_V2", "ASSISTANT_STREAM_V2", "OUTLINE_STREAM_V2", "STREAM_CANCEL",
             "STREAM_RECOVERY", "DRAFT_RUN_EVENTS", "STREAM_BLOCKS", "STRUCTURED_STREAM",
             "SCREENPLAY_PREVIEW", "SCREENPLAY_IMPORT", "SCREENPLAY_PDF_IMPORT", "VERTEX_STREAM"):
    assert os.environ["FIRSTFRAME_" + flag] == "true"
assert os.environ["AI_PROVIDER"] == "disabled" and not os.getenv("GEMINI_API_KEY")
assert not os.getenv("VERTEX_PROJECT_ID") and not os.getenv("VERTEX_LOCATION")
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
curl -4 --fail --silent --show-error --retry 8 --retry-all-errors --cacert "$scratch/ca.crt" "$url/" >"$scratch/default.html"
grep -q '<html[^>]*lang="vi"' "$scratch/default.html"
for lang in en vi en; do
  curl -4 --fail --silent --show-error --cacert "$scratch/ca.crt" \
    --cookie "ff_ui_language=$lang" "$url/" >"$scratch/$lang.html"
  grep -q "<html[^>]*lang=\"$lang\"" "$scratch/$lang.html"
  grep -q 'id="ui-language"' "$scratch/$lang.html"
done
curl -4 --fail --silent --show-error --retry 8 --retry-all-errors --cacert "$scratch/ca.crt" "$url/health"
test "$(curl -4 --silent --show-error --retry 8 --retry-all-errors --cacert "$scratch/ca.crt" --output /dev/null --write-out '%{http_code}' "$url/api/auth/me")" = 401
test "$(curl -4 --silent --show-error --cacert "$scratch/ca.crt" -X POST --output /dev/null --write-out '%{http_code}' "$url/api/screenplay-imports")" = 401
"${compose[@]}" exec -T backend python -c 'from app.api.routes.projects import get_project_store; get_project_store().create({"id": "staging-smoke", "revision": 0})'
test "$(curl -4 --silent --show-error --cacert "$scratch/ca.crt" --output /dev/null --write-out '%{http_code}' "$url/api/ai/status")" = 401
export STAGING_AI_PROVIDER=gemini STAGING_GEMINI_API_KEY="$GEMINI_API_KEY"
export GEMINI_MODEL=gemini-3.5-flash-lite GEMINI_TIMEOUT_SECONDS=180 GEMINI_MAX_CALLS=1 GEMINI_RUN_OUTPUT_TOKENS=1024

check_backend() {
  "${compose[@]}" up --detach --wait --wait-timeout 45 --no-build
  "${compose[@]}" exec -T backend python -c '
import os, sys
from unittest.mock import patch
from app.api.routes.health import ai_status
from app.api.routes.projects import get_project_store
with patch("google.auth.default", side_effect=AssertionError("ADC during status")), \
     patch("socket.socket.connect", side_effect=AssertionError("Network during status")):
    status = ai_status()
selected = sys.argv[1]
if selected == "disabled":
    assert status["status"] == "disabled"
else:
    assert status["status"] == "configured" and status["max_output_tokens"] == 1024
    assert status["provider"] == "gemini" and status["gemini_backend"] == selected
assert status["release"] == os.environ["FIRSTFRAME_RELEASE"]
assert "fixture-" not in str(status)
if selected == "developer":
    assert os.environ["GEMINI_API_KEY"].startswith("fixture-only-")
else:
    assert not os.getenv("GEMINI_API_KEY")
if selected == "vertex":
    assert os.environ["VERTEX_PROJECT_ID"].startswith("fixture-vertex-")
    assert os.environ["VERTEX_LOCATION"] == "global"
    assert not os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
else:
    assert not os.getenv("VERTEX_PROJECT_ID") and not os.getenv("VERTEX_LOCATION")
assert get_project_store().get("staging-smoke")["id"] == "staging-smoke"
' "$1"
  for service in frontend proxy; do
    "${compose[@]}" exec -T "$service" sh -ec '
      test -z "${GEMINI_API_KEY:-}${STAGING_GEMINI_API_KEY:-}${GEMINI_BACKEND:-}${VERTEX_PROJECT_ID:-}${VERTEX_LOCATION:-}"
      test -z "${STAGING_GEMINI_BACKEND:-}${STAGING_VERTEX_PROJECT_ID:-}${STAGING_VERTEX_LOCATION:-}"'
  done
  "${compose[@]}" logs >> "$scratch/check" 2>&1
  echo "verified $1"
}

check_backend developer
unset STAGING_GEMINI_API_KEY
export STAGING_GEMINI_BACKEND=vertex STAGING_VERTEX_PROJECT_ID="$VERTEX_PROJECT_ID" STAGING_VERTEX_LOCATION=global
check_backend vertex
export STAGING_STREAMING_UI=false
unset STAGING_VERTEX_PROJECT_ID STAGING_VERTEX_LOCATION
export STAGING_GEMINI_BACKEND=developer STAGING_GEMINI_API_KEY="$GEMINI_API_KEY"
check_backend developer
unset STAGING_AI_PROVIDER STAGING_GEMINI_BACKEND STAGING_GEMINI_API_KEY
check_backend disabled
"${compose[@]}" exec -T backend python -c '
import os
assert all(os.environ["FIRSTFRAME_" + flag] == "false" for flag in
           ("SCREENPLAY_PREVIEW", "STREAM_RECOVERY", "DRAFT_RUN_EVENTS", "VERTEX_STREAM"))'

for service in frontend backend; do
  image=$("${compose[@]}" images -q "$service")
  docker image inspect "$image" >> "$scratch/check"
  docker history --no-trunc "$image" >> "$scratch/check"
done
if grep -Fq -e "$GEMINI_API_KEY" -e "$VERTEX_PROJECT_ID" "$scratch/check" "$scratch/staging.env"; then exit 1; fi
