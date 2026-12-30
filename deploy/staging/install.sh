#!/usr/bin/env bash
set -euo pipefail

root=/srv/firstframe-staging
mountpoint -q "$root/data" || { echo "Mount the staging Persistent Disk at $root/data." >&2; exit 1; }
test -d "$root/data/backend"
release=$2
tar --no-same-owner --no-overwrite-dir -xf "$1" -C "$release"
test "$(sed -n 's/^FIRSTFRAME_SHA=//p' "$release/staging.env")" = "$3"
# These variables arrive over SSH stdin after the build. Keep them with this release for rollback.
chmod 600 "$release/staging.env"
if [[ -n "${gemini_backend:-}" ]]; then
  {
    case "$gemini_backend" in
      developer) printf 'STAGING_GEMINI_API_KEY=%s\n' "${gemini_key:?}" ;;
      vertex) printf 'STAGING_VERTEX_PROJECT_ID=%s\nSTAGING_VERTEX_LOCATION=%s\n' "${vertex_project:?}" "${vertex_location:?}" ;;
      *) exit 1 ;;
    esac
    printf 'STAGING_AI_PROVIDER=gemini\nSTAGING_GEMINI_BACKEND=%s\nGEMINI_MODEL=%s\n' "$gemini_backend" "$gemini_model"
    printf 'GEMINI_TIMEOUT_SECONDS=%s\nGEMINI_MAX_CALLS=%s\nGEMINI_RUN_OUTPUT_TOKENS=%s\n' \
      "$gemini_timeout" "$gemini_calls" "$gemini_tokens"
    if [[ -n "${stage_models:-}" ]]; then
      printf 'FIRSTFRAME_STAGE_MODELS=%s\n' "$stage_models"
    fi
  } >> "$release/staging.env"
  unset gemini_key vertex_project vertex_location
fi
# Compose prioritizes the shell over --env-file. Always use the selected release, also on rollback.
unset FIRSTFRAME_SCREENPLAY_PDF_IMPORT NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT
unset STAGING_STREAMING_UI FIRSTFRAME_SCREENPLAY_IMPORT NEXT_PUBLIC_SCREENPLAY_IMPORT
unset STAGING_AI_PROVIDER STAGING_GEMINI_BACKEND STAGING_GEMINI_API_KEY STAGING_VERTEX_PROJECT_ID STAGING_VERTEX_LOCATION
unset FIRSTFRAME_STAGE_MODELS GEMINI_MODEL GEMINI_TIMEOUT_SECONDS GEMINI_MAX_CALLS GEMINI_RUN_OUTPUT_TOKENS
if [[ -n "${lf_url:-}" ]]; then
  {
    printf 'FIRSTFRAME_LANGFUSE_ENABLED=true\nLANGFUSE_BASE_URL=%s\n' "$lf_url"
    printf 'LANGFUSE_PUBLIC_KEY=%s\nLANGFUSE_SECRET_KEY=%s\n' "$lf_public" "$lf_secret"
  } >> "$release/staging.env"
  unset lf_url lf_public lf_secret
fi
docker image load --input "$release/images.tar.gz"
rm "$release/images.tar.gz"
previous=$(readlink "$root/current" || true)

compose() {
  local directory=$1
  shift
  docker compose -p firstframe-staging --env-file "$directory/staging.env" -f "$directory/compose.staging.yaml" "$@"
}

start() {
  compose "$1" up --wait --wait-timeout 60 --pull never --no-build
}

probe() {
  local release=$1 host base revision
  revision=$(sed -n 's/^FIRSTFRAME_SHA=//p' "$release/staging.env")
  host=$(sed -n 's/^STAGING_HOST=//p' "$release/staging.env")
  base="https://$host"
  local tls=(--silent --show-error --resolve "$host:443:127.0.0.1" --connect-timeout 5 --max-time 10)
  local expected=disabled backend="" streaming=legacy routes
  local import_flag=legacy
  if grep -Eq '^(NEXT_PUBLIC|FIRSTFRAME)_SCREENPLAY_IMPORT=' "$release/staging.env"; then
    import_flag=$(sed -n 's/^FIRSTFRAME_SCREENPLAY_IMPORT=//p' "$release/staging.env")
    [[ "$import_flag" == true || "$import_flag" == false ]] || return 1
    [[ "$(sed -n 's/^NEXT_PUBLIC_SCREENPLAY_IMPORT=//p' "$release/staging.env")" == "$import_flag" ]] || return 1
  fi
  local pdf_flag=legacy
  if grep -Eq '^(NEXT_PUBLIC|FIRSTFRAME)_SCREENPLAY_PDF_IMPORT=' "$release/staging.env"; then
    pdf_flag=$(sed -n 's/^FIRSTFRAME_SCREENPLAY_PDF_IMPORT=//p' "$release/staging.env")
    [[ "$pdf_flag" == true || "$pdf_flag" == false ]] || return 1
    [[ "$pdf_flag" != true || "$import_flag" == true ]] || return 1
    [[ "$(sed -n 's/^NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT=//p' "$release/staging.env")" == "$pdf_flag" ]] || return 1
  fi
  routes=$(sed -n 's/^FIRSTFRAME_STAGE_MODELS=//p' "$release/staging.env")
  if grep -q '^STAGING_STREAMING_UI=' "$release/staging.env"; then
    streaming=$(sed -n 's/^STAGING_STREAMING_UI=//p' "$release/staging.env")
    [[ "$streaming" == true || "$streaming" == false ]] || return 1
  fi
  if grep -qx STAGING_AI_PROVIDER=gemini "$release/staging.env"; then
    expected=configured
    backend=$(sed -n 's/^STAGING_GEMINI_BACKEND=//p' "$release/staging.env")
    backend=${backend:-developer}  # Releases from before #601 used Developer exclusively.
  fi
  compose "$release" exec -T backend python -c \
    'import os, sys
from app.api.routes.health import ai_status
status = ai_status()
expected_routes = dict(pair.split("=gemini:", 1) for pair in sys.argv[5].split(",") if pair)
if status.get("stage_models", {}) != expected_routes:
    sys.exit(1)
backend = status.get("gemini_backend", "developer") if status.get("provider") == "gemini" else ""
if backend != "developer" and os.getenv("GEMINI_API_KEY"):
    sys.exit(1)
if backend != "vertex" and (os.getenv("VERTEX_PROJECT_ID") or os.getenv("VERTEX_LOCATION")):
    sys.exit(1)
if sys.argv[6] != "legacy" and os.getenv("FIRSTFRAME_SCREENPLAY_IMPORT") != sys.argv[6]:
    sys.exit(1)
if sys.argv[7] != "legacy" and os.getenv("FIRSTFRAME_SCREENPLAY_PDF_IMPORT") != sys.argv[7]:
    sys.exit(1)
streaming = sys.argv[4]
if streaming != "legacy":
    for flag in ("STRUCTURED_STREAM", "STREAM_BLOCKS", "SCREENPLAY_PREVIEW", "DRAFT_RUN_EVENTS",
                 "STREAM_RECOVERY", "VERTEX_STREAM"):
        if os.getenv("FIRSTFRAME_" + flag) != streaming:
            sys.exit(1)
    if streaming == "true" and backend == "vertex" and status.get("model") != os.getenv("FIRSTFRAME_VERTEX_PREVIEW_MODEL"):
        sys.exit(1)
sys.exit([status["status"], backend, os.environ["FIRSTFRAME_RELEASE"]] != sys.argv[1:4])' "$expected" "$backend" "$revision" "$streaming" "$routes" "$import_flag" "$pdf_flag" &&
    status 200 "$base/health" --fail --retry 10 --retry-delay 4 --retry-all-errors &&
    status 200 "$base/" && status 401 "$base/api/auth/me"
}

status() {
  local code
  code=$(curl "${tls[@]}" --output /dev/null --write-out '%{http_code}' "${@:2}") && test "$code" = "$1"
}

echo switching
if start "$release" && probe "$release"; then
  if [[ -n "$previous" ]]; then ln -sfn "$previous" "$root/previous"; fi
  ln -sfn "$release" "$root/current"
  echo "probe=200/200/401"
else
  rc=$?
  if [[ -n "$previous" ]]; then
    if start "$previous" && probe "$previous"; then echo rollback=success; else echo rollback=failed; fi
  else
    compose "$release" stop || true
    echo rollback=failed
  fi
  exit "$rc"
fi
# End of complete installer
