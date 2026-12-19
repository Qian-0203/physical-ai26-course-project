#!/usr/bin/env bash
# Usage in an empty experiment directory beside project/ (see README).
set -eo pipefail
w=$PWD
project=$(realpath "${PROJECT:-../project}")
base="$project/outputs/train/cup8_act/checkpoints/last/pretrained_model"
old=Qian0203/cup_stacking_r123b
new=Cody/cup_stacking_r4
mix=Cody/cup_stacking_r1234
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 WANDB_MODE=disabled HF_HUB_DISABLE_XET=1
export HF_LEROBOT_HOME="$w/datasets" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
source "$project/.venv/bin/activate"
sim() {
    source "$project/scripts/sim_env.sh"
    cd "$w"
    export HF_LEROBOT_HOME="$w/datasets" PRIVACY_CONSENT=N
}
case "$1" in
    setup)
        ln -s "$project/scripts" scripts
        ln -s "$project/eval" eval
        hf download "$old" --revision 8d7522b03842839d0beb07cb2f014493c467840e --repo-type dataset --local-dir "datasets/$old"
        ;;
    collect)
        test ! -e "datasets/$new"
        sim
        python collect.py --task HCIS-CupStacking-SingleArm-v0 --num_demos 20 --num_envs 4 --seed 904 \
            --device cuda --enable_cameras --headless --record --use_lerobot_recorder --lerobot_dataset_repo_id "$new"
        ;;
    merge)
        test ! -e "datasets/$mix"
        python check.py
        python merge_source.py
        lerobot-edit-dataset --repo_id="$mix" --operation.type=merge \
            "--operation.repo_ids=['Cody/r123b_view','$new']" --push_to_hub=false
        python check.py --merged
        ;;
    B|C)
        if [[ $1 == B ]]; then data=$old; else data=$mix; python check.py --merged; fi
        job=r4_$1
        steps=5000
        echo "a1182ba9313a7acab6a9c0074cfbac8985c271816460f0b489adcd0a0bbd96e2  $base/model.safetensors" | sha256sum -c -
        lerobot-train --dataset.repo_id="$data" --policy.path="$base" \
            --policy.optimizer_lr=1e-6 --policy.optimizer_lr_backbone=1e-6 --policy.device=cuda \
            --policy.push_to_hub=false --policy.repo_id="Cody/$job" --wandb.enable=false \
            --job_name="$job" --output_dir="outputs/train/$job" --batch_size=8 --num_workers=6 \
            --seed=1000 --steps="$steps" --save_freq="$steps" --log_freq=100 --eval_freq=0
        python "$project/group/diag/enable_te.py" "$job" last 0.01
        ;;
    eval)
        case "$2" in
            A) if [[ ! -d outputs/train/r4_A_te ]]; then
                   mkdir -p outputs/train/r4_A/checkpoints/last
                   ln -s "$base" outputs/train/r4_A/checkpoints/last/pretrained_model
                   python "$project/group/diag/enable_te.py" r4_A last 0.01
               fi ;;
            B|C) ;;
            *) exit 2 ;;
        esac
        sim
        mkdir -p results
        out="results/$2-$3.jsonl"
        test ! -e "$out"
        touch results/start
        python scripts/rollout.py --task=eval/cup_stacking_eval.py --policy_type=lerobot-act \
            --policy_checkpoint_path="outputs/train/r4_${2}_te/checkpoints/last/pretrained_model" \
            --device=cuda --enable_cameras --headless --seed="$3" --eval_rounds=50 --num_envs 4
        mapfile -t files < <(find outputs/rollout -name '*.jsonl' -newer results/start)
        test "${#files[@]}" = 1
        test "$(grep -c '"episode":' "${files[0]}")" = 50
        cp "${files[0]}" "$out"
        ;;
    *) exit 2 ;;
esac
