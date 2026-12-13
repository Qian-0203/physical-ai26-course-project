"""Attempt-by-attempt comparison of two diag runs on the same seed.
python3 group/diag/compare_ab.py group/logs/diag.jsonl group/logs/diag_adaptive.jsonl"""
import json, math, sys
B = [json.loads(l) for l in open(sys.argv[1])]
A = [json.loads(l) for l in open(sys.argv[2])]
def snap(r, ev): return next((s for s in r["snaps"] if s["tag"] == "phase" and s["event"] == ev), None)
def frames(r):  # total steps = sum of each phase's last step count is not logged; use phase count of snapshots
    return None
for i, (b, a) in enumerate(zip(B, A), 1):
    same = math.dist(a["snaps"][0]["blue"][:2], b["snaps"][0]["blue"][:2]) < 1e-3
    s6, s2, b2 = snap(a, 6), snap(a, 2), snap(b, 2)
    rel = math.dist(s6["blue"][:2], s6["pink"][:2]) * 100 if s6 else float("nan")
    up = (s6["blue"][2] - s6["pink"][2]) * 100 if s6 else float("nan")
    print(f"{i:2d} layout_same={same!s:5s} base={b['success']!s:5s} new={a['success']!s:5s} "
          f"| release: blue-pink {rel:4.1f} cm, blue above pink {up:4.1f} cm "
          f"| grasp ee above cup: new {(s2['ee'][2]-s2['blue'][2])*100:4.1f} base {(b2['ee'][2]-b2['blue'][2])*100:4.1f} cm")
n = len(A)
print(f"new {sum(r['success'] for r in A)}/{n}   baseline on same layouts {sum(r['success'] for r in B[:n])}/{n}")
