# ACT R5 | Final policy selection

**We selected ACT R5 for cup stacking.** With the same 50 trials used for the team comparison
(seed 42), it solved 49, up from 47 for R4 and 46 for ACT at 200k updates. After freezing
the checkpoint, we measured **97.2% success on 250 fresh trials**.

## §2 Data collection

Eight of the ten R4 failures on seeds 42–45 involved long transfers near the robot.
We defined this subset by the initial blue cup position (y < 6.50 m) and an initial
horizontal cup separation greater than 32.2731 cm, the largest gap among the 289
near-side demonstrations in r123b. The adaptive state machine sampled four ranges of
distance and direction with an independent seed (905). We kept 20 of 32 attempts,
with recorded gaps of 32.77–37.96 cm. Each saved final frame met the task's position
and height tolerances. Combining 538 original demonstrations, nine R4 demonstrations
and 20 R5 demonstrations gave **567 state-machine episodes and 347,556 frames**.

## §3 Policy training

Both variants started from the same R4 weights. The control continued on 547 episodes
and R5 trained on all 567. Each used a fresh AdamW optimizer for 5,000 updates, batch
size 8, learning rate 1e-6 for both backbone and policy, weight decay 1e-4 and seed 1000.
ACT predicts 100 actions from front and wrist images and nine joint positions. At evaluation,
we queried it every step and combined overlapping predictions with temporal ensembling
(coefficient 0.01). We used the final checkpoint of each run.

![Training losses, first-run scores and initial geometry of fresh trials](act_r5.png)

*Figure. (A) Training loss logged every 100 updates. The control had lower loss on its
own training distribution, yet solved fewer matched trials. (B) Each dot covers 50
episodes. The dashed line separates the initial comparison from the five fresh seeds.
(C) Five of the seven fresh failures fell in the shaded near-side, long-transfer region.
The remaining two occurred at shorter distances.*

## §4 Policy results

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

**Frozen-policy validation.** Seeds 48–52 scored 48, 48, 50, 49 and 48 out of 50,
respectively (243/250, 95% Wilson interval 94.33–98.64% assuming independent trials).
Two further runs each of seeds 42 and 46 reproduced every original success and failure
(196/200). Together these runs yielded **439/450**. Counting each seed only once across
the comparison and validation gives **488/500 (97.6%)**. The repeats assess the same
checkpoint and do not add independent layouts.

**Timing.** The 439 successes took 9.08 simulated seconds on average (95th percentile
10.25, maximum 10.98). Every failure reached the 1,200-step limit. On one L40S, the
nine sequential runs took about 2 h 5 min. Across 75,409 batch calls, the mean CUDA event
interval around action selection was 18.62 ms. The full synchronized policy call, including
processing and transfer, averaged 52.18 ms (95th percentile 60.12 ms). These times exceed
the 16.67 ms budget for real-time 60 Hz control.

## §5 Discussion

The matched comparison supports targeting gaps in the relative positions of the two cups.
On fresh layouts, R5 still solved only 12/17 near-side long transfers versus 231/233
elsewhere. Reviewing the grasp, transport and release phases of those five failures is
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
| Final policy | [PiXelManKao/act_r123b_r5 @ 53eac18](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/53eac1805cdb8caaa15b92ad563e264ed4422a2d) |

[Team fork](https://github.com/Qian-0203/physical-ai26-course-project) ·
[Experiment log and control hashes](../experiments/log.md#act-r5-final-model-1220-cody) ·
[Reproduction](../r5/README.md) ·
[Evaluation records](https://huggingface.co/PiXelManKao/act_r123b_r5/tree/53eac1805cdb8caaa15b92ad563e264ed4422a2d/validation)
