"""Classify each attempt in a diag JSONL by the phase where it went wrong."""
import json, sys, math
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else "group/logs/diag.jsonl")]
PH = ["above_blue", "approach", "grasp", "lift", "to_pink", "release", "away"]
def at(r, ev):  # snapshot taken when phase `ev` began
    for s in r["snaps"]:
        if s["tag"] == "phase" and s["event"] == ev: return s
    return None
out = []
for i, r in enumerate(rows, 1):
    s0, end = r["snaps"][0], r["snaps"][-1]
    z0 = s0["blue"][2]
    lift = at(r, 4)          # start of "move to pink" = end of lift
    rel = at(r, 5)           # start of release = carried over pink
    lifted = lift is not None and lift["blue"][2] - z0 > 0.05
    carried = rel is not None and rel["blue"][2] - z0 > 0.05
    dxy = math.dist(end["blue"][:2], end["pink"][:2])
    pink_moved = math.dist(end["pink"][:2], s0["pink"][:2])
    if r["success"]: why = "ok"
    elif r.get("fell"): why = "fell"
    elif not lifted: why = "not_lifted"
    elif not carried: why = "dropped_in_transit"
    else: why = "misplaced"
    d0 = math.dist(s0["blue"][:2], s0["pink"][:2])
    out.append((i, why, s0["blue"][:2], s0["pink"][:2], d0, r.get("yaw_offset"), dxy, pink_moved,
                lift["fingers"] if lift else None, end["blue"][2] - z0))
    print(f"{i:2d} {why:18s} blue0 {s0['blue'][0]:.3f},{s0['blue'][1]:.3f} pink0 {s0['pink'][0]:.3f},{s0['pink'][1]:.3f} "
          f"d0 {d0:.3f} yaw {r.get('yaw_offset')} fingers@lift {lift['fingers'] if lift else None} "
          f"end_dxy {dxy:.3f} blue_dz_end {end['blue'][2]-z0:+.3f} pink_moved {pink_moved:.3f}")
from collections import Counter
print(Counter(o[1] for o in out))
for k in ("ok", "not_lifted", "dropped_in_transit", "misplaced"):
    g = [o for o in out if o[1] == k]
    if not g: continue
    avg = lambda f: sum(f(o) for o in g) / len(g)
    print(f"{k:18s} n={len(g):2d} blue_x {avg(lambda o:o[2][0]):.3f} blue_y {avg(lambda o:o[2][1]):.3f} "
          f"pink_x {avg(lambda o:o[3][0]):.3f} pink_y {avg(lambda o:o[3][1]):.3f} d0 {avg(lambda o:o[4]):.3f}")
