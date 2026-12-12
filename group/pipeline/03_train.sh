#!/usr/bin/env bash
# Train a LeRobot policy on the local dataset (general env, GPU).
# Usage: group/pipeline/03_train.sh <job_name> [extra lerobot-train flags, e.g. --policy.chunk_size=50]
# Per-policy flags and memory needs: docs/lerobot_training.md.
source "$(dirname "$0")/common.sh"

job="${1:?usage: $0 <job_name> [extra flags]}"; shift
in_gen lerobot-train \
    --dataset.repo_id="${DATASET_REPO}" \
    --dataset.root="${DATASET_DIR}" \
    --policy.type="${POLICY}" \
    --policy.device=cuda \
    --policy.repo_id="${HF_USER}/${job}" \
    --batch_size="${BATCH_SIZE}" \
    --output_dir="outputs/train/${job}" \
    --job_name="${job}" \
    --wandb.enable=true \
    "$@"
