# my_specs/

The group's filled-in coverage specs, one `.ttl` per axis that we check.
Created from `specs/cup_stacking/` with `group/pipeline/00_init_specs.sh`.
The name/color phrases in `object_property.ttl` are the shipped ones (the evaluation's wording).

**Design rule: every spec describes the public evaluation's distribution
(`eval/cup_stacking_eval.py`), not what our data has now.** A spec copied from the
current data would hide exactly the gaps the check is meant to find. A failed
check therefore tells us where the next collection round has to add episodes.

| Axis | File | Our requirement | Why these values |
|---|---|---|---|
| Object Poses (VB-POSE) | `object_pose.ttl` | blue_cup x 8.80–9.00, y 6.38–6.58; pink_cup x 9.00–9.20, y 6.38–6.58; 4 × 4 grid (5 cm cells); ≥ 3 episodes per cell | The areas are the eval's nominal positions (blue 8.90, 6.48; pink 9.10, 6.48) ± 0.10 m. 5 cm cells match both the ±5 cm success tolerance and our failure analysis: the state machine's success dropped sharply within one 5 cm band at the eval's far edges (blue y 6.53–6.58: 2/14; blue x 8.80–8.85: 2/11), so a coarser grid would hide that. 3 per cell = at least 48 episodes per object, which random placement fills with roughly 150–200 episodes. |
| Image Augmentations (V-AUG) | `image_augmentation.ttl` | intensity 2500–8000, color temperature 3000–6500 K; 3 × 3 bins; ≥ 3 episodes per cell | The ranges are the eval's. 3 bins split each range into about 1830 intensity units and 1170 K, roughly the step at which the camera images look clearly darker/brighter or warmer/cooler. 9 cells × 3 = 27 episodes minimum. Lighting does not change the state machine's success, so widening it costs no extra attempts. |
| Object Properties (S-PROP) | `object_property.ttl` | ≥ 10 episodes for each reference ("blue cup", "blue object", "pink cup", "pink object") | The eval uses name and color references 50/50, so the policy must have seen both. 10 per reference is a small, clearly measurable floor that a 0.5/0.5 recording weight fills with about 20 episodes. |

The "Why" column goes straight into report §4 (Data Quality Analysis).

## Result on round 1 (`cup_stacking_r1`, 125 episodes)

Round 1 used the course's default collection settings, which are narrower than the
evaluation on all three axes. `verify` result: **all three specs NOT met.**

| Axis | Round 1 setting | Verdict | What is missing |
|---|---|---|---|
| Object Poses | blue x 8.907–9.002, y 6.474–6.567; pink x 9.094–9.124, y 6.453–6.483 | blue 6/16, pink 4/16 cells | blue: the whole x < 8.90 half and the y < 6.43 row; pink: everything outside a 3 cm × 3 cm patch |
| Image Augmentations | intensity 4500–5500, 5300–5900 K | 2/9 cells | every intensity outside 4333–6167 and every color temperature below 4167 K |
| Object Properties | reference weights name 0.99 / color 0.01 | name 122 / color 3 per object | "blue object" and "pink object" (3 of 10 each) |

Iteration 2 therefore collects with the evaluation's ranges for lighting and
positions, and reference weights 0.5 / 0.5. Figures: `stores/cup_stacking_r1/figures/` on gpu01.

Known issue: `store.py verify --json` crashes (`Decimal is not JSON serializable`)
when `image_augmentation.ttl` is among the specs. The printed report, findings and
figures are written before the crash, so the result above is complete.
