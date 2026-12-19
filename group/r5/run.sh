#!/usr/bin/env bash
set -eo pipefail
w=$PWD
project=$(realpath "${PROJECT:-../project}")
prev=$(realpath "${PREV:-../r4}")
base="$prev/outputs/train/r4_C/checkpoints/last/pretrained_model"
old=Cody/cup_stacking_r1234
new=Cody/cup_stacking_r5
mix=Cody/cup_stacking_r12345
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 WANDB_MODE=disabled
export HF_LEROBOT_HOME="$w/datasets" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
source "$project/.venv/bin/activate"
sim() {
    source "$project/scripts/sim_env.sh"
    cd "$w"
    export HF_LEROBOT_HOME="$w/datasets" PRIVACY_CONSENT=N
}
case "$1" in
    setup)
        mkdir -p datasets/Cody outputs/train results
        ln -s "$project/scripts" scripts
        ln -s "$project/eval" eval
        ln -s "$prev/datasets/$old" "datasets/$old"
        ln -s "$prev/outputs/train/r4_C_te" outputs/train/r4_C_te
        ;;
    collect)
        test ! -e "datasets/$new"
        sim
        python collect.py --task HCIS-CupStacking-SingleArm-v0 --num_demos 32 --num_envs 4 --seed 905 \
            --device cuda --enable_cameras --headless --record --use_lerobot_recorder --lerobot_dataset_repo_id "$new"
        ;;
    merge)
        test ! -e "datasets/$mix"
        python check.py
        lerobot-edit-dataset --repo_id="$mix" --operation.type=merge \
            "--operation.repo_ids=['$old','$new']" --push_to_hub=false
        python check.py --merged
        ;;
    D|E)
        if [[ $1 == D ]]; then data=$old; else data=$mix; python check.py --merged; fi
        job=r5_$1
        echo "75f7cb39f3f570502a90cfa47ffb4c5b859e1053340cde926eac3fd78606e990  $base/model.safetensors" | sha256sum -c -
        lerobot-train --dataset.repo_id="$data" --policy.path="$base" \
            --policy.optimizer_lr=1e-6 --policy.optimizer_lr_backbone=1e-6 --policy.device=cuda \
            --policy.push_to_hub=false --policy.repo_id="Cody/$job" --wandb.enable=false \
            --job_name="$job" --output_dir="outputs/train/$job" --batch_size=8 --num_workers=6 \
            --seed=1000 --steps=5000 --save_freq=5000 --log_freq=100 --eval_freq=0
        python "$project/group/diag/enable_te.py" "$job" last 0.01
        ;;
    eval)
        case "$2" in
            C) job=r4_C_te ;;
            D|E) job=r5_${2}_te ;;
            *) exit 2 ;;
        esac
        sim
        mkdir -p results
        out="results/$2-$3.jsonl"
        test ! -e "$out"
        touch results/start
        python scripts/rollout.py --task=eval/cup_stacking_eval.py --policy_type=lerobot-act \
            --policy_checkpoint_path="outputs/train/$job/checkpoints/last/pretrained_model" \
            --device=cuda --enable_cameras --headless --seed="$3" --eval_rounds=50 --num_envs 4
        mapfile -t files < <(find outputs/rollout -name '*.jsonl' -newer results/start)
        test "${#files[@]}" = 1
        test "$(grep -c '"episode":' "${files[0]}")" = 50
        cp "${files[0]}" "$out"
        ;;
    *) exit 2 ;;
esac
