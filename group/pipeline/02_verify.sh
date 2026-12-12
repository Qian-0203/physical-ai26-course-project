#!/usr/bin/env bash
# Ingest the dataset into its verification store and verify it against my_specs/ (general env).
# Usage: group/pipeline/02_verify.sh [extra verify flags, e.g. --strict]
source "$(dirname "$0")/common.sh"

mapfile -t specs < <(filled_specs)
[ "${#specs[@]}" -gt 0 ] || { echo "No filled-in spec in my_specs/ (run 00_init_specs.sh, then fill the TODOs)." >&2; exit 1; }

in_gen python scripts/store.py ingest --dataset "${DATASET_DIR}" --task "${TASK_ID}"
status=0
in_gen python scripts/store.py verify --store "${STORE_DIR}" \
    --spec "${specs[@]}" --json "${STORE_DIR}/verify.json" "$@" || status=$?
echo "verify exit code: ${status} (0 = every spec met). Figures: ${STORE_DIR}/figures/"
exit "${status}"
