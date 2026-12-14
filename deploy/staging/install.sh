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
if [[ -n "${gemini_key:-}" ]]; then
  {
    printf 'STAGING_AI_PROVIDER=gemini\nSTAGING_GEMINI_API_KEY=%s\nGEMINI_MODEL=%s\n' "$gemini_key" "$gemini_model"
    printf 'GEMINI_TIMEOUT_SECONDS=%s\nGEMINI_MAX_CALLS=%s\nGEMINI_RUN_OUTPUT_TOKENS=%s\n' \
      "$gemini_timeout" "$gemini_calls" "$gemini_tokens"
  } >> "$release/staging.env"
  unset gemini_key
fi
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
  local expected=disabled
  if grep -qx STAGING_AI_PROVIDER=gemini "$release/staging.env"; then expected=configured; fi
  compose "$release" exec -T backend python -c \
    'import os, sys; from app.api.routes.health import ai_status; sys.exit([ai_status()["status"], os.environ["FIRSTFRAME_RELEASE"]] != sys.argv[1:])' "$expected" "$revision" &&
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
