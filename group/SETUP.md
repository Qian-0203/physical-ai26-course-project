# Group workspace

Everything the group adds lives in `group/` and `my_specs/`, so `git merge upstream/main`
never conflicts with course updates. Upstream files are left untouched.

## One-time setup

```bash
cp group/config.env.example group/config.env   # then fill in HF_USER, TASK, DATASET_NAME
# General env (training + verification), pick one:
make install-gen                               #   host .venv; needs gcc, cmake, ffmpeg (sudo)
group/docker/run_gen.sh --build                #   or a container, no sudo needed (used on gpu01)
group/docker/run_gen.sh                        # then, once, inside: hf auth login && wandb login
group/docker/run_sim.sh --build                # build the Isaac Lab image (~57 GB disk, slow; no make needed)
```

`group/docker/run_gen.sh` runs training/verification in a container; the pipeline
scripts use it automatically when there is no host `.venv` (force with `GEN_MODE=host|docker`).

**RTX 50xx (Blackwell, sm_120):** upstream `uv.lock` installs `torch 2.7.0+cu126`, which has
no sm_120 kernels, so training crashes on an RTX 5060/5060 Ti. `run_gen.sh` swaps in the
same torch/torchvision built for CUDA 12.8 (as the simulator image uses) and sets
`UV_NO_SYNC=1` so `uv run` does not swap it back. A host `.venv` needs the same fix:
`uv pip install --reinstall --index-url https://download.pytorch.org/whl/cu128 torch==2.7.0 torchvision==0.22.0`
and `uv run --no-sync`.

`group/docker/run_sim.sh` is `make launch-isaaclab` plus persistent shader caches,
the host HF token, and an optional command to run. Without arguments it opens a shell.

## Which environment runs what

| Step | Script | Environment |
|---|---|---|
| Copy spec templates | `group/pipeline/00_init_specs.sh [axis...]` | host |
| Record demos (state machine) | `group/pipeline/01_collect.sh <num_demos> [--resume]` | simulator (container is started automatically) |
| Ingest + verify | `group/pipeline/02_verify.sh` | general `.venv` |
| Train | `group/pipeline/03_train.sh <job_name>` | general `.venv`, GPU |
| Rollout | `group/pipeline/04_rollout.sh <job_name> [ckpt]` | simulator |
| Compare rollout vs. dataset | `group/pipeline/05_compare.sh [rollout.jsonl]` | general `.venv` |

Each script appends the exact command, time and git commit to `group/experiments/commands.log`.
Teleoperation (GUI only) is run by hand in `group/docker/run_sim.sh`; see `docs/data_collection.md`.

## Iteration loop

1. Collect → 2. verify (fix coverage gaps, re-collect with `--resume` and a **new** `COLLECT_SEED`)
→ 3. train → 4. rollout (fixed `ROLLOUT_SEED`) → 5. compare → write the row in
`group/experiments/log.md` → decide what to change next. Bump `DATASET_NAME` when the
collection design changes, so each dataset has its own store.

## Git

- `origin` = the group fork (push here), `upstream` = HCIS-lab course repo (fetch only).
- Never commit `datasets/`, `outputs/`, `checkpoints/`, `stores/`, tokens, or `group/config.env`.
