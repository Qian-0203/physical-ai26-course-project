#!/usr/bin/env bash
# Run in an empty directory with PROJECT and R5_MODEL set as in README.md.
set -eo pipefail
root=$PWD
project=$(realpath "${PROJECT:?Set PROJECT to the course repository}")
model=$(realpath "${R5_MODEL:?Set R5_MODEL to the published ACT R5 directory}")
source "$project/scripts/sim_env.sh"
cd "$root"
export PRIVACY_CONSENT=N PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export VIDEO_OUT="$root/seed42"
ckpt=outputs/train/r5_E_te/checkpoints/last/pretrained_model
mkdir scripts outputs
mkdir -p "$ckpt"
cp "$model"/{config.json,train_config.json,model.safetensors,policy_*.json,policy_*.safetensors} "$ckpt/"
cp "$project/scripts/rollout.py" scripts/
ln -s "$project/eval" eval
echo "96d1f797e7a7fb7dfcca9c67c04d0230fa8ad2f7258925a923e5de79ca6cdbb3  $ckpt/model.safetensors" | sha256sum -c -
echo "5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf  eval/cup_stacking_eval.py" | sha256sum -c -
echo "0179bb5a0c15afca50319fa4117fd15bd1ef864ec13d9b418b9561abe7fcbe41  scripts/rollout.py" | sha256sum -c -
case "$(sha256sum "$ckpt/config.json" | cut -d ' ' -f 1)" in
    378ceebec9c84759b2235382b59e28f14b363d799f65763d2a499f2834cb546d|27bd64635c7a6db8be72f5d94e7cdf316f01ee14a4cc183eff816860f6fa4067) ;;
    *) echo "Unexpected R5 inference config" >&2; exit 1 ;;
esac
# Skip frames after the first termination of each environment in the batch.
python "$project/group/diag/make_video.py"
sed -i '/^    for e in range(batch):$/a\        if done_mask[e].item(): continue' scripts/rollout_video.py
sed -i 's/def _vid_add(obs, batch, step):/def _vid_add(obs, batch, step, done_mask):/;s/batch, _vstep);/batch, _vstep, done_mask);/' scripts/rollout_video.py
echo "70b37a78cca7c1025b5afb9bdc5c411396bff6129b1df40cd79096d82ea17a65  scripts/rollout_video.py" | sha256sum -c -
sha256sum "$ckpt"/* scripts/rollout*.py eval/cup_stacking_eval.py > hashes.txt
date +%s.%N > start
python scripts/rollout_video.py --task=eval/cup_stacking_eval.py --policy_type=lerobot-act \
    --policy_checkpoint_path="$ckpt" --device=cuda --enable_cameras --headless \
    --seed=42 --eval_rounds=50 --num_envs 4 > rollout.log 2>&1
date +%s.%N > end
cp outputs/rollout/*.jsonl result.jsonl
test "$(wc -l < result.jsonl)" = 51
test "$(find seed42 -name '*.mp4' | wc -l)" = 50
grep 'Final success rate' rollout.log
touch complete
