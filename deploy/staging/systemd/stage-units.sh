#!/usr/bin/env bash
# Run from a trusted dev checkout after deployment. Never start or enable a service here.
set -euo pipefail
repo=thomasMinh1995/firstframe-ai
fail() { echo "$1" >&2; exit 1; }
sha=$(gh api "repos/$repo/git/ref/heads/dev" --jq .object.sha)
[[ $sha =~ ^[0-9a-f]{40}$ && $sha == "$(git rev-parse HEAD)" ]] || fail "Check out current dev first"
status=$(gh run list -R "$repo" --workflow staging.yml --branch dev --event push --commit "$sha" \
  --limit 1 --json conclusion --jq '.[0].conclusion')
[[ $status == success ]] || fail "Wait for the successful staging deploy"
enabled=$(gh api --paginate "repos/$repo/actions/variables" \
  --jq '.variables[] | select(.name=="FIRSTFRAME_CLEANUP_SCHEDULE_ENABLED") | .value')
[[ ${enabled:-false} == false ]] || fail "Turn off the GitHub cleanup schedule first"

# Read fixed files from the approved commit, never from the working tree.
name=firstframe-staging-cleanup
tool=$(git show "$sha:deploy/staging/cleanup.py" | shasum -a 256 | cut -d' ' -f1)
service=$(git show "$sha:deploy/staging/systemd/$name.service" | base64 | tr -d '\n')
timer=$(git show "$sha:deploy/staging/systemd/$name.timer" | base64 | tr -d '\n')
[[ -n $service && -n $timer ]] || fail "Missing unit files"

gcloud compute ssh firstframe-staging --project firstframe-staging --zone asia-southeast1-b \
  --tunnel-through-iap --quiet --command="sudo -n bash -s -- $sha $tool $service $timer" <<'REMOTE'
set -euo pipefail
test "$(hostname -s)" = firstframe-staging
umask 077
name=firstframe-staging-cleanup
tool=/srv/firstframe-staging/maintenance/cleanup.py
echo "$2  $tool" | sha256sum -c --status
report=$(/usr/bin/python3 -IB "$tool" --timer dry-run)
/usr/bin/python3 -I -c '
import json, sys
r = json.load(sys.stdin)
if r.get("status") != "ok" or (r["current"], r["depth"], r["removed"], r["blockers"]) != (sys.argv[1], "full", [], []):
    sys.exit("Check the serving release and timer dry-run before installation")
print(json.dumps(r))
' "$1" <<< "$report"

tmp=$(mktemp -d)
trap 'rm -f "$tmp/$name.service" "$tmp/$name.timer"; rmdir "$tmp"' EXIT
printf %s "$3" | base64 -d > "$tmp/$name.service"
printf %s "$4" | base64 -d > "$tmp/$name.timer"
systemd-analyze verify "$tmp/$name.service" "$tmp/$name.timer"
for unit in "$name.service" "$name.timer"; do
  dest=/etc/systemd/system/$unit
  test ! -L "$dest"
  if [[ -e $dest ]]; then cmp "$tmp/$unit" "$dest"; else install -m 0644 "$tmp/$unit" "$dest"; fi
done
systemctl daemon-reload
REMOTE
