"""Render console transcripts as images for the written report."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def save_text_image(text: str, path: Path, title: str) -> None:
    lines = text.splitlines() or [""]
    height = max(2.4, 0.22 * len(lines) + 1.0)
    width = min(14, max(8.0, max(len(line) for line in lines) * 0.085))
    fig, ax = plt.subplots(figsize=(width, height))
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=12, pad=8)
    ax.text(
        0.01,
        0.98,
        text,
        va="top",
        ha="left",
        family="monospace",
        fontsize=8.5,
        transform=ax.transAxes,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)
