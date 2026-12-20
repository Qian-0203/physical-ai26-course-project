# Report outline (PDF §6.4)

Single English PDF, ≤ 15 pages incl. references/appendices. Submit `<group-id>_cp.zip` with
`report.pdf` (+ `video.mp4` only if the institution requires a presentation video) at the zip root, no enclosing folder.
Course §6.4 (p. 20) requires policy rollout screenshots and training loss figures.
The team also requests W&B screenshots. The presentation video is a separate item (§7, p. 21).
Entry Level: skip items marked (Advanced).

[Final ACT R5 text, figure and pinned resources](act_r5.md) for §§2–5 and 7.
Use seed 42 for the model comparison and seeds 48–52 for generalization.
The R5 loss plot uses local training logs. W&B was disabled during training.
R5 assets include the [LeRobot viewer](act_r5_demo_end.jpg), [action traces](act_r5_demo_signals.jpg),
[coverage results](../data_verification/r5/verify_r5.txt), [failure cases](act_r5_failures.pdf)
and [rollout screenshots](act_r5_rollout.png).

## 1. Task Description
- [ ] The chosen task, its objects, task texts, success term, episode length.

## 2. Data Collection
- [ ] Total episodes and share per method: state machine / keyboard teleop / own method.
- [ ] (Optional) Own collection method: justification + implementation.
- [ ] Visualizations from the LeRobot dataset visualizer.

## 3. Policy Training
- [ ] Model architecture + key configs. (Optional) modifications, motivation, observations.
- [ ] Training procedure; key hyperparameters and optimizer settings.

## 4. Experimental Results
### Data Quality Analysis
- [ ] Selected axes, the spec requirement for each, rationale for the values (from `my_specs/README.md`).
- [ ] Verification results: which requirements are met / not met.
- [ ] Coverage figures (`stores/<name>/figures/`).
- [ ] Success rate inside vs. outside dataset coverage (compare report).
- [ ] Is the data sufficient? What changed in the next collection iteration.
### Policy results
- [ ] Training loss curves (W&B) + analysis of trends / convergence.
- [ ] Success rate over N rollouts; state N and the success criterion.
- [ ] Rollout screenshots.
- [ ] Before/after comparisons across iterations (from `group/experiments/log.md`).

## 5. Discussion
- [ ] Insights, challenges, lessons learned, future work.

## 6. Work Distribution
- [ ] Each member's tasks and contribution % (sums to 100%).

## 7. Resources
- [ ] Public HF dataset link(s); best HF checkpoint link; GitHub fork link.
