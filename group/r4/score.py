"""Compare complete, paired official rollouts. Run in the experiment directory."""
import csv
import json
import math
import sys
from pathlib import Path

EVAL = "5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf"
LIMIT = .3227311380971554


def read(model, seed):
    file = Path("results") / f"{model}-{seed}.jsonl"
    h, *episodes = [json.loads(line) for line in file.read_text().splitlines()]
    assert h["eval_sha256"] == EVAL and h["num_envs"] == 4 and h["seed"] == seed
    assert h["task"] == "Public-CupStacking-Eval-v0" and h["episode_length_s"] == 20
    jobs = [f"r4_{model}_te"]
    if model == "A" and seed in (42, 43, 44):
        jobs.append("cup8_grid_0.01")
    assert h["checkpoint"] in [f"outputs/train/{j}/checkpoints/last/pretrained_model" for j in jobs]
    assert [e["episode"] for e in episodes] == list(range(50))
    assert all(e["type"] == "episode" and e["status"] in ("succeeded", "failed") for e in episodes)
    return episodes


def paired(seed):
    for a, b, c in zip(*(read(m, seed) for m in "ABC"), strict=True):
        assert a["factors"] == b["factors"] == c["factors"]
        assert a["instruction"] == b["instruction"] == c["instruction"]
        pos = a["factors"]["object_position"]
        blue, pink = pos["blue_cup"][:2], pos["pink_cup"][:2]
        d = math.dist(blue, pink)
        yield dict(seed=seed, episode=a["episode"], bx=blue[0], by=blue[1], px=pink[0], py=pink[1],
                   gap_cm=d*100, target=blue[1] < 6.5 and d > LIMIT,
                   **{k: int(e["status"] == "succeeded") for k, e in zip("ABC", (a,b,c))})


def summarize(label, rows):
    print(label, "N", len(rows), {k: sum(r[k] for r in rows) for k in "ABC"})
    for ref in "AB":
        wins = sum(r["C"] > r[ref] for r in rows)
        losses = sum(r["C"] < r[ref] for r in rows)
        n = wins + losses
        p = min(1., 2*sum(math.comb(n, k) for k in range(min(wins, losses)+1))/2**n)
        print(f"  C vs {ref}: +{wins} -{losses}, exact paired p={p:.4f}")


if __name__ == "__main__":
    seeds = list(map(int, sys.argv[1:])) or [42, 45]
    assert len(set(seeds)) == len(seeds)
    rows = []
    for seed in seeds:
        part = list(paired(seed))
        rows.extend(part)
        summarize(seed, part)
        summarize(f"{seed} target", [r for r in part if r["target"]])
    summarize("all", rows)
    summarize("target", [r for r in rows if r["target"]])
    summarize("other", [r for r in rows if not r["target"]])
    with open("paired.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
