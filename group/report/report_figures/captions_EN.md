# Figure captions

Insert each figure at 100 % (6.5 in wide). Use the PDF in LaTeX and the PNG in Word.

**Figure 1 (fig1_success_rate).** Success rate over 50 rollouts, by policy and training data. Filled circles are the seed 42 evaluation. Hollow circles repeat the same checkpoint on the same 50 layouts, and diamonds use the layouts of seeds 43 and 44. Grey bars are 95% Wilson intervals for the first seed 42 run. "Rounds 1–2, then 1–3" starts from the rounds 1–2 checkpoint and trains 30k more steps on all three rounds. For ACT at 200k and after round 4, counts follow seeds 42, 43 and 44. Round 5 shows seed 42 first (49), its separate video rerun (50), then seeds 43 and 44 (49 each). Identical scores overlap. The [R5 report](../act_r5.md) covers all ten seeds, including the 50/50 first run on seed 50.

**Figure 2 (fig2_coverage).** Demonstrations per cell after each collection round, counted at the first frame of each episode. Our specification requires at least three per cell, and orange cells fall short. Starts outside the required area are not counted (17 for the blue cup and 8 for the pink cup over all rounds). Lighting bin edges are rounded.

**Figure 3 (fig3_success_by_position).** Rollout outcome by blue cup start position on the same 50 layouts (seed 42). (a) Diffusion Policy trained on rounds 1–2. (b, c) Two runs of the checkpoint fine-tuned on rounds 1–3. Grey dots are the training demonstrations available to each policy. The robot base is below the plotted area, at y = 6.0 m. Numbers on the right give successes in the far (y ≥ 6.55 m), middle and near (y < 6.50 m) bands. Relative to (a), run (b) gains 11 layouts and loses 1, and run (c) gains 12 and loses 4 (exact McNemar p = 0.006 and 0.077, unadjusted).

**Figure 4 (fig4_demonstration).** One scripted demonstration from round 3 (episode 95). The front view is cropped around the robot. The uniform grey band at the bottom of the wrist image is removed.

**Figure 5 (fig5_rollout_success_failure).** Two rollouts of the fine-tuned Diffusion Policy from similar starts (repeated seed 42 run, 43/50). (a) Episode 37 succeeds. The episode ends as soon as the success condition holds (blue cup within 2 cm of the pink cup in both x and y, and 8–10 cm above it), so the gripper is still closed in the last frame. (b) In episode 42 the policy grasps and lifts the cup but opens the gripper before reaching the pink cup. The cup lands beside it and the policy does not recover within the 20 s limit. The same checkpoint solved episode 42 in its first run. Images are cropped as in Figure 4.
