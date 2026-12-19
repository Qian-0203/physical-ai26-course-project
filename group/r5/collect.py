"""R5 collection only. Execute beside the shared scripts symlink."""
import math
import random
from pathlib import Path


def sample(rng, stratum):
    # Two long horizontal starts, one medium diagonal and one steep diagonal.
    low, high, dy_min, dy_max = [
        (.360, .382, .025, .09),
        (.332, .36, .035, .09),
        (.328, .37, .09, .14),
        (.328, .37, .14, .19),
    ][stratum]
    for _ in range(10000):
        d = rng.uniform(low, high)
        dy = rng.uniform(dy_min, dy_max)
        dx = math.sqrt(d*d - dy*dy)
        bx = rng.uniform(-.098, -.012)
        by = rng.uniform(-.098, min(.014, .098-dy))
        px, py = bx + dx - .2, by + dy
        if .015 <= px <= .098:
            return bx, by, px, py
    raise RuntimeError("Infeasible collection bounds")


def configure(cfg, seed):
    import simulator.datagen.state_machine.cup_stacking as sm
    from simulator.utils.domain_randomization import reset_objects_apart
    sm._ADAPTIVE_PHASES = True
    rng = random.Random(seed)

    def reset(env, env_ids, pose_ranges, min_distance, max_retries):
        for i, idx in enumerate(env_ids.tolist()):
            bx, by, px, py = sample(rng, idx % 4)
            poses = {"blue_cup": {"x": (bx, bx), "y": (by, by)},
                     "pink_cup": {"x": (px, px), "y": (py, py)}}
            reset_objects_apart(env, env_ids[i:i+1], poses, min_distance, max_retries)

    terms = [t for t in vars(cfg.events).values() if getattr(t, "func", None) is reset_objects_apart]
    if len(terms) != 1:
        raise RuntimeError("Unexpected cup reset signature")
    terms[0].func = reset


def positions(env):
    import torch
    return [env.scene[n].data.root_pos_w - env.scene.env_origins for n in ("blue_cup","pink_cup")]


def log_positions(env):
    import torch
    xy = torch.cat([c[:, :2] for c in positions(env)], dim=1).tolist()
    for bx, by, px, py in xy:
        if not (by < 6.5 and py > by and .3279 <= math.hypot(px-bx, py-by) <= .3821):
            raise ValueError(xy)
    print("R5 starts", xy, flush=True)


def strict_stack(env):
    blue, pink = positions(env)
    d = blue - pink
    print("R5 offsets", d.tolist(), flush=True)
    return (d[:, :2].abs() <= .02).all(dim=1) & (d[:, 2] >= .08) & (d[:, 2] <= .10)


if __name__ == "__main__":
    source = Path("scripts/datagen/generate.py")
    code = source.read_text()
    for marker, extra in [
        ("    env_cfg.use_teleop_device(device)", "    configure(env_cfg, args_cli.seed)"),
        ("        _replace_recorder_manager(env, env_cfg, args_cli)",
         "        env.recorder_manager._buffers.dataset.start_image_writer(num_threads=5)"),
        ("                    if not start_record_state:", "                        log_positions(env)"),
        ("        success_mask = sm.success_mask(env).bool()",
         "        env.recorder_manager._buffers.dataset._wait_image_writer()\n        success_mask &= strict_stack(env)"),
    ]:
        if code.count(marker) != 1:
            raise RuntimeError(f"Unexpected generator version at {marker}")
        code = code.replace(marker, marker + "\n" + extra)
    exec(compile(code, str(source), "exec"))
