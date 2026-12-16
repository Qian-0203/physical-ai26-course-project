"""Make a temporal-ensembling copy of an ACT checkpoint (inference only, no retraining).

Usage (from the repository root, any Python 3):
    python group/diag/enable_te.py <job> [step] [coeff]

    job    training job under outputs/train/, e.g. act_r12
    step   checkpoint folder, default last (e.g. 100000)
    coeff  temporal_ensemble_coeff, default 0.01 (the ACT paper's value)

Reads  outputs/train/<job>/checkpoints/<step>/pretrained_model
Writes outputs/train/<job>_te/checkpoints/last/pretrained_model           (step = last)
       outputs/train/<job>_<step/1000>k_te/checkpoints/last/pretrained_model (e.g. act_r123b_100k_te)
The weights are hard-linked (no extra disk) when possible; only config.json changes:
temporal_ensemble_coeff -> coeff, n_action_steps -> 1.

Then evaluate it like any other job:
    source scripts/sim_env.sh
    group/pipeline/04_rollout.sh <new job> last --num_envs 4
"""
import json
import os
import shutil
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) > 1 else 1)
    job = sys.argv[1]
    step = sys.argv[2] if len(sys.argv) > 2 else "last"
    coeff = float(sys.argv[3]) if len(sys.argv) > 3 else 0.01

    src = (Path("outputs/train") / job / "checkpoints" / step / "pretrained_model").resolve()
    if not (src / "config.json").is_file():
        sys.exit(f"No checkpoint at {src} (run from the repository root).")
    config = json.loads((src / "config.json").read_text())
    if config.get("type") != "act":
        sys.exit(f"{src} is a '{config.get('type')}' checkpoint; temporal ensembling is ACT only.")

    new_job = f"{job}_te" if step == "last" else f"{job}_{int(step) // 1000}k_te"
    dst = Path("outputs/train") / new_job / "checkpoints" / "last" / "pretrained_model"
    if dst.exists():
        sys.exit(f"{dst} already exists; remove it first.")
    dst.mkdir(parents=True)

    for f in src.iterdir():
        if f.name == "config.json" or not f.is_file():
            continue
        try:
            os.link(f, dst / f.name)  # same weights, no extra disk
        except OSError:
            shutil.copy2(f, dst / f.name)

    config["temporal_ensemble_coeff"] = coeff
    config["n_action_steps"] = 1
    (dst / "config.json").write_text(json.dumps(config, indent=4))
    (dst.parents[2] / "README.txt").write_text(
        f"Copy of {os.path.relpath(src)} (weights hard-linked when possible).\n"
        f"Only change: config.json temporal_ensemble_coeff -> {coeff}, n_action_steps -> 1 "
        "(inference-time, no retraining).\n"
    )
    print(f"Wrote {dst}")
    print(f"chunk_size={config.get('chunk_size')}, n_action_steps=1, temporal_ensemble_coeff={coeff}")
    print(f"Evaluate: group/pipeline/04_rollout.sh {new_job} last --num_envs 4")


if __name__ == "__main__":
    main()
