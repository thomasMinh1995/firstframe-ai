#!/usr/bin/env bash
# Pipe to the remote installer only. No secrets in the archive, argv or a terminal.
set -euo pipefail
export LC_ALL=C
[[ ! -t 1 ]] || exit 1
if [[ "${STAGING_AI_PROVIDER:-disabled}" != disabled ]]; then
  [[ "$STAGING_AI_PROVIDER" == gemini && "$GEMINI_MODEL" =~ ^gemini-[a-zA-Z0-9][a-zA-Z0-9._-]{0,126}$ ]] || exit 1
  [[ "$GEMINI_TIMEOUT_SECONDS" =~ ^[1-9][0-9]{0,2}$ && "$GEMINI_MAX_CALLS" =~ ^[1-9][0-9]?$ ]] || exit 1
  [[ "$GEMINI_RUN_OUTPUT_TOKENS" =~ ^[1-9][0-9]{0,5}$ ]] || exit 1
  (( GEMINI_TIMEOUT_SECONDS <= 180 && GEMINI_MAX_CALLS <= 32 &&
     GEMINI_RUN_OUTPUT_TOKENS >= GEMINI_MAX_CALLS && GEMINI_RUN_OUTPUT_TOKENS <= 131072 )) || exit 1
  if [[ -n "${FIRSTFRAME_STAGE_MODELS:-}" ]]; then
    [[ "$FIRSTFRAME_STAGE_MODELS" =~ ^[a-zA-Z0-9_:.,=-]+$ && "$FIRSTFRAME_STAGE_MODELS" != *, ]] || exit 1
    IFS=, read -ra entries <<< "$FIRSTFRAME_STAGE_MODELS"
    seen=,
    for entry in "${entries[@]}"; do
      [[ "$entry" =~ ^(planner|scene_generation|outline_cut_review|writer|critic)=gemini:gemini-[a-zA-Z0-9][a-zA-Z0-9._-]{0,126}$ ]] || exit 1
      [[ "$seen" != *,"${entry%%=*}",* ]] || exit 1
      seen+="${entry%%=*},"
    done
  fi
  case "${GEMINI_BACKEND-developer}" in
    developer)
      [[ "${GEMINI_API_KEY:-}" =~ ^[a-zA-Z0-9_.-]+$ ]] || exit 1
      printf 'gemini_backend=developer\ngemini_key=%q\n' "$GEMINI_API_KEY" ;;
    vertex)
      [[ "${VERTEX_PROJECT_ID:-}" =~ ^[a-z][a-z0-9-]{4,28}[a-z0-9]$ && "${VERTEX_LOCATION:-}" == global ]] || exit 1
      printf 'gemini_backend=vertex\nvertex_project=%q\nvertex_location=%q\n' "$VERTEX_PROJECT_ID" "$VERTEX_LOCATION" ;;
    *) exit 1 ;;
  esac
  printf 'gemini_model=%q\ngemini_timeout=%q\ngemini_calls=%q\ngemini_tokens=%q\n' \
    "$GEMINI_MODEL" "$GEMINI_TIMEOUT_SECONDS" "$GEMINI_MAX_CALLS" "$GEMINI_RUN_OUTPUT_TOKENS"
  printf 'stage_models=%q\n' "${FIRSTFRAME_STAGE_MODELS:-}"
fi
