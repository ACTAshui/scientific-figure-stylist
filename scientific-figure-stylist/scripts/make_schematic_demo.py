#!/usr/bin/env python
"""Generate original publication-style schematic demo figures.

The demos are programmatic stand-ins for common explanatory figure families:
cell mechanism, crystal/material structure, fluid field, and explanation flow.
They use restrained colors, explicit labels, and vector-friendly shapes.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MplPath

from material_imagegen_assets import generate_material_assets, insert_svg_asset


COLORS = {
    "ink": "#202124",
    "muted": "#6b7280",
    "light": "#eef2f6",
    "panel": "#f7f8fa",
    "blue": "#0072B2",
    "sky": "#56B4E9",
    "orange": "#E69F00",
    "green": "#009E73",
    "magenta": "#CC79A7",
    "purple": "#7E57C2",
    "sand": "#D8B365",
    "red": "#D55E00",
}


DIRECTIONAL_TRACE: dict[str, dict[str, list[dict]]] = {"figures": {}}
CURRENT_PANEL: str | None = None


def begin_panel(stem: str) -> None:
    global CURRENT_PANEL
    CURRENT_PANEL = stem
    DIRECTIONAL_TRACE["figures"].setdefault(stem, {"arrows": []})


def record_direction(start, end, role: str = "direction", label_text: str | None = None) -> None:
    if CURRENT_PANEL is None:
        return
    sx, sy = float(start[0]), float(start[1])
    ex, ey = float(end[0]), float(end[1])
    length = float(np.hypot(ex - sx, ey - sy))
    DIRECTIONAL_TRACE["figures"].setdefault(CURRENT_PANEL, {"arrows": []})["arrows"].append(
        {
            "start": [round(sx, 4), round(sy, 4)],
            "end": [round(ex, 4), round(ey, 4)],
            "role": role,
            "label": label_text,
            "length": round(length, 4),
            "dx": round(ex - sx, 4),
            "dy": round(ey - sy, 4),
        }
    )


def write_directionality_manifest(outdir: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "schematic_directionality_manifest.json"
    path.write_text(json.dumps(DIRECTIONAL_TRACE, indent=2), encoding="utf-8")
    return path


def setup_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 8,
            "axes.linewidth": 0.7,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
        }
    )


def new_canvas(width: float = 7.2, height: float = 3.4):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 48)
    ax.axis("off")
    return fig, ax


def arrow(
    ax,
    start,
    end,
    color=COLORS["ink"],
    lw=1.1,
    rad=0.0,
    mutation_scale=10,
    role: str = "direction",
    label_text: str | None = None,
):
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        connectionstyle=f"arc3,rad={rad}",
        mutation_scale=mutation_scale,
        lw=lw,
        color=color,
        shrinkA=2,
        shrinkB=2,
    )
    ax.add_patch(patch)
    record_direction(start, end, role=role, label_text=label_text)
    return patch


def label(ax, x, y, text, size=8, weight="normal", color=COLORS["ink"], ha="center"):
    ax.text(x, y, text, fontsize=size, fontweight=weight, color=color, ha=ha, va="center")


def save_all(fig, outdir: Path, stem: str) -> dict[str, Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for suffix in ["png", "svg", "pdf"]:
        path = outdir / f"{stem}.{suffix}"
        fig.savefig(path)
        paths[suffix] = path
    plt.close(fig)
    return paths


def draw_material_inset(ax, x0: float, y0: float, w: float, h: float, seed: int = 7) -> Rectangle:
    rng = np.random.default_rng(seed)
    frame = Rectangle((x0, y0), w, h, facecolor="#f7f4eb", edgecolor="#c7b58a", lw=0.8, zorder=1)
    ax.add_patch(frame)
    for _ in range(13):
        cx = x0 + rng.uniform(0.05, 0.95) * w
        cy = y0 + rng.uniform(0.12, 0.88) * h
        rx = rng.uniform(0.10, 0.22) * w
        ry = rng.uniform(0.10, 0.24) * h
        angles = np.linspace(0, 2 * np.pi, 7, endpoint=False) + rng.uniform(-0.25, 0.25)
        pts = [(cx + np.cos(a) * rx * rng.uniform(0.75, 1.15), cy + np.sin(a) * ry * rng.uniform(0.75, 1.15)) for a in angles]
        color = rng.choice(["#d8b365", "#e6cfa1", "#c7a45b", "#d6d8d5", "#b9c0c4"])
        patch = Polygon(pts, closed=True, facecolor=color, edgecolor="#7c6d55", lw=0.35, alpha=0.85, zorder=2)
        patch.set_clip_path(frame)
        ax.add_patch(patch)
    for _ in range(6):
        y = y0 + rng.uniform(0.2, 0.85) * h
        line = ax.plot(
            [x0 - 0.1 * w, x0 + 1.1 * w],
            [y, y + rng.uniform(-0.35, 0.35) * h],
            color="#2f6f9f",
            lw=0.7,
            alpha=0.75,
            zorder=3,
        )[0]
        line.set_clip_path(frame)
    for _ in range(18):
        px = x0 + rng.uniform(0.08, 0.92) * w
        py = y0 + rng.uniform(0.15, 0.85) * h
        dot = Circle((px, py), rng.uniform(0.12, 0.28), facecolor="#f1eee1", edgecolor="#655b49", lw=0.25, zorder=4)
        dot.set_clip_path(frame)
        ax.add_patch(dot)
    return frame


def draw_cell_mechanism(outdir: Path) -> None:
    begin_panel("demo_cell_mechanism")
    fig, ax = new_canvas()
    ax.add_patch(Rectangle((0, 0), 100, 48, color="white", zorder=-10))
    label(ax, 3, 45, "a", size=12, weight="bold", ha="left")
    label(ax, 50, 45, "Ligand sensing rewires secretory state", size=9, weight="bold")

    cell = Ellipse((48, 22), 70, 34, facecolor="#EAF4F8", edgecolor=COLORS["blue"], lw=1.3)
    ax.add_patch(cell)
    membrane = Ellipse((48, 22), 72, 36, facecolor="none", edgecolor="#9BC9DD", lw=3.0, alpha=0.8)
    ax.add_patch(membrane)

    nucleus = Ellipse((47, 22), 20, 14, facecolor="#F3E8F7", edgecolor=COLORS["purple"], lw=1.0)
    ax.add_patch(nucleus)
    label(ax, 47, 22, "nucleus", size=7, color=COLORS["purple"])

    for x, y, angle in [(28, 17, 20), (64, 28, -18)]:
        mito = Ellipse((x, y), 10, 4, angle=angle, facecolor="#FCE6B1", edgecolor=COLORS["orange"], lw=0.8)
        ax.add_patch(mito)
        ax.plot([x - 2, x, x + 2], [y, y + 0.8, y - 0.5], color=COLORS["orange"], lw=0.7)

    receptor_x = 22
    ax.plot([receptor_x, receptor_x], [36, 42], color=COLORS["blue"], lw=2)
    ax.plot([receptor_x - 3, receptor_x, receptor_x + 3], [42, 38, 42], color=COLORS["blue"], lw=1.2)
    ligand = Circle((16, 43), 2.2, facecolor=COLORS["green"], edgecolor="none")
    ax.add_patch(ligand)
    label(ax, 16, 46, "ligand", size=7)
    arrow(ax, (18.5, 43), (21, 42), color=COLORS["green"], lw=1.0, role="binding", label_text="ligand to receptor")

    arrow(ax, (24, 35), (39, 27), color=COLORS["blue"], lw=1.4, rad=-0.12, role="signal_flow", label_text="signal relay")
    label(ax, 32, 34, "signal relay", size=7, color=COLORS["blue"])
    arrow(ax, (52, 22), (66, 18), color=COLORS["purple"], lw=1.4, rad=0.12, role="signal_flow", label_text="transcription")
    label(ax, 63, 23.5, "transcription", size=7, color=COLORS["purple"])

    vesicle = Circle((72, 17), 3, facecolor="#DDF2E8", edgecolor=COLORS["green"], lw=0.9)
    ax.add_patch(vesicle)
    arrow(ax, (75, 17), (87, 17), color=COLORS["green"], lw=1.4, role="secretion", label_text="secreted factor")
    for i, x in enumerate([90, 94, 97]):
        ax.add_patch(Circle((x, 17 + i % 2), 1.4, facecolor=COLORS["green"], edgecolor="none", alpha=0.85))
    label(ax, 91, 22, "secreted factor", size=7, color=COLORS["green"])

    label(ax, 13, 7, "context", size=7, color=COLORS["muted"])
    ax.plot([21, 39, 56, 76, 91], [6, 6, 6, 6, 6], color="#d9dee5", lw=0.8)
    for x, txt in [(21, "sense"), (39, "relay"), (56, "activate"), (76, "package"), (91, "release")]:
        ax.add_patch(Circle((x, 6), 1.3, facecolor="white", edgecolor=COLORS["muted"], lw=0.7))
        label(ax, x, 3.3, txt, size=6, color=COLORS["muted"])
    save_all(fig, outdir, "demo_cell_mechanism")


def draw_crystal_lattice(outdir: Path, material_asset_svg: Path | None = None) -> None:
    begin_panel("demo_crystal_lattice")
    fig, ax = new_canvas()
    ax.add_patch(Rectangle((0, 0), 100, 48, color="white", zorder=-10))
    label(ax, 3, 45, "b", size=12, weight="bold", ha="left")
    label(ax, 50, 45, "Defect-guided ion migration in a metal lattice", size=9, weight="bold")

    origin = np.array([19, 11])
    vx = np.array([8, 2.2])
    vy = np.array([4.4, 6.2])
    vz = np.array([0, 7.0])
    points = []
    for i in range(5):
        for j in range(4):
            for k in range(2):
                p = origin + i * vx + j * vy + k * vz
                if p[0] < 88 and p[1] < 39:
                    points.append((i, j, k, p))

    point_map = {(i, j, k): p for i, j, k, p in points}
    for i, j, k, p in points:
        for step in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
            q = point_map.get((i + step[0], j + step[1], k + step[2]))
            if q is not None:
                ax.plot([p[0], q[0]], [p[1], q[1]], color="#c8cdd4", lw=0.8, zorder=1)

    vacancy = (2, 1, 1)
    for i, j, k, p in sorted(points, key=lambda item: item[3][1]):
        if (i, j, k) == vacancy:
            ax.add_patch(Circle(p, 2.7, facecolor="white", edgecolor=COLORS["red"], lw=1.2, ls="--", zorder=4))
            label(ax, 72, 24, "vacancy", size=7, color=COLORS["red"], ha="left")
            arrow(ax, (70, 23), (p[0] + 2.4, p[1] - 1.8), color=COLORS["red"], lw=0.8, mutation_scale=8, role="callout", label_text="vacancy")
            continue
        face = COLORS["sand"] if k == 0 else "#E6CFA1"
        edge = "#8B6F47"
        ax.add_patch(Circle(p, 2.5, facecolor=face, edgecolor=edge, lw=0.6, zorder=3 + k))

    path = [point_map[(0, 1, 1)], point_map[(1, 1, 1)], point_map[(2, 1, 1)], point_map[(3, 1, 1)], point_map[(4, 1, 1)]]
    for p, q in zip(path[:-1], path[1:]):
        arrow(ax, p + np.array([0, 3.2]), q + np.array([0, 3.2]), color=COLORS["blue"], lw=1.6, mutation_scale=11, role="transport", label_text="ion pathway")
    label(ax, 70, 35, "ion pathway", size=7, color=COLORS["blue"], ha="left")

    ax.add_patch(Rectangle((9, 8), 80, 31, facecolor="none", edgecolor="#e5e7eb", lw=0.8))
    label(ax, 19, 39, "surface layer", size=7, color=COLORS["muted"], ha="left")
    if material_asset_svg:
        draw_material_inset(ax, 61.5, 8.8, 24, 9.8, seed=11)
        label(ax, 73.5, 19.8, "vectorized metal sample", size=6.2, color=COLORS["muted"])
        label(ax, 64, 10.2, "slip bands", size=5.8, color=COLORS["blue"], ha="left")
    paths = save_all(fig, outdir, "demo_crystal_lattice")
    if material_asset_svg:
        insert_svg_asset(paths["svg"], material_asset_svg, x_frac=0.61, y_frac=0.58, width_frac=0.23)


def draw_fluid_streamlines(outdir: Path) -> None:
    begin_panel("demo_fluid_streamlines")
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    setup_axes = ax
    setup_axes.set_facecolor("white")
    x = np.linspace(-3.0, 3.0, 240)
    y = np.linspace(-1.55, 1.55, 140)
    X, Y = np.meshgrid(x, y)
    r2 = X**2 + Y**2
    a2 = 0.33**2
    r2_safe = np.maximum(r2, a2 * 1.02)
    U = 1 - a2 * (X**2 - Y**2) / (r2_safe**2)
    V = -2 * a2 * X * Y / (r2_safe**2)
    mask = r2 < a2
    U = np.ma.masked_where(mask, U)
    V = np.ma.masked_where(mask, V)
    speed = np.sqrt(U**2 + V**2)

    anomaly = np.abs(speed - 1.0)
    anomaly = np.ma.masked_where(mask | (anomaly < 0.045), anomaly)
    ax.contourf(X, Y, anomaly, levels=[0.045, 0.10, 0.18, 0.32, 0.52, 0.85], cmap="Blues", alpha=0.56)
    ax.streamplot(X, Y, U, V, density=0.78, color=COLORS["ink"], linewidth=0.5, arrowsize=0.65)
    record_direction((-2.6, 1.3), (2.6, 1.3), role="flow_field", label_text="streamlines")
    cyl = Circle((0, 0), np.sqrt(a2), facecolor="white", edgecolor=COLORS["orange"], lw=1.6, zorder=10)
    ax.add_patch(cyl)
    ax.add_patch(Rectangle((-2.95, -1.42), 5.9, 2.84, facecolor="none", edgecolor="#d9dee5", lw=0.8))
    ax.text(-2.95, 1.86, "c", fontsize=12, fontweight="bold", ha="left", va="top")
    ax.text(0, 1.86, "Flow acceleration around a cylindrical obstacle", fontsize=9, fontweight="bold", ha="center", va="top")
    ax.text(-2.72, 1.15, "inlet", fontsize=7, color=COLORS["muted"])
    ax.text(2.45, 1.15, "wake", fontsize=7, color=COLORS["muted"])
    ax.annotate("high-speed shear", xy=(0.42, 0.45), xytext=(1.0, 1.0), fontsize=7, color=COLORS["blue"], arrowprops={"arrowstyle": "-|>", "lw": 0.8, "color": COLORS["blue"]})
    record_direction((1.0, 1.0), (0.42, 0.45), role="callout", label_text="high-speed shear")
    ax.set_xlim(-3, 3)
    ax.set_ylim(-1.6, 1.9)
    ax.set_aspect("equal")
    ax.axis("off")
    save_all(fig, outdir, "demo_fluid_streamlines")


def rounded_rect_path(x, y, w, h, r):
    verts = [
        (x + r, y), (x + w - r, y), (x + w, y), (x + w, y + r),
        (x + w, y + h - r), (x + w, y + h), (x + w - r, y + h),
        (x + r, y + h), (x, y + h), (x, y + h - r),
        (x, y + r), (x, y), (x + r, y),
    ]
    codes = [
        MplPath.MOVETO, MplPath.LINETO, MplPath.CURVE3, MplPath.CURVE3,
        MplPath.LINETO, MplPath.CURVE3, MplPath.CURVE3,
        MplPath.LINETO, MplPath.CURVE3, MplPath.CURVE3,
        MplPath.LINETO, MplPath.CURVE3, MplPath.CURVE3,
    ]
    return MplPath(verts, codes)


def draw_metal_multiscale(outdir: Path, material_asset_svg: Path | None = None) -> None:
    begin_panel("demo_metal_multiscale")
    fig, ax = new_canvas()
    ax.add_patch(Rectangle((0, 0), 100, 48, color="white", zorder=-10))
    label(ax, 3, 45, "e", size=12, weight="bold", ha="left")
    label(ax, 50, 45, "Multiscale metal damage pathway", size=9, weight="bold")

    ax.add_patch(Rectangle((7, 27), 27, 7, facecolor="#d6d8d5", edgecolor="#667085", lw=0.9))
    ax.add_patch(Rectangle((7, 29.2), 27, 1.0, facecolor="#f0f2f3", edgecolor="none", alpha=0.8))
    for x in [5.5, 35.5]:
        ax.plot([x, x], [26, 35], color=COLORS["ink"], lw=0.9)
    arrow(ax, (4.7, 30.5), (1.8, 30.5), color=COLORS["blue"], lw=1.0, role="force", label_text="tensile loading")
    arrow(ax, (36.3, 30.5), (39.2, 30.5), color=COLORS["blue"], lw=1.0, role="force", label_text="tensile loading")
    label(ax, 20.5, 37.8, "tensile loading", size=7, color=COLORS["blue"])
    label(ax, 20.5, 23.8, "surface crack initiates at a weak grain boundary", size=6.3, color=COLORS["muted"])
    ax.plot([22, 23.4, 24.1, 25.2, 26.0], [34, 31.5, 33.0, 30.0, 28.0], color=COLORS["red"], lw=1.3)
    arrow(ax, (26, 28), (42, 25), color=COLORS["muted"], lw=0.9, role="scale_transition", label_text="crack to grains")

    draw_material_inset(ax, 42, 14, 30, 22, seed=19)
    label(ax, 57, 38, "grain-scale localization", size=7, weight="bold")
    label(ax, 45, 17.2, "grain boundary", size=6, color="#6a5940", ha="left")
    arrow(ax, (50, 18.2), (54, 22), color="#6a5940", lw=0.7, mutation_scale=7, role="callout", label_text="grain boundary")
    label(ax, 68, 32, "precipitates", size=6, color=COLORS["muted"], ha="left")
    arrow(ax, (67.4, 30.5), (63.2, 28.3), color=COLORS["muted"], lw=0.7, mutation_scale=7, role="callout", label_text="precipitates")
    arrow(ax, (72, 25), (77, 25), color=COLORS["muted"], lw=0.9, role="scale_transition", label_text="grain to atomistic")

    origin = np.array([80, 13])
    vx = np.array([3.8, 1.1])
    vy = np.array([2.2, 3.2])
    point_map = {}
    for i in range(4):
        for j in range(4):
            p = origin + i * vx + j * vy
            point_map[(i, j)] = p
    for i in range(4):
        for j in range(4):
            p = point_map[(i, j)]
            for step in [(1, 0), (0, 1)]:
                q = point_map.get((i + step[0], j + step[1]))
                if q is not None:
                    ax.plot([p[0], q[0]], [p[1], q[1]], color="#ccd1d5", lw=0.55)
    for (i, j), p in point_map.items():
        if (i, j) == (2, 2):
            ax.add_patch(Circle(p, 1.4, facecolor="white", edgecolor=COLORS["red"], lw=0.9, ls="--", zorder=4))
        else:
            ax.add_patch(Circle(p, 1.35, facecolor="#d8b365", edgecolor="#7f6846", lw=0.45, zorder=3))
    label(ax, 88, 34.5, "defect-assisted slip", size=7, weight="bold")
    label(ax, 90, 10.4, "vacancy", size=6, color=COLORS["red"], ha="left")
    arrow(ax, (89.8, 11.2), point_map[(2, 2)], color=COLORS["red"], lw=0.7, mutation_scale=7, role="callout", label_text="vacancy")

    paths = save_all(fig, outdir, "demo_metal_multiscale")
    if material_asset_svg:
        insert_svg_asset(paths["svg"], material_asset_svg, x_frac=0.42, y_frac=0.30, width_frac=0.28)


def draw_explanation_flow(outdir: Path) -> None:
    begin_panel("demo_explanation_flow")
    fig, ax = new_canvas()
    ax.add_patch(Rectangle((0, 0), 100, 48, color="white", zorder=-10))
    label(ax, 3, 45, "d", size=12, weight="bold", ha="left")
    label(ax, 50, 45, "From perturbation to interpretable mechanism", size=9, weight="bold")

    steps = [
        (10, 20, "Perturb", "controlled input", COLORS["orange"]),
        (34, 20, "Observe", "multi-scale readout", COLORS["blue"]),
        (58, 20, "Resolve", "causal module", COLORS["purple"]),
        (82, 20, "Explain", "testable model", COLORS["green"]),
    ]
    for x, y, title, subtitle, color in steps:
        path = rounded_rect_path(x - 9, y - 8, 18, 16, 2)
        ax.add_patch(PathPatch(path, facecolor="#f7f8fa", edgecolor=color, lw=1.2))
        ax.add_patch(Circle((x, y + 2.8), 2.6, facecolor=color, edgecolor="none", alpha=0.9))
        label(ax, x, y - 1.8, title, size=8, weight="bold")
        label(ax, x, y - 5.2, subtitle, size=6, color=COLORS["muted"])

    for start, end, color in [((20, 20), (24, 20), COLORS["muted"]), ((44, 20), (48, 20), COLORS["muted"]), ((68, 20), (72, 20), COLORS["muted"])]:
        arrow(ax, start, end, color=color, lw=1.0, role="process", label_text="step progression")

    ax.plot([34, 34, 58, 58], [12, 7, 7, 12], color=COLORS["magenta"], lw=0.9)
    arrow(ax, (58, 7), (34, 7), color=COLORS["magenta"], lw=0.9, mutation_scale=9, role="feedback", label_text="iteration")
    label(ax, 46, 4, "iteration removes ambiguity", size=7, color=COLORS["magenta"])
    arrow(ax, (24, 35), (76, 35), color="#9aa3ad", lw=0.9, mutation_scale=9, role="confidence_axis", label_text="increasing mechanistic confidence")
    label(ax, 50, 37, "increasing mechanistic confidence", size=7, color=COLORS["muted"])
    save_all(fig, outdir, "demo_explanation_flow")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, default=Path("schematic_demo_outputs"))
    parser.add_argument("--enhanced-materials", action="store_true", help="Generate/vectorize material image assets and embed editable SVG groups into metal panels.")
    parser.add_argument("--asset-provider", choices=["auto", "procedural", "imagegen-cli"], default="auto", help="Asset source for --enhanced-materials. auto uses imagegen CLI when available, otherwise procedural fallback.")
    parser.add_argument("--imagegen-cli", type=Path, help="Optional path to the bundled imagegen CLI for provider=imagegen-cli or auto.")
    args = parser.parse_args()
    setup_style()
    material_asset_svg = None
    if args.enhanced_materials:
        status = generate_material_assets(
            args.outdir / "imagegen_material_assets",
            provider=args.asset_provider,
            count=2,
            imagegen_cli=args.imagegen_cli,
        )
        material_asset_svg = Path(status["assets"][0]["svg"])
    draw_cell_mechanism(args.outdir)
    draw_crystal_lattice(args.outdir, material_asset_svg=material_asset_svg)
    draw_fluid_streamlines(args.outdir)
    draw_explanation_flow(args.outdir)
    if args.enhanced_materials:
        draw_metal_multiscale(args.outdir, material_asset_svg=material_asset_svg)
    write_directionality_manifest(args.outdir)
    print(f"Wrote schematic demo figures to {args.outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
