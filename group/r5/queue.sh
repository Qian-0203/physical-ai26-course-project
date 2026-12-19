#!/usr/bin/env bash
# Run from the experiment root. Each queue uses its own simulator log directory.
set -eo pipefail
export PROJECT=$(realpath "${PROJECT:-../project}")
export PREV=$(realpath "${PREV:-../r4}")
root=$PWD
slot=$1
shift
mkdir -p "$slot/outputs" "$slot/results"
cd "$slot"
[[ -L scripts ]] || ln -s "$PROJECT/scripts" scripts
[[ -L eval ]] || ln -s "$PROJECT/eval" eval
[[ -L outputs/train ]] || ln -s "$root/outputs/train" outputs/train
for pair in "$@"; do
    key=${pair%-*}
    seed=${pair#*-}
    test ! -e "$root/results/$pair.jsonl"
    date
    bash "$root/run.sh" eval "$key" "$seed" >"$root/$pair.log" 2>&1
    cp "results/$pair.jsonl" "$root/results/"
    echo "finished $pair"
done
date
