"""Print phase-by-phase positions for chosen attempts: python3 detail_diag.py 3 9 11"""
import json, math, sys
rows = [json.loads(l) for l in open("group/logs/diag.jsonl")]
for i in map(int, sys.argv[1:]):
    r = rows[i - 1]; print("attempt", i, "success", r["success"], "yaw", r.get("yaw_offset"))
    for s in r["snaps"]:
        b, p, e = s["blue"], s["pink"], s["ee"]
        print(f"  ev{s['event']} {s['tag']:5s} blue {b[0]:.3f},{b[1]:.3f},{b[2]:.3f}  pink {p[0]:.3f},{p[1]:.3f},{p[2]:.3f}  "
              f"ee {e[0]:.3f},{e[1]:.3f},{e[2]:.3f}  ee-blue {math.dist(e[:2], b[:2]):.3f}  ee-pink {math.dist(e[:2], p[:2]):.3f}  "
              f"blue-pink {math.dist(b[:2], p[:2]):.3f}  fing {s['fingers'][0]:.4f}")
