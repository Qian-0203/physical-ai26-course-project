#!/usr/bin/env bash
# Launch in a new experiment directory alongside r5/ and project/.
set -eo pipefail
root=$PWD
project=$(realpath "${PROJECT:-../project}")
source "$project/scripts/sim_env.sh"
cd "$root"
export PRIVACY_CONSENT=N PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export HF_LEROBOT_HOME="$root/../r5/datasets"
ckpt=outputs/train/r5_E_te/checkpoints/last/pretrained_model
model=$(realpath "${R5_MODEL:-../r5/$ckpt}")
for tag in 42a 46a 48 49 50 51 52 42b 46b; do
    seed=${tag:0:2}
    cd "$root"
    if test -f "$tag/complete"; then continue; fi
    mkdir "$tag"
    cd "$tag"
    ln -s "$project/scripts" scripts
    ln -s "$project/eval" eval
    mkdir -p "$ckpt"
    cp "$model"/{config.json,train_config.json,model.safetensors,policy_*.json,policy_*.safetensors} "$ckpt/"
    echo "96d1f797e7a7fb7dfcca9c67c04d0230fa8ad2f7258925a923e5de79ca6cdbb3  $ckpt/model.safetensors" | sha256sum -c -
    # The public config normalizes the original checkpoint path and repository ID.
    case "$(sha256sum "$ckpt/config.json" | cut -d ' ' -f 1)" in
        378ceebec9c84759b2235382b59e28f14b363d799f65763d2a499f2834cb546d|27bd64635c7a6db8be72f5d94e7cdf316f01ee14a4cc183eff816860f6fa4067) ;;
        *) echo "Unexpected R5 inference config" >&2; exit 1 ;;
    esac
    echo "5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf  eval/cup_stacking_eval.py" | sha256sum -c -
    sha256sum "$ckpt"/* scripts/rollout.py eval/cup_stacking_eval.py >hashes.txt
    echo "START $tag $(date -u -Is)"
    date +%s.%N >start
    python ../timed.py --task=eval/cup_stacking_eval.py --policy_type=lerobot-act \
        --policy_checkpoint_path="$ckpt" --device=cuda --enable_cameras --headless \
        --seed="$seed" --eval_rounds=50 --num_envs 4 >rollout.log 2>&1
    date +%s.%N >end
    cp outputs/rollout/*.jsonl result.jsonl
    test "$(wc -l < result.jsonl)" = 51
    test -s steps.jsonl
    grep 'Final success rate' rollout.log
    echo "DONE $tag $(date -u -Is)"
    touch complete
done
