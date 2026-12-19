"""Run from a separate experiment directory containing a scripts symlink to the project."""
from pathlib import Path
import math
import random


def configure(cfg, seed):
    import simulator.datagen.state_machine.cup_stacking as sm
    from simulator.utils.domain_randomization import reset_objects_apart

    sm._ADAPTIVE_PHASES = True
    rng = random.Random(seed)

    def reset(env, env_ids, pose_ranges, min_distance, max_retries):
        for i in range(len(env_ids)):
            while True:
                bx, by = rng.uniform(-.1, -.015), rng.uniform(-.1, .019)
                px, py = rng.uniform(.015, .1), rng.uniform(by, .1)
                if .33 <= math.hypot(.20 + px - bx, py - by) <= .37:
                    break
            poses = {"blue_cup": {"x": (bx, bx), "y": (by, by)},
                     "pink_cup": {"x": (px, px), "y": (py, py)}}
            reset_objects_apart(env, env_ids[i:i+1], poses, min_distance, max_retries)

    terms = [t for t in vars(cfg.events).values() if getattr(t, "func", None) is reset_objects_apart]
    if len(terms) != 1:
        raise RuntimeError(f"Expected one cup reset term, found {len(terms)}")
    terms[0].func = reset


def log_positions(env):
    import torch
    xy = torch.cat([(env.scene[n].data.root_pos_w - env.scene.env_origins)[:, :2]
                    for n in ("blue_cup", "pink_cup")], dim=1).tolist()
    for bx, by, px, py in xy:
        if not (by < 6.5 and py > by and .3299 <= math.hypot(px-bx, py-by) <= .3701):
            raise ValueError(xy)
    print("R4 starts", xy, flush=True)


if __name__ == "__main__":
    source = Path("scripts/datagen/generate.py")
    code = source.read_text()
    # Instrument only this process. Leave the shared task, recorder and evaluation unchanged.
    for marker, extra in [
        ("    env_cfg.use_teleop_device(device)", "    configure(env_cfg, args_cli.seed)"),
        ("                    if not start_record_state:", "                        log_positions(env)"),
    ]:
        if code.count(marker) != 1:
            raise RuntimeError(f"Unexpected generator version at {marker}")
        code = code.replace(marker, marker + "\n" + extra)
    exec(compile(code, str(source), "exec"))
