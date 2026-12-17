"""Draw the five report figures from data/ into figures/ (PDF and 300 dpi PNG).

    python make_figures.py

Needs matplotlib, numpy and Pillow. Every figure is 6.5 in wide: insert it at 100 % so that
the text stays at 9 pt (panel and axis titles) and 8 pt (everything else).
"""
import csv, json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from PIL import Image

HERE = Path(__file__).resolve().parent
DATA, OUT = HERE / "data", HERE / "figures"
OUT.mkdir(exist_ok=True)

# ---- shared style -------------------------------------------------------------------------
WIDTH = 6.5
TITLE, BODY = 9, 8
INK, MUTED = "#1a1a1a", "#595959"
BLUE, ORANGE = "#2166ac", "#d6561f"
plt.rcParams.update({
    "font.family": "Arial", "font.size": BODY, "text.color": INK,
    "axes.titlesize": TITLE, "axes.labelsize": TITLE, "axes.labelcolor": INK,
    "axes.edgecolor": INK, "axes.linewidth": 0.6,
    "xtick.labelsize": BODY, "ytick.labelsize": BODY, "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 3, "ytick.major.size": 3,
    "legend.fontsize": BODY, "legend.frameon": False, "pdf.fonttype": 42,
})


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rollout(name):
    with open(DATA / "rollouts" / f"{name}.jsonl", encoding="utf-8") as f:
        eps = [json.loads(line) for line in f][1:]
    xy = np.array([e["factors"]["object_position"]["blue_cup"][:2] for e in eps])
    return xy, np.array([e["status"] == "succeeded" for e in eps])


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (mid - half), 100 * (mid + half)


# ---- Figure 1: success rate by training data ----------------------------------------------
def figure1():
    runs = rows("success_rates.csv")
    for r in runs:
        if r["source"].startswith("rollouts/"):
            _, ok = rollout(Path(r["source"]).stem)
            assert (ok.sum(), len(ok)) == (int(r["successes"]), int(r["trials"])), r
    groups = {}
    for r in runs:
        groups.setdefault(r["policy"], {}).setdefault((r["training_data"], r["demos"], r["steps"]), []).append(r)

    names = {"ACT": "ACT with temporal ensembling"}
    n_rows = sum(len(g) + 1 for g in groups.values())
    height = 0.215 * n_rows + 1.0
    fig = plt.figure(figsize=(WIDTH, height))
    ax = fig.add_axes([0.415, 0.50 / height, 0.40, 0.215 * n_rows / height])
    style = {"first": dict(marker="o", mfc=BLUE, mec="white", mew=0.6, ms=6.5),
             "rerun": dict(marker="o", mfc="white", mec=BLUE, mew=1.1, ms=5.5),
             "other": dict(marker="D", mfc="white", mec=MUTED, mew=1.0, ms=4.5)}
    left = ax.get_yaxis_transform()
    y = 0
    for policy, configs in groups.items():
        ax.text(-1.015, y, names.get(policy, policy), transform=left, va="center_baseline", fontsize=BODY, weight="bold")
        y += 1
        for (data, demos, steps), rs in configs.items():
            ax.text(-0.975, y, data.replace("-", "\N{EN DASH}"), transform=left, va="center_baseline")
            ax.text(-0.345, y, demos, transform=left, va="center_baseline", ha="right")
            ax.text(-0.05, y, steps, transform=left, va="center_baseline", ha="right")
            first = next(r for r in rs if r["kind"] == "first")
            ax.plot(wilson(int(first["successes"]), int(first["trials"])), [y, y], color="#b5b5b5", lw=1.4,
                    solid_capstyle="butt", zorder=1)
            for r in sorted(rs, key=lambda r: r["kind"] == "first"):
                ax.plot(100 * int(r["successes"]) / int(r["trials"]), y, ls="", zorder=3, **style[r["kind"]])
            ax.text(1.05, y, ", ".join(r["successes"] for r in rs), transform=left, va="center_baseline")
            y += 1
    ax.set(xlim=(0, 100), ylim=(y - 0.5, -0.5), yticks=[], xticks=range(0, 101, 20), xlabel="Success rate (%)")
    ax.grid(axis="x", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    ax.spines[["left", "right", "top"]].set_visible(False)
    for x, t, ha in [(-1.015, "Training data", "left"), (-0.345, "Demos", "right"), (-0.05, "Steps", "right"),
                     (1.05, "Successes of 50", "left")]:
        ax.text(x, -1.0, t, transform=left, va="center_baseline", ha=ha, fontsize=TITLE)
    ax.plot([-1.015, 1.44], [-0.55, -0.55], transform=left, color=INK, lw=0.6, clip_on=False)
    handles = [Line2D([], [], ls="", label=l, **style[k]) for k, l in
               [("first", "Seed 42"), ("rerun", "Seed 42, repeated"), ("other", "Seeds 43 and 44")]]
    handles.append(Line2D([], [], color="#b5b5b5", lw=1.4, label="95% interval (first run)"))
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=4, handletextpad=0.4,
               columnspacing=1.6, borderaxespad=0.2)
    save(fig, "fig1_success_rate")


# ---- Figure 2: demonstration coverage after each round ------------------------------------
def figure2():
    demos = rows("demo_starts.csv")
    col = lambda sel, k: np.array([float(r[k]) for r in sel])
    axes_def = [("Blue cup", "blue_x_m", "blue_y_m", (8.80, 9.00), (6.38, 6.58), 4, "x (m)", "y (m)"),
                ("Pink cup", "pink_x_m", "pink_y_m", (9.00, 9.20), (6.38, 6.58), 4, "x (m)", "y (m)"),
                ("Lighting", "intensity", "kelvin", (2500, 8000), (3000, 6500), 3, "Intensity", "Temperature (K)")]
    stages = [("Round 1", 1), ("Rounds 1\N{EN DASH}2", 2), ("Rounds 1\N{EN DASH}3", 3)]
    colors = ["#fbd5b5", "#dfeaf6", "#a3c8e4", "#2f76b0", "#123f73"]
    cmap, norm = ListedColormap(colors), BoundaryNorm([0, 3, 10, 25, 50, 1e4], 5)
    size, top, gap_y, left = 1.20, 0.36, 0.25, (1.30, 3.12, 5.06)
    height = top + 3 * size + 2 * gap_y + 0.74
    fig = plt.figure(figsize=(WIDTH, height))
    result = {}
    for i, (stage, last) in enumerate(stages):
        sel = [r for r in demos if int(r["round"]) <= last]
        bottom = height - top - (i + 1) * size - i * gap_y
        fig.text(0.003, (bottom + size / 2) / height, f"{stage}\n{len(sel)} demos", va="center", linespacing=1.4,
                 fontsize=TITLE)
        for j, (name, kx, ky, rx, ry, n, lx, ly) in enumerate(axes_def):
            ax = fig.add_axes([left[j] / WIDTH, bottom / height, size / WIDTH, size / height])
            # Cells are half-open like the course tool; values outside the required area are not counted.
            h, ex, ey = np.histogram2d(col(sel, kx), col(sel, ky), bins=n, range=(rx, ry))
            result[(last, name)] = h
            ax.pcolormesh(ex, ey, h.T, cmap=cmap, norm=norm, edgecolors="white", linewidth=1.2)
            for a in range(n):
                for b in range(n):
                    v = int(h[a, b])
                    ax.text((ex[a] + ex[a + 1]) / 2, (ey[b] + ey[b + 1]) / 2, v, ha="center", va="center",
                            color="white" if v >= 25 else INK)
            ax.set_title(f"{int((h >= 3).sum())} of {n * n} cells met", fontsize=BODY, pad=3)
            ax.set_xticks([rx[0], sum(rx) / 2, rx[1]] if n == 4 else ex)
            ax.set_yticks([ry[0], sum(ry) / 2, ry[1]] if n == 4 else ey)
            ax.xaxis.set_major_formatter("{x:.2f}" if n == 4 else "{x:.0f}")
            ax.yaxis.set_major_formatter("{x:.2f}" if n == 4 else "{x:.0f}")
            ax.spines[:].set_visible(False)
            ax.tick_params(length=2, pad=2)
            if i < 2:
                ax.set_xticklabels([])
            else:
                ax.set_xlabel(lx, labelpad=2)
            if i == 1:
                ax.set_ylabel(ly, labelpad=2 if n == 4 else 4)
            if i == 0:
                fig.text((left[j] + size / 2) / WIDTH, 1 - 0.02 / height, name, ha="center",
                         va="top", fontsize=TITLE, weight="bold")
    labels = ["0\N{EN DASH}2 demos (below requirement)", "3\N{EN DASH}9", "10\N{EN DASH}24", "25\N{EN DASH}49", "50 or more"]
    fig.legend(handles=[Patch(fc=c, label=l) for c, l in zip(colors, labels)], title=None, loc="lower center",
               bbox_to_anchor=(0.5, 0.0), ncol=5, handlelength=1.1, handleheight=1.0, handletextpad=0.5, columnspacing=1.6,
               borderaxespad=0.3)
    save(fig, "fig2_coverage")
    return result


# ---- Figure 3: where the policy succeeds --------------------------------------------------
def figure3():
    demos = rows("demo_starts.csv")
    panels = [("(a) Before fine-tuning", "dp_r12__seed42", 2), ("(b) After, first run", "dp_r12ft__seed42", 3),
              ("(c) After, repeated run", "dp_r12ft__seed42_run2_video", 3)]
    size, left, gap, bottom, height = 1.50, 0.55, 0.50, 0.66, 2.50
    fig = plt.figure(figsize=(WIDTH, height))
    bands = {}
    for i, (title, name, last) in enumerate(panels):
        ax = fig.add_axes([(left + i * (size + gap)) / WIDTH, bottom / height, size / WIDTH, size / height])
        sel = [r for r in demos if int(r["round"]) <= last]
        ax.plot([float(r["blue_x_m"]) for r in sel], [float(r["blue_y_m"]) for r in sel], ls="", marker="o", ms=1.8,
                mfc="#cfcfcf", mec="none", zorder=1)
        xy, ok = rollout(name)
        ax.plot(*xy[ok].T, ls="", marker="o", ms=4.6, mfc=BLUE, mec="white", mew=0.5, zorder=3)
        ax.plot(*xy[~ok].T, ls="", marker="X", ms=6.0, mfc=ORANGE, mec="white", mew=0.5, zorder=4)
        for lo, hi in [(6.38, 6.50), (6.50, 6.55), (6.55, 6.58)]:
            m = (xy[:, 1] >= lo) & (xy[:, 1] < hi + (0.01 if hi == 6.58 else 0))
            bands[(name, lo)] = (int(ok[m].sum()), int(m.sum()))
            ax.text(1.03, (lo + hi) / 2, f"{ok[m].sum()}/{m.sum()}", transform=ax.get_yaxis_transform(), va="center")
        for v in (6.50, 6.55):
            ax.axhline(v, color="#8c8c8c", lw=0.6, zorder=2)
        ax.set(xlim=(8.793, 9.007), ylim=(6.373, 6.587), xticks=[8.80, 8.90, 9.00], yticks=[6.38, 6.48, 6.58])
        ax.xaxis.set_major_formatter("{x:.2f}")
        ax.yaxis.set_major_formatter("{x:.2f}")
        ax.set_title(f"{title}\n{ok.sum()} of {len(ok)} succeeded", loc="left", pad=4, linespacing=1.3)
        ax.set_xlabel("Blue cup x (m)", labelpad=2)
        if i == 0:
            ax.set_ylabel("Blue cup y (m)", labelpad=2)
        else:
            ax.set_yticklabels([])
    handles = [Line2D([], [], ls="", marker="o", ms=4.6, mfc=BLUE, mec="white", mew=0.5, label="Success"),
               Line2D([], [], ls="", marker="X", ms=6.0, mfc=ORANGE, mec="white", mew=0.5, label="Failure"),
               Line2D([], [], ls="", marker="o", ms=1.8, mfc="#a8a8a8", mec="none", label="Training demonstration")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=3, handletextpad=0.3,
               columnspacing=2.0, borderaxespad=0.2)
    save(fig, "fig3_success_by_position")
    return bands


# ---- Figure 4: one demonstration ----------------------------------------------------------
def figure4():
    steps = [("1start", "Start, 0 s"), ("2grasp", "Grasp, 4.3 s"), ("3carry", "Carry, 6.3 s"), ("5end", "Release, 9.9 s")]
    crop = {"front": (135, 101, 497, 319), "wrist": (0, 0, 640, 385)}
    left, gap = 0.28, 0.05
    w = (WIDTH - left - 3 * gap) / 4
    h = w * 385 / 640
    height = 0.24 + 2 * h + gap
    fig = plt.figure(figsize=(WIDTH, height))
    for i, cam in enumerate(("front", "wrist")):
        y = height - 0.24 - (i + 1) * h - i * gap
        fig.text(0.10 / WIDTH, (y + h / 2) / height, f"{cam.capitalize()} camera", rotation=90, ha="center", va="center",
                 fontsize=BODY)
        for j, (key, name) in enumerate(steps):
            ax = fig.add_axes([(left + j * (w + gap)) / WIDTH, y / height, w / WIDTH, h / height])
            ax.imshow(Image.open(DATA / "frames" / f"{cam}_{key}.png").convert("RGB").crop(crop[cam]), aspect="auto",
                      interpolation="lanczos")
            ax.axis("off")
            if i == 0:
                ax.set_title(name, pad=4)
    save(fig, "fig4_demonstration")


# ---- Figure 5: a successful and a failed rollout ------------------------------------------
def figure5():
    panels = [("(a) Success, episode 37", "ep37",
               ["Start, 0 s", "Approach, 3.0 s", "Grasp, 4.7 s", "Carry, 7.4 s", "Stacked, 10.4 s"]),
              ("(b) Failure, episode 42", "ep42",
               ["Start, 0 s", "Grasp, 5.7 s", "Carry, 8.5 s", "Early release, 10.8 s", "Time limit, 20 s"])]
    crop = {"Front": (67, 50, 249, 159.5), "Wrist": (320, 0, 640, 192.5)}  # video frames are front | wrist
    left, gap, head, block_gap = 0.28, 0.05, 0.40, 0.16
    w = (WIDTH - left - 4 * gap) / 5
    h = w * 192.5 / 320
    height = 2 * (head + 2 * h + gap) + block_gap
    fig = plt.figure(figsize=(WIDTH, height))
    top = height
    for title, ep, labels in panels:
        fig.text(left / WIDTH, (top - 0.03) / height, title, va="top", fontsize=TITLE)
        for i, (cam, box) in enumerate(crop.items()):
            y = top - head - (i + 1) * h - i * gap
            fig.text(0.10 / WIDTH, (y + h / 2) / height, cam, rotation=90, ha="center", va="center")
            for j, label in enumerate(labels):
                ax = fig.add_axes([(left + j * (w + gap)) / WIDTH, y / height, w / WIDTH, h / height])
                im = Image.open(DATA / "frames" / f"rollout_{ep}_{j + 1}.png").convert("RGB")
                ax.imshow(im.resize((960, 578), Image.LANCZOS, box=box), aspect="auto", interpolation="antialiased")
                ax.axis("off")
                if i == 0:
                    ax.set_title(label, fontsize=BODY, pad=3)
        top -= head + 2 * h + gap + block_gap
    save(fig, "fig5_rollout_success_failure")


if __name__ == "__main__":
    figure1()
    coverage = figure2()
    bands = figure3()
    figure4()
    figure5()
    for (last, name), h in coverage.items():
        print(f"rounds 1-{last} {name}: {int((h >= 3).sum())}/{h.size} cells, min {int(h.min())}, counted {int(h.sum())}")
    print(bands)
