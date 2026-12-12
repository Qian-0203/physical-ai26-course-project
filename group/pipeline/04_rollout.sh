#!/usr/bin/env bash
# Evaluate a trained checkpoint with the task's evaluation file (simulator env).
# Usage: group/pipeline/04_rollout.sh <job_name> [checkpoint=last] [extra rollout.py flags]
# Writes outputs/rollout/<timestamp>.jsonl (used by 05_compare.sh).
source "$(dirname "$0")/common.sh"

job="${1:?usage: $0 <job_name> [checkpoint] [extra flags]}"; shift
ckpt="${1:-last}"; [ "$#" -gt 0 ] && shift
in_sim python scripts/rollout.py \
    --task="${EVAL_FILE}" \
    --policy_type="lerobot-${POLICY}" \
    --policy_checkpoint_path="outputs/train/${job}/checkpoints/${ckpt}/pretrained_model" \
    --device=cuda --enable_cameras --headless \
    --seed="${ROLLOUT_SEED}" \
    --eval_rounds="${EVAL_ROUNDS}" \
    "$@"
