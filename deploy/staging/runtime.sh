#!/usr/bin/env bash
# Pipe to the remote installer only. No secrets in the archive, argv or a terminal.
set -euo pipefail
[[ ! -t 1 ]] || exit 1
if [[ "${STAGING_AI_PROVIDER:-disabled}" != disabled ]]; then
  [[ "$STAGING_AI_PROVIDER" == gemini && "$GEMINI_MODEL" =~ ^gemini-[a-zA-Z0-9][a-zA-Z0-9._-]{0,126}$ ]] || exit 1
  [[ "$GEMINI_API_KEY" =~ ^[a-zA-Z0-9_.-]+$ ]] || exit 1
  [[ "$GEMINI_TIMEOUT_SECONDS" =~ ^[1-9][0-9]{0,2}$ && "$GEMINI_MAX_CALLS" =~ ^[1-9][0-9]?$ ]] || exit 1
  [[ "$GEMINI_RUN_OUTPUT_TOKENS" =~ ^[1-9][0-9]{0,5}$ ]] || exit 1
  (( GEMINI_TIMEOUT_SECONDS <= 180 && GEMINI_MAX_CALLS <= 32 &&
     GEMINI_RUN_OUTPUT_TOKENS >= GEMINI_MAX_CALLS && GEMINI_RUN_OUTPUT_TOKENS <= 131072 )) || exit 1
  printf 'gemini_key=%q\ngemini_model=%q\ngemini_timeout=%q\ngemini_calls=%q\ngemini_tokens=%q\n' \
    "$GEMINI_API_KEY" "$GEMINI_MODEL" "$GEMINI_TIMEOUT_SECONDS" "$GEMINI_MAX_CALLS" "$GEMINI_RUN_OUTPUT_TOKENS"
fi
