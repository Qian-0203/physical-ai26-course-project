#!/usr/bin/env bash
# Record demonstrations with the task's scripted state machine (simulator env).
# Usage: group/pipeline/01_collect.sh <num_demos> [--resume] [extra generate.py flags]
#   num_demos counts attempts; only successful ones are saved.
# Teleoperation instead: see docs/data_collection.md (scripts/teleop.py, GUI only).
source "$(dirname "$0")/common.sh"

num_demos="${1:?usage: $0 <num_demos> [--resume] [extra flags]}"; shift

# The same seed replays the same object positions and lighting, so a --resume
# round with a reused seed only adds duplicates. Refuse that.
if [ -f "${CMD_LOG}" ] && grep -F -- "--lerobot_dataset_repo_id ${DATASET_REPO}" "${CMD_LOG}" \
        | grep -q -F -- "--seed ${COLLECT_SEED} "; then
    echo "COLLECT_SEED=${COLLECT_SEED} was already used for ${DATASET_REPO}; set a new one in group/config.env." >&2
    exit 1
fi
in_sim python scripts/datagen/generate.py \
    --task "${TASK_ID}" \
    --num_demos "${num_demos}" \
    --seed "${COLLECT_SEED}" \
    --device cuda --enable_cameras --headless \
    --record --use_lerobot_recorder \
    --lerobot_dataset_repo_id "${DATASET_REPO}" \
    "$@"
