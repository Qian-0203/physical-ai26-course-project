"""開環評估（不需模擬器）：把示範影片的畫面餵給 dp_r12 / dp_r123b，看兩個模型在夾取前後預測的動作。

用途：檢驗「dp_r123b 近端掉分是因為學到 r3 adaptive phases 的晚夾取」(H1)。
每個查詢時間點 t，給模型 t-1 與 t 兩幀（n_obs_steps=2）的 front/wrist 影像與關節狀態，
用同一組 diffusion 噪聲讓兩個模型各預測 8 步動作，記錄：
  - 預測的夾爪指令（action[7]，+1 張開 / -1 閉合）→ 模型「認為該夾了」的最早時間
  - 7 個關節目標與示範動作的平均絕對誤差（rad）

用法（一般環境 .venv，需先下載 r123b 的 videos/ 與兩個 checkpoint）：
  .venv/Scripts/python.exe group/analysis/open_loop_eval.py \
      --dataset datasets/Qian0203/cup_stacking_r123b \
      --models dp_r12=checkpoints/dp_r12 dp_r123b=checkpoints/dp_r123b --out group/report/figs
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.policies.diffusion.modeling_diffusion import DiffusionPolicy

FPS = 60
CAMS = ["observation.images.wrist", "observation.images.front"]  # same order as config.image_features
GRASP_TIMES = np.round(np.arange(3.5, 5.01, 0.05), 2)  # fixed timeline closes at 3.917 s, adaptive ~4.5-4.8 s
OTHER_TIMES = [1.0, 2.0, 6.0, 7.5]  # reach / carry phases, for overall joint error


def load_model(path: Path, device: str):
    policy = DiffusionPolicy.from_pretrained(str(path)).to(device).eval()
    pre = load_file(str(path / "policy_preprocessor_step_3_normalizer_processor.safetensors"))
    post = load_file(str(path / "policy_postprocessor_step_0_unnormalizer_processor.safetensors"))
    stats = {k: v.to(device) for k, v in {**pre, **post}.items()}
    return policy, stats


def normalize(batch: dict, stats: dict) -> dict:
    out = {}
    s_min, s_max = stats["observation.state.min"], stats["observation.state.max"]
    out["observation.state"] = (batch["observation.state"] - s_min) / (s_max - s_min + 1e-8) * 2 - 1
    for cam in CAMS:
        mean, std = stats[f"{cam}.mean"], stats[f"{cam}.std"]
        out[cam] = (batch[cam] - mean) / (std + 1e-8)
    out["observation.images"] = torch.stack([out[c] for c in CAMS], dim=-4)
    return out


def unnormalize_action(a: torch.Tensor, stats: dict) -> torch.Tensor:
    lo, hi = stats["action.min"], stats["action.max"]
    return (a + 1) / 2 * (hi - lo) + lo


def pick_episodes(ep_csv: Path, per_group: int, seed: int) -> pd.DataFrame:
    ep = pd.read_csv(ep_csv)
    rng = np.random.default_rng(seed)
    groups = []
    for (band, src), g in ep.groupby(["band", "source"]):
        groups.append(g.iloc[rng.permutation(len(g))[:per_group]])
    return pd.concat(groups).sort_values("episode").reset_index(drop=True)


def plot(res: pd.DataFrame, out: Path) -> None:
    """Paired per-episode joint error, dp_r123b - dp_r12, with 95 % bootstrap CI (labels in English for the report)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    e = res.groupby(["episode", "band", "phase", "model"])["joint_err"].mean().unstack("model").reset_index()
    names = [c for c in e.columns if c.startswith("dp_")]
    e["diff"] = (e[names[1]] - e[names[0]]) * 1000  # mrad
    rng = np.random.default_rng(0)
    bands = ["near (<6.50)", "middle (6.50-6.55)", "far (>=6.55)"]
    fig, ax = plt.subplots(figsize=(7, 4))
    for i, phase in enumerate(["other", "grasp"]):
        for j, band in enumerate(bands):
            x = e[(e["band"] == band) & (e["phase"] == phase)]["diff"].to_numpy()
            boot = [rng.choice(x, len(x)).mean() for _ in range(5000)]
            lo, hi = np.percentile(boot, [2.5, 97.5])
            pos = j + (i - 0.5) * 0.3
            ax.errorbar(pos, x.mean(), yerr=[[x.mean() - lo], [hi - x.mean()]], fmt="o", capsize=4,
                        color=["#2a78c8", "#e0742a"][i], label=["reach / carry", "around grasp"][i] if j == 0 else None)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(range(3), ["near", "middle", "far"])
    ax.set_ylabel(f"joint error {names[1]} - {names[0]} (mrad)")
    ax.set_title("Open-loop action error on demo frames (paired, 95% CI)\n> 0: dp_r123b worse")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "open_loop_joint_error.png", dpi=150)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", type=Path, default=Path("datasets/Qian0203/cup_stacking_r123b"))
    ap.add_argument("--episodes-csv", type=Path, default=Path("group/report/figs/dataset_episodes.csv"))
    ap.add_argument("--models", nargs="+", default=["dp_r12=checkpoints/dp_r12", "dp_r123b=checkpoints/dp_r123b"])
    ap.add_argument("--per-group", type=int, default=8, help="episodes per (band, source) group")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path("group/report/figs"))
    ap.add_argument("--plot-only", action="store_true", help="只用既有的 open_loop_raw.csv 重畫圖")
    args = ap.parse_args()
    device = "cuda"
    if args.plot_only:
        plot(pd.read_csv(args.out / "open_loop_raw.csv"), args.out)
        return

    eps = pick_episodes(args.episodes_csv, args.per_group, args.seed)
    print(f"{len(eps)} episodes:\n{eps.groupby(['band', 'source']).size()}")
    delta = {k: [-1 / FPS, 0.0] for k in ["observation.state", *CAMS]}
    delta["action"] = [i / FPS for i in range(8)]
    ds = LeRobotDataset("Qian0203/cup_stacking_r123b", root=args.dataset, delta_timestamps=delta,
                        video_backend="pyav")
    ds_index = {int(e): int(f) for e, f in zip(ds.meta.episodes["episode_index"], ds.meta.episodes["dataset_from_index"])}

    models = {name: load_model(Path(p), device) for name, p in (m.split("=", 1) for m in args.models)}
    rows = []
    gen = torch.Generator(device=device)
    for k, row in eps.iterrows():
        e = int(row["episode"])
        times = list(GRASP_TIMES) + OTHER_TIMES
        frames = [min(int(round(t * FPS)), int(row["frames"]) - 1) for t in times]
        items = [ds[ds_index[e] + f] for f in frames]
        batch = {key: torch.stack([it[key] for it in items]).to(device) for key in ["observation.state", *CAMS]}
        gt = torch.stack([it["action"] for it in items]).to(device)  # (B, 8, 8)
        gen.manual_seed(1000 + e)
        noise = torch.randn((len(items), 16, 8), generator=gen, device=device)
        for name, (policy, stats) in models.items():
            with torch.no_grad():
                pred = policy.diffusion.generate_actions(normalize(batch, stats), noise=noise.clone())
            pred = unnormalize_action(pred, stats)
            joint_err = (pred[:, :, :7] - gt[:, :, :7]).abs().mean(dim=(1, 2)).cpu().numpy()
            grip = pred[:, 0, 7].cpu().numpy()
            for t, f, je, g, gtg in zip(times, frames, joint_err, grip, gt[:, 0, 7].cpu().numpy()):
                rows.append({"episode": e, "band": row["band"], "source": row["source"],
                             "warm": row["warm"], "demo_grasp_s": row["grasp_s"], "model": name,
                             "t": t, "phase": "grasp" if t in GRASP_TIMES else "other",
                             "joint_err": je, "pred_grip": g, "demo_grip": gtg})
        print(f"[{k + 1}/{len(eps)}] episode {e} ({row['band']}, {row['source']}) done", flush=True)

    res = pd.DataFrame(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    res.to_csv(args.out / "open_loop_raw.csv", index=False)
    plot(res, args.out)

    # Earliest query time where the model commands "close".
    g = res[res["phase"] == "grasp"]
    first_close = (g[g["pred_grip"] < 0].groupby(["episode", "model"])["t"].min()
                   .unstack("model").reindex(eps["episode"]))
    summary = eps.set_index("episode")[["band", "source", "warm", "grasp_s"]].join(first_close)
    summary.to_csv(args.out / "open_loop_grasp.csv")
    print("\n== 預測閉合時間 (s)，依區段/來源平均；示範閉合時間 grasp_s ==")
    print(summary.groupby(["band", "source"])[["grasp_s", *models]].mean().round(3))
    print("\n== 關節平均絕對誤差 (rad) ==")
    print(res.groupby(["band", "phase", "model"])["joint_err"].mean().unstack("model").round(4))


if __name__ == "__main__":
    main()
