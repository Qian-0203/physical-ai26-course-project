# ACT R5 | Final policy selection

**We selected ACT R5 for cup stacking.** With the same 50 trials used for the team comparison
(seed 42), it solved 49, up from 47 for R4 and 46 for ACT at 200k updates. After freezing
the checkpoint, we measured **97.2% success on 250 fresh trials**. Only seed 50 scored
50/50 on its first run. The ten first runs averaged **48.8/50 (97.6%)**.

## §2 Data collection

Eight of the ten R4 failures on seeds 42–45 involved long transfers near the robot.
We defined this subset by the initial blue cup position (y < 6.50 m) and an initial
horizontal cup separation greater than 32.2731 cm, the largest gap among the 289
near-side demonstrations in r123b. The adaptive state machine sampled four ranges of
distance and direction with an independent seed (905). We kept 20 of 32 attempts,
with recorded gaps of 32.77–37.96 cm. Each saved final frame met the task's position
and height tolerances. Combining 538 original demonstrations, nine R4 demonstrations
and 20 R5 demonstrations gave **567 state-machine episodes and 347,556 frames**.

![LeRobot viewer at the start of R5 demonstration zero](act_r5_demo_start.jpg)
![LeRobot viewer at the end of the same demonstration](act_r5_demo_end.jpg)

*Dataset inspection. The [LeRobot viewer](https://huggingface.co/spaces/lerobot/visualize_dataset?dataset=PiXelManKao/cup_stacking_r5&episode=0)
shows the wrist and front views of R5 demonstration 0 at reset and at the last frame
(698, 11.63 s). The gripper has released the blue cup above the pink one.
[Action and joint traces](act_r5_demo_signals.jpg) show the gripper command switching
during grasp and release. These frames come from the state machine.*

## §3 Policy training

Both variants started from the same R4 weights. The control continued on 547 episodes
and R5 trained on all 567. Each used a fresh AdamW optimizer for 5,000 updates, batch
size 8, learning rate 1e-6 for both backbone and policy, weight decay 1e-4 and seed 1000.
ACT predicts 100 actions from front and wrist images and nine joint positions. At evaluation,
we queried it every step and combined overlapping predictions with temporal ensembling
(coefficient 0.01). We used the final checkpoint of each run.

![Training losses, first-run scores and initial geometry of fresh trials](act_r5.png)

*Figure. (A) LeRobot logged the loss every 100 updates. From the first to the last ten
logged values, R5's mean loss moved from 0.0229 to 0.0223. The control averaged 0.0212
in both windows. Training loss stayed within a narrow range. The control had lower loss on its
own training distribution, yet solved fewer matched trials. (B) Each dot covers 50
episodes. The dashed line separates the initial comparison from the five fresh seeds.
(C) Five of the seven fresh failures fell in the shaded near-side, long-transfer region.
The remaining two occurred at shorter distances.*

## §4 Policy results

### Dataset coverage

The course verifier found ≥3 demonstrations per required cell for the blue cup
[16/16](../data_verification/r5/object_pose__blue_cup.png), pink cup
[16/16](../data_verification/r5/object_pose__pink_cup.png) and rectangular light
[9/9](../data_verification/r5/image_augmentation__rect_light.png). Name and color
instructions occurred 353 and 214 times per cup, both above the minimum of ten.
The checker excluded 17 blue and nine pink positions outside the specified rectangle
from the corresponding cell counts. [Verification report](../data_verification/r5/verify_r5.txt).

[All ten first runs](../data_verification/r5/compare_r5.txt) were within coverage on
all three axes, with 488/500 successes. There were **zero outside-coverage trials**,
so an outside success rate cannot be estimated. The fresh seeds test new combinations
within this coverage. Separate position grids can cover each cup individually while
long transfers between those positions remain difficult.

### Matched comparison

The course evaluator counts a stack when the blue cup is within 2 cm of the pink cup on
each horizontal axis and 8–10 cm above it. Each episode has a 20-second simulation limit.
We used four parallel environments and matched positions, lighting and instructions across models.

| Policy | Seed 42 | Seeds 42–44 | Seeds 46–47 | All five | Long transfers near robot |
|---|---:|---:|---:|---:|---:|
| R4 | 47/50 | 141/150 | 96/100 | 237/250 | 10/21 |
| R4 + 5k updates | 48/50 | 143/150 | 95/100 | 238/250 | 10/21 |
| **R5** | **49/50** | **147/150** | **98/100** | **245/250** | **17/21** |

Seed 42 is included in 42–44. The last column is a subset of all five seeds.
R5 recovered eight control failures and lost one control success. All nine changes
occurred in the targeted region. This paired comparison is exploratory because three
seeds were used in earlier diagnosis. We trained each variant once.

### Frozen-policy validation

[Per-seed counts and zero-based failure IDs](https://huggingface.co/PiXelManKao/act_r123b_r5/blob/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts/first_runs.csv) · [First-run records](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts)

| First run | 42 | 43 | 44 | 46 | 47 | 48 | 49 | **50** | 51 | 52 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Successes / 50 | 49 | 49 | 49 | 49 | 49 | 48 | 48 | **50** | 49 | 48 |
| Rate (%) | 98 | 98 | 98 | 98 | 98 | 96 | 96 | **100** | 98 | 96 |

Seeds 42–44 and 46–47 contributed 245/250. Seed 45 informed the earlier R4 diagnosis
and was excluded before the R5 comparison. Seeds 48–52 contributed 243/250
(97.2%, 95% Wilson interval 94.33–98.64% assuming independent trials).
Two further runs each of seeds 42 and 46 reproduced every original success and failure
(196/200). Together these runs yielded **439/450**. Counting each seed only once across
the comparison and validation gives **488/500 (97.6%)**. The repeats assess the same
checkpoint and do not add independent layouts.

**Timing.** The 439 successes took 9.08 simulated seconds on average (95th percentile
10.25, maximum 10.98). Every failure reached the 1,200-step limit. On one L40S, the
nine sequential runs took about 2 h 5 min. Across 75,409 batch calls, the mean CUDA event
interval around action selection was 18.62 ms. The full synchronized policy call, including
processing and transfer, averaged 52.18 ms (95th percentile 60.12 ms). These times exceed
the 16.67 ms budget for real-time 60 Hz control. This limits real-time deployment.
The [course evaluator](../../scripts/rollout.py#L745-L754) uses a [20-second simulation timeout](../../eval/cup_stacking_eval.py#L111)
and imposes no wall-clock deadline on individual actions.

### Recorded policy rollout

![Seed 42 episode 44, front and wrist views of a successful R5 rerun](act_r5_rollout.png)

*Recorded rerun of seed 42, episode 44 (zero-based). The front and wrist views show the
approach, grasp, transfer and first valid stack. The evaluator ends the trial at the first
valid pose, so the final image cannot establish stability after release.*

We recorded a separate run of all 50 episodes after validation. It solved 50/50 in
14 min 49 s. Episode 44, with an initial gap of 33.02 cm, was the only outcome that
changed from the first run. The first run and both timed repeats had failed on that layout.
The positions, lighting and instructions matched across runs. The recording demonstrates
a successful retry. We cannot attribute the change to recording or infer the earlier
failure mechanism. The first-run score remains 49/50. We excluded the video run from
the validation, timing and first-run aggregates.

[Episode 44 video](https://huggingface.co/PiXelManKao/act_r123b_r5/resolve/3bfe8df46724ec21f748ff078a73d4add1660634/rollout_videos/seed42/ep44_succeeded.mp4) · [All 50 videos](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/rollout_videos/seed42) · [Matching rollout log](https://huggingface.co/PiXelManKao/act_r123b_r5/blob/3bfe8df46724ec21f748ff078a73d4add1660634/rollouts/seed42_video.jsonl)

## §5 Discussion

The matched comparison supports targeting gaps in the relative positions of the two cups.
On fresh layouts, R5 still solved only 12/17 near-side long transfers versus 231/233
elsewhere. The [seven timeouts](act_r5_failures.pdf) comprised 5/17 near-side long
transfers, 2/148 shorter near-side transfers and 0/85 other starts. These small counts
warrant caution. Reviewing the grasp, transport and release phases of the five long transfers is
the next step. The fresh trials measure the selected checkpoint's performance in this
simulator. Establishing an advantage over R4 on those trials would require running R4 on
the same seeds. Retraining variability and physical deployment remain untested.

## §7 Resources

| Resource | Hugging Face revision |
|---|---|
| r123b | [Qian0203/cup_stacking_r123b @ 8d7522b](https://huggingface.co/datasets/Qian0203/cup_stacking_r123b/tree/8d7522b03842839d0beb07cb2f014493c467840e) |
| R4 supplement | [PiXelManKao/cup_stacking_r4 @ 98d9251](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r4/tree/98d9251532905dfabca7d3e5cc04ca92f1c2023a) |
| R5 supplement | [PiXelManKao/cup_stacking_r5 @ 8eb4153](https://huggingface.co/datasets/PiXelManKao/cup_stacking_r5/tree/8eb4153f51fe3f738b7a759b5b99567d3625fa4a) |
| Original ACT | [Bing-lin/act_r123b @ 29f6f1f](https://huggingface.co/Bing-lin/act_r123b) |
| R4 initialization | [PiXelManKao/act_r123b_r4 @ 690a2c0](https://huggingface.co/PiXelManKao/act_r123b_r4/tree/690a2c089f627747fed71a8ebceef8734006b2ee) |
| Final policy | [PiXelManKao/act_r123b_r5 @ 3bfe8df](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634) |

[Team fork](https://github.com/Qian-0203/physical-ai26-course-project) ·
[Experiment log and control hashes](../experiments/log.md#act-r5-final-model-1220-cody) ·
[Reproduction](../r5/README.md) ·
[Evaluation records](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/3bfe8df46724ec21f748ff078a73d4add1660634/validation)
