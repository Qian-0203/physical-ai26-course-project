"""Build scripts/datagen/generate_diag.py: a copy of generate.py that logs, per attempt,
cup and gripper positions at every state-machine phase change and at the end.
Output: one JSON line per attempt in $DIAG_OUT. Does not touch generate.py."""
import pathlib, sys
src = pathlib.Path("scripts/datagen/generate.py").read_text()

helper = '''
import json as _json
_DIAG = {"rows": [], "cur": None, "prev_event": None}
def _diag_snap(env, sm, tag):
    o = env.scene.env_origins[0]
    b = (env.scene["blue_cup"].data.root_pos_w[0] - o).tolist()
    p = (env.scene["pink_cup"].data.root_pos_w[0] - o).tolist()
    r = env.scene["robot"]
    ee = (r.data.body_pos_w[0, sm._ee_body_idx] - o).tolist()
    fj = r.data.joint_pos[0, -2:].tolist()
    return {"tag": tag, "event": int(sm._event), "step": int(sm._step_count),
            "blue": [round(v, 4) for v in b], "pink": [round(v, 4) for v in p],
            "ee": [round(v, 4) for v in ee], "fingers": [round(v, 4) for v in fj]}
def _diag_step(env, sm):
    if _DIAG["cur"] is None:
        _DIAG["cur"] = {"snaps": [_diag_snap(env, sm, "start")]}
        _DIAG["prev_event"] = int(sm._event)
    elif int(sm._event) != _DIAG["prev_event"]:
        _DIAG["cur"]["snaps"].append(_diag_snap(env, sm, "phase"))
        _DIAG["prev_event"] = int(sm._event)
    y = getattr(sm, "_gripper_down_yaw_offset_w", None)
    if y is not None and "yaw_offset" not in _DIAG["cur"]:
        _DIAG["cur"]["yaw_offset"] = round(float(y[0]), 4)
def _diag_end(env, sm, success, fell):
    cur = _DIAG["cur"] or {"snaps": []}
    cur["snaps"].append(_diag_snap(env, sm, "end"))
    cur["success"] = bool(success); cur["fell"] = bool(fell)
    with open(os.environ.get("DIAG_OUT", "group/logs/diag.jsonl"), "a") as f:
        f.write(_json.dumps(cur) + "\\n")
    _DIAG["cur"] = None; _DIAG["fell"] = False
'''

def sub(old, new):
    global src
    assert src.count(old) == 1, f"pattern not unique/found: {old[:60]!r}"
    src = src.replace(old, new)

sub("def _any_object_fell(", helper + "\n\ndef _any_object_fell(")
sub("""                if sm.is_episode_done:
                    (""", """                if sm.is_episode_done:
                    _diag_end(env, sm, bool(sm.success_mask(env)[0].item()), _DIAG.get("fell", False))
                    (""")
sub("""                    sm.advance()
""", """                    sm.advance()
                    _diag_step(env, sm)
""")
sub("""                        sm._episode_done = True""", """                        sm._episode_done = True
                        _DIAG["fell"] = True""")
pathlib.Path("scripts/datagen/generate_diag.py").write_text(src)
print("wrote scripts/datagen/generate_diag.py")
