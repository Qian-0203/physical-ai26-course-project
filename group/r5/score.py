"""Verify and compare official R4 vs R5 continuation vs R5 supplement evaluations."""
from pathlib import Path
import csv
import json
import math
import sys

EVAL = "5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf"
LIMIT = .3227311380971554
JOBS = {"C": "r4_C_te", "D": "r5_D_te", "E": "r5_E_te"}


def read(model, seed):
    path = Path("results") / f"{model}-{seed}.jsonl"
    h, *episodes = [json.loads(line) for line in path.read_text().splitlines()]
    assert h["eval_sha256"] == EVAL and h["num_envs"] == 4 and h["seed"] == seed
    assert h["task"] == "Public-CupStacking-Eval-v0" and h["episode_length_s"] == 20 and not h["fixed_objects"]
    assert h["checkpoint"] == f"outputs/train/{JOBS[model]}/checkpoints/last/pretrained_model"
    assert [e["episode"] for e in episodes] == list(range(50))
    assert all(e["type"] == "episode" and e["status"] in ("succeeded", "failed") for e in episodes)
    return episodes


def paired(seed):
    for c, d, e in zip(*(read(m, seed) for m in JOBS), strict=True):
        assert c["factors"] == d["factors"] == e["factors"]
        assert c["instruction"] == d["instruction"] == e["instruction"]
        pos = c["factors"]["object_position"]
        blue, pink = pos["blue_cup"][:2], pos["pink_cup"][:2]
        dist = math.dist(blue, pink)
        yield dict(seed=seed, episode=c["episode"], bx=blue[0], by=blue[1], px=pink[0], py=pink[1],
                   gap_cm=dist*100, dy_cm=(pink[1]-blue[1])*100, target=blue[1] < 6.5 and dist > LIMIT,
                   **{k: int(t["status"] == "succeeded") for k, t in zip(JOBS, (c,d,e))})


def summarize(label, rows):
    print(label, "N", len(rows), {k: sum(r[k] for r in rows) for k in JOBS})
    for ref in "CD":
        wins = sum(r["E"] > r[ref] for r in rows)
        losses = sum(r["E"] < r[ref] for r in rows)
        n = wins + losses
        p = min(1., 2*sum(math.comb(n, k) for k in range(min(wins, losses)+1))/2**n)
        print(f"  E vs {ref}: +{wins} -{losses}, exact paired p={p:.4f}")


if __name__ == "__main__":
    seeds = list(map(int, sys.argv[1:])) or [42, 43, 44, 46, 47]
    assert len(set(seeds)) == len(seeds)
    rows = []
    for seed in seeds:
        part = list(paired(seed))
        rows.extend(part)
        summarize(seed, part)
        summarize(f"{seed} target", [r for r in part if r["target"]])
    for label, keys in [("regression", {42,43,44}), ("unseen", {46,47}), ("all", set(seeds))]:
        sample = [r for r in rows if r["seed"] in keys]
        if not sample:
            continue
        summarize(label, sample)
        summarize(label+" target", [r for r in sample if r["target"]])
        summarize(label+" other", [r for r in sample if not r["target"]])
    with open("paired.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
