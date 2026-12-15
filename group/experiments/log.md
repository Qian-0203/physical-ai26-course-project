# Experiment log

One row per iteration of record → verify → train → rollout → compare.
Record the Hugging Face commit hash of every dataset and checkpoint you report (PDF §4.5).
Exact commands with timestamps and git commit are appended to `commands.log` by the pipeline scripts.

## Iterations

| It | Dataset (HF repo @ commit) | Episodes (SM / teleop / own) | Collect seeds | Specs met? | Policy + key hparams | Checkpoint (HF @ commit) | Rollout seed / N | Success (all) | Success in-dist / out-dist | Decision for next iteration |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `Qian0203/cup_stacking_r1` @ `8e0a504` (public) | 125 / 0 / 0 | 3 | No: pose blue 6/16 pink 4/16, light 2/9, color refs 3/10 | Diffusion Policy, 100k steps, batch 8 (`dp_r1`) | local `outputs/train/dp_r1` (not uploaded) | 42 / 50 | **2/50 (4%)** | pose 0/5 in vs 2/45 out; all axes 0/0 in | Collect r2 over the eval ranges |
| 2 | `Qian0203/cup_stacking_r2` (local, not uploaded) | 244 / 0 / 0 (452 attempts) | 4 | Light 9/9, refs met; pose blue 15/16 (far corner x 8.80-8.85, y 6.53-6.58 empty), pink 16/16 | Diffusion Policy, 100k steps, batch 8 (`dp_r2`, r2 only) | local `outputs/train/dp_r2` (not uploaded) | not rolled out | | | Train on r1 + r2 merged instead |
| 2b | `Qian0203/cup_stacking_r12` @ `c151349` (public) = r1 + r2 merged | 369 / 0 / 0 | 3, 4 | Not verified as one store; its r2 part is the row above | Diffusion Policy, 100k steps, batch 8 (`dp_r12`) | local `outputs/train/dp_r12` (not uploaded) | 42 / 50 | **35/50 (70%)** | No compare yet. By hand: blue in the empty far-corner cell 0/4; cups < 15 cm apart 2/5 | Upload data + checkpoints; optional: roll out `dp_r2` to separate coverage from dataset size |

## Data collection notes (before iteration 1)

All runs on gpu01 (RTX 5060 Ti 16 GB), state machine, headless. Logs in `group/logs/` on gpu01 (not committed).

| Run | Ranges | Seed | Recorded | Attempts | Successes | Note |
|---|---|---|---|---|---|---|
| Smoke test | original | — | no | 1 | 1 | environment works |
| Widened test | eval ranges (commit 1b4bd3a) | 1 | no | 10 | 9 | |
| Pilot `cup_stacking_it1` | eval ranges | 1 | yes | 50 | 28 | dataset loads; 28 eps, 16 660 frames, 60 fps |
| Diagnostic (baseline) | eval ranges | 2 | no | 40 | 22 | per-phase positions logged (`group/diag/`) |
| A/B try 1: adaptive phases | eval ranges | 2 | no | 2 | 0 | phase 5 pushed 120 steps; cup slid off the rim |
| A/B try 2: adaptive phases | eval ranges | 2 | no | 15 | 5 | phases ended early; grasp ~1.5 cm higher; cup knocked off after release (baseline 10/15) |
| A/B try 3: adaptive, min = original lengths | eval ranges | 2 | no | 15 | 8 | baseline 10/15 on the same layouts |

Failure analysis of the baseline diagnostic (state machine with fixed phase lengths, eval ranges):
- 12/18 failures: missed grasp. The gripper had not finished descending when the fixed-length
  approach phase ended (11 cm above the cup vs 7.8 cm in successes); blue cup at the far edge
  (y 6.53-6.58: 2/14 success) or left edge (x 8.80-8.85: 2/11).
- 6/18 failures: released off-centre or the cup tipped; cups > 0.24 m apart: 3/15 success.
- Consequence: successful demos under-cover the far corner of the eval area.

Tried: end each phase when the gripper reaches its target (`_ADAPTIVE_PHASES` in
`cup_stacking.py`, written by the group). It fixed the far-edge grasps but caused new failures
after release and never beat the fixed timeline, so it is switched off.

Decision: go back to the original (non-widened) collection ranges for round 1
(`cup_stacking_r1`, seed 3, 160 attempts, `--num_envs 4`). The coverage gap versus the eval
area is a known limitation to evaluate and discuss in the report.

Result: 125/160 saved (78%), 74 375 frames, 60 fps, 9.9 s per episode, 768 MB; ingested into
`stores/cup_stacking_r1`. Start positions: blue x 8.907-9.002, y 6.474-6.567; pink x 9.094-9.124,
y 6.453-6.483; light 4513-5500 / 5303-5883 K. About 2.3 min per round of 4 envs (~95 min total).

## Notes per iteration

### Iteration 1
- Hypothesis:
- What changed vs. previous:
- Verify report summary (violations / warnings):
- Compare report summary + hints:
- Failure cases seen in rollout (screenshots → `group/report/figs/`):
- Conclusion:

## Round 1 rollout notes (12/14)

- The first rollout (12/13, damping 4) gave 3/50 and is superseded by the TA's fix
  (upstream 60e3e6e: damping 10 everywhere, per-episode seeding). Log kept as
  `outputs/rollout/20261213-122901_damping4_superseded.jsonl` on gpu01.
- Re-run on the fixed code: 2/50, `outputs/rollout/20261214-073227.jsonl`, `--num_envs 4`.
- `compare`: no run was in distribution on all three axes. On position alone, 0/5 in vs
  2/45 out, so the policy also fails where round 1 has data: coverage is not the only cause.

## Round 2 notes (12/14-12/15, run from the server session)

- `dp_r2`: trained on `cup_stacking_r2` alone, 12/14 05:12-13:57, W&B run `7bna35j9`. Not rolled out.
- `cup_stacking_r12`: `lerobot-edit-dataset --operation.type=merge` of r1 + r2 (369 episodes,
  219,555 frames). The merge ignores per-dataset roots, so it runs with
  `HF_LEROBOT_HOME=/workspace/physicalai/datasets` (`group/logs/queue_r12.sh` on gpu01).
- `dp_r12`: 12/14 19:21 - 12/15 04:06, W&B run `wigalpd9`, final loss 0.002.
- Rollout: `outputs/rollout/20261215-071653.jsonl`, seed 42, 50 episodes, `--num_envs 4`,
  on the fixed upstream code (same setup as the round 1 re-run): **35/50**, up from 2/50.
- Where the 15 failures are: all 4 runs with the blue cup in the one cell r2 could not fill
  (x 8.80-8.85, y 6.53-6.58) failed, as verify predicted. Cups closer than 15 cm: 2/5.
  Name vs color wording (20/24 vs 15/26) and lighting show no clear pattern; Diffusion Policy
  does not read the task text, so the wording gap is most likely layout noise.
- GPU jobs on gpu01 now go through `/srv/isaac/bin/gpu_lock.sh` (shared server setup).
- Same 50 layouts as the round 1 re-run: every layout `dp_r1` solved, `dp_r12` also solved, plus 33 more.
- By blue-cup y (from the rollout log): y >= 6.55: 1/11, 6.50-6.55: 8/11, < 6.50: 26/28, so 10 of the
  15 failures are at the far edge. Only 19 of 369 training demos start there (r1 12, r2 7): the state
  machine fails there and only successes are saved. Failed layouts are 5.1 cm on average from the
  nearest training start (blue + pink xy), successes 3.1 cm.
- Warm light (< 4200 K) with the blue cup not at the far edge: 11/15 vs 23/24 at >= 4200 K
  (r1 has no demos below 4200 K, r2 has 89). Far edge and warm light together: 0/8.
- Start-position coverage of the training data:

  | Dataset | Blue x | Blue y | Pink x | Pink y | Cup distance | Light intensity / temp. |
  |---|---|---|---|---|---|---|
  | r1 | 8.907-9.002 | 6.474-6.567 | 9.094-9.124 | 6.453-6.483 | 0.110-0.217 | 4513-5500 / 5303-5883 |
  | r2 | 8.811-9.005 | 6.385-6.574 | 9.007-9.201 | 6.383-6.582 | 0.112-0.323 | 2556-7979 / 3007-6449 |

## Round 3 plan (12/16)

- Target the two gaps: run A = blue cup at the far edge (y 6.52-6.58, seed 5, ~100 saved),
  run B = warm light 3000-4200 K over the eval area (seed 6, ~60 saved), into `cup_stacking_r3`.
  Chosen with `COLLECT_RANGE=A|B` in `group/config.env` (default `eval` = round 2 ranges).
- Pilot first: 2 x 20 unrecorded far-edge episodes (seed 7), fixed vs adaptive phases; the better one
  collects run A. Then merge r12 + r3, train `dp_r123` (100k steps), roll out with seed 42 / 50.
