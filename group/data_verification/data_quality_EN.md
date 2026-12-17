# Data Quality Analysis (report §4)

Draft text for the report. Figure numbers refer to `group/report/report_figures/`.

## Axes and requirements

We checked three generalization axes with the course verification tool. Each specification describes the start conditions of the public evaluation, not the range of our own data, so an unmet requirement shows where to collect next.

| Axis | Requirement | Why these values |
|---|---|---|
| Object poses | Blue cup x 8.80–9.00 m, pink cup x 9.00–9.20 m, both y 6.38–6.58 m. 4 × 4 cells, at least 3 demonstrations per cell | The areas are the evaluation's start areas. In 40 test runs of the scripted demonstrator, only 2 of 14 succeeded in the farthest 5 cm band and 2 of 11 in the leftmost, so larger cells would hide the weak regions. |
| Lighting | Intensity 2500–8000, color temperature 3000–6500 K. 3 × 3 cells, at least 3 demonstrations per cell | The ranges are the evaluation's. One cell spans about 1830 intensity units and 1170 K. |
| Object references | At least 10 demonstrations for each of "blue cup", "blue object", "pink cup" and "pink object" | The evaluation uses the name and the color wording equally often. |

## Verification results

| Training data | Demos | Blue cup cells | Pink cup cells | Lighting cells | Name / color wording | Result |
|---|---:|---:|---:|---:|---:|---|
| Round 1 | 125 | 6/16 | 4/16 | 2/9 | 122 / 3 | No axis met |
| Rounds 1–2 | 369 | 15/16 | 16/16 | 9/9 | 251 / 118 | Object poses not met |
| Rounds 1–3 | 538 | 16/16 | 16/16 | 9/9 | 337 / 201 | All axes met |

Figure 2 shows the demonstrations in every cell. A start outside the required area gives a warning and is not counted. Over all three rounds this affects 17 blue cup and 8 pink cup starts.

## What changed between rounds

**Round 2** widened the cup positions and the lighting to the evaluation ranges and used both wordings equally often. Of 452 attempts, 244 succeeded and were saved. One blue cup cell stayed empty (x 8.80–8.85 m, y 6.53–6.58 m). Only successful demonstrations are saved, so cells where the demonstrator itself fails receive little data.

**Round 3** targeted the two weak regions found in round 2: the far edge of the blue cup area and warm light. Ending each motion phase when the gripper reached its target raised the demonstrator's far-edge success from 1/20 to 14/20 in a pilot. We then saved 95 far-edge and 74 warm-light demonstrations, which put 20 demonstrations in the empty cell.

## Success within and beyond coverage

We compared each rollout with the data its policy was trained on. A rollout counts as covered when its start conditions meet the requirement on every axis.

| Policy | Training data | Covered | Not covered |
|---|---|---:|---:|
| `dp_r1` (object poses only) | Round 1 | 0/5 | 2/45 |
| `dp_r12` | Rounds 1–2 | 35/46 | 0/4 |
| `dp_r123b`, two runs | Rounds 1–3 | 34/50, 38/50 | no rollouts |
| `dp_r12ft`, two runs on seed 42 | Rounds 1–2, then 1–3 | 45/50, 43/50 | no rollouts |
| `dp_r12ft`, seeds 43 and 44 | Rounds 1–2, then 1–3 | 39/50, 42/50 | no rollouts |

For `dp_r12`, success was 35/46 within coverage and 0/4 beyond it (Fisher exact test, p = 0.006). All four uncovered rollouts started in the empty blue cup cell, so this result rests on a small sample from one region. After round 3, `dp_r12ft` succeeded on these same four layouts in both seed 42 runs. On seeds 43 and 44 it succeeded in 5 of 8 rollouts from that cell.

Coverage did not explain every failure. `dp_r1` had no rollout covered on all three axes. On object poses alone it failed all five covered rollouts.

## Is the data sufficient?

The final dataset meets every requirement we set, but that is not enough for reliable success. With every rollout covered, `dp_r12ft` still failed 5 to 11 of 50 rollouts, and `dp_r123b`, trained from scratch on the same data, reached only 34/50 and 38/50. The training procedure therefore matters as well as coverage.

Two limits remain in the data:

- **Uneven density.** The blue cup cells hold between 11 and 71 demonstrations. Only 13% of the demonstrations start at the far edge (y ≥ 6.55 m), compared with 11 of the 50 seed 42 rollouts.
- **Separate axes.** The check counts cup position and lighting independently. Of the 144 combinations of a blue cup cell and a lighting cell, 13 have no demonstration and 59 have only one or two.

A further round should target these sparse combinations and the far edge, not add more demonstrations at random.
