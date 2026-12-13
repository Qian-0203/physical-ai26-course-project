#!/usr/bin/env bash
# A/B test of the state machine on the same 40 cup layouts as the baseline
# (seed 2, unrecorded). Run on gpu01 from the repo root after syncing
# cup_stacking.py:   group/diag/ab_test.sh [label]
# Baseline result: group/logs/diag.jsonl (fixed phases, 22/40).
set -euo pipefail
label="${1:-adaptive}"
out="group/logs/diag_${label}.jsonl"
rm -f "$out" "group/logs/diag_${label}.exit"
python3 group/diag/make_diag.py
tmux new-session -d -s "diag_${label}" \
  "group/docker/run_sim.sh env DIAG_OUT=$out python scripts/datagen/generate_diag.py \
     --task HCIS-CupStacking-SingleArm-v0 --num_demos 40 --seed 2 \
     --device cuda --enable_cameras --headless > group/logs/diag_${label}.log 2>&1; \
   echo \$? > group/logs/diag_${label}.exit"
echo "started tmux session diag_${label}; when done: python3 group/diag/analyze_diag.py $out"
