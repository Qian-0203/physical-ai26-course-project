"""Run from the final evidence directory. Optional positional tags for interim checks."""
from pathlib import Path
import csv
import hashlib
import json
import math
import re
import statistics
import sys

TAGS = "42a 46a 48 49 50 51 52 42b 46b".split()
PREVIOUS = Path("previous")
EVAL = "5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf"
MODEL = "96d1f797e7a7fb7dfcca9c67c04d0230fa8ad2f7258925a923e5de79ca6cdbb3"
CONFIG = "378ceebec9c84759b2235382b59e28f14b363d799f65763d2a499f2834cb546d"
PUBLIC_CONFIG = "27bd64635c7a6db8be72f5d94e7cdf316f01ee14a4cc183eff816860f6fa4067"
ROLLOUT = "0179bb5a0c15afca50319fa4117fd15bd1ef864ec13d9b418b9561abe7fcbe41"
CKPT = "outputs/train/r5_E_te/checkpoints/last/pretrained_model"


def read(path, seed):
    h, *records = map(json.loads, path.read_text().splitlines())
    assert h["eval_sha256"] == EVAL and h["checkpoint"] == CKPT
    assert h["seed"] == seed and h["num_envs"] == 4 and h["episode_length_s"] == 20
    assert h["task"] == "Public-CupStacking-Eval-v0" and not h["fixed_objects"]
    assert [e["episode"] for e in records] == list(range(50))
    assert all(r["status"] in ["succeeded","failed"] for r in records)
    return records


def summarize(values):
    v = sorted(values)
    def pct(p):
        x = p*(len(v)-1)
        a, b = int(x), math.ceil(x)
        return v[a]+(v[b]-v[a])*(x-a)
    return {k:round(x,5) for k,x in dict(n=len(v),mean=statistics.mean(v),min=v[0],
                                      p50=pct(.5),p95=pct(.95),p99=pct(.99),max=v[-1]).items()}


def write(file, rows):
    with open(file,"w",newline="",encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def analyze(tag):
    seed = int(tag[:2])
    base = Path(tag)
    hashes = {path:digest for digest,path in (x.split() for x in (base/"hashes.txt").read_text().splitlines())}
    assert hashes[CKPT+"/model.safetensors"] == MODEL
    assert hashes[CKPT+"/config.json"] in (CONFIG, PUBLIC_CONFIG)
    assert hashes["eval/cup_stacking_eval.py"] == EVAL and hashes["scripts/rollout.py"] == ROLLOUT
    log = (base/"rollout.log").read_text(encoding="utf8",errors="replace")
    assert log.count("round done:")==13 and "episode_length_s = 20" in log
    assert "time_out |   True" in log and "success  |  False" in log
    assert "chunk_size=100, n_action_steps=1" in log and f"[rollout] seed = {seed}\n" in log
    rows = read(base/"result.jsonl",seed)
    failures = [r["episode"] for r in rows if r["status"]=="failed"]
    assert "Final success rate:" in log and f"[{50-len(failures)}/50]" in log.split("Final success rate:")[-1]
    old = read(PREVIOUS/f"E-{seed}.jsonl",seed) if seed in (42,46) else None
    timings = [json.loads(row) for row in (base/"steps.jsonl").read_text().splitlines()]
    assert all(0 < x["select_ms"] < 30000 and 0 < x["policy_ms"] < 30000 for x in timings)
    episodes = []
    index = 0
    for start in range(0,50,4):
        k = min(4,50-start)
        active = set(range(start,start+k))
        chunk = []
        while active:
            step = timings[index]
            index += 1
            assert step["first"]==start and step["batch"]==k and step["step"]==len(chunk)+1
            assert step["step"]<=1200 and abs(step["step_dt"]-1/60)<1e-10
            assert not chunk or step["wall_s"]>chunk[-1]["wall_s"]
            chunk.append(step)
            for i in step["finished"]:
                active.remove(i)
                row = rows[i]
                if old:
                    assert (old[i]["factors"],old[i]["instruction"]) == (row["factors"],row["instruction"])
                pos = row["factors"]["object_position"]
                b,p = pos["blue_cup"][:2],pos["pink_cup"][:2]
                dist = math.dist(b,p)
                sel = [x["select_ms"] for x in chunk]
                pol = [x["policy_ms"] for x in chunk]
                episodes.append(dict(run=tag,seed=seed,id=i,success=int(row["status"]=="succeeded"),
                    original=int(old[i]["status"]=="succeeded") if old else "",
                    steps=len(chunk),sim_s=len(chunk)*step["step_dt"],wall_s=step["wall_s"],
                    bx=b[0],by=b[1],px=p[0],py=p[1],gap_cm=100*dist,target=int(b[1]<6.50 and dist>.3227311380971554),
                    select_mean_ms=statistics.mean(sel),policy_mean_ms=statistics.mean(pol),
                    policy_p95_ms=summarize(pol)["p95"]))
    assert index==len(timings) and len(episodes)==50
    elapsed=float((base/"end").read_text())-float((base/"start").read_text())
    err = [line for line in log.splitlines() if re.search(r"\[Error\]|Traceback|discarded",line)]
    result=dict(run=tag,seed=seed,success=50-len(failures),failures=" ".join(map(str,failures)),
                job_s=round(elapsed,2),issues=len(err),calls=len(timings),
                sim_success_s=round(statistics.mean(r["sim_s"] for r in episodes if r["success"]),4),
                policy_p95_ms=summarize([s["policy_ms"] for s in timings])["p95"])
    print(result)
    return result, sorted(episodes,key=lambda r:r["id"]), timings


def main(tags):
    if Path("manifest.sha256").exists():
        for row in Path("manifest.sha256").read_text().splitlines():
            expected, path = row.split()
            assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected,path
    results,episodes,steps = [],[],[]
    for tag in tags:
        result,rows,timings=analyze(tag)
        results.append(result)
        episodes.extend(rows)
        steps.extend(timings)
    write("runs.csv",results)
    write("episodes.csv",episodes)
    summary = {}
    for group,subset in [("all",episodes),("unseen",[r for r in episodes if r["seed"]>=48]),
                         ("repeat",[r for r in episodes if r["seed"]<48])]:
        if not subset:
            continue
        successes = [r for r in subset if r["success"]]
        target = [r for r in subset if r["target"]]
        stats = dict(n=len(subset),wins=len(successes),target=len(target),target_wins=sum(r["success"] for r in target),
                     sim_s=summarize([r["sim_s"] for r in successes]),wall_s=summarize([r["wall_s"] for r in successes]),
                     fail_steps=sorted(set(r["steps"] for r in subset if not r["success"])),
                     unique_layouts=len({(r["bx"],r["by"],r["px"],r["py"]) for r in subset}))
        print(group,stats)
        summary[group]=stats
    for seed in (42,46):
        groups=[r for r in results if r["seed"]==seed]
        if groups:
            orig=read(PREVIOUS/f"E-{seed}.jsonl",seed)
            scores=[sum(r["status"]=="succeeded" for r in orig)]+[r["success"] for r in groups]
            flips=sorted(set(r["id"] for r in episodes if r["seed"]==seed and r["success"]!=r["original"]))
            summary[str(seed)]=dict(scores=scores,spread=max(scores)-min(scores),flips=flips)
            print(seed,summary[str(seed)])
    for key in ("select_ms","policy_ms"):
        values=[s[key] for s in steps]
        summary[key]=dict(**summarize(values),over_60hz=sum(x>1000/60 for x in values))
        print(key,summary[key])
    summary["total_job_seconds"]=sum(r["job_s"] for r in results)
    if tags==TAGS:
        summary["criteria"]=dict(unseen_mean=summary["unseen"]["wins"]>=238,
                                 minimum=all(r["success"]>=45 for r in results),
                                 repeat=all(summary[s]["spread"]<=2 for s in ("42","46")))
        print(summary["criteria"])
    Path("summary.json").write_text(json.dumps(summary,indent=2)+"\n")


if __name__=="__main__":
    main(sys.argv[1:] or TAGS)
