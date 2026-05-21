#!/usr/bin/env python
"""Generate a small publication-style demo figure for visual inspection."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np


PALETTE = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "pink": "#CC79A7",
    "sky": "#56B4E9",
    "dark": "#222222",
    "gray": "#777777",
}


def set_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 7,
            "axes.labelsize": 7,
            "axes.titlesize": 7,
            "xtick.labelsize": 6,
            "ytick.labelsize": 6,
            "legend.fontsize": 6,
            "axes.linewidth": 0.6,
            "xtick.major.width": 0.5,
            "ytick.major.width": 0.5,
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "lines.linewidth": 1.0,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.02,
        }
    )


def add_panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.18,
        1.08,
        label,
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=9,
        fontweight="bold",
        color=PALETTE["dark"],
    )


def make_demo(outdir: Path) -> None:
    set_style()
    rng = np.random.default_rng(7)
    x = np.linspace(0, 12, 120)
    y1 = 1 / (1 + np.exp(-(x - 5))) + rng.normal(0, 0.025, size=x.size)
    y2 = 0.72 / (1 + np.exp(-(x - 6.2))) + rng.normal(0, 0.025, size=x.size)
    groups = ["Ctrl", "Drug A", "Drug B"]
    values = [
        rng.normal(1.00, 0.12, 24),
        rng.normal(1.42, 0.14, 24),
        rng.normal(1.18, 0.15, 24),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(7.05, 2.55), constrained_layout=True)

    ax = axes[0]
    ax.plot(x, y1, color=PALETTE["blue"], label="Responsive")
    ax.plot(x, y2, color=PALETTE["orange"], label="Attenuated")
    ax.fill_between(x, y1 - 0.08, y1 + 0.08, color=PALETTE["blue"], alpha=0.14, linewidth=0)
    ax.fill_between(x, y2 - 0.07, y2 + 0.07, color=PALETTE["orange"], alpha=0.16, linewidth=0)
    ax.set_xlabel("Time after stimulus (h)")
    ax.set_ylabel("Normalized signal")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.25)
    ax.legend(frameon=False, loc="lower right", handlelength=1.6)
    ax.spines[["top", "right"]].set_visible(False)
    add_panel_label(ax, "a")

    ax = axes[1]
    positions = np.arange(len(groups))
    means = [np.mean(v) for v in values]
    sems = [np.std(v, ddof=1) / np.sqrt(len(v)) for v in values]
    colors = [PALETTE["gray"], PALETTE["blue"], PALETTE["green"]]
    ax.bar(positions, means, yerr=sems, color=colors, edgecolor="none", width=0.58, capsize=2.0)
    for i, vals in enumerate(values):
        jitter = rng.normal(0, 0.045, len(vals))
        ax.scatter(np.full(len(vals), i) + jitter, vals, s=8, color="#222222", alpha=0.55, linewidths=0)
    ax.set_xticks(positions, groups)
    ax.set_ylabel("Fold change")
    ax.set_ylim(0.6, 1.75)
    ax.spines[["top", "right"]].set_visible(False)
    ax.plot([0, 1], [1.67, 1.67], color=PALETTE["dark"], lw=0.6)
    ax.text(0.5, 1.69, "P = 0.004", ha="center", va="bottom", fontsize=6)
    add_panel_label(ax, "b")

    for ax in axes:
        ax.grid(False)
        ax.tick_params(direction="out")

    outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(outdir / "demo_scientific_figure.pdf")
    fig.savefig(outdir / "demo_scientific_figure.svg")
    fig.savefig(outdir / "demo_scientific_figure.png")
    plt.close(fig)
    print(f"Wrote demo figure files to {outdir}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, default=Path("demo_outputs"))
    args = parser.parse_args()
    make_demo(args.outdir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
