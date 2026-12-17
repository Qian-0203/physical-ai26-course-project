"""離線資料集分析（Evaluation & failure analysis 用，不需模擬器）。
說明：圖表標籤維持英文，因為期末報告須以英文撰寫。

Offline dataset analysis for the Evaluation & failure analysis section (no simulator).

Reads only meta/ and data/ of cup_stacking_r123b (= r1 + r2 + r3, in that episode order)
and tests the two explanations in group/experiments/log.md for why dp_r123b lost
near-cup layouts that dp_r12 solved:
  H1 motion style: r3 was recorded with adaptive phases, r1/r2 with fixed ones.
  H2 dilution:     same 100k steps x batch 8 over more frames = fewer passes per demo.

Usage (general env):
  .venv/Scripts/python.exe group/analysis/dataset_analysis.py \
      --dataset datasets/Qian0203/cup_stacking_r123b --out group/report/figs
"""

from __future__ import annotations

import argparse
import glob
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Episode index ranges inside cup_stacking_r123b (merge order r1, r2, r3).
SOURCES = {"r1": (0, 125), "r2": (125, 369), "r3": (369, 538)}
# Blue-cup y bands used in log.md for the rollout results.
BANDS = [("near (<6.50)", -np.inf, 6.50), ("middle (6.50-6.55)", 6.50, 6.55), ("far (>=6.55)", 6.55, np.inf)]
TRAIN_SAMPLES = 100_000 * 8  # steps x batch, both dp_r12 and dp_r123b
FPS = 60


def load_frames(dataset: Path) -> pd.DataFrame:
    files = sorted(glob.glob(str(dataset / "data" / "**" / "*.parquet"), recursive=True))
    cols = ["episode_index", "frame_index", "observation.state", "action",
            "object_position.blue_cup", "object_position.pink_cup", "lighting.rect_light"]
    return pd.concat([pd.read_parquet(f, columns=cols) for f in files], ignore_index=True)


def source_of(ep: int) -> str:
    return next(s for s, (a, b) in SOURCES.items() if a <= ep < b)


def band_of(y: float) -> str:
    return next(name for name, lo, hi in BANDS if lo <= y < hi)


def per_episode(frames: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for ep, g in frames.groupby("episode_index", sort=True):
        g = g.sort_values("frame_index")
        state = np.stack(g["observation.state"].to_numpy())
        action = np.stack(g["action"].to_numpy())
        blue0 = g["object_position.blue_cup"].iloc[0]
        pink0 = g["object_position.pink_cup"].iloc[0]
        light0 = g["lighting.rect_light"].iloc[0]
        cmd = action[:, 7]  # gripper command: +1 open, -1 close
        closed = np.flatnonzero(cmd < 0)
        grasp = closed[0] if closed.size else np.nan
        release = np.nan
        if closed.size:
            reopened = np.flatnonzero((np.arange(len(cmd)) > closed[0]) & (cmd > 0))
            release = reopened[0] if reopened.size else np.nan
        held = state[closed, 7] if closed.size else np.array([np.nan])
        joint_speed = np.abs(np.diff(state[:, :7], axis=0)).sum(axis=1) * FPS  # rad/s, summed over joints
        rows.append({
            "episode": ep, "source": source_of(ep),
            "blue_x": blue0[0], "blue_y": blue0[1], "pink_x": pink0[0], "pink_y": pink0[1],
            "cup_dist": float(np.hypot(blue0[0] - pink0[0], blue0[1] - pink0[1])),
            "intensity": light0[0], "temp_k": light0[1],
            "frames": len(g), "length_s": len(g) / FPS,
            "grasp_s": grasp / FPS, "release_s": release / FPS,
            "carry_s": (release - grasp) / FPS,
            "mean_joint_speed": joint_speed.mean(), "peak_joint_speed": np.percentile(joint_speed, 99),
            "grip_width_mm": float(np.median(held) * 2000),  # both fingers, while closed
        })
    ep_df = pd.DataFrame(rows)
    ep_df["band"] = ep_df["blue_y"].map(band_of)
    ep_df["warm"] = ep_df["temp_k"] < 4200
    return ep_df


def motion_table(ep: pd.DataFrame) -> pd.DataFrame:
    cols = ["length_s", "grasp_s", "release_s", "carry_s", "grip_width_mm", "mean_joint_speed"]
    return ep.groupby(["band", "source"])[cols].agg(["mean", "std", "count"]).round(3)


def dilution_table(ep: pd.DataFrame) -> pd.DataFrame:
    out = []
    for name, srcs in [("r12 (dp_r12)", ["r1", "r2"]), ("r123b (dp_r123b)", ["r1", "r2", "r3"])]:
        d = ep[ep["source"].isin(srcs)]
        total = d["frames"].sum()
        epochs = TRAIN_SAMPLES / total
        for band, _, _ in BANDS:
            b = d[d["band"] == band]
            near_warm = b[b["warm"]]
            out.append({
                "dataset": name, "band": band, "episodes": len(b),
                "share_frames_%": round(100 * b["frames"].sum() / total, 1),
                "epochs": round(epochs, 2),
                "samples_seen_k": round(epochs * b["frames"].sum() / 1000, 1),
                "warm_episodes": len(near_warm),
                "warm_samples_seen_k": round(epochs * near_warm["frames"].sum() / 1000, 1),
            })
    return pd.DataFrame(out)


def plot_starts(ep: pd.DataFrame, out: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    colors = {"r1": "#7a7a7a", "r2": "#2a78c8", "r3": "#e0742a"}
    for ax, obj, xr in [(axes[0], "blue", (8.80, 9.00)), (axes[1], "pink", (9.00, 9.20))]:
        for s, c in colors.items():
            d = ep[ep["source"] == s]
            ax.scatter(d[f"{obj}_x"], d[f"{obj}_y"], s=9, c=c, alpha=0.7, label=f"{s} ({len(d)})")
        ax.add_patch(plt.Rectangle((xr[0], 6.38), 0.20, 0.20, fill=False, ls="--", color="k", lw=1))
        for y in (6.50, 6.55):
            ax.axhline(y, color="k", lw=0.5, alpha=0.4)
        ax.set_title(f"{obj} cup start position (dashed = eval area)")
        ax.set_xlabel("x (m)")
    axes[0].set_ylabel("y (m)")
    axes[0].legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "dataset_start_positions.png", dpi=150)
    plt.close(fig)


def plot_motion(ep: pd.DataFrame, out: Path) -> None:
    metrics = [("grasp_s", "time to grasp (s)"), ("carry_s", "grasp -> release (s)"),
               ("grip_width_mm", "grip width while holding (mm)"), ("mean_joint_speed", "mean joint speed (rad/s)")]
    fig, axes = plt.subplots(1, len(metrics), figsize=(15, 4))
    order = [b for b, _, _ in BANDS]
    colors = {"r1": "#7a7a7a", "r2": "#2a78c8", "r3": "#e0742a"}
    width = 0.26
    for ax, (col, label) in zip(axes, metrics):
        for i, s in enumerate(colors):
            data = [ep[(ep["band"] == b) & (ep["source"] == s)][col].dropna().to_numpy() for b in order]
            pos = np.arange(len(order)) + (i - 1) * width
            keep = [k for k, d in enumerate(data) if len(d)]
            bp = ax.boxplot([data[k] for k in keep], positions=list(pos[keep]), widths=width * 0.9,
                            patch_artist=True, showfliers=False)
            for patch in bp["boxes"]:
                patch.set_facecolor(colors[s])
                patch.set_alpha(0.75)
        ax.set_xticks(range(len(order)), [b.split(" ")[0] for b in order])
        ax.set_title(label, fontsize=10)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c, alpha=0.75) for c in colors.values()]
    axes[-1].legend(handles, list(colors), fontsize=8)
    fig.suptitle("Demo motion by blue-cup y band and source (r3 = adaptive phases)")
    fig.tight_layout()
    fig.savefig(out / "dataset_motion_by_source.png", dpi=150)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", type=Path, default=Path("datasets/Qian0203/cup_stacking_r123b"))
    ap.add_argument("--out", type=Path, default=Path("group/report/figs"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    ep = per_episode(load_frames(args.dataset))
    ep.to_csv(args.out / "dataset_episodes.csv", index=False)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 40)
    print("== 各來源 × 藍杯 y 區段的示範數 ==")
    print(pd.crosstab(ep["band"], ep["source"], margins=True))
    print("\n== H1 動作風格（各區段、各來源；秒 / mm / rad/s）==")
    print(motion_table(ep))
    print("\n== H2 資料稀釋（100k steps x batch 8；samples_seen_k = 訓練中看到的樣本數，千）==")
    print(dilution_table(ep).to_string(index=False))
    plot_starts(ep, args.out)
    plot_motion(ep, args.out)
    print(f"\n已輸出 {args.out}/dataset_episodes.csv、dataset_start_positions.png、dataset_motion_by_source.png")


if __name__ == "__main__":
    main()
