#!/usr/bin/env bash
# Compare a rollout log with the dataset store, against the same specs (general env).
# Usage: group/pipeline/05_compare.sh [rollout_log=latest in outputs/rollout/] [extra flags]
# Run 02_verify.sh first: verify deletes earlier compare results of its specs.
source "$(dirname "$0")/common.sh"

log="${1:-$(ls -t outputs/rollout/*.jsonl 2>/dev/null | head -1)}"; [ "$#" -gt 0 ] && shift
[ -n "${log}" ] && [ -f "${log}" ] || { echo "No rollout log found." >&2; exit 1; }
mapfile -t specs < <(filled_specs)
[ "${#specs[@]}" -gt 0 ] || { echo "No filled-in spec in my_specs/." >&2; exit 1; }

echo "Comparing ${log}"
in_gen python scripts/store.py compare --store "${STORE_DIR}" \
    --spec "${specs[@]}" --rollout-log "${log}" "$@"
