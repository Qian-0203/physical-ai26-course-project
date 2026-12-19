"""Render the English R5 report figure from a local copy of the Hub model records."""
import csv
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def rows(path):
    with (Path(sys.argv[1]) / path).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


ink, teal, gray, red = "#153249", "#00776D", "#586885", "#B03518"
plt.rcParams.update({"font.size": 9, "text.color": ink, "axes.labelcolor": ink,
                     "xtick.color": ink, "ytick.color": ink, "axes.edgecolor": "#A8B7C5",
                     "axes.spines.right": False, "axes.spines.top": False})
fig = plt.figure(figsize=(6.5, 4.65), layout="constrained")
grid = fig.add_gridspec(2, 2, height_ratios=[1, 1.12], hspace=.12, wspace=.04)
loss, scores, gaps = fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1]), fig.add_subplot(grid[1, :])
for ax, title in zip((loss, scores, gaps), ("A   Training loss", "B   First run per seed", "C   Fresh layouts (seeds 48–52)")):
    ax.set_title(title, loc="left", weight="bold", fontsize=10, pad=8, color=ink)
    ax.grid(axis="y", lw=.55, color="#DCE4EA")
    ax.set_axisbelow(True)

for m, label, color in [("D", "Continued", gray), ("E", "R5", teal)]:
    entries = rows(f"training/loss_{m}.csv")
    loss.plot([int(r["step"])/1000 for r in entries], [float(r["loss"]) for r in entries],
              color=color, label=label, linewidth=1.2)
loss.set(xlabel="Updates (thousands)", ylim=(.0196, .027), yticks=[.020, .022, .024, .026])
loss.legend(frameon=False, ncols=2, loc="upper right", handlelength=1.1)

paired = rows("validation/comparison/paired.csv")
fresh = [r for r in rows("validation/episodes.csv") if int(r["seed"]) >= 48]
seeds = [42, 43, 44, 46, 47, 48, 49, 50, 51, 52]
for i, seed in enumerate(seeds):
    outcomes = [int(r["E"] if "E" in r else r["success"]) for r in paired + fresh if int(r["seed"]) == seed]
    assert len(outcomes) == 50
    scores.scatter(i, 2*sum(outcomes), color=gray if i < 5 else teal, s=27)
scores.axvline(4.5, color="#A8B7C5", ls="--", lw=1)
scores.set(xlabel="Evaluation seed", ylim=(94, 100.8), xlim=(-.5, 9.5), yticks=[94, 96, 98, 100])
scores.set_xticks(range(len(seeds)), seeds)
scores.yaxis.set_major_formatter(PercentFormatter(decimals=0))

gaps.fill_between([6.37, 6.50], 32.2731, 42, color="#FCEBDD")
for ok, marker, color, label in [(1, "o", teal, "Success"), (0, "X", red, "Failure")]:
    sample = [r for r in fresh if int(r["success"]) == ok]
    gaps.scatter([float(r["by"]) for r in sample], [float(r["gap_cm"]) for r in sample],
                 color=color, marker=marker, s=14 if ok else 48, alpha=.62 if ok else 1,
                 label=f"{label} ({len(sample)})", edgecolors="white", linewidths=.4)
gaps.set(xlabel="Initial blue cup y (m)", ylabel="Initial cup gap (cm)", ylim=(4, 42), xlim=(6.37, 6.59))
gaps.legend(frameon=False, loc="upper left", bbox_to_anchor=(1, 1), borderaxespad=0, handletextpad=.1)
gaps.text(1.02, .54, "Shaded area\n12/17 solved\n\nElsewhere\n231/233 solved", transform=gaps.transAxes, va="top")
fig.savefig(Path(__file__).resolve().parents[1] / "report/act_r5.png", dpi=300)
