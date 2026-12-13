"""How far the gripper was from each phase's target when that phase ended (fixed timeline)."""
import json, math, statistics as st
rows = [json.loads(l) for l in open("group/logs/diag.jsonl")]
# phase k ends at the snapshot whose event == k+1; target is relative to the cup it tracks
TARGET = {0: ("blue", 0.15), 1: ("blue", 0.08), 4: ("pink", 0.25), 5: ("pink", 0.09)}
def snap(r, ev): return next((s for s in r["snaps"] if s["tag"] == "phase" and s["event"] == ev), None)
for k, (cup, dz) in TARGET.items():
    for label, grp in (("ok", [r for r in rows if r["success"]]), ("fail", [r for r in rows if not r["success"]])):
        xy, z = [], []
        for r in grp:
            s = snap(r, k + 1)
            if not s: continue
            c = s[cup]
            xy.append(math.dist(s["ee"][:2], c[:2])); z.append(s["ee"][2] - (c[2] + dz))
        if xy:
            q = lambda a, p: sorted(a)[min(len(a) - 1, int(p * len(a)))]
            print(f"phase {k} {label:4s} n={len(xy):2d}  xy med {st.median(xy)*100:4.1f} p90 {q(xy,.9)*100:4.1f} max {max(xy)*100:4.1f} cm"
                  f" | z med {st.median(z)*100:+5.1f} p90 {q(z,.9)*100:+5.1f} max {max(z)*100:+5.1f} cm")
