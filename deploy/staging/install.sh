#!/usr/bin/env bash
set -euo pipefail

root=/srv/firstframe-staging
mountpoint -q "$root/data" || { echo "Mount the staging Persistent Disk at $root/data." >&2; exit 1; }
test -d "$root/data/backend"
mkdir -p "$root/releases"
release=$(mktemp -d "$root/releases/release.XXXXXX")
tar --no-same-owner --no-overwrite-dir -xf "$1" -C "$release"
# These variables arrive over SSH stdin after the build. Keep them with this release for rollback.
if [[ -n "${lf_url:-}" ]]; then
  chmod 600 "$release/staging.env"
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
  local host base
  host=$(sed -n 's/^STAGING_HOST=//p' "$release/staging.env")
  base="https://$host"
  local tls=(--silent --show-error --resolve "$host:443:127.0.0.1" --connect-timeout 5 --max-time 10)
  curl "${tls[@]}" --fail --retry 10 --retry-delay 4 --retry-all-errors "$base/health" &&
    curl "${tls[@]}" --fail --output /dev/null "$base/" &&
    test "$(curl "${tls[@]}" --output /dev/null --write-out '%{http_code}' "$base/api/auth/me")" = 401
}

if start "$release" && probe; then
  if [[ -n "$previous" ]]; then ln -sfn "$previous" "$root/previous"; fi
  ln -sfn "$release" "$root/current"
  sed -n 's/^FIRSTFRAME_SHA=/Deployed /p' "$release/staging.env"
else
  echo "Staging release failed." >&2
  if [[ -n "$previous" ]]; then
    start "$previous"
  else
    compose "$release" stop
  fi
  exit 1
fi
