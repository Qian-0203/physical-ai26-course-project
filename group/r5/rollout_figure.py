"""Render policy screenshots from the seed 42 video in the public model repo."""
from pathlib import Path
import sys

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main(path):
    video = cv2.VideoCapture(str(path))
    assert video.isOpened() and video.get(cv2.CAP_PROP_FPS) == 15
    assert video.get(cv2.CAP_PROP_FRAME_COUNT) == 133
    labels = {0: "Start", 45: "Approach", 65: "Grasp", 100: "Carry", 132: "Stack"}
    plt.rcParams.update({"font.family": "Arial", "font.size": 8, "pdf.fonttype": 42})
    width, gap, margin = 6.5, .045, .28
    w = (width - margin - 4 * gap) / 5
    h = w * .6
    height = 2 * h + gap + .28
    fig = plt.figure(figsize=(width, height))
    for index in range(133):
        ok, frame = video.read()
        assert ok and frame.shape == (240, 640, 3)
        if index not in labels:
            continue
        j = list(labels).index(index)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        for i, (name, crop) in enumerate([("Front", rgb[43:157, 52:242]), ("Wrist", rgb[:192, 320:])]):
            y = (1 - i) * (h + gap)
            ax = fig.add_axes([(margin + j * (w + gap)) / width, y / height, w / width, h / height])
            ax.imshow(crop, interpolation="lanczos")
            ax.axis("off")
            if not i:
                ax.set_title(f"{labels[index]}, {index / 15:.1f} s", fontsize=8, pad=4)
            if not j:
                fig.text(.10 / width, (y + h / 2) / height, name, rotation=90, ha="center", va="center")
    video.release()
    for ext in ["pdf", "png"]:
        fig.savefig(Path(__file__).resolve().parents[1] / "report" / f"act_r5_rollout.{ext}", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main(Path(sys.argv[1]) / "rollout_videos/seed42/ep44_succeeded.mp4")
