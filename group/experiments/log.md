# Experiment log

One row per iteration of record → verify → train → rollout → compare.
Record the Hugging Face commit hash of every dataset and checkpoint you report (PDF §4.5).
Exact commands with timestamps and git commit are appended to `commands.log` by the pipeline scripts.

## Iterations

| It | Dataset (HF repo @ commit) | Episodes (SM / teleop / own) | Collect seeds | Specs met? | Policy + key hparams | Checkpoint (HF @ commit) | Rollout seed / N | Success (all) | Success in-dist / out-dist | Decision for next iteration |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `Qian0203/cup_stacking_r1` @ `8e0a504` (public) | 125 / 0 / 0 | 3 | No: pose blue 6/16 pink 4/16, light 2/9, color refs 3/10 | Diffusion Policy, 100k steps, batch 8 (`dp_r1`) | local `outputs/train/dp_r1` (not uploaded) | 42 / 50 | **2/50 (4%)** | pose 0/5 in vs 2/45 out; all axes 0/0 in | Collect r2 over the eval ranges |
| 2 | `Qian0203/cup_stacking_r2` (local, not uploaded) | 244 / 0 / 0 (452 attempts) | 4 | Light 9/9, refs met; pose blue 15/16 (far corner x 8.80-8.85, y 6.53-6.58 empty), pink 16/16 | Diffusion Policy, 100k steps, batch 8 (`dp_r2`, r2 only) | local `outputs/train/dp_r2` (not uploaded) | not rolled out | | | Train on r1 + r2 merged instead |
| 2b | `Qian0203/cup_stacking_r12` @ `c151349` (public) = r1 + r2 merged | 369 / 0 / 0 | 3, 4 | No: pose blue 15/16 (far corner x 8.80-8.85, y 6.53-6.58 empty), pink 16/16; light 9/9, refs met | Diffusion Policy, 100k steps, batch 8 (`dp_r12`) | local `outputs/train/dp_r12` (not uploaded) | 42 / 50 | **35/50 (70%)** | Compare, all axes: **35/46 in vs 0/4 out** (all 4 in the empty far-corner cell; `group/data_verification/`); cups < 15 cm apart 2/5 | Upload data + checkpoints; optional: roll out `dp_r2` to separate coverage from dataset size |
| 2b (ACT) | `Qian0203/cup_stacking_r12` @ `c151349` (public) | 369 / 0 / 0 | 3, 4 | As row 2b | ACT, 100k steps, batch 8, chunk 100 (`act_r12`) | `Bing-lin/act_r12` @ `b557ff1` (public) | 42 / 50 | **25/50 (50%)**; temporal ensembling **29/50 (58%)**; 25-step horizon 21/50 | < 3 training starts within 2 cm of the blue start: 0/16 (TE 1/16); >= 8: 20/25 (TE 22/25) | Train on r123b (`act_r123b`); ACT tuning runs registered in `act_tuning.md` |
| 3 | `Qian0203/cup_stacking_r3` @ `8a0be84` (public): far edge + warm light; trained on `cup_stacking_r123b` = r12 + r3 (local) | 169 / 0 / 0 (r3); 538 in r123b | 5 (A), 6 + 8 (B) | Yes: r3 and r123b both pose 16/16 + 16/16, light 9/9, refs met | Diffusion Policy, 100k steps, batch 8 (`dp_r123b`) | local `outputs/train/dp_r123b` (not uploaded) | 42 / 50 | **34/50 (68%)** | Compare: 50/50 runs in dist (34/50, rerun 38/50), none out. Same 50 layouts as dp_r12: blue far edge 5/11 (was 1/11), middle 11/11 (8/11), near 18/28 (26/28) | Roll out 60k/80k checkpoints + videos; fine-tune dp_r12 on r123b (`dp_r12ft`) |
| 3 (DP fine-tune) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (public) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Yes: r123b pose 16/16 + 16/16, light 9/9, refs met | Diffusion Policy, start from `dp_r12` (100k), +30k steps, lr 1e-5, batch 8 (`dp_r12ft`) | `Qian0203/dp_r12ft` @ `fa33502` (public) | 42 / 50 | **45/50 (90%)**; seeds 43, 44: 39/50, 42/50 (mean 84%) | Compare: all runs in dist for seeds 42, 43, 44, none out; far edge 9/11 (dp_r12 1/11), middle 11/11 (8/11), near 25/28 (26/28) | DP 200k on r123b (A2) |
| 3 (DP 200k) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (public) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Not verified | Diffusion Policy, 200k steps from scratch, batch 8, lr 1e-4 (`dp_r123b_200k`; stopped at 42k, resumed from the 40k checkpoint) | `Qian0203/dp_r123b_200k` @ `848d3d7` (public) | 42 / 50 | **42/50 (84%)** | far edge 8/11, middle 11/11, near 23/28 (100k: 5/11, 11/11, 18/28) | Seeds 43, 44 |
| 3 (ACT) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (merged locally, data identical to HF) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Yes: r123b pose 16/16 + 16/16, light 9/9, refs met | ACT, 200k steps (constant lr), batch 8, chunk 100 (`act_r123b`); evaluated at 100k and 200k | `Bing-lin/act_r123b` @ `29f6f1f` (public, step 200k); `Bing-lin/act_r123b_100k` @ `7f08195` (public, step 100k) | 42 / 50 | 100k + temporal ensembling 39/50 (78%); **200k + temporal ensembling 46/50 (92%)** | far edge 11/11 (act_r12 TE 2/11), far corner 4/4 (0/4), blue x < 8.85 12/16 (5/16), near 19/28 (21/28). 200k: near 26/28, 7 flips to success and none to failure; 2 of the 4 failures are at blue x 8.80, outside the data | Confirmed on seeds 43 and 44 (below) |
| 3 (ACT evaluation) | `Qian0203/cup_stacking_r123b` @ `8d7522b` | 538 / 0 / 0 | 3, 4, 5, 6, 8 | As above | ACT 200k, TE 0.01, no retraining | `Bing-lin/act_r123b` @ `29f6f1f` | 42, 43, 44 / 50 each | 46, 47, 45; **138/150 (92%)** | In/out comparison pending. Near 72/82, middle 32/34, far 34/34 | Keep TE 0.01. Check training coverage in the near-left region. |
| 2b (GR00T) | `Qian0203/cup_stacking_r12` @ `c151349` (public) | 369 / 0 / 0 | 3, 4 | As row 2b | GR00T N1.5 (`nvidia/GR00T-N1.5-3B`, lerobot 0.4.4), 12k steps, batch 32, seed 42; projector + action head trained, LLM + vision frozen; bf16, chunk 50 (`groot_r12`) | `kkyucheng/groot_r12` @ `0769cdf` (public) | 42 / 50 | 3k: 8/50 (16%); 6k: 0/50 (0%); **9k (`step-9000`): 16/50 (32%)**; 12k: 14/50 (28%) | | Compare with `dp_r12` / `act_r12` |
| 3 (GR00T) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (public) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Yes: r123b pose 16/16 + 16/16, light 9/9, refs met | GR00T N1.5, same settings as `groot_r12` (`groot_r123b`) | `kkyucheng/groot_r123b` @ `36c6a2c` (public) | 42 / 50 | 3k: 15/50 (30%); 6k: 17/50 (34%); **9k (`step-9000`): 39/50 (78%)**; 12k: 20/50 (40%) | | |
| 2b (GR00T frozen) | `Qian0203/cup_stacking_r12` @ `c151349` (public) | 369 / 0 / 0 | 3, 4 | As row 2b | GR00T N1.5, as `groot_r12` but action head frozen (`--policy.tune_diffusion_model=false`, projector only) (`groot_r12_frozen`) | `kkyucheng/groot_r12_frozen` @ `768d4ac` (public) | 42 / 50 | **32/50 (64%)** | | |
| 3 (GR00T fine-tune) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (public) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Yes: r123b pose 16/16 + 16/16, light 9/9, refs met | GR00T N1.5, start from `groot_r12` (12k, @ `0769cdf`), +6k steps, lr 1e-5 (cosine to 1e-6), batch 32, other settings as `groot_r12` (`groot_r12ft`) | `kkyucheng/groot_r12ft` @ `71b0d6a` (public) | 42 / 50 | 2k: 29/50 (58%); 4k: 35/50 (70%); **6k: 40/50 (80%)** | | |
| 3 (GR00T frozen) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (public) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Yes: r123b pose 16/16 + 16/16, light 9/9, refs met | GR00T N1.5, as `groot_r123b` but action head frozen (`--policy.tune_diffusion_model=false`, projector only) (`groot_r123b_frozen`) | `kkyucheng/groot_r123b_frozen` @ `a321b98` (public) | 42 / 50 | 3k: 15/50 (30%); 6k: 5/50 (10%); **9k (`step-9000`): 32/50 (64%)**; 12k: 31/50 (62%). 9k with temporal ensembling: 35/50 (70%); 9k with action horizon 8: 30/50 (60%) | | |
| 3 (SmolVLA) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (public) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Yes: r123b pose 16/16 + 16/16, light 9/9, refs met | SmolVLA from `lerobot/smolvla_base` (lerobot 0.4.4), 30k steps, batch 64, lr 1e-4 (cosine), chunk 50, action expert only (`smolvla_r123b`) | local, kept by Jerry (not uploaded) | 42 / 50 | **32/50 (64%)**; seeds 43, 44: 36/50, 37/50 (mean 70%) | Compare not run; same layouts as `dp_r12ft` (all in dist). Far edge 7/11, middle 6/11, near 19/28 | Continue training with float32 weights (`smolvla_r123b_f32`) |
| 3 (SmolVLA f32) | `Qian0203/cup_stacking_r123b` @ `8d7522b` (public) | 538 / 0 / 0 | 3, 4, 5, 6, 8 | Yes: r123b pose 16/16 + 16/16, light 9/9, refs met | Start from `smolvla_r123b` (30k), +30k steps with trainable weights in float32 (bf16 autocast), lr restart 1e-4 (cosine), batch 64 (`smolvla_r123b_f32`); evaluated at 15k and 30k | local, kept by Jerry (not uploaded) | 42 / 50 | 15k: **35/50 (70%)**; seeds 43, 44: 37/50, 44/50 (mean 77%). 30k: 29/50; seeds 43, 44: 31/50, 37/50 (mean 65%) | Compare not run; same layouts. 15k: far edge 7/11, middle 7/11, near 21/28. 30k: far edge 2/11, middle 6/11, near 21/28 | |
| 4 (ACT) | `Qian0203/cup_stacking_r123b` @ `8d7522b` + `PiXelManKao/cup_stacking_r4` @ `98d9251` | 9 / 0 / 0 new, 547 total | 904 | [All three axes met](../data_verification/r5/verify_r4.txt) | ACT 200k + 5k, lr 1e-6, TE 0.01 | `PiXelManKao/act_r123b_r4` @ `690a2c0` | 42 / 50 | 47/50 | [47/50 in, no outside trials](../data_verification/r5/compare_r4.txt) | Refine near-side long transfers |
| 5 (ACT) | Round 4 mix + `PiXelManKao/cup_stacking_r5` @ `8eb4153` | 20 / 0 / 0 new, 567 total | 905 | [All three axes met](../data_verification/r5/verify_r5.txt) | R4 + 5k, lr 1e-6, TE 0.01 | `PiXelManKao/act_r123b_r5` @ `3bfe8df` | 42 / 50 | **49/50 (98%)** | [49/50 in, no outside trials](../data_verification/r5/compare_r5.txt). Target 1/2, other 48/48 | **Final model** after [450 further episodes](#act-r5-final-model-1220-cody) |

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

## Round 3 results (12/16)

- Pilot, far edge, seed 7, 20 unrecorded episodes each: fixed phases 1/20, adaptive phases 14/20.
  Run A used adaptive phases (`_ADAPTIVE_PHASES = True` only for that run, then back to False).
- Run A (far edge, seed 5, adaptive): 144 attempts, 95 saved. Run B (warm light, seed 6): only 12 saved,
  because `--resume` counts the episodes already in the dataset toward `--num_demos` (112 asked, 95 there).
  Run B2 (seed 8, `--num_demos 219 --resume`): +62. `cup_stacking_r3` = 169 episodes (95 far edge, 74 warm).
- The first merge/train (`cup_stacking_r123`, 476 eps, `dp_r123`) was stopped after 22 min and not used.
- `cup_stacking_r123b` = r12 + r3: 538 episodes, 327 468 frames. `dp_r123b`: 100k steps, final loss 0.003.
- Rollout (seed 42, 50, same layouts as dp_r12): 34/50 vs 35/50. 7 episodes fail -> succeed, 8 succeed -> fail.

| Blue cup start (y) | dp_r12 | dp_r123b |
|---|---|---|
| far edge (>= 6.55) | 1/11 | 5/11 |
| middle (6.50-6.55) | 8/11 | 11/11 |
| near (< 6.50) | 26/28 | 18/28 |
| near, warm light (< 4200 K) | 8/10 | 4/10 |

- Round 3 data fixed part of the targeted gap but the model got worse on near cups. Two guesses:
  (1) r3 demos use adaptive phases, r1/r2 fixed ones, so the policy mixes two motion styles;
  (2) more data with the same 100k steps = fewer passes over each demo.
- Next (queued 12-16 night): roll out the 60k and 80k checkpoints, record videos of the last checkpoint
  (`group/diag/make_video.py` builds `scripts/rollout_video.py`), and fine-tune dp_r12 on r123b
  (30k steps, lr 1e-5, `dp_r12ft`).

## ACT results (12/16, Policy B)

- `act_r12`: ACT on `cup_stacking_r12` @ `c151349`, 100k steps, batch 8, `chunk_size=100`,
  `n_action_steps=100`, other settings LeRobot defaults (lr 1e-5 constant, ImageNet ResNet-18, VAE,
  seed 1000). Local RTX 5080 (host install), 2 h 21 min, final loss 0.032, W&B run `3deem3wa`.
  Uploaded as [`Bing-lin/act_r12`](https://huggingface.co/Bing-lin/act_r12) @ `b557ff1` (step 100000).
- Rollouts (seed 42, 50, `--num_envs 4`, same 50 layouts as `dp_r12`), files on the RTX 5080 machine:
  default `outputs/rollout/20261216-212227.jsonl` **25/50**; `--policy_action_horizon=25`
  `20261216-214230.jsonl` 21/50; temporal ensembling (`temporal_ensemble_coeff=0.01`, `n_action_steps=1`,
  same weights, made with `group/diag/enable_te.py`) `20261216-222934.jsonl` **29/50**.

| Blue cup start | dp_r12 | act_r12 default | act_r12 25-step | act_r12 TE |
|---|---|---|---|---|
| far edge (y >= 6.55) | 1/11 | 2/11 | 1/11 | 2/11 |
| middle (6.50-6.55) | 8/11 | 4/11 | 6/11 | 6/11 |
| near (< 6.50) | 26/28 | 19/28 | 14/28 | 21/28 |
| not far edge, light >= 4200 K | 23/24 | 14/24 | 11/24 | 17/24 |
| empty far-corner cell | 0/4 | 0/4 | 0/4 | 0/4 |

| Training starts (r12) within 2 cm of the blue start | act_r12 default | 25-step | TE |
|---|---|---|---|
| < 3 | 0/16 | 0/16 | 1/16 |
| 3-7 | 5/9 | 4/9 | 6/9 |
| >= 8 | 20/25 | 17/25 | 22/25 |

- ACT's failures are mostly coverage, like DP's, but ACT is more sensitive to it, and its sparse region
  also includes the left edge (blue x 8.80-8.85: 2/16 default, 5/16 TE; x >= 8.90: 13/16, 14/16).
  r2 sampled x uniformly but saved only 22 demos at x 8.80-8.85 (vs 75 / 77 / 70 in the other
  quarters): the state machine fails there too.
- Two failure modes seen in the GUI: (1) episode 1, blue x 8.802 (training min 8.811): the gripper
  closes next to the cup; (2) episode 6, data-dense layout: the gripper knocks the cup away and never
  recovers (no recovery demos in the data).
- Caveat: the same checkpoint and seed differ in 20 of 50 episodes between runs (Qian, `dp_r123b` 34 vs 38),
  so 25 / 21 / 29 are within run-to-run noise and the per-episode comparisons below are suggestive only.
  The coverage result holds in all three runs (< 3 nearby starts: 1 success in 48 episodes).
- 25-step horizon did not help (fewer successes near the robot), so the near failures are not about
  replanning less often. Temporal ensembling recovered 3 of the 5 data-dense layouts that failed under
  both other settings (episodes 9, 18, 46) and lost none of the 17 that succeeded under both.
  Of the 17 layouts that fail under all three settings, 15 have < 3 training starts nearby.
- r12 + r3: 12 of those 16 sparse layouts get >= 3 training starts; the 4 left are at blue x 8.80-8.82.
  r3 far-edge demos last 11.2 s on average vs 9.9 s for r1, r2 and r3 warm (adaptive phases move
  differently), which supports guess (1) for `dp_r123b`.
- Next: `act_r123b` (r12 + r3 merged locally, 538 episodes, 327,468 frames; 200k steps). ACT's lr is
  constant, so its 100k checkpoint stands in for a 100k run: 100k vs `act_r12` = effect of r3,
  200k vs 100k = effect of training longer. Both evaluated with temporal ensembling.

### act_r123b at 100k (12/17)

- Same weights at step 100000 of the 200k run, temporal ensembling (`enable_te.py`), seed 42 / 50:
  **39/50**, `outputs/rollout/20261217-015110.jsonl` (run while training continued). Highest single
  result so far; `dp_r123b` got 34 and 38 on the same 50 layouts, so ACT and DP on r123b are within noise.
- Uploaded 12/20 as `Bing-lin/act_r123b_100k` @ `7f08195` (public; `config.json` has temporal ensembling off,
  weights identical to `outputs/train/act_r123b/checkpoints/100000`).

| Blue cup start | act_r12 TE | act_r123b 100k TE | dp_r123b (34/50 run) |
|---|---|---|---|
| far edge (y >= 6.55) | 2/11 | **11/11** | 5/11 |
| middle (6.50-6.55) | 6/11 | 9/11 | 11/11 |
| near (< 6.50) | 21/28 | 19/28 | 18/28 |
| far corner cell | 0/4 | 4/4 | |
| left edge (x < 8.85) | 5/16 | 12/16 | |
| < 3 r12 starts within 2 cm | 1/16 | 14/16 | |

- r3 fixed what it targeted, for ACT more than for DP: far edge 2/11 -> 11/11. 14 layouts flip to success,
  4 flip to failure. Near cups did not get worse beyond noise (21 -> 19/28), unlike `dp_r123b` (26 -> 18/28).

### act_r123b at 200k (12/17)

- Final checkpoint of the same run (step 200000, 4.9 epochs over r123b), temporal ensembling, seed 42 / 50:
  **46/50 (92%)**, `outputs/rollout/20261217-042427.jsonl`. Highest result so far. W&B run `5o2100tx`.
  Uploaded as `Bing-lin/act_r123b` @ `29f6f1f` (public; `config.json` has temporal ensembling off).

| Blue cup start | act_r12 TE | act_r123b 100k TE | act_r123b 200k TE |
|---|---|---|---|
| all | 29/50 | 39/50 | **46/50** |
| far edge (y >= 6.55) | 2/11 | 11/11 | 11/11 |
| middle (6.50-6.55) | 6/11 | 9/11 | 9/11 |
| near (< 6.50) | 21/28 | 19/28 | **26/28** |
| left edge (x < 8.85) | 5/16 | 12/16 | 14/16 |
| < 3 r12 starts within 2 cm | 1/16 | 14/16 | 14/16 |
| >= 8 r12 starts within 2 cm | 22/25 | 19/25 | 24/25 |

- 100k -> 200k: 7 layouts flip to success (episodes 6, 9, 11, 26, 31, 45, 46), none flip to failure.
  The gain is in near, well-covered layouts, so the near-cup dip at 100k looks like undertraining on the
  larger dataset (2.4 epochs at 100k vs 3.6 for `act_r12`) rather than a conflict between motion styles.
- 39 -> 46 is beyond the run-to-run spread (about 4), and a 7-0 split of flips is unlikely by chance
  (sign test p = 0.016). But 200k was picked after seeing seed 42, so we checked seeds 43 and 44 separately below.
- The 4 failures (episodes 3, 36, 38, 44) fail in all three ACT runs. Episodes 36 and 38 put the blue cup
  at x = 8.80, with no r123b training start within 2 cm (lowest training blue x is 8.807): outside the data.
  Episodes 3 (8.869, 6.387) and 44 (8.852, 6.424) have 10-12 training starts nearby; cause not checked yet.

### ACT 200k multi-seed evaluation and TE sweep (12/19, Cody)

- Reused Victor's `Bing-lin/act_r123b` @ `29f6f1f` (200k, r123b @ `8d7522b`). No weight updates.
  GlowsAI L40S, repo `133a3d3`, Isaac Sim 5.1.0, LeRobot 0.4.4. Ran `scripts/rollout.py` with
  `--task=eval/cup_stacking_eval.py --policy_type=lerobot-act --eval_rounds=50 --num_envs 4`,
  CUDA, headless, cameras on. Fixed chunk size 100 and `n_action_steps=1`. Logs kept locally by Cody.

| TE coefficient | Seed | Success | Failed episode IDs (zero-based) | Rollout log |
|---|---|---|---|---|
| 0.01 | 42 | 46/50 | 3, 36, 38, 44 | `20261219-143359.jsonl` |
| 0.01 | 43 | 47/50 | 40, 46, 47 | `20261219-141032.jsonl` |
| 0.01 | 44 | 45/50 | 16, 19, 21, 28, 40 | `20261219-142142.jsonl` |
| 0.005 | 42 | 46/50 | 3, 36, 38, 44 | `20261219-144515.jsonl` |
| 0.02 | 42 | 46/50 | 3, 36, 38, 44 | `20261219-145627.jsonl` |

- TE 0.01 reproduced Victor's seed 42 result down to the four failures. Seeds 43 and 44 alone
  gave **92/100**, compared with 81/100 for `dp_r12ft`. Across all three seeds ACT scored
  **138/150 (92%)** vs. 126/150 (84%) for DP fine-tuning. DP scores are from the earlier runs.
- On seed 42, all three coefficients had the same initial positions, lighting, instructions and
  binary outcomes on all 50 layouts. Neither candidate improved on 0.01, so we kept 0.01 and
  stopped the sweep. The 250 rollouts cover 150 distinct seed/episode pairs.
- At 0.01, 10 of 12 failures were near (blue y < 6.50). Within that region ACT succeeded on
  20/26 left starts (x < 8.85) vs. 52/56 elsewhere. Five of the six near-left failures came
  from seed 44. This exploratory split motivates checking demo density before collecting more data.
- One discarded-frame warning from the synthetic data plugin during the seed 42 baseline
  (episodes 12–15, all succeeded). All five logs contain 50 complete episode records.

### ACT R4 pilot (12/20, Cody)

- **Motivation.** Of 538 r123b demonstrations, 289 start near the robot (blue y < 6.50 m).
  Their largest initial xy cup separation is 32.2731 cm. On seeds 42–44, ACT succeeded on
  71/71 near layouts inside this range and 1/11 beyond it. Those 11 account for 10/12 failures.
  All have the pink cup farther along y. Distance and direction are confounded, and the split
  was chosen after inspecting failures. DP R12 FT solved 9/11 on the same layouts.
- **Collection.** Sampled new layouts with seed 904, blue y < 6.50 m, pink y > blue y and
  33–37 cm separation. Kept the original lighting ranges and enabled adaptive phases for collection.
  9/20 attempts succeeded (6,189 frames, 60 fps). All nine saved starts were in the target region
  (33.02–36.06 cm), and each final frame met the official xy and height tolerances.
- **Control.** A is Victor's `Bing-lin/act_r123b` @ `29f6f1f` (200k). B and C start from A with
  fresh optimizers, 5k steps each, batch 8, seed 1000, lr 1e-6 including the backbone. B uses
  `Qian0203/cup_stacking_r123b` @ `8d7522b` (538 episodes). C adds the nine R4 demos
  (547 episodes, 333,657 frames). Fixed stale metadata file pointers in a temporary merge view.
  GlowsAI L40S, repo `133a3d3`, LeRobot 0.4.4, Isaac Sim 5.1.0. [Scripts](../r4/README.md).
- **Evaluation.** Same official settings as above, TE 0.01. Reused A on 42–44 and ran the
  remaining nine evaluations. Verified all 200 triplets by episode, object positions, lighting
  and instruction. Seed 45 was held out from the ACT failure analysis.

| Seed | A original | B continued | C with R4 | C failed IDs (zero-based) | Target A / B / C |
|---|---:|---:|---:|---|---|
| 42 | 46/50 | 46/50 | 47/50 | 3, 36, 44 | 0 / 0 / 0 of 2 |
| 43 | 47/50 | 46/50 | 47/50 | 40, 46, 47 | 1 / 0 / 1 of 4 |
| 44 | 45/50 | 44/50 | 47/50 | 19, 21, 28 | 0 / 0 / 2 of 5 |
| 42–44 | 138/150 | 136/150 | **141/150** | | 1 / 0 / 3 of 11 |
| 45 | 47/50 | 49/50 | 49/50 | 34 | 1 / 1 / 2 of 2 |

- On 42–44, C recovered episode 38 on seed 42 (boundary) and 16 and 40 on seed 44 (target),
  with no new failures vs A. Two-sided exact McNemar p = 0.25 vs A and 0.0625 vs B.
  On 45, C recovered target episode 6 vs B but lost episode 34. Across all four seeds C
  scored 190/200 vs 185/200 for both controls (six gains, one loss vs each, p = 0.125).
  Keep C as a candidate. One training seed and two new target layouts give limited evidence
  for a repeatable improvement over continuing training alone.
- Hub releases (PiXelManKao): [R4 supplement](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r4/tree/98d9251532905dfabca7d3e5cc04ca92f1c2023a) @ `98d9251`,
  [B](https://huggingface.co/PiXelManKao/act_r123b_control/tree/ebebd25ca7479dc2f594fdd009ce5e08c3b8157d) @ `ebebd25`,
  [C](https://huggingface.co/PiXelManKao/act_r123b_r4/tree/690a2c089f627747fed71a8ebceef8734006b2ee) @ `690a2c0`.
  Each checkpoint includes the training configuration, `config_te.json` for evaluation and
  four rollout logs. C also includes A's logs in `baseline/`. No optimizer state or W&B run.
  Model SHA-256 prefixes for B and C are `94617600bbbb` and `75f7cb39f3f5`.
  [Distribution analysis and reproduction](../r4/README.md).

### ACT R5 final model (12/20, Cody)

**Selected E, step 5,000.** The team comparison uses seed 42, 50 episodes and four
environments with `eval/cup_stacking_eval.py`. Each horizontal offset must be at most
2 cm and the blue cup must be 8–10 cm higher within 20 simulated seconds.
The controller queries ACT every step with chunk 100 and TE 0.01. Same L40S, course
revision `133a3d3`, Isaac Sim 5.1.0 and LeRobot 0.4.4 as the R4 pilot.

- **Collection.** Eight of ten R4 failures on 42–45 involved near-side long transfers
  (blue y < 6.50 m and initial xy gap > 32.2731 cm, the r123b near-side maximum).
  We sampled four distance/direction ranges independently of the evaluation coordinates.
  The adaptive state machine retained 3, 4, 8 and 5 of eight trials per range (seed 905).
  All 20 saved starts were distinct, with gaps of 32.77–37.96 cm. Final poses passed the
  per-axis and height checks. The two cameras each recorded 13,899 frames at 60 Hz.
- **Training.** C is the R4 checkpoint @ `690a2c0`. D continued on 538 + 9 episodes.
  E added the 20 R5 demos (567 episodes, 347,556 frames). Both started from C with fresh
  AdamW, weight decay 1e-4, lr 1e-6 including backbone, batch 8, six workers, seed 1000,
  5,000 updates and no intermediate selection. Training used 100 action steps.
  [Loss logs and controls](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/training)
  were recorded locally with W&B disabled.

| Seed / 50 | C R4 | D continued | E R5 | E failed ID (zero-based) |
|---|---:|---:|---:|---:|
| **42** | 47 | 48 | **49** | 44 |
| 43 | 47 | 48 | 49 | 40 |
| 44 | 47 | 47 | 49 | 16 |
| 46 | 48 | 48 | 49 | 46 |
| 47 | 48 | 47 | 49 | 26 |
| Total | 237/250 | 238/250 | **245/250** | |

- **Pairing.** Positions, lighting and instructions match across C/D/E. We reused C on
  42–44 and reserved 46–47 for new scenes (96/100, 95/100, 98/100). Seed 45 informed the
  R4 diagnosis. On the target subset C/D/E scored 10/21, 10/21 and **17/21**. Elsewhere
  they scored 227/229, 228/229 and 228/229. E recovered nine C failures and lost one C
  success (two-sided exact McNemar p = 0.0215). Against D the counts were +8/−1
  (p = 0.0391). These exploratory comparisons include familiar scenes, one training seed
  and no multiplicity adjustment. On 46–47 alone p = 0.50 and 0.25 respectively.
- **Diagnostics.** After dropped-frame warnings, C-46 repeated identically. On a partial
  D-44 repeat, ID 16 flipped from success to failure. All four affected D-47 episodes
  succeeded, with no repeat. Keep the original complete runs and exclude all 70 diagnostic
  episodes. E had no such warnings. [Matched JSONL and paired.csv](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/validation/comparison).

#### Frozen checkpoint validation

| Seed | Final run(s) / 50 | Failed IDs in each run | Purpose |
|---|---:|---|---|
| 42 | 49, 49 | 44 | Repeat |
| 46 | 49, 49 | 46 | Repeat |
| 48 | 48 | 32, 37 | Fresh |
| 49 | 48 | 12, 38 | Fresh |
| **50** | **50 (100%)** | None | Fresh |
| 51 | 49 | 15 | Fresh |
| 52 | 48 | 18, 31 | Fresh |

- **Seed accounting.** Seed 50 was the only perfect first run. Seeds 51 and 52 added
  97/100. The [course comparison](../data_verification/r5/compare_r5.txt) places all 500
  first-run layouts within the three specified axes. No outside-coverage rate is estimable.
- **Generalization.** Fresh seeds scored **243/250 (97.2%)**, Wilson 95% interval
  94.33–98.64% assuming independent episodes. Target 12/17, other 231/233.
  Only E ran on these seeds. No comparison to C or D is available here.
- **Repeatability.** The 200 repeats scored 196/200. All binary outcomes matched the
  original runs, though completion steps varied. All three internal criteria passed
  (fresh mean ≥95%, every run ≥90%, three-run spread ≤2 successes on each repeated seed).
  The nine final runs gave **439/450** across 350 layouts. Using only the first run per seed
  across both phases gives **488/500 (97.6%)** across 500 distinct layouts.
- **Timing.** The nine sequential jobs spanned 2 h 05 min 19 s including startup and gaps.
  Successful episodes averaged 9.08 simulated seconds (p95 10.25, max 10.98).
  All 11 failures reached step 1,200. Over 75,409 batch calls, CUDA events around
  `select_action` averaged 18.62 ms (p95 19.61). Synchronized policy time including
  preprocessing and device transfer averaged 52.18 ms (p95 60.12, max 1,139.57).
  This excludes the simulator step and exceeds the 16.67 ms budget for real-time 60 Hz.
  The evaluator uses a 20 s simulation timeout and does not score wall-clock latency.
- **Release.** [R5 supplement](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r5/tree/8eb4153f51fe3f738b7a759b5b99567d3625fa4a) @ `8eb4153`,
  [E and training config](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634) @ `3bfe8df`,
  [timings, JSONL archive and summary](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/validation).
  D is a local control (weight SHA-256 `e7244953a9777546efbca36d165540579a60a4cf1573e4e59a0bdc5d8d810177`).
  [Reproduction](../r5/README.md) · [Report and figure](../report/act_r5.md).

#### R5 supplementary recording and coverage audit (12/20, Cody)

- Team recording protocol, seed 42, four environments, 50 episodes, 15 fps side-by-side
  front and wrist views. The recorder stops collecting frames for each environment at
  first termination. We decoded all 6,851 frames from [50 clips](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/rollout_videos/seed42) and checked
  the 50 [recorded outcomes](https://huggingface.co/PiXelManKao/act_r123b_r5/blob/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts/seed42_video.jsonl) against the original run.
- **50/50 in the video run**, 889.14 s including startup. Same initial conditions and
  instructions, one flip from failure to success (episode 44). It failed in all three
  earlier seed 42 evaluations. No recorded failures. This supplemental run is excluded
  from 439/450 and 488/500. [Screenshots](../report/act_r5_rollout.png).
- The [first-run index](https://huggingface.co/PiXelManKao/act_r123b_r5/blob/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts/first_runs.csv) gives 49, 49, 49, 49, 49, 48, 48, **50**, 49, 48 in
  seed order (42–44, 46–52). The HF model revision `3bfe8df` adds records and figures
  to `53eac18` with identical weights, processors and inference config.
- Both merged datasets passed the three course coverage checks. [R4](../data_verification/r5/compare_r4.txt)
  had 190/200 covered successes on seeds 42–45. [R5](../data_verification/r5/compare_r5.txt)
  had 488/500 on ten first runs. Neither sample includes trials outside coverage.
  Compare policies only on matched seeds, as in the table above.

## DP fine-tune results (12/17)

- `dp_r12ft`: start from `dp_r12` (last, 100k), train 30k more steps on `cup_stacking_r123b`, lr 1e-5
  (was 1e-4), other settings unchanged. Normalization stats come from r123b. Final loss 0.002.
- Rollout (seed 42, 50, same layouts as dp_r12): **45/50**. Against dp_r12, 11 episodes flip to success
  and 1 to failure; +10 is well beyond the run-to-run spread (about 4).

| Blue cup start (y) | dp_r12 | dp_r123b (2 runs) | dp_r12ft |
|---|---|---|---|
| far edge (>= 6.55) | 1/11 | 5/11, 8/11 | **9/11** |
| middle (6.50-6.55) | 8/11 | 11/11, 9/11 | **11/11** |
| near (< 6.50) | 26/28 | 18/28, 21/28 | 25/28 |

- Fine-tuning keeps dp_r12's near-cup skill and adds the far-edge skill from r3; training from scratch on
  r123b (100k, about 2.4 epochs) loses part of the near-cup skill. With ACT 100k -> 200k (+7), this points
  to undertraining on r123b, not a conflict between the two motion styles.
- Failures: episodes 20, 26, 32, 39, 49. Episode 39 also failed in both dp_r123b runs.
- Seeds 43 and 44 (50 each, other layouts): 39/50 and 42/50. Seeds 42/43/44: 45, 39, 42, mean **42/50 (84%)**.
- Video run (seed 42 again, `rollouts/seed42_run2_video.jsonl` on HF): 43/50. Episodes 20 and 26 fail in both seed-42 runs.
- Next: DP 200k from scratch on r123b, see below.

## GR00T results (12/17, Policy C)

- Trained by Kevin on a DGX Spark (GB10, 121 GB unified memory, aarch64) with lerobot 0.4.4, torch 2.10 (CUDA 13),
  flash-attn 2.8.3 built from source. `lerobot-train --policy.type=groot`, default `tune_*` flags
  (`tune_projector` and `tune_diffusion_model` true, `tune_llm` and `tune_visual` false; 1.07B of 2.4B parameters
  trained), bf16, `chunk_size` = `n_action_steps` = 50, image size 224, `embodiment_tag` new_embodiment.
- `groot_r12`: `Qian0203/cup_stacking_r12` @ `c151349`, 12,000 steps, batch 32 (about 1.75 epochs), seed 42,
  lr 1e-4 (cosine), 12/17 00:51-10:49 (about 3.0 s/step). Loss 0.47 (step 50) -> 0.022 (1k) -> 0.010 (6k)
  -> 0.004 (12k). W&B run [`zyqh0hw9`](https://wandb.ai/k22062515-national-tsing-hua-university/lerobot/runs/zyqh0hw9).
  Checkpoints every 3k steps (local on the Spark); the 12k checkpoint is uploaded as
  [`kkyucheng/groot_r12`](https://huggingface.co/kkyucheng/groot_r12) @ `0769cdf` (public).
  Intermediate checkpoints on branches of the same repo: `step-3000` @ `296929f`, `step-6000` @ `5850cd4`,
  `step-9000` @ `a1bddf4` (`main` = 12k @ `0769cdf`).
- Rollout (seed 42): 3k 8/50, 6k 0/50, 9k 16/50, 12k 14/50. Download with `hf download kkyucheng/groot_r12 --repo-type model --local-dir checkpoints/groot_r12`
  and run `scripts/rollout.py` with `--policy_type lerobot-groot`, seed 42, 50 episodes.
- `groot_r123b`: `Qian0203/cup_stacking_r123b` @ `8d7522b`, same settings as `groot_r12` (12,000 steps, batch 32,
  about 1.17 epochs of the 538 episodes), 12/17 11:03-21:41. Loss 0.48 (step 50) -> 0.022 (1k) -> 0.009 (6k)
  -> 0.005 (12k). W&B run [`tn2k6uh6`](https://wandb.ai/k22062515-national-tsing-hua-university/lerobot/runs/tn2k6uh6).
  12k checkpoint: [`kkyucheng/groot_r123b`](https://huggingface.co/kkyucheng/groot_r123b) @ `36c6a2c` (public).
  Rollout (seed 42): 3k 15/50, 6k 17/50, 9k 39/50, 12k 20/50.
  Intermediate checkpoints on branches of the same repo (`hf download kkyucheng/groot_r123b --revision step-3000 ...`):
  `step-3000` @ `d0a13ac`, `step-6000` @ `841ca89`, `step-9000` @ `a4872aa` (`main` = 12k @ `36c6a2c`).
- `groot_r12_frozen`: r12, as `groot_r12` but `--policy.tune_diffusion_model=false` (518M trainable parameters instead
  of 1.07B; about 2.65 s/step instead of 2.96). Started 12/17 21:47, W&B
  [`trdgpbzy`](https://wandb.ai/k22062515-national-tsing-hua-university/lerobot/runs/trdgpbzy); uploads to
  `kkyucheng/groot_r12_frozen` when done (ETA 12/18 about 06:40). Done 12/18 06:52, final loss 0.004:
  [`kkyucheng/groot_r12_frozen`](https://huggingface.co/kkyucheng/groot_r12_frozen) @ `768d4ac` (public). Rollout: 32/50 (seed 42).
- `groot_r12ft` (queued after `groot_r12_frozen`, like `dp_r12ft`): `--policy.path` = `groot_r12` 12k checkpoint
  (= `kkyucheng/groot_r12` @ `0769cdf`), `Qian0203/cup_stacking_r123b` @ `8d7522b`, 6,000 steps, lr 1e-5
  (`--policy.optimizer_lr=1e-5`, cosine to 1e-6, 60 warmup steps), batch 32, seed 42. With `--policy.path` and no
  `--resume`, lerobot 0.4.4 recomputes the normalization stats from r123b (as for `dp_r12ft`). Uploads to
  `kkyucheng/groot_r12ft` (public) when done, ETA 12/18 about 12:00.
  Done 12/18 ~12:00, final loss 0.004, W&B [`eadrwjm2`](https://wandb.ai/k22062515-national-tsing-hua-university/lerobot/runs/eadrwjm2):
  [`kkyucheng/groot_r12ft`](https://huggingface.co/kkyucheng/groot_r12ft) @ `71b0d6a` (public, step 6k); branches
  `step-2000` @ `74a10b8`, `step-4000` @ `3fe9870`. Rollout (seed 42): 2k 29/50,
  4k 35/50, 6k 40/50.
- `groot_r123b_frozen`: r123b @ `8d7522b`, as `groot_r123b` but `--policy.tune_diffusion_model=false` (518M trainable),
  12,000 steps, batch 32, seed 42. The first run (12/18 15:49, W&B `c4o9qau0`) was lost at about step 2,777 when the
  Spark was rebooted before the first checkpoint. Restarted from step 0 on 12/18 21:05 with `--save_freq=1000`,
  otherwise the same settings. Done 12/19 06:10, final loss 0.004, W&B
  [`bmetiw0s`](https://wandb.ai/k22062515-national-tsing-hua-university/lerobot/runs/bmetiw0s):
  [`kkyucheng/groot_r123b_frozen`](https://huggingface.co/kkyucheng/groot_r123b_frozen) @ `a321b98` (public, step 12k);
  branches `step-3000` @ `f66126d`, `step-6000` @ `2580070`, `step-9000` @ `abb13e0`. Rollout (seed 42): 3k 15/50,
  6k 5/50, 9k 32/50, 12k 31/50. Inference settings on 9k (seed 42): temporal ensembling 35/50, action horizon 8 30/50,
  against 32/50 with the default setting.
- All GR00T rollouts: `eval/cup_stacking_eval.py`, seed 42, 50 episodes, `--policy_type lerobot-groot`, on
  vmrl-robot. One seed each, so the usual run-to-run spread (about +/-4 episodes) applies.
- Full GR00T results (12/20), successes out of 50, seed 42:

  | Model | 2k | 3k | 4k | 6k | 9k | 12k |
  |---|---:|---:|---:|---:|---:|---:|
  | `groot_r12` | | 8 | | 0 | **16** | 14 |
  | `groot_r12_frozen` | | | | | | 32 |
  | `groot_r12ft` | 29 | | 35 | **40** | | |
  | `groot_r123b` | | 15 | | 17 | **39** | 20 |
  | `groot_r123b_frozen` | | 15 | | 5 | **32** | 31 |

  Success does not rise steadily with training steps except in `groot_r12ft`. The best step of each model was picked on
  the same seed 42 that is reported, so those numbers may be optimistic.

## DP 200k results (12/18)

- `dp_r123b_200k`: same settings as `dp_r123b`, `--steps=200000` (about 4.9 epochs). Stopped at step 42k to
  record dp_r12ft videos first, then resumed from the 40k checkpoint (`--resume=true`). Final loss 0.002.
- Rollout (seed 42, 50, same layouts): **42/50**. Against dp_r123b (100k), 10 episodes flip to success, 2 to failure.

| Blue cup start (y) | dp_r12 | dp_r123b (100k) | dp_r123b_200k | dp_r12ft |
|---|---|---|---|---|
| far edge (>= 6.55) | 1/11 | 5/11 | 8/11 | 9/11 |
| middle (6.50-6.55) | 8/11 | 11/11 | 11/11 | 11/11 |
| near (< 6.50) | 26/28 | 18/28 | 23/28 | 25/28 |

- 200k from scratch and the 30k fine-tune end within the run-to-run spread (42 vs 45). This matches ACT
  (100k 39 -> 200k 46): 100k steps undertrain the 538-episode set. Fine-tuning gets there with less compute.
- Failures: episodes 3, 4, 5, 20, 23, 29, 42, 44. Episode 20 also fails in both dp_r12ft seed-42 runs.
- dp_r12 video run (seed 42 again): 34/50 (first run 35/50). 12 episodes fail in both dp_r12 runs:
  14, 19, 24, 27, 29, 32, 33, 36, 39, 42, 48, 49. Videos: `Qian0203/dp_r12` `rollout_videos/seed42/`.

## SmolVLA results (12/18, Jerry)

- Trained and rolled out on a rented GlowsAI L40S (48 GB), repo at `133a3d3`, lerobot 0.4.4, torch 2.7.0.
- `smolvla_r123b`: `lerobot-train` from a local copy of `lerobot/smolvla_base` with the `config.json` input
  features set to our two cameras, `Qian0203/cup_stacking_r123b` @ `8d7522b`, 30,000 steps, batch 64 (about
  5.9 epochs), seed 1000, lr 1e-4 -> 2.5e-6 (cosine, warmup 1000), `chunk_size` = `n_action_steps` = 50,
  default freeze flags (`freeze_vision_encoder` and `train_expert_only` true; 100M of 450M parameters
  trained). 12/17 20:27 to 12/18 02:10 (about 0.69 s/step). Final loss 0.002.
- Rollout: `scripts/rollout.py --policy_type=lerobot-smolvla`, 50 episodes, `--num_envs 4`, in the IsaacLab
  container on the same machine. Seed 42: **32/50**. Seeds 43 / 44: 36, 37 (second runs: 35, 38).
  Seeds 42/43/44 mean **35/50 (70%)**. Seeds 45 / 46: 32, 28. All seven runs: 238/350 (68%).

| Blue cup start (y), seed 42 | smolvla_r123b | f32 15k | f32 30k | dp_r12ft |
|---|---|---|---|---|
| far edge (>= 6.55) | 7/11 | 7/11 | 2/11 | 9/11 |
| middle (6.50-6.55) | 6/11 | 7/11 | 6/11 | 11/11 |
| near (< 6.50) | 19/28 | 21/28 | 21/28 | 25/28 |

- Failures (`smolvla_r123b`, seed 42): episodes 1, 2, 3, 5, 6, 8, 10, 12, 13, 14, 19, 30, 38, 39, 41, 42, 44, 49.
- Other settings on seed 45 (30k checkpoint: 32/50): `n_action_steps` 25 -> 36/50, 10 -> 23/50; checkpoint
  10k 22/50, 20k 31/50.
- Failure videos (seed 46, 22 failures): 13 missed grasps (the gripper closes beside the cup, then the arm
  goes on to the pink cup empty and does not retry), 9 cups placed off-centre and fallen.
- Finding: SmolVLA creates its action expert in bfloat16 and trains it in bfloat16. Once the learning rate
  decays, updates smaller than one bfloat16 step are rounded away. Share of the expert's bf16 weights that
  changed between saved checkpoints: 68% (base -> 5k), 59%, 53%, 34%, 17%, 5.46% (25k -> 30k). The float32
  weights changed 100% in every interval.
- `smolvla_r123b_f32`: continue from the 30k checkpoint for 30,000 steps with the trainable weights cast to
  float32 and the forward pass under bf16 autocast (`ACCELERATE_MIXED_PRECISION=bf16`), lr restart
  1e-4 -> 1e-6 (cosine, warmup 500), other settings unchanged. Final loss 0.001 (was 0.002).
  In this run all 145 expert tensors are float32 and 100% of their weights change in every interval.
- By checkpoint on seeds 45 + 46 (100 episodes each; `smolvla_r123b` 60/100):

| f32 checkpoint | 10k | 15k | 20k | 25k | 30k |
|---|---|---|---|---|---|
| seeds 45 + 46 | 52/100 | **76/100** | 66/100 | 55/100 | 67/100 |

- 15k was chosen on seeds 45 / 46, then run on seeds 42 / 43 / 44 (not used to choose it): 35, 37, 44 =
  **116/150 (77%)** against 105/150 (70%) for `smolvla_r123b`. Paired by layout: 25 flip to success, 14 to
  failure (sign test p about 0.11), so on these seeds alone the gain is inside the run-to-run spread.
  All six 15k runs: 227/300 (76%). A seventh on seed 47: 35/50, so 262/350 (75%).
- Inference settings on the 15k checkpoint, seeds 45 + 46 (default: 39 + 37 = 76/100): `num_steps` 20
  (flow-matching denoising steps, default 10) 38 + 30 = 68/100; `n_action_steps` 25: 29 + 24 = 53/100.
  Neither beats the default, so they were not run on seeds 42 / 43 / 44.
- 30k on five seeds: 29, 31, 37, 35, 32 = 164/250 (66%), the same as `smolvla_r123b` on those seeds
  (165/250). Lower loss did not give higher success; the far edge got worse at 30k (seed 42: 2/11).
- Caveats: 15k is the best of five checkpoints, and its neighbours are not better than `smolvla_r123b`.
  A bf16 control with the same lr restart was stopped at 4.4k steps, so float32, the lr restart and the
  checkpoint choice are not separated. The same checkpoint and seed agree in only 34 of 50 episodes
  between two runs (15k, seed 46: 37 and 35).
- Pitfall: `rollout.py` names the per-episode log by the second (`outputs/rollout/<timestamp>.jsonl`). Two
  rollouts that open it in the same second overwrite each other. This damaged the first seed 43 / 44 logs
  of `smolvla_r123b` (their totals are counted in the process and are valid). Start parallel rollouts a
  few seconds apart and check that each log has one header and 50 episodes.
- Headless rollout in the container needed the NVIDIA EGL Vulkan ICD (`VK_ICD_FILENAMES` pointing to a
  JSON with `libEGL_nvidia.so.0`, `DISPLAY` unset); the default GLX ICD fails without an X server.
- All 12 saved checkpoints of the two runs (every 5k steps, model only), per-episode logs, rollout logs and
  seed 46 videos (`smolvla_r123b` and f32 15k, same layouts) are kept by Jerry, not uploaded yet.
- The GlowsAI instance was released on 12/18 18:24 (one L40S, about 25 h, 20.83 credits). Optimizer states
  were not kept, so neither run can be resumed.
