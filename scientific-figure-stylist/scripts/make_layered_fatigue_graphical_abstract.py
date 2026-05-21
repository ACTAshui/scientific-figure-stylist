#!/usr/bin/env python
"""Create a layered editable metal-fatigue graphical abstract.

The default topic is a CT specimen observed by DIC and interpreted by a machine
learning model. The PPTX is the primary editable artifact; raster textures are
kept as separate movable sub-assets rather than flattening the whole figure.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MplPath
from PIL import Image, ImageDraw, ImageFilter

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_DEPS = Path.cwd() / ".local_py_deps"
if WORKSPACE_DEPS.exists():
    sys.path.insert(0, str(WORKSPACE_DEPS))
sys.path.insert(0, str(SCRIPT_DIR))

from audit_directionality import audit_manifest  # noqa: E402
from audit_graphical_abstract_bundle import audit_bundle  # noqa: E402
from audit_graphical_abstract_goal_completion import audit_goal_completion  # noqa: E402
from audit_graphical_abstract_readiness import audit_readiness  # noqa: E402
from audit_graphical_abstract_review_index import audit_review_index  # noqa: E402
from apply_graphical_abstract_style_contract import apply_contract  # noqa: E402
from audit_pptx_editability import audit_pptx  # noqa: E402
from make_graphical_abstract_acceptance_matrix import write_matrix  # noqa: E402
from make_graphical_abstract_artifact_manifest import build_manifest  # noqa: E402
from make_graphical_abstract_contract_promotion_plan import build_plan, write_markdown as write_promotion_markdown  # noqa: E402
from make_graphical_abstract_design_review_gate import write_design_review_gate  # noqa: E402
from make_graphical_abstract_design_decision_sheet import write_markdown as write_design_decision_sheet  # noqa: E402
from make_graphical_abstract_design_decision_sheet_image import build_sheet_image as write_design_decision_sheet_image  # noqa: E402
from make_graphical_abstract_layer_matrix import write_layer_matrix  # noqa: E402
from make_graphical_abstract_narrative_storyboard import write_storyboard  # noqa: E402
from make_graphical_abstract_objective_completion_matrix import write_objective_completion_matrix  # noqa: E402
from make_graphical_abstract_ppt_self_correction_report import write_ppt_self_correction_report  # noqa: E402
from make_graphical_abstract_preacceptance_safety_audit import write_preacceptance_safety_audit  # noqa: E402
from make_graphical_abstract_confirmation_handoff_audit import write_confirmation_handoff_audit  # noqa: E402
from make_graphical_abstract_completion_evidence_audit import write_completion_evidence_audit  # noqa: E402
from make_graphical_abstract_post_acceptance_dry_run_audit import write_dry_run_audit  # noqa: E402
from make_graphical_abstract_style_seed_candidate import build_seed  # noqa: E402
from make_graphical_abstract_visual_self_critique import write_visual_self_critique  # noqa: E402
from make_graphical_abstract_confirmation_packet import machine_summary, write_markdown as write_confirmation_markdown  # noqa: E402
from make_graphical_abstract_review_index import write_review_index  # noqa: E402
from make_graphical_abstract_review_board import build_board  # noqa: E402
from make_graphical_abstract_zoom_inspection_sheet import build_zoom_sheet  # noqa: E402
from plan_graphical_abstract_from_prompt import plan_from_prompt  # noqa: E402

try:
    from audit_schematic_figure import audit as audit_schematic_image  # noqa: E402
except Exception:  # pragma: no cover - optional visual audit path
    audit_schematic_image = None

try:
    from material_imagegen_assets import default_imagegen_cli, vectorize_png_to_svg  # noqa: E402
except Exception:  # pragma: no cover - optional richer asset path
    default_imagegen_cli = None
    vectorize_png_to_svg = None


COLORS = {
    "ink": "#202124",
    "muted": "#667085",
    "steel": "#B9C2CB",
    "steel_dark": "#4F5A65",
    "steel_light": "#EEF2F5",
    "blue": "#0072B2",
    "cyan": "#56B4E9",
    "orange": "#E69F00",
    "red": "#D55E00",
    "green": "#009E73",
    "purple": "#7E57C2",
    "panel": "#F6F8FA",
}


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"
DEFAULT_PROMPT = (
    "Create an advanced metal fatigue CT-DIC graphical abstract from left to right: "
    "a metallic compact tension CT specimen with loading holes, crack tip, and force arrows; "
    "filled horizontal parallel evidence bands containing DIC speckle strain field, SEM fracture striations, "
    "micro-CT internal crack slice, crack growth path, experiment traces, Delta K, epsilon_xx, da/dN formula, "
    "feature matrix, SHAP-like importance bars, uncertainty curve, physics-informed neural network model reasoning, "
    "fatigue life prediction curve, and crack damage outcome. Use editable tonal gradients and dense local detail "
    "inside the evidence bands, with strong, unambiguous left-to-right directional arrows and arrowheads. "
    "Use a clean white background, keep PPT/SVG layered editable, "
    "and use image generation only for movable SEM/CT texture sub-assets, never for the whole canvas."
)
SVG_LAYER_PREFIX = "svg-layer-"
PPT_LAYER_PREFIX = "ppt-layer-"
SVG_SEMANTIC_LAYERS = [
    "engineering_structure",
    "parallel_evidence_bands",
    "dic_field",
    "multiscale_evidence_stack",
    "evidence_textures",
    "experiment_traces",
    "feature_streams",
    "feature_interpretation",
    "model_reasoning",
    "prediction",
]

TEXTURE_PROMPTS = [
    {
        "key": "sem",
        "out": "sem_fracture_texture.png",
        "prompt": (
            "Original scientific texture sub-asset for a metal fatigue figure: "
            "SEM-like fracture striations, grayscale, subtle pits, secondary micro-cracks, tonal gradients, no labels, "
            "no watermark, clean rectangular sample, vector-friendly contrast."
        ),
    },
    {
        "key": "ct",
        "out": "micro_ct_slice_texture.png",
        "prompt": (
            "Original scientific texture sub-asset for a metal fatigue figure: "
            "micro-CT slice of an internal crack in a compact tension specimen, "
            "blue-gray density field, sparse voids, branching crack path, subtle density gradient, no labels, no watermark, "
            "clean rectangular sample, vector-friendly contrast."
        ),
    },
]

PARALLEL_EVIDENCE_BANDS = [
    {
        "role": "sem_striation_band",
        "label": "SEM / fracture texture",
        "x_range": [5.2, 97.0],
        "y_range": [34.0, 40.7],
        "color": "#F5F7FA",
        "gradient": ["#FFFFFF", "#EDF2F7", "#DCE8F2"],
        "accent": "#0072B2",
    },
    {
        "role": "dic_crack_band",
        "label": "DIC crack-tip field",
        "x_range": [5.2, 97.0],
        "y_range": [26.0, 33.2],
        "color": "#F2F8FB",
        "gradient": ["#FFFFFF", "#E7F6FB", "#D7EEF8"],
        "accent": "#56B4E9",
    },
    {
        "role": "ct_growth_band",
        "label": "CT + crack-growth trace",
        "x_range": [5.2, 97.0],
        "y_range": [18.0, 25.2],
        "color": "#FAF8F1",
        "gradient": ["#FFFFFF", "#FAF1DA", "#F3E0B5"],
        "accent": "#E69F00",
    },
    {
        "role": "feature_prediction_band",
        "label": "features + prediction",
        "x_range": [5.2, 97.0],
        "y_range": [6.4, 16.8],
        "color": "#F6F5FB",
        "gradient": ["#FFFFFF", "#EEF0FC", "#E6E0F6"],
        "accent": "#7E57C2",
    },
]


def setup_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 8,
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
        }
    )


class DirectionLog:
    def __init__(self) -> None:
        self.manifest = {"figures": {FIGURE_NAME: {"arrows": []}}}

    def add(self, start, end, role: str, label: str) -> None:
        sx, sy = float(start[0]), float(start[1])
        ex, ey = float(end[0]), float(end[1])
        self.manifest["figures"][FIGURE_NAME]["arrows"].append(
            {
                "start": [round(sx, 4), round(sy, 4)],
                "end": [round(ex, 4), round(ey, 4)],
                "role": role,
                "label": label,
                "length": round(float(np.hypot(ex - sx, ey - sy)), 4),
                "dx": round(ex - sx, 4),
                "dy": round(ey - sy, 4),
            }
        )


def hex_to_rgb_tuple(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    return int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)


def blend_hex(left: str, right: str, t: float) -> str:
    lr, lg, lb = hex_to_rgb_tuple(left)
    rr, rg, rb = hex_to_rgb_tuple(right)
    rgb = (
        round(lr + (rr - lr) * t),
        round(lg + (rg - lg) * t),
        round(lb + (rb - lb) * t),
    )
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def multi_stop_gradient(colors: list[str], t: float) -> str:
    if len(colors) == 1:
        return colors[0]
    span = max(0.0, min(0.9999, t)) * (len(colors) - 1)
    index = int(span)
    local_t = span - index
    return blend_hex(colors[index], colors[index + 1], local_t)


def make_sem_texture(path: Path, seed: int = 44) -> None:
    rng = np.random.default_rng(seed)
    w, h = 900, 540
    base = rng.normal(138, 18, (h, w)).clip(70, 220).astype(np.uint8)
    x_grad = np.linspace(-22, 28, w, dtype=np.float32)
    y_grad = np.linspace(18, -16, h, dtype=np.float32)[:, None]
    base = np.clip(base.astype(np.float32) + x_grad + y_grad, 50, 235).astype(np.uint8)
    image = Image.fromarray(base).filter(ImageFilter.GaussianBlur(1.45)).convert("RGB")
    draw = ImageDraw.Draw(image, "RGBA")
    for i in range(22):
        y = int(36 + i * 21.0 + rng.uniform(-4, 4))
        amp = rng.uniform(3, 10)
        points = []
        for x in range(18, w - 18, 16):
            points.append((x, y + int(np.sin(x * 0.028 + i) * amp + rng.uniform(-2, 2))))
        shade = int(rng.uniform(50, 110))
        draw.line(points, fill=(shade, shade, shade, 135), width=int(rng.integers(1, 4)))
        if i % 3 == 0:
            draw.line([(x + 4, y + 7) for x, y in points[::2]], fill=(235, 235, 235, 58), width=1)
    for _ in range(35):
        x = int(rng.uniform(35, w - 35))
        y = int(rng.uniform(30, h - 30))
        r = int(rng.uniform(2, 11))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(45, 45, 45, 60), outline=(230, 230, 230, 80))
    for _ in range(10):
        x = int(rng.uniform(80, w - 120))
        y = int(rng.uniform(70, h - 70))
        branch = [(x, y), (x + int(rng.uniform(20, 70)), y + int(rng.uniform(-18, 18)))]
        draw.line(branch, fill=(42, 42, 42, 130), width=2)
    image = image.filter(ImageFilter.GaussianBlur(0.35))
    image.save(path)


def make_ct_texture(path: Path, seed: int = 51) -> None:
    rng = np.random.default_rng(seed)
    w, h = 760, 520
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    bg[:] = np.array([226, 235, 241], dtype=np.uint8)
    yy, xx = np.indices((h, w))
    bg = np.clip(bg.astype(np.float32) + np.linspace(18, -24, w)[None, :, None] + np.linspace(12, -10, h)[:, None, None], 0, 255).astype(np.uint8)
    for cx, cy, rx, ry, color in [
        (300, 265, 250, 145, [194, 207, 216]),
        (430, 260, 210, 110, [166, 184, 197]),
        (250, 315, 180, 80, [235, 239, 241]),
    ]:
        mask = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
        bg[mask] = color
    image = Image.fromarray(bg)
    draw = ImageDraw.Draw(image, "RGBA")
    crack = [(80, 310), (170, 285), (260, 330), (345, 292), (460, 350), (610, 300), (700, 320)]
    draw.line(crack, fill=(198, 72, 24, 230), width=8)
    for x, y in crack[1:-1]:
        draw.line([(x, y), (x + int(rng.uniform(26, 72)), y + int(rng.uniform(-44, 42)))], fill=(198, 72, 24, 150), width=3)
    for _ in range(14):
        x = int(rng.uniform(80, 680))
        y = int(rng.uniform(100, 430))
        r = int(rng.uniform(6, 22))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(90, 110, 124, 90), outline=(50, 60, 70, 100))
    for _ in range(10):
        x = int(rng.uniform(70, 700))
        y = int(rng.uniform(80, 440))
        draw.line([(x, y), (x + int(rng.uniform(20, 60)), y + int(rng.uniform(-14, 14)))], fill=(245, 248, 250, 70), width=2)
    image = image.filter(ImageFilter.GaussianBlur(0.45))
    image.save(path)


def write_texture_prompt_manifest(asset_dir: Path) -> Path:
    manifest = asset_dir / "texture_imagegen_prompts.jsonl"
    with manifest.open("w", encoding="utf-8") as handle:
        for spec in TEXTURE_PROMPTS:
            handle.write(
                json.dumps(
                    {
                        "prompt": spec["prompt"],
                        "use_case": "scientific-educational texture sub-asset",
                        "style": "publication-style, no text, no labels",
                        "constraints": "original image; no copied journal artwork; no watermark; no full-canvas figure",
                        "size": "1024x1024",
                        "quality": "medium",
                        "out": spec["out"],
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    return manifest


def run_texture_imagegen_cli(asset_dir: Path, manifest: Path, imagegen_cli: Path) -> tuple[bool, str]:
    raw_dir = asset_dir / "raw_imagegen"
    raw_dir.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        str(imagegen_cli),
        "generate-batch",
        "--input",
        str(manifest),
        "--out-dir",
        str(raw_dir),
        "--concurrency",
        "2",
        "--force",
    ]
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if result.returncode != 0:
        return False, (result.stderr or result.stdout).strip()
    for spec in TEXTURE_PROMPTS:
        source = raw_dir / spec["out"]
        target = asset_dir / spec["out"]
        if source.exists():
            target.write_bytes(source.read_bytes())
    missing = [spec["out"] for spec in TEXTURE_PROMPTS if not (asset_dir / spec["out"]).exists()]
    if missing:
        return False, f"imagegen-cli completed but did not create: {', '.join(missing)}"
    return True, result.stdout.strip()


def generate_texture_assets(
    asset_dir: Path,
    provider: str = "auto",
    imagegen_cli: Path | None = None,
) -> tuple[dict[str, Path], dict]:
    asset_dir.mkdir(parents=True, exist_ok=True)
    assets = {
        "sem": asset_dir / "sem_fracture_texture.png",
        "ct": asset_dir / "micro_ct_slice_texture.png",
    }
    prompt_manifest = write_texture_prompt_manifest(asset_dir)
    status = {
        "provider_requested": provider,
        "provider_used": "procedural",
        "prompt_manifest": str(prompt_manifest),
        "notes": [],
        "vectorized_svg": {},
    }

    if provider in {"auto", "imagegen-cli"}:
        cli = imagegen_cli
        if cli is None and callable(default_imagegen_cli):
            cli = default_imagegen_cli()
        if cli and os.environ.get("OPENAI_API_KEY"):
            ok, message = run_texture_imagegen_cli(asset_dir, prompt_manifest, cli)
            if ok:
                status["provider_used"] = "imagegen-cli"
                status["notes"].append("Generated only movable texture sub-assets with imagegen-cli; no whole-canvas image was generated.")
            elif provider == "imagegen-cli":
                raise RuntimeError(message)
            else:
                status["notes"].append(f"imagegen-cli failed; used procedural fallback: {message}")
        elif provider == "imagegen-cli":
            raise RuntimeError("imagegen-cli provider requires OPENAI_API_KEY and a valid imagegen CLI path")
        else:
            status["notes"].append("OPENAI_API_KEY or imagegen CLI unavailable; used procedural fallback")

    if status["provider_used"] == "procedural":
        make_sem_texture(assets["sem"])
        make_ct_texture(assets["ct"])

    if callable(vectorize_png_to_svg):
        for key, png in assets.items():
            svg = png.with_suffix(".svg")
            info = vectorize_png_to_svg(png, svg, max_colors=9)
            status["vectorized_svg"][key] = {"svg": str(svg), **info}
    else:
        status["notes"].append("Texture SVG vectorization unavailable; kept raster texture sub-assets.")
    return assets, status


def specimen_path(x: float, y: float, w: float, h: float) -> MplPath:
    # Compact tension specimen silhouette with a V-notch on the right.
    notch_x = x + w * 0.73
    notch_y = y + h * 0.50
    verts = [
        (x, y),
        (x + w, y),
        (x + w, notch_y - h * 0.09),
        (notch_x, notch_y),
        (x + w, notch_y + h * 0.09),
        (x + w, y + h),
        (x, y + h),
        (x, y),
    ]
    codes = [
        MplPath.MOVETO,
        MplPath.LINETO,
        MplPath.LINETO,
        MplPath.LINETO,
        MplPath.LINETO,
        MplPath.LINETO,
        MplPath.LINETO,
        MplPath.CLOSEPOLY,
    ]
    return MplPath(verts, codes)


def svg_layer_id(layer: str) -> str:
    return f"{SVG_LAYER_PREFIX}{layer}"


def mark_svg_layer(artist, layer: str):
    artist.set_gid(svg_layer_id(layer))
    return artist


def ppt_layer_name(layer: str) -> str:
    return f"{PPT_LAYER_PREFIX}{layer}"


def mark_ppt_layer(shape, layer: str):
    shape.name = ppt_layer_name(layer)
    return shape


def text(ax, x, y, value, size=8, weight="normal", color=COLORS["ink"], ha="center"):
    return ax.text(x, y, value, fontsize=size, fontweight=weight, color=color, ha=ha, va="center")


def panel_label(ax, x: float, y: float, value: str):
    return ax.text(x, y, value, fontsize=7.2, fontweight="bold", color=COLORS["ink"], ha="center", va="center")


def arrow(ax, log: DirectionLog, start, end, color=COLORS["ink"], lw=1.0, role="direction", label="", rad=0.0, alpha=1.0, layer: str | None = None):
    if role in {"feature_stream", "prediction"}:
        halo = FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            connectionstyle=f"arc3,rad={rad}",
            mutation_scale=17,
            lw=lw + 3.4,
            color=color,
            alpha=0.14,
            shrinkA=4,
            shrinkB=4,
            zorder=5,
        )
        ax.add_patch(halo)
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        connectionstyle=f"arc3,rad={rad}",
        mutation_scale=15 if role in {"feature_stream", "prediction"} else 12,
        lw=lw,
        color=color,
        alpha=alpha,
        shrinkA=3,
        shrinkB=3,
        zorder=6 if role in {"feature_stream", "prediction"} else 4,
    )
    if layer:
        mark_svg_layer(patch, layer)
    ax.add_patch(patch)
    if role in {"feature_stream", "prediction"}:
        sx, sy = start
        ex, ey = end
        for t, size, fill in [(0.28, 0.15, "#FFFFFF"), (0.76, 0.15, "#FFFFFF")]:
            node = Circle((sx + (ex - sx) * t, sy + (ey - sy) * t), size, facecolor=fill, edgecolor=color, lw=0.65, alpha=0.92, zorder=7)
            if layer:
                mark_svg_layer(node, layer)
            ax.add_patch(node)
    log.add(start, end, role, label)
    return patch


def draw_parallel_evidence_bands(ax) -> None:
    """Draw functional horizontal evidence corridors behind the editable layers."""
    for index, band in enumerate(PARALLEL_EVIDENCE_BANDS):
        x0, x1 = band["x_range"]
        y0, y1 = band["y_range"]
        gradient_colors = band.get("gradient", [band["color"]])
        strip_count = 18
        for strip in range(strip_count):
            t0 = strip / strip_count
            t1 = (strip + 1) / strip_count
            x = x0 + (x1 - x0) * t0
            width = (x1 - x0) * (t1 - t0) + 0.04
            patch = Rectangle(
                (x, y0),
                width,
                y1 - y0,
                facecolor=multi_stop_gradient(gradient_colors, t0),
                edgecolor="none",
                alpha=0.72,
                zorder=-19,
            )
            if index == 0 and strip == 0:
                mark_svg_layer(patch, "parallel_evidence_bands")
            ax.add_patch(patch)
        band_patch = FancyBboxPatch(
            (x0, y0),
            x1 - x0,
            y1 - y0,
            boxstyle="round,pad=0.06,rounding_size=0.7",
            facecolor="none",
            edgecolor="#D8DEE7",
            lw=0.45,
            alpha=0.92,
            zorder=-18,
        )
        ax.add_patch(band_patch)
        lane_count = 3 if index < 3 else 4
        for lane in range(lane_count):
            yy = y0 + (lane + 1) * (y1 - y0) / (lane_count + 1)
            ax.plot([x0 + 1.5, x1 - 1.8], [yy, yy], color="#94A3B8", lw=0.36, alpha=0.24, zorder=-17)
            for tick_index, tick in enumerate(np.linspace(x0 + 6.0 + lane * 2.1, x1 - 9.0, 8)):
                width = 2.6 + 0.45 * ((lane + index) % 3)
                ax.add_patch(
                    Rectangle(
                        (tick, yy - 0.12),
                        width,
                        0.24,
                        facecolor=band.get("accent", [COLORS["blue"], COLORS["cyan"], COLORS["orange"], COLORS["purple"]][(lane + index) % 4]),
                        edgecolor="none",
                        alpha=0.18 + 0.03 * ((tick_index + lane) % 2),
                        zorder=-16,
                    )
                )
                if tick_index % 4 == 1:
                    ax.add_patch(Circle((tick + width + 0.38, yy), 0.18, facecolor="white", edgecolor=band.get("accent", COLORS["blue"]), lw=0.48, alpha=0.68, zorder=-15))


def draw_technology_link_mesh(ax, log: DirectionLog) -> None:
    """Add editable high-tech directed links without turning the scene into a box workflow."""
    mesh_paths = [
        ((13.8, 38.8), (31.2, 39.4), (49.0, 36.9), COLORS["blue"], "specimen sensor link"),
        ((13.2, 18.8), (31.0, 19.4), (49.2, 20.5), COLORS["orange"], "low-band evidence link"),
        ((21.0, 41.0), (55.5, 41.8), (85.6, 38.2), COLORS["cyan"], "top evidence bus"),
        ((22.0, 6.0), (54.0, 5.3), (90.5, 12.3), COLORS["purple"], "feature prediction bus"),
    ]
    for start, mid, end, color, label in mesh_paths:
        ax.plot([start[0], mid[0], end[0]], [start[1], mid[1], end[1]], color=color, lw=0.62, alpha=0.24, zorder=-2)
        for x, y in [start, mid, end]:
            ax.add_patch(Circle((x, y), 0.34, facecolor="white", edgecolor=color, lw=0.8, alpha=0.88, zorder=3))
        arrow(ax, log, mid, end, color=color, lw=1.05, role="feature_stream", label=label, rad=0.02, alpha=0.86, layer="feature_streams")
def draw_specimen(ax, log: DirectionLog) -> None:
    panel_label(ax, 5.2, 42.9, "a")
    body = mark_svg_layer(PathPatch(specimen_path(6.5, 18.5, 32.5, 21.5), facecolor="#d7e0e8", edgecolor=COLORS["steel_dark"], lw=1.4), "engineering_structure")
    ax.add_patch(body)
    for i in range(22):
        t = i / 21
        strip = Rectangle((6.5 + 32.5 * t, 18.5), 32.5 / 21 + 0.02, 21.5, facecolor=multi_stop_gradient(["#F4F8FB", "#CDD8E2", "#9EADB8"], t), edgecolor="none", alpha=0.42, zorder=0)
        strip.set_clip_path(body)
        ax.add_patch(strip)
    ax.add_patch(PathPatch(specimen_path(7.6, 28.8, 29.5, 4.8), facecolor="#edf2f5", edgecolor="none", alpha=0.9))
    ax.add_patch(PathPatch(specimen_path(7.8, 20.0, 29.2, 3.6), facecolor="#aeb8c2", edgecolor="none", alpha=0.35))
    for offset, alpha in [(0, 0.18), (4, 0.12), (8, 0.10)]:
        ax.plot([9 + offset, 36.0 + offset], [39.0, 19.5], color="white", lw=0.75, alpha=alpha, clip_path=body)
    ax.add_patch(Polygon([(39.0, 25.7), (30.1, 29.2), (39.0, 32.6)], closed=True, facecolor="white", edgecolor=COLORS["steel_dark"], lw=1.1))
    ax.add_patch(Polygon([(39.0, 27.0), (32.0, 29.2), (39.0, 31.3)], closed=True, facecolor="#f7fafc", edgecolor="none", alpha=0.9))
    for cx, cy, r in [(14.2, 29.0, 4.1), (29.3, 29.0, 3.85)]:
        ax.add_patch(Circle((cx, cy), r, facecolor="white", edgecolor=COLORS["steel_dark"], lw=1.2))
        ax.add_patch(Circle((cx, cy), 1.05, facecolor="#d6dde3", edgecolor=COLORS["steel_dark"], lw=0.6))
    rng = np.random.default_rng(13)
    for _ in range(58):
        px = rng.uniform(8.5, 37.5)
        py = rng.uniform(20.5, 38.6)
        if (px - 14.2) ** 2 + (py - 29.0) ** 2 < 17 or (px - 29.3) ** 2 + (py - 29.0) ** 2 < 15:
            continue
        ax.add_patch(Circle((px, py), rng.uniform(0.04, 0.12), facecolor="#111827", edgecolor="none", alpha=0.58))
    sensor_nodes = [(11.2, 36.8), (18.4, 38.0), (25.6, 36.6), (33.2, 34.8), (12.4, 21.5), (22.3, 20.8), (34.2, 22.2)]
    for i, (px, py) in enumerate(sensor_nodes):
        color = [COLORS["blue"], COLORS["cyan"], COLORS["purple"], COLORS["orange"]][i % 4]
        ax.add_patch(Circle((px, py), 0.36, facecolor="white", edgecolor=color, lw=0.85, alpha=0.96, zorder=5))
        ax.add_patch(Circle((px, py), 0.78, facecolor=color, edgecolor="none", alpha=0.08, zorder=4))
    for a, b in zip(sensor_nodes[:-1], sensor_nodes[1:]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#6B7280", lw=0.38, alpha=0.36, zorder=3)
    crack = [(38.2, 29.1), (35.7, 30.3), (33.2, 29.5), (31.0, 30.1), (28.8, 29.7)]
    ax.plot([p[0] for p in crack], [p[1] for p in crack], color=COLORS["red"], lw=2.0)
    for i, (cx, cy, ww, hh, color, alpha) in enumerate([
        (32.8, 29.6, 9.8, 4.7, COLORS["red"], 0.24),
        (32.2, 29.4, 14.4, 7.0, COLORS["orange"], 0.18),
        (31.1, 29.2, 20.5, 10.2, COLORS["blue"], 0.11),
        (30.4, 29.1, 25.0, 12.5, COLORS["cyan"], 0.07),
    ]):
        ellipse = Ellipse((cx, cy), ww, hh, angle=-6, facecolor=color, edgecolor=color, lw=0.75, alpha=alpha)
        if i == 0:
            mark_svg_layer(ellipse, "dic_field")
        ax.add_patch(ellipse)
    for i, width in enumerate([4.2, 5.8, 7.6, 9.8, 12.0]):
        ax.add_patch(Ellipse((31.9 - i * 0.22, 29.3), width, width * 0.42, angle=-8, fill=False, edgecolor=[COLORS["red"], COLORS["orange"], COLORS["blue"], COLORS["cyan"], COLORS["green"]][i], lw=0.7, alpha=0.85))
    ax.add_patch(Rectangle((8.1, 19.4), 1.0, 7.0, facecolor="#1f77b4", edgecolor="none", alpha=0.12))
    for i, color in enumerate([COLORS["blue"], COLORS["cyan"], COLORS["green"], COLORS["orange"], COLORS["red"]]):
        ax.add_patch(Rectangle((8.25, 20.0 + i * 1.08), 0.65, 0.95, facecolor=color, edgecolor="none", alpha=0.74))
    text(ax, 9.55, 25.6, "DIC strain", size=5.1, color=COLORS["muted"], ha="left")
    text(ax, 12.0, 38.9, "sensor mesh", size=4.9, color=COLORS["blue"], ha="left")
    arrow(ax, log, (5.8, 29.1), (2.5, 29.1), color=COLORS["blue"], lw=1.2, role="force", label="cyclic load left")
    arrow(ax, log, (39.4, 29.1), (42.5, 29.1), color=COLORS["blue"], lw=1.2, role="force", label="cyclic load right")
    text(ax, 22.5, 42.8, "instrumented CT / digital-twin anchor", size=8.2, weight="bold")


def draw_evidence(ax, log: DirectionLog, assets: dict[str, Path]) -> None:
    panel_label(ax, 42.2, 40.8, "b")
    ax.add_patch(mark_svg_layer(FancyBboxPatch((44, 28), 15.8, 11.2, boxstyle="round,pad=0.18,rounding_size=1.0", facecolor="#f3f4f6", edgecolor="#c6ccd3", lw=0.9), "multiscale_evidence_stack"))
    for i in range(10):
        ax.add_patch(Rectangle((44.3 + i * 1.45, 28.35), 0.62, 10.45, facecolor=multi_stop_gradient(["#FFFFFF", "#DCE8F2"], i / 9), edgecolor="none", alpha=0.22, zorder=0))
    sem = plt.imread(assets["sem"])
    mark_svg_layer(ax.imshow(sem, extent=(45.0, 58.8, 29.0, 37.6), zorder=1, alpha=0.95, aspect="auto"), "evidence_textures")
    ax.plot([53.8, 57.8], [29.7, 29.7], color="white", lw=2.0)
    text(ax, 55.8, 29.2, "20 um", size=4.8, color="white")
    for i, y in enumerate(np.linspace(30.6, 36.6, 6)):
        ax.plot([45.7, 58.0], [y, y + 0.35 * np.sin(i)], color="#FFFFFF", lw=0.55, alpha=0.32, zorder=2)
    text(ax, 51.9, 40.8, "texture evidence tile", size=6.8, weight="bold")
    ax.add_patch(mark_svg_layer(FancyBboxPatch((44, 10.5), 15.8, 11.5, boxstyle="round,pad=0.18,rounding_size=1.0", facecolor="#edf3f7", edgecolor="#c6ccd3", lw=0.9), "evidence_textures"))
    ct = plt.imread(assets["ct"])
    ax.imshow(ct, extent=(45.0, 58.8, 11.5, 20.0), zorder=1, alpha=0.95, aspect="auto")
    for x in np.linspace(45.6, 58.2, 7):
        ax.plot([x, x + 0.7], [19.1, 12.4], color="#FFFFFF", lw=0.42, alpha=0.20, zorder=2)
    ax.plot([54.2, 58.0], [12.1, 12.1], color="white", lw=2.0)
    text(ax, 56.1, 11.6, "1 mm", size=4.8, color="white")
    text(ax, 51.9, 23.5, "density / crack map", size=6.8, weight="bold")
    arrow(ax, log, (37.3, 34.6), (44.0, 34.6), color=COLORS["blue"], lw=1.7, role="feature_stream", label="sensor anchor to texture evidence", rad=0.00, layer="feature_streams")
    arrow(ax, log, (37.8, 22.0), (44.0, 16.8), color=COLORS["orange"], lw=1.55, role="feature_stream", label="sensor anchor to density evidence", rad=-0.03, layer="feature_streams")


def draw_experiment_traces(ax, log: DirectionLog) -> None:
    panel_label(ax, 6.2, 15.7, "c")
    text(ax, 24.0, 16.0, "experiment traces", size=6.9, weight="bold")
    ax.add_patch(mark_svg_layer(FancyBboxPatch((8.0, 7.2), 14.2, 7.0, boxstyle="round,pad=0.14,rounding_size=0.55", facecolor="#ffffff", edgecolor="#d5dbe3", lw=0.8), "experiment_traces"))
    ax.add_patch(FancyBboxPatch((24.2, 7.2), 14.2, 7.0, boxstyle="round,pad=0.14,rounding_size=0.55", facecolor="#ffffff", edgecolor="#d5dbe3", lw=0.8))
    # Cyclic load waveform.
    ax.plot([9.4, 20.8], [8.4, 8.4], color=COLORS["ink"], lw=0.55)
    ax.plot([9.4, 9.4], [8.0, 13.2], color=COLORS["ink"], lw=0.55)
    xs = np.linspace(9.5, 20.6, 180)
    ys = 10.7 + 1.75 * np.sin((xs - 9.5) * 2.2) * (0.95 - 0.025 * (xs - 9.5))
    ax.plot(xs, ys, color=COLORS["blue"], lw=1.15)
    ax.fill_between(xs, 10.7, ys, color=COLORS["cyan"], alpha=0.16, lw=0)
    text(ax, 15.0, 13.45, "cyclic load", size=5.8, color=COLORS["muted"])
    text(ax, 20.2, 7.8, "N", size=5.2, color=COLORS["muted"])
    # Crack growth trace with threshold.
    ax.plot([25.7, 37.0], [8.4, 8.4], color=COLORS["ink"], lw=0.55)
    ax.plot([25.7, 25.7], [8.0, 13.2], color=COLORS["ink"], lw=0.55)
    t = np.linspace(0, 1, 120)
    ax.plot(25.9 + 10.6 * t, 8.7 + 4.1 * t**2.2, color=COLORS["red"], lw=1.2)
    ax.plot([25.9, 36.8], [12.0, 12.0], color=COLORS["orange"], lw=0.7, ls="--")
    for tx in [0.18, 0.44, 0.72, 0.92]:
        ax.add_patch(Circle((25.9 + 10.6 * tx, 8.7 + 4.1 * tx**2.2), 0.28, facecolor="white", edgecolor=COLORS["red"], lw=0.8))
    text(ax, 31.5, 13.45, "crack length", size=5.8, color=COLORS["muted"])
    arrow(ax, log, (33.5, 18.5), (31.5, 14.2), color=COLORS["muted"], lw=0.8, role="callout", label="specimen to experiment traces", rad=0.08, alpha=0.75)


def draw_feature_interpretation(ax, log: DirectionLog) -> None:
    panel_label(ax, 61.9, 15.3, "d")
    text(ax, 73.0, 15.8, "feature interpretation", size=6.7, weight="bold")
    ax.add_patch(mark_svg_layer(FancyBboxPatch((61.6, 7.2), 10.6, 7.0, boxstyle="round,pad=0.14,rounding_size=0.55", facecolor="#ffffff", edgecolor="#d5dbe3", lw=0.8), "feature_interpretation"))
    ax.add_patch(FancyBboxPatch((72.9, 7.2), 12.3, 7.0, boxstyle="round,pad=0.14,rounding_size=0.55", facecolor="#ffffff", edgecolor="#d5dbe3", lw=0.8))
    # Feature matrix, based on the composite figure grammar learned from OA examples.
    matrix = np.array(
        [
            [0.25, 0.40, 0.70, 0.84, 0.62],
            [0.18, 0.52, 0.58, 0.76, 0.91],
            [0.42, 0.35, 0.64, 0.68, 0.80],
            [0.15, 0.30, 0.46, 0.72, 0.88],
        ]
    )
    for r in range(matrix.shape[0]):
        for c in range(matrix.shape[1]):
            v = matrix[r, c]
            color = mpl.colors.to_hex(plt.cm.viridis(v))
            ax.add_patch(Rectangle((62.9 + c * 1.50, 8.2 + (3 - r) * 0.92), 1.10, 0.65, facecolor=color, edgecolor="white", lw=0.45))
    text(ax, 66.8, 13.1, "feature matrix", size=5.6, color=COLORS["muted"])
    # SHAP-like importance bars.
    names = ["strain", "CT void", "striations", "Delta K", "path"]
    vals = [0.86, 0.72, 0.55, 0.48, 0.30]
    for i, (name, value) in enumerate(zip(names, vals)):
        y = 12.55 - i * 0.92
        ax.add_patch(Rectangle((78.2, y - 0.32), 5.0 * value, 0.52, facecolor=[COLORS["blue"], COLORS["cyan"], COLORS["orange"], COLORS["purple"], COLORS["green"]][i], edgecolor="none", alpha=0.85))
        text(ax, 73.8, y - 0.04, name, size=4.7, color=COLORS["muted"], ha="left")
    text(ax, 79.5, 13.25, "importance", size=5.2, color=COLORS["muted"])
    arrow(ax, log, (59.8, 18.6), (65.7, 14.1), color=COLORS["orange"], lw=1.25, role="feature_stream", label="evidence tile to feature matrix", rad=-0.03, alpha=0.88, layer="feature_streams")
    arrow(ax, log, (70.9, 10.8), (73.2, 10.8), color=COLORS["purple"], lw=1.15, role="feature_stream", label="feature matrix to importance bars", alpha=0.88, layer="feature_streams")
    arrow(ax, log, (82.8, 14.1), (76.2, 18.2), color=COLORS["muted"], lw=0.7, role="callout", label="feature interpretation to model", rad=0.09, alpha=0.45)


def draw_model(ax, log: DirectionLog) -> None:
    panel_label(ax, 63.8, 40.6, "e")
    for s, e, color, rad in [
        ((59.5, 34.2), (66.8, 31.6), COLORS["blue"], -0.05),
        ((59.5, 16.8), (66.8, 23.1), COLORS["orange"], 0.07),
        ((38.0, 29.1), (66.8, 27.1), COLORS["purple"], 0.02),
    ]:
        arrow(ax, log, s, e, color=color, lw=1.35, role="feature_stream", label="evidence to model link", rad=rad, alpha=0.92, layer="feature_streams")
    for px, py, color in [
        (61.5, 33.3, COLORS["blue"]), (63.2, 32.7, COLORS["cyan"]), (65.0, 32.0, COLORS["blue"]),
        (61.5, 18.8, COLORS["orange"]), (63.4, 20.2, COLORS["green"]), (65.1, 21.6, COLORS["orange"]),
        (49.5, 28.9, COLORS["purple"]), (54.8, 28.5, COLORS["purple"]), (60.2, 28.0, COLORS["purple"]),
    ]:
        ax.add_patch(Polygon([(px, py + 0.35), (px + 0.35, py), (px, py - 0.35), (px - 0.35, py)], closed=True, facecolor=color, edgecolor="white", lw=0.35, alpha=0.9))
    ax.add_patch(mark_svg_layer(FancyBboxPatch((66, 17), 18.5, 23.5, boxstyle="round,pad=0.25,rounding_size=1.5", facecolor="#ffffff", edgecolor="#e3e7ed", lw=0.7, alpha=0.9), "model_reasoning"))
    xs = [69, 75, 81]
    layers = [[21, 26, 31, 36], [23, 29, 35], [25.5, 32.5]]
    for li in range(len(xs) - 1):
        for y0 in layers[li]:
            for y1 in layers[li + 1]:
                ax.plot([xs[li], xs[li + 1]], [y0, y1], color="#c9ced6", lw=0.45, zorder=1)
    for x, layer in zip(xs, layers):
        for y in layer:
            ax.add_patch(Circle((x, y), 1.2, facecolor="white", edgecolor=COLORS["purple"], lw=1.0, zorder=2))
            ax.add_patch(Circle((x, y), 2.2, facecolor=COLORS["purple"], edgecolor="none", alpha=0.08, zorder=1))
    text(ax, 75, 42.0, "physics-informed ML", size=8.4, weight="bold")
    for x, y, label in [(65.1, 37.0, r"$\Delta K$"), (83.8, 37.2, r"$da/dN$"), (65.3, 18.2, r"$\epsilon_{xx}$"), (83.2, 18.8, r"$N_f$")]:
        text(ax, x, y, label, size=8.2, color=COLORS["muted"])
    arrow(ax, log, (84.4, 28.8), (88.5, 28.8), color=COLORS["muted"], lw=1.2, role="prediction", label="model to predicted life")


def draw_prediction(ax) -> None:
    panel_label(ax, 87.0, 40.6, "f")
    ax.add_patch(mark_svg_layer(FancyBboxPatch((88.6, 16), 9.6, 23.2, boxstyle="round,pad=0.24,rounding_size=0.9", facecolor="white", edgecolor="#c6ccd3", lw=0.9), "prediction"))
    text(ax, 93.4, 41.4, "fatigue life", size=8.0, weight="bold")
    x = np.linspace(0, 1, 120)
    y = 33.5 - 11.8 * np.log10(1 + 7 * x)
    xp = 90.2 + 6.5 * x
    ax.fill_between(xp, y - 2.0, y + 2.0, color="#b8d8ef", lw=0, alpha=0.6)
    ax.plot(xp, y, color=COLORS["blue"], lw=1.5)
    points_x = np.array([90.7, 91.4, 92.3, 93.5, 94.8, 96.0])
    points_y = np.interp(points_x, xp, y) + np.array([1.1, -0.4, 0.6, -0.5, 0.3, -0.8])
    ax.scatter(points_x, points_y, s=11, facecolor="white", edgecolor=COLORS["blue"], lw=0.8, zorder=4)
    ax.plot([90.2, 96.9], [22.0, 22.0], color=COLORS["red"], lw=0.8, ls="--")
    ax.plot([90.2, 90.2], [20.0, 35.6], color=COLORS["ink"], lw=0.65)
    ax.plot([90.2, 96.9], [20.0, 20.0], color=COLORS["ink"], lw=0.65)
    text(ax, 93.5, 14.1, "cycles", size=6.0, color=COLORS["muted"])
    # Small fractured edge, vector only.
    fracture = [(88.9, 10.0), (90.5, 11.0), (91.6, 9.8), (93.1, 10.8), (94.0, 9.7), (95.8, 11.2)]
    ax.plot([p[0] for p in fracture], [p[1] for p in fracture], color=COLORS["red"], lw=1.2)
    text(ax, 92.5, 8.3, "fracture outcome", size=6.2, color=COLORS["muted"])


def draw_matplotlib(outdir: Path, assets: dict[str, Path], log: DirectionLog) -> None:
    setup_style()
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 48)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 48, facecolor="white", edgecolor="none", zorder=-20))
    text(ax, 50, 45.3, "Connected evidence graph drives predictive intelligence", size=8.7, weight="bold")
    draw_parallel_evidence_bands(ax)
    draw_specimen(ax, log)
    draw_evidence(ax, log, assets)
    draw_experiment_traces(ax, log)
    draw_feature_interpretation(ax, log)
    draw_model(ax, log)
    draw_technology_link_mesh(ax, log)
    draw_prediction(ax)
    for suffix in ["png", "svg", "pdf"]:
        fig.savefig(outdir / f"{FIGURE_NAME}.{suffix}")
    plt.close(fig)


def add_local_pptx_deps() -> None:
    candidates = [
        Path.cwd() / ".local_py_deps",
        Path.cwd().parent / ".local_py_deps",
        SCRIPT_DIR / ".local_py_deps",
    ]
    for candidate in candidates:
        if candidate.exists():
            sys.path.insert(0, str(candidate))


def _has_python_pptx() -> bool:
    return importlib.util.find_spec("pptx") is not None


def _install_python_pptx(target: Path) -> tuple[bool, str]:
    command = [
        sys.executable,
        "-m",
        "pip",
        "install",
        "python-pptx",
        "--disable-pip-version-check",
        "--no-input",
        "--target",
        str(target),
    ]
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if result.returncode != 0:
        detail = (result.stdout or "") + (result.stderr or "")
        return False, detail.strip() or "python-pptx install returned non-zero exit code."
    return True, ""


def ensure_python_pptx_dependency() -> tuple[bool, str]:
    add_local_pptx_deps()
    if _has_python_pptx():
        return True, "python-pptx already available"
    target = WORKSPACE_DEPS
    try:
        target.mkdir(parents=True, exist_ok=True)
    except Exception as exc:
        return False, f"Unable to create local dependency directory: {exc}"
    ok, detail = _install_python_pptx(target)
    if not ok:
        return False, detail
    add_local_pptx_deps()
    if _has_python_pptx():
        return True, "python-pptx installed into .local_py_deps"
    return False, "python-pptx installation completed but module remains unavailable."


def draw_pptx_with_com_fallback(outdir: Path, assets: dict[str, Path]) -> bool:
    png_path = outdir / f"{FIGURE_NAME}.png"
    if not png_path.exists():
        return False
    if not (assets["sem"].exists() and assets["ct"].exists()):
        return False

    try:
        import win32com.client as win32  # type: ignore
    except Exception:
        return False

    slide_width = 13.333 * 72
    slide_height = 7.5 * 72
    pptx_path = outdir / f"{FIGURE_NAME}.pptx"
    app = None
    presentation = None

    def _pt(v: float) -> float:
        return float(v) * 72

    try:
        app = win32.Dispatch("PowerPoint.Application")
        app.Visible = False
        presentation = app.Presentations.Add()
        slide = presentation.Slides.Add(1, 12)
        slide.Shapes.AddPicture(str(png_path.resolve()), False, True, 0, 0, slide_width, slide_height)

        # Minimal editable scaffold with semantic layer names, so users can continue edits in PPT.
        for role, left, top, width, height, label in [
            ("engineering_structure", 0.82, 1.20, 4.20, 2.55, "engineering structure"),
            ("parallel_evidence_bands", 5.20, 7.55, 46.0, 2.85, "parallel evidence bands"),
            ("dic_field", 0.80, 1.55, 4.35, 2.55, "DIC field"),
            ("multiscale_evidence_stack", 5.20, 1.20, 2.14, 2.82, "multiscale evidence stack"),
            ("evidence_textures", 5.20, 1.20, 2.14, 2.82, "evidence textures"),
            ("experiment_traces", 0.90, 5.34, 1.92, 1.20, "experiment traces"),
            ("feature_streams", 7.30, 1.50, 4.30, 1.55, "feature streams"),
            ("feature_interpretation", 7.00, 5.34, 2.35, 1.20, "feature interpretation"),
            ("model_reasoning", 8.00, 1.40, 2.55, 3.18, "model reasoning"),
            ("prediction", 11.08, 1.45, 1.82, 2.92, "prediction"),
        ]:
            shape = slide.Shapes.AddShape(1, _pt(left), _pt(top), _pt(width), _pt(height))
            shape.Name = f"ppt-layer-{role}"
            tf = shape.TextFrame.TextRange
            tf.Text = label
            tf.Font.Size = 10
            tf.Font.Bold = True

        preview_text = (
            "Connected evidence graph drives predictive intelligence"
            "\nEditable layer boxes are inserted for a direct PPT editing handoff."
            "\nUse this file for local edits and refinements in PowerPoint."
        )
        note = slide.Shapes.AddTextbox(1, _pt(0.20), _pt(0.20), _pt(6.60), _pt(0.95))
        note.TextFrame.TextRange.Text = preview_text
        note.Name = "ppt-layer-editing-note"

        # Keep editable texture sub-asset references in place for manual swap-in.
        for picture, left, top, width, height in [
            (str(assets["sem"].resolve()), 5.20, 1.25, 2.04, 1.25),
            (str(assets["ct"].resolve()), 5.20, 3.05, 2.04, 1.30),
        ]:
            tex = slide.Shapes.AddPicture(picture, False, True, _pt(left), _pt(top), _pt(width), _pt(height))
            tex.Name = "ppt-layer-evidence_textures"

        presentation.SaveAs(str(pptx_path), 24)
        return True
    except Exception:
        return False
    finally:
        if presentation is not None:
            presentation.Close()
        if app is not None:
            app.Quit()


def ppt_rgb(hex_color: str):
    from pptx.dml.color import RGBColor

    return RGBColor(*hex_to_rgb_tuple(hex_color))


def ppt_shape(slide, shape_type, x, y, w, h, fill, line=None, lw=0.8, transparency=0):
    from pptx.util import Inches, Pt

    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ppt_rgb(fill)
    shape.fill.transparency = transparency
    if line is None:
        line = fill
    shape.line.color.rgb = ppt_rgb(line)
    shape.line.width = Pt(lw)
    return shape


def ppt_text(slide, x, y, w, h, value, size=9, bold=False, color=COLORS["ink"], align="center"):
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = value
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = ppt_rgb(color)
    p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}.get(align, PP_ALIGN.CENTER)
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return box


def ppt_line(slide, x1, y1, x2, y2, color=COLORS["ink"], width=1.0):
    from pptx.enum.shapes import MSO_CONNECTOR
    from pptx.util import Inches, Pt

    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = ppt_rgb(color)
    line.line.width = Pt(width)
    return line


def ppt_arrow(slide, x1, y1, x2, y2, color=COLORS["ink"], width=1.0):
    from pptx.enum.shapes import MSO_SHAPE

    ppt_line(slide, x1, y1, x2, y2, color=color, width=width)
    angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
    head_size = 0.19 if width >= 1.0 else 0.15
    head = ppt_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE, x2 - head_size / 2, y2 - head_size / 2, head_size, head_size, color, color, lw=0.1)
    head.rotation = angle + 90


def ppt_link_node(slide, x, y, color, size=0.075):
    from pptx.enum.shapes import MSO_SHAPE

    ppt_shape(slide, MSO_SHAPE.OVAL, x - size / 2, y - size / 2, size, size, "FFFFFF", color, lw=0.6)


def ppt_parallel_evidence_bands(slide) -> None:
    from pptx.enum.shapes import MSO_SHAPE

    slide_w, slide_h = 13.333, 7.5
    for index, band in enumerate(PARALLEL_EVIDENCE_BANDS):
        x0, x1 = band["x_range"]
        y0, y1 = band["y_range"]
        px = slide_w * x0 / 100.0
        py = slide_h * (1.0 - y1 / 48.0)
        pw = slide_w * (x1 - x0) / 100.0
        ph = slide_h * (y1 - y0) / 48.0
        gradient_colors = band.get("gradient", [band["color"]])
        strip_count = 32
        for strip in range(strip_count):
            t = strip / max(1, strip_count - 1)
            strip_shape = ppt_shape(
                slide,
                MSO_SHAPE.RECTANGLE,
                px + pw * strip / strip_count,
                py,
                pw / strip_count + 0.01,
                ph,
                multi_stop_gradient(gradient_colors, t),
                multi_stop_gradient(gradient_colors, t),
                lw=0.1,
                transparency=20,
            )
            if index == 0 and strip == 0:
                mark_ppt_layer(strip_shape, "parallel_evidence_bands")
        band_shape = ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, px, py, pw, ph, band["color"], "D8DEE7", lw=0.35, transparency=100)
        if index == 0:
            mark_ppt_layer(band_shape, "parallel_evidence_bands")
        lane_count = 3 if index < 3 else 4
        for lane in range(lane_count):
            yy = py + (lane + 1) * ph / (lane_count + 1)
            ppt_line(slide, px + 0.18, yy, px + pw - 0.20, yy, "94A3B8", width=0.22)
            for tick_index, tick in enumerate(np.linspace(px + 0.72 + lane * 0.14, px + pw - 1.05, 12)):
                color = band.get("accent", [COLORS["blue"], COLORS["cyan"], COLORS["orange"], COLORS["purple"]][(lane + index) % 4])
                ppt_shape(
                    slide,
                    MSO_SHAPE.RECTANGLE,
                    float(tick),
                    yy - 0.014,
                    0.28 + 0.04 * ((lane + index) % 3),
                    0.028,
                    color,
                    color,
                    lw=0.1,
                    transparency=60,
                )
                if tick_index % 3 == 1:
                    ppt_link_node(slide, float(tick) + 0.34, yy, color, size=0.05)

def draw_pptx(outdir: Path, assets: dict[str, Path]) -> None:
    add_local_pptx_deps()
    if not _has_python_pptx():
        installed, detail = ensure_python_pptx_dependency()
        if not installed:
            if draw_pptx_with_com_fallback(outdir, assets):
                return
            raise RuntimeError(
                f"Unable to create editable PPTX via python-pptx and no PowerPoint COM fallback was possible. {detail}"
            )
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    ppt_shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, "FFFFFF", "FFFFFF")
    ppt_parallel_evidence_bands(slide)
    ppt_text(slide, 0.2, 0.28, 12.9, 0.35, "Connected evidence graph drives predictive intelligence", size=17, bold=True)
    for x, y, label in [(0.42, 0.92, "a"), (5.00, 0.92, "b"), (0.78, 5.08, "c"), (7.05, 5.08, "d"), (7.63, 0.92, "e"), (10.88, 0.92, "f")]:
        ppt_text(slide, x, y, 0.22, 0.18, label, size=8, bold=True)

    # Engineering structure layer: native editable shapes.
    ppt_text(slide, 1.0, 0.90, 4.0, 0.25, "instrumented CT specimen / digital-twin anchor", size=10, bold=True)
    mark_ppt_layer(ppt_shape(slide, MSO_SHAPE.RECTANGLE, 0.72, 1.55, 4.22, 2.35, COLORS["steel"], COLORS["steel_dark"], lw=1.2), "engineering_structure")
    ppt_shape(slide, MSO_SHAPE.RECTANGLE, 0.88, 2.52, 3.70, 0.30, COLORS["steel_light"], COLORS["steel_light"], transparency=0)
    for x, alpha in [(0.95, 72), (1.35, 80), (1.75, 84)]:
        strip = ppt_shape(slide, MSO_SHAPE.PARALLELOGRAM, x, 1.55, 0.30, 2.35, "FFFFFF", "FFFFFF", transparency=alpha, lw=0.1)
        strip.rotation = 25
    notch = ppt_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE, 4.15, 2.24, 0.86, 0.86, "FFFFFF", "FFFFFF", lw=0.1)
    notch.rotation = 270
    ppt_line(slide, 4.94, 2.32, 4.18, 2.66, COLORS["steel_dark"], width=0.9)
    ppt_line(slide, 4.18, 2.66, 4.94, 3.00, COLORS["steel_dark"], width=0.9)
    for cx, cy, r in [(1.60, 2.66, 0.42), (3.50, 2.66, 0.39)]:
        ppt_shape(slide, MSO_SHAPE.OVAL, cx - r, cy - r, 2 * r, 2 * r, "FFFFFF", COLORS["steel_dark"], lw=1.0)
        ppt_shape(slide, MSO_SHAPE.OVAL, cx - 0.09, cy - 0.09, 0.18, 0.18, "D6DDE3", COLORS["steel_dark"], lw=0.4)
    rng = np.random.default_rng(13)
    for _ in range(60):
        px = rng.uniform(0.90, 4.65)
        py = rng.uniform(1.85, 3.60)
        if (px - 1.60) ** 2 + (py - 2.66) ** 2 < 0.20 or (px - 3.50) ** 2 + (py - 2.66) ** 2 < 0.16:
            continue
        r = rng.uniform(0.008, 0.019)
        ppt_shape(slide, MSO_SHAPE.OVAL, px, py, r, r, "111827", "111827", transparency=20)
    sensor_nodes = [(1.10, 1.72), (1.95, 1.66), (2.74, 1.79), (3.70, 1.95), (1.30, 3.45), (2.62, 3.55), (4.05, 3.32)]
    for i, (px, py) in enumerate(sensor_nodes):
        color = [COLORS["blue"], COLORS["cyan"], COLORS["purple"], COLORS["orange"]][i % 4]
        ppt_link_node(slide, px, py, color, size=0.10)
        ppt_shape(slide, MSO_SHAPE.OVAL, px - 0.075, py - 0.075, 0.15, 0.15, color, color, transparency=88, lw=0.1)
    for a, b in zip(sensor_nodes[:-1], sensor_nodes[1:]):
        ppt_line(slide, a[0], a[1], b[0], b[1], "6B7280", width=0.28)
    for a, b in [((4.76, 2.62), (4.42, 2.78)), ((4.42, 2.78), (4.08, 2.66)), ((4.08, 2.66), (3.75, 2.76))]:
        ppt_line(slide, a[0], a[1], b[0], b[1], COLORS["red"], width=2.0)
    for x, y, w, h, color, trans in [
        (3.70, 2.35, 1.25, 0.55, COLORS["red"], 72),
        (3.46, 2.22, 1.75, 0.78, COLORS["orange"], 79),
        (3.05, 2.00, 2.40, 1.12, COLORS["blue"], 88),
        (2.82, 1.88, 2.82, 1.34, COLORS["cyan"], 91),
    ]:
        shape = ppt_shape(slide, MSO_SHAPE.OVAL, x, y, w, h, color, color, transparency=trans, lw=0.4)
        if color == COLORS["red"]:
            mark_ppt_layer(shape, "dic_field")
    for x, y, w, h, color in [
        (3.82, 2.45, 0.58, 0.23, COLORS["red"]),
        (3.72, 2.37, 0.78, 0.31, COLORS["orange"]),
        (3.58, 2.28, 1.05, 0.42, COLORS["blue"]),
        (3.42, 2.17, 1.35, 0.54, COLORS["cyan"]),
    ]:
        ppt_shape(slide, MSO_SHAPE.OVAL, x, y, w, h, color, color, transparency=100, lw=0.7)
    for i, color in enumerate([COLORS["blue"], COLORS["cyan"], COLORS["green"], COLORS["orange"], COLORS["red"]]):
        ppt_shape(slide, MSO_SHAPE.RECTANGLE, 0.92, 1.90 + i * 0.13, 0.11, 0.10, color, color, lw=0.1)
    ppt_text(slide, 0.82, 2.60, 0.56, 0.18, "strain", size=6, color=COLORS["muted"], align="left")
    ppt_arrow(slide, 0.68, 2.68, 0.20, 2.68, COLORS["blue"], width=1.2)
    ppt_arrow(slide, 4.95, 2.68, 5.38, 2.68, COLORS["blue"], width=1.2)
    ppt_text(slide, 1.15, 4.05, 3.8, 0.22, "editable DIC sensor mesh + strain field", size=8, color=COLORS["muted"])

    # Experiment trace layer: native mini charts rather than decorative boxes.
    ppt_text(slide, 2.05, 5.05, 1.55, 0.20, "experiment traces", size=8, bold=True)
    mark_ppt_layer(ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.90, 5.34, 1.92, 1.20, "FFFFFF", "D5DBE3", lw=0.6), "experiment_traces")
    ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 3.05, 5.34, 1.92, 1.20, "FFFFFF", "D5DBE3", lw=0.6)
    ppt_line(slide, 1.10, 6.30, 2.58, 6.30, COLORS["ink"], width=0.45)
    ppt_line(slide, 1.10, 6.30, 1.10, 5.55, COLORS["ink"], width=0.45)
    wave = []
    for i in range(32):
        t = i / 31
        wave.append((1.12 + 1.42 * t, 5.92 - 0.27 * math.sin(t * math.pi * 5.7) * (0.98 - 0.25 * t)))
    for a, b in zip(wave[:-1], wave[1:]):
        ppt_line(slide, a[0], a[1], b[0], b[1], COLORS["blue"], width=0.9)
    ppt_text(slide, 1.22, 5.43, 1.35, 0.15, "cyclic load", size=5.5, color=COLORS["muted"])
    ppt_line(slide, 3.25, 6.30, 4.70, 6.30, COLORS["ink"], width=0.45)
    ppt_line(slide, 3.25, 6.30, 3.25, 5.55, COLORS["ink"], width=0.45)
    growth = []
    for i in range(22):
        t = i / 21
        growth.append((3.28 + 1.34 * t, 6.22 - 0.62 * t**2.1))
    for a, b in zip(growth[:-1], growth[1:]):
        ppt_line(slide, a[0], a[1], b[0], b[1], COLORS["red"], width=0.9)
    ppt_line(slide, 3.28, 5.72, 4.72, 5.72, COLORS["orange"], width=0.55)
    for x, y in [growth[4], growth[9], growth[15], growth[20]]:
        ppt_shape(slide, MSO_SHAPE.OVAL, x - 0.025, y - 0.025, 0.05, 0.05, "FFFFFF", COLORS["red"], lw=0.55)
    ppt_text(slide, 3.38, 5.43, 1.35, 0.15, "crack length", size=5.5, color=COLORS["muted"])
    ppt_arrow(slide, 4.18, 4.02, 3.98, 5.35, COLORS["muted"], width=0.65)

    # Evidence texture layer: movable raster sub-assets only.
    ppt_text(slide, 5.45, 0.95, 1.85, 0.22, "SEM texture evidence", size=8, bold=True)
    mark_ppt_layer(slide.shapes.add_picture(str(assets["sem"]), Inches(5.20), Inches(1.25), width=Inches(2.04), height=Inches(1.25)), "evidence_textures")
    mark_ppt_layer(ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 5.15, 1.20, 2.14, 1.35, "FFFFFF", "C7CED6", transparency=100, lw=0.8), "multiscale_evidence_stack")
    ppt_line(slide, 6.50, 2.34, 7.05, 2.34, "FFFFFF", width=2.0)
    ppt_text(slide, 6.42, 2.36, 0.75, 0.16, "20 um", size=5, color="FFFFFF")
    ppt_text(slide, 5.48, 4.18, 1.75, 0.22, "micro-CT density / crack map", size=8, bold=True)
    mark_ppt_layer(slide.shapes.add_picture(str(assets["ct"]), Inches(5.20), Inches(3.05), width=Inches(2.04), height=Inches(1.30)), "evidence_textures")
    ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 5.15, 3.00, 2.14, 1.40, "FFFFFF", "C7CED6", transparency=100, lw=0.8)
    ppt_line(slide, 6.52, 4.20, 7.05, 4.20, "FFFFFF", width=2.0)
    ppt_text(slide, 6.48, 4.22, 0.70, 0.16, "1 mm", size=5, color="FFFFFF")

    # Directed feature streams.
    for s, e, color in [
        ((4.72, 2.55), (5.14, 1.86), COLORS["blue"]),
        ((4.72, 2.76), (5.14, 3.65), COLORS["orange"]),
        ((7.30, 1.80), (8.05, 2.65), COLORS["blue"]),
        ((7.30, 3.70), (8.05, 3.15), COLORS["orange"]),
        ((4.78, 2.68), (8.05, 2.95), COLORS["purple"]),
    ]:
        ppt_arrow(slide, s[0], s[1], e[0], e[1], color, width=1.45)
        ppt_link_node(slide, s[0] + (e[0] - s[0]) * 0.55, s[1] + (e[1] - s[1]) * 0.55, color, size=0.065)
    for a, b, c, color in [
        ((1.72, 1.50), (6.55, 1.02), (11.30, 1.46), COLORS["cyan"]),
        ((1.35, 4.15), (6.25, 4.62), (11.10, 4.12), COLORS["purple"]),
        ((2.30, 6.75), (7.00, 6.83), (12.10, 5.03), COLORS["blue"]),
    ]:
        ppt_line(slide, a[0], a[1], b[0], b[1], color, width=0.52)
        ppt_arrow(slide, b[0], b[1], c[0], c[1], color, width=1.0)
        for x, y in [a, b, c]:
            ppt_link_node(slide, x, y, color, size=0.075)
    for px, py, color in [
        (7.45, 1.95, COLORS["blue"]), (7.68, 2.18, COLORS["cyan"]), (7.88, 2.42, COLORS["blue"]),
        (7.45, 3.56, COLORS["orange"]), (7.70, 3.42, COLORS["green"]), (7.92, 3.26, COLORS["orange"]),
        (5.55, 2.72, COLORS["purple"]), (6.28, 2.78, COLORS["purple"]), (7.05, 2.86, COLORS["purple"]),
    ]:
        shape = ppt_shape(slide, MSO_SHAPE.DIAMOND, px - 0.045, py - 0.045, 0.09, 0.09, color, "FFFFFF", lw=0.25)
        if color == COLORS["blue"]:
            mark_ppt_layer(shape, "feature_streams")

    # Feature interpretation layer: editable heatmap and importance bars.
    ppt_text(slide, 7.30, 5.05, 2.38, 0.20, "feature interpretation", size=8, bold=True)
    mark_ppt_layer(ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 6.98, 5.34, 1.72, 1.20, "FFFFFF", "D5DBE3", lw=0.6), "feature_interpretation")
    matrix = [
        [0.25, 0.40, 0.70, 0.84, 0.62],
        [0.18, 0.52, 0.58, 0.76, 0.91],
        [0.42, 0.35, 0.64, 0.68, 0.80],
        [0.15, 0.30, 0.46, 0.72, 0.88],
    ]
    for r, row in enumerate(matrix):
        for c, value in enumerate(row):
            color = mpl.colors.to_hex(plt.cm.viridis(value)).lstrip("#")
            ppt_shape(slide, MSO_SHAPE.RECTANGLE, 7.17 + c * 0.23, 5.60 + r * 0.18, 0.19, 0.13, color, "FFFFFF", lw=0.2)
    ppt_text(slide, 7.21, 6.28, 1.25, 0.13, "feature matrix", size=5.0, color=COLORS["muted"])
    ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 8.78, 5.34, 2.05, 1.20, "FFFFFF", "D5DBE3", lw=0.6)
    for i, (label, value, color) in enumerate(
        [
            ("strain", 0.86, COLORS["blue"]),
            ("CT void", 0.72, COLORS["cyan"]),
            ("striations", 0.55, COLORS["orange"]),
            ("Delta K", 0.48, COLORS["purple"]),
            ("path", 0.30, COLORS["green"]),
        ]
    ):
        y = 5.67 + i * 0.15
        ppt_text(slide, 8.90, y - 0.02, 0.62, 0.12, label, size=4.4, color=COLORS["muted"], align="left")
        ppt_shape(slide, MSO_SHAPE.RECTANGLE, 9.63, y, 0.82 * value, 0.08, color, color, lw=0.1)
    ppt_text(slide, 9.58, 5.44, 1.00, 0.13, "importance", size=5.0, color=COLORS["muted"])
    ppt_arrow(slide, 7.28, 4.34, 7.78, 5.34, COLORS["orange"], width=0.65)
    ppt_arrow(slide, 8.70, 5.94, 8.78, 5.94, COLORS["muted"], width=0.65)
    ppt_arrow(slide, 9.86, 5.34, 9.56, 4.58, COLORS["purple"], width=0.65)

    # Model reasoning layer.
    mark_ppt_layer(ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 8.00, 1.40, 2.55, 3.18, "FFFFFF", "E3E7ED", lw=0.5), "model_reasoning")
    ppt_text(slide, 8.10, 0.90, 2.40, 0.28, "physics-informed ML", size=10, bold=True)
    xs = [8.35, 9.05, 9.75]
    ys = [[2.0, 2.55, 3.10, 3.65], [2.25, 2.95, 3.55], [2.50, 3.30]]
    for li in range(2):
        for y0 in ys[li]:
            for y1 in ys[li + 1]:
                ppt_line(slide, xs[li], y0, xs[li + 1], y1, "C9CED6", 0.35)
    for x, layer in zip(xs, ys):
        for y in layer:
            ppt_shape(slide, MSO_SHAPE.OVAL, x - 0.095, y - 0.095, 0.19, 0.19, "FFFFFF", COLORS["purple"], lw=0.9)
            ppt_shape(slide, MSO_SHAPE.OVAL, x - 0.17, y - 0.17, 0.34, 0.34, COLORS["purple"], COLORS["purple"], transparency=88, lw=0.1)
    for x, y, label in [(7.65, 1.55, "Delta K"), (10.28, 1.55, "da/dN"), (7.66, 4.42, "eps_xx"), (10.25, 4.35, "Nf")]:
        ppt_text(slide, x, y, 0.70, 0.20, label, size=8, color=COLORS["muted"])
    ppt_arrow(slide, 10.58, 2.90, 11.02, 2.90, COLORS["muted"], width=1.1)

    # Prediction layer.
    mark_ppt_layer(ppt_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 11.08, 1.45, 1.82, 2.92, "FFFFFF", "C6CCD3", lw=0.8), "prediction")
    ppt_text(slide, 11.07, 1.04, 1.85, 0.25, "fatigue life", size=9, bold=True)
    ppt_line(slide, 11.34, 3.86, 12.55, 3.86, COLORS["ink"], width=0.6)
    ppt_line(slide, 11.34, 3.86, 11.34, 2.08, COLORS["ink"], width=0.6)
    curve = []
    for i in range(24):
        t = i / 23
        curve.append((11.36 + 1.05 * t, 2.25 + 1.18 * math.log10(1 + 7 * t) / math.log10(8)))
    for a, b in zip(curve[:-1], curve[1:]):
        ppt_line(slide, a[0], a[1], b[0], b[1], COLORS["blue"], width=1.4)
    for x, y in [curve[2], curve[6], curve[10], curve[15], curve[20]]:
        ppt_shape(slide, MSO_SHAPE.OVAL, x - 0.035, y - 0.035, 0.07, 0.07, "FFFFFF", COLORS["blue"], lw=0.7)
    ppt_line(slide, 11.36, 3.28, 12.62, 3.28, COLORS["red"], width=0.7)
    ppt_text(slide, 11.45, 4.48, 1.20, 0.20, "cycles", size=8, color=COLORS["muted"])
    for a, b in [((11.04, 4.90), (11.24, 5.02)), ((11.24, 5.02), (11.40, 4.88)), ((11.40, 4.88), (11.62, 5.04)), ((11.62, 5.04), (11.84, 4.90))]:
        ppt_line(slide, a[0], a[1], b[0], b[1], COLORS["red"], width=1.1)

    prs.save(outdir / f"{FIGURE_NAME}.pptx")


def write_prompt_plan(outdir: Path, prompt_file: Path | None) -> dict | None:
    prompt = prompt_file.read_text(encoding="utf-8") if prompt_file is not None else DEFAULT_PROMPT
    plan = plan_from_prompt(prompt)
    (outdir / "prompt_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    if not plan.get("summary", {}).get("ready_for_layered_generator"):
        warnings = "; ".join(plan.get("summary", {}).get("warnings", []))
        raise RuntimeError(f"Prompt plan is not ready for layered generator. Inspect prompt_plan.json. {warnings}".strip())
    return plan


def prompt_understanding_summary(plan: dict | None) -> dict | None:
    if not plan:
        return None
    summary = plan.get("summary", {})
    contract = plan.get("composition_contract", {})
    return {
        "plan_file": "prompt_plan.json",
        "ready_for_layered_generator": bool(summary.get("ready_for_layered_generator")),
        "role_count": int(summary.get("role_count") or 0),
        "layer_count": int(summary.get("layer_count") or 0),
        "imagegen_subasset_count": int(summary.get("imagegen_subasset_count") or 0),
        "composition_layout": contract.get("composition_layout"),
        "imagegen_scope": contract.get("imagegen_scope"),
        "editability_target": contract.get("editability_target"),
        "journal_style_direction": contract.get("journal_style_direction"),
        "ppt_layout_policy": contract.get("ppt_layout_policy"),
    }


def write_manifests(
    outdir: Path,
    assets: dict[str, Path],
    texture_status: dict,
    log: DirectionLog,
    prompt_plan: dict | None = None,
) -> None:
    layer_manifest = {
        "mode": "layered-editable",
        "whole_canvas_imagegen": False,
        "user_style_contract": {
            "background": "clean-white-or-pale",
            "editability_target": "pptx-svg-layered-editable",
            "raster_policy": "movable-texture-subassets-only",
            "imagegen_scope": "texture-subassets-only",
            "visual_strategy": "composite-evidence-not-flowchart",
            "composition_layout": "filled-horizontal-parallel-bands",
            "band_segment_coverage": "distributed-across-width",
            "material_focus": "metal-fatigue-first",
            "visual_priority": "advanced-technology-linkage",
            "domain_anchor_policy": "do-not-force-metal-when-tech-linkage-better-serves-the-figure",
            "linkage_aesthetic": "directed-editable-data-links-with-tonal-gradients",
            "ppt_native_structure": True,
            "avoid_decorative_background": True,
            "avoid_whole_canvas_bitmap": True,
            "avoid_top_bottom_scatter": True,
        },
        "parallel_evidence_bands": PARALLEL_EVIDENCE_BANDS,
        "dominant_metal_anchor": {
            "role": "ct_specimen_under_cyclic_loading",
            "label": "CT specimen under cyclic loading",
            "x_range": [6.0, 41.0],
            "y_range": [18.0, 41.0],
            "min_canvas_area_fraction": 0.12,
            "min_nonwhite_fraction": 0.32,
            "min_edge_density": 0.025,
        },
        "prompt_understanding": prompt_understanding_summary(prompt_plan),
        "texture_asset_provider": texture_status,
        "pptx_primary_editable": True,
        "style_basis": {
            "corpus_profile": "top-journal-composite-patterns",
            "nature_reference": "nature-portfolio-playbook",
            "nature_visual_direction": "broad-reader-claim-supported-by-evidence-chain",
            "nature_usage_policy": "reference editorial direction and evidence framing only; do not copy protected figure layouts",
            "principle": "dominant anchor plus local evidence stack, experiment traces, feature interpretation, model reasoning, and predictive output",
        },
        "ppt_self_correction": {
            "mode": "manual-layout-judgment",
            "policy": "self-correct-editable-ppt-structure-do-not-copy-nature-layout",
            "applied_corrections": [
                "claim_title_shortened",
                "feature_importance_spacing",
                "model_prediction_alignment",
                "second_texture_layer_named_for_ppt_selection",
                "technology_link_mesh_added",
                "gradient_evidence_bands_added",
                "stronger_directional_arrowheads",
            ],
            "review_focus": [
                "readable broad-claim title",
                "non-overlapping lower feature panels",
                "editable semantic layer names",
                "left-to-right evidence-to-prediction alignment",
                "advanced technology linkage without simple flowchart boxes",
            ],
        },
        "evidence_types": [
            "CT specimen geometry",
            "DIC speckle field",
            "crack-tip strain contours",
            "SEM striation texture",
            "micro-CT internal crack texture",
            "cyclic load waveform",
            "crack growth trace",
            "feature matrix",
            "feature importance bars",
            "fatigue-life uncertainty curve",
            "filled horizontal evidence bands",
            "high-tech directed link mesh",
            "tonal gradient evidence bands",
        ],
        "note": "PPTX uses native shapes/connectors/text for the scientific structure. Texture sub-assets are separate movable rasters. The revised visual priority is high-tech directed linkage; the domain anchor remains editable and can be swapped.",
        "layers": [
            {"name": "engineering_structure", "type": "vector", "editable": True, "movable": True},
            {"name": "parallel_evidence_bands", "type": "vector", "editable": True, "movable": True},
            {"name": "dic_field", "type": "vector", "editable": True, "movable": True},
            {"name": "multiscale_evidence_stack", "type": "mixed", "editable": True, "movable": True},
            {
                "name": "evidence_textures",
                "type": "raster-subassets-with-vectorized-companions",
                "editable": False,
                "movable": True,
                "files": [str(assets["sem"]), str(assets["ct"])],
                "svg_companions": texture_status.get("vectorized_svg", {}),
            },
            {"name": "experiment_traces", "type": "vector", "editable": True, "movable": True},
            {"name": "feature_streams", "type": "vector", "editable": True, "movable": True},
            {"name": "feature_interpretation", "type": "vector", "editable": True, "movable": True},
            {"name": "model_reasoning", "type": "vector", "editable": True, "movable": True},
            {"name": "prediction", "type": "vector", "editable": True, "movable": True},
        ],
    }
    (outdir / "layer_manifest.json").write_text(json.dumps(layer_manifest, indent=2), encoding="utf-8")
    direction_path = outdir / "directionality_manifest.json"
    direction_path.write_text(json.dumps(log.manifest, indent=2), encoding="utf-8")
    report = audit_manifest(log.manifest)
    (outdir / "directionality_audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    source_note = {
        "topic": "CT specimen fatigue fracture observed by DIC",
        "imagegen": "not used for whole canvas; at most used for separate movable SEM/CT texture sub-assets",
        "texture_provider": texture_status.get("provider_used"),
        "editable_priority": "PPTX first, SVG/PDF/PNG as companion exports",
        "nature_reference": "nature-portfolio-playbook",
        "ppt_layout_policy": "self-correct editable PPT structure; do not copy Nature layouts",
    }
    (outdir / "source_note.json").write_text(json.dumps(source_note, indent=2), encoding="utf-8")


def write_visual_audit(outdir: Path) -> None:
    if not callable(audit_schematic_image):
        return
    result = audit_schematic_image(outdir / f"{FIGURE_NAME}.png")
    report = {
        "generated_at": datetime_now_utc(),
        "summary": {
            "schematic_quality_score": result["schematic_quality_score"],
            "warning_count": len(result["warnings"]),
            "warnings": result["warnings"],
        },
        "figures": [result],
    }
    (outdir / "schematic_audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


def write_readiness_report(outdir: Path) -> dict:
    readiness = audit_readiness(outdir, user_confirmed=False)
    (outdir / "readiness_pending.json").write_text(json.dumps(readiness, indent=2, ensure_ascii=False), encoding="utf-8")
    return readiness


def datetime_now_utc() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat()


def write_bundle_audits(outdir: Path) -> None:
    quality_report = audit_bundle(outdir)
    (outdir / "quality_gate.json").write_text(json.dumps(quality_report, indent=2, ensure_ascii=False), encoding="utf-8")
    pptx_report = audit_pptx(outdir / f"{FIGURE_NAME}.pptx")
    (outdir / "pptx_editability_audit.json").write_text(json.dumps(pptx_report, indent=2, ensure_ascii=False), encoding="utf-8")
    build_board(outdir, outdir / "design_confirmation_board.png")
    build_zoom_sheet(outdir, outdir / "design_zoom_inspection_sheet.png")
    write_matrix(outdir, outdir / "visual_acceptance_revision_matrix.md")
    write_layer_matrix(outdir, outdir / "semantic_layer_matrix.json", outdir / "semantic_layer_matrix.md")
    write_storyboard(outdir, outdir / "narrative_storyboard.json", outdir / "narrative_storyboard.md")
    write_design_review_gate(outdir, outdir / "design_review_gate.json", outdir / "design_review_gate.md")
    write_ppt_self_correction_report(
        outdir,
        out_json=outdir / "ppt_self_correction_report.json",
        out_md=outdir / "ppt_self_correction_report.md",
    )
    write_visual_self_critique(outdir, out_json=outdir / "visual_self_critique.json", out_md=outdir / "visual_self_critique.md")
    write_readiness_report(outdir)
    write_ppt_self_correction_report(
        outdir,
        out_json=outdir / "ppt_self_correction_report.json",
        out_md=outdir / "ppt_self_correction_report.md",
    )
    confirmation = machine_summary(outdir)
    (outdir / "confirmation_evidence.json").write_text(json.dumps(confirmation, indent=2, ensure_ascii=False), encoding="utf-8")
    write_confirmation_markdown(confirmation, outdir / "confirmation_packet.md")
    seed = build_seed(outdir)
    (outdir / "style_seed_candidate.json").write_text(json.dumps(seed, indent=2, ensure_ascii=False), encoding="utf-8")
    manifest = build_manifest(outdir)
    (outdir / "artifact_hash_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    plan = build_plan(outdir)
    (outdir / "style_contract_promotion_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    write_promotion_markdown(plan, outdir / "style_contract_promotion_plan.md")
    apply_contract(outdir, SCRIPT_DIR.parent / "references" / "user-style-contract-metal-fatigue.md", SCRIPT_DIR.parent / "SKILL.md", outdir / "style_contract_application_report.json")
    goal = audit_goal_completion(outdir)
    (outdir / "goal_completion_audit.json").write_text(json.dumps(goal, indent=2, ensure_ascii=False), encoding="utf-8")
    plan = build_plan(outdir)
    (outdir / "style_contract_promotion_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    write_promotion_markdown(plan, outdir / "style_contract_promotion_plan.md")
    goal = audit_goal_completion(outdir)
    (outdir / "goal_completion_audit.json").write_text(json.dumps(goal, indent=2, ensure_ascii=False), encoding="utf-8")
    write_visual_self_critique(outdir, out_json=outdir / "visual_self_critique.json", out_md=outdir / "visual_self_critique.md")
    write_objective_completion_matrix(
        outdir,
        out_json=outdir / "objective_completion_matrix.json",
        out_md=outdir / "objective_completion_matrix.md",
    )
    write_preacceptance_safety_audit(
        outdir,
        out_json=outdir / "preacceptance_safety_audit.json",
        out_md=outdir / "preacceptance_safety_audit.md",
    )
    write_matrix(outdir, outdir / "visual_acceptance_revision_matrix.md")
    confirmation = machine_summary(outdir)
    (outdir / "confirmation_evidence.json").write_text(json.dumps(confirmation, indent=2, ensure_ascii=False), encoding="utf-8")
    write_confirmation_markdown(confirmation, outdir / "confirmation_packet.md")
    write_design_decision_sheet(outdir, outdir / "design_decision_sheet.md")
    write_design_decision_sheet_image(outdir, outdir / "design_decision_sheet.png")
    write_review_index(outdir, outdir / "review_index.html")
    write_confirmation_handoff_audit(
        outdir,
        out_json=outdir / "confirmation_handoff_audit.json",
        out_md=outdir / "confirmation_handoff_audit.md",
    )
    write_objective_completion_matrix(
        outdir,
        out_json=outdir / "objective_completion_matrix.json",
        out_md=outdir / "objective_completion_matrix.md",
    )
    write_preacceptance_safety_audit(
        outdir,
        out_json=outdir / "preacceptance_safety_audit.json",
        out_md=outdir / "preacceptance_safety_audit.md",
    )
    write_matrix(outdir, outdir / "visual_acceptance_revision_matrix.md")
    confirmation = machine_summary(outdir)
    (outdir / "confirmation_evidence.json").write_text(json.dumps(confirmation, indent=2, ensure_ascii=False), encoding="utf-8")
    write_confirmation_markdown(confirmation, outdir / "confirmation_packet.md")
    write_design_decision_sheet(outdir, outdir / "design_decision_sheet.md")
    write_design_decision_sheet_image(outdir, outdir / "design_decision_sheet.png")
    write_review_index(outdir, outdir / "review_index.html")
    write_confirmation_handoff_audit(
        outdir,
        out_json=outdir / "confirmation_handoff_audit.json",
        out_md=outdir / "confirmation_handoff_audit.md",
    )
    # The confirmation handoff audit is itself a readiness requirement. After
    # the handoff exists, refresh readiness and the reports that summarize it.
    write_readiness_report(outdir)
    confirmation = machine_summary(outdir)
    (outdir / "confirmation_evidence.json").write_text(json.dumps(confirmation, indent=2, ensure_ascii=False), encoding="utf-8")
    write_confirmation_markdown(confirmation, outdir / "confirmation_packet.md")
    seed = build_seed(outdir)
    (outdir / "style_seed_candidate.json").write_text(json.dumps(seed, indent=2, ensure_ascii=False), encoding="utf-8")
    manifest = build_manifest(outdir)
    (outdir / "artifact_hash_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    plan = build_plan(outdir)
    (outdir / "style_contract_promotion_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    write_promotion_markdown(plan, outdir / "style_contract_promotion_plan.md")
    apply_contract(outdir, SCRIPT_DIR.parent / "references" / "user-style-contract-metal-fatigue.md", SCRIPT_DIR.parent / "SKILL.md", outdir / "style_contract_application_report.json")
    goal = audit_goal_completion(outdir)
    (outdir / "goal_completion_audit.json").write_text(json.dumps(goal, indent=2, ensure_ascii=False), encoding="utf-8")
    plan = build_plan(outdir)
    (outdir / "style_contract_promotion_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    write_promotion_markdown(plan, outdir / "style_contract_promotion_plan.md")
    goal = audit_goal_completion(outdir)
    (outdir / "goal_completion_audit.json").write_text(json.dumps(goal, indent=2, ensure_ascii=False), encoding="utf-8")
    write_visual_self_critique(outdir, out_json=outdir / "visual_self_critique.json", out_md=outdir / "visual_self_critique.md")
    write_objective_completion_matrix(
        outdir,
        out_json=outdir / "objective_completion_matrix.json",
        out_md=outdir / "objective_completion_matrix.md",
    )
    write_preacceptance_safety_audit(
        outdir,
        out_json=outdir / "preacceptance_safety_audit.json",
        out_md=outdir / "preacceptance_safety_audit.md",
    )
    write_matrix(outdir, outdir / "visual_acceptance_revision_matrix.md")
    confirmation = machine_summary(outdir)
    (outdir / "confirmation_evidence.json").write_text(json.dumps(confirmation, indent=2, ensure_ascii=False), encoding="utf-8")
    write_confirmation_markdown(confirmation, outdir / "confirmation_packet.md")
    write_design_decision_sheet(outdir, outdir / "design_decision_sheet.md")
    write_design_decision_sheet_image(outdir, outdir / "design_decision_sheet.png")
    write_review_index(outdir, outdir / "review_index.html")
    write_confirmation_handoff_audit(
        outdir,
        out_json=outdir / "confirmation_handoff_audit.json",
        out_md=outdir / "confirmation_handoff_audit.md",
    )
    goal = audit_goal_completion(outdir)
    (outdir / "goal_completion_audit.json").write_text(json.dumps(goal, indent=2, ensure_ascii=False), encoding="utf-8")
    write_objective_completion_matrix(
        outdir,
        out_json=outdir / "objective_completion_matrix.json",
        out_md=outdir / "objective_completion_matrix.md",
    )
    write_completion_evidence_audit(
        outdir,
        out_json=outdir / "completion_evidence_audit.json",
        out_md=outdir / "completion_evidence_audit.md",
    )
    write_confirmation_handoff_audit(
        outdir,
        out_json=outdir / "confirmation_handoff_audit.json",
        out_md=outdir / "confirmation_handoff_audit.md",
    )
    # Finalize non-self-referential identity after all visual handoff images
    # have been written. The design decision sheet image is decision-bound,
    # while the markdown sheet can safely reflect the resulting hash table.
    manifest = build_manifest(outdir)
    (outdir / "artifact_hash_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    plan = build_plan(outdir)
    (outdir / "style_contract_promotion_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    write_promotion_markdown(plan, outdir / "style_contract_promotion_plan.md")
    write_design_decision_sheet(outdir, outdir / "design_decision_sheet.md")
    write_review_index(outdir, outdir / "review_index.html")
    review_index_report = audit_review_index(outdir)
    (outdir / "review_index_audit.json").write_text(json.dumps(review_index_report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_dry_run_audit(
        outdir,
        out_json=outdir / "post_acceptance_dry_run_audit.json",
        out_md=outdir / "post_acceptance_dry_run_audit.md",
    )
    confirmation = machine_summary(outdir)
    (outdir / "confirmation_evidence.json").write_text(json.dumps(confirmation, indent=2, ensure_ascii=False), encoding="utf-8")
    write_confirmation_markdown(confirmation, outdir / "confirmation_packet.md")
    write_design_decision_sheet(outdir, outdir / "design_decision_sheet.md")
    write_design_decision_sheet_image(outdir, outdir / "design_decision_sheet.png")
    write_review_index(outdir, outdir / "review_index.html")
    review_index_report = audit_review_index(outdir)
    (outdir / "review_index_audit.json").write_text(json.dumps(review_index_report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_review_index(outdir, outdir / "review_index.html")
    review_index_report = audit_review_index(outdir)
    (outdir / "review_index_audit.json").write_text(json.dumps(review_index_report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_design_review_gate(outdir, outdir / "design_review_gate.json", outdir / "design_review_gate.md")
    write_readiness_report(outdir)
    write_objective_completion_matrix(
        outdir,
        out_json=outdir / "objective_completion_matrix.json",
        out_md=outdir / "objective_completion_matrix.md",
    )
    write_preacceptance_safety_audit(
        outdir,
        out_json=outdir / "preacceptance_safety_audit.json",
        out_md=outdir / "preacceptance_safety_audit.md",
    )
    write_confirmation_handoff_audit(
        outdir,
        out_json=outdir / "confirmation_handoff_audit.json",
        out_md=outdir / "confirmation_handoff_audit.md",
    )
    goal = audit_goal_completion(outdir)
    (outdir / "goal_completion_audit.json").write_text(json.dumps(goal, indent=2, ensure_ascii=False), encoding="utf-8")
    write_objective_completion_matrix(
        outdir,
        out_json=outdir / "objective_completion_matrix.json",
        out_md=outdir / "objective_completion_matrix.md",
    )
    write_completion_evidence_audit(
        outdir,
        out_json=outdir / "completion_evidence_audit.json",
        out_md=outdir / "completion_evidence_audit.md",
    )
    write_confirmation_handoff_audit(
        outdir,
        out_json=outdir / "confirmation_handoff_audit.json",
        out_md=outdir / "confirmation_handoff_audit.md",
    )


def build(
    outdir: Path,
    asset_provider: str = "auto",
    imagegen_cli: Path | None = None,
    audit_bundle_outputs: bool = False,
    prompt_file: Path | None = None,
) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    prompt_plan = write_prompt_plan(outdir, prompt_file)
    asset_dir = outdir / "texture_assets"
    assets, texture_status = generate_texture_assets(asset_dir, provider=asset_provider, imagegen_cli=imagegen_cli)
    log = DirectionLog()
    draw_matplotlib(outdir, assets, log)
    draw_pptx(outdir, assets)
    write_manifests(outdir, assets, texture_status, log, prompt_plan=prompt_plan)
    write_visual_audit(outdir)
    if audit_bundle_outputs:
        write_bundle_audits(outdir)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, default=Path("fatigue_intro_outputs"))
    parser.add_argument("--topic", choices=["ct-dic"], default="ct-dic")
    parser.add_argument("--asset-provider", choices=["auto", "procedural", "imagegen-cli"], default="auto")
    parser.add_argument("--imagegen-cli", type=Path)
    parser.add_argument("--prompt-file", type=Path, help="Optional complex prompt to convert into prompt_plan.json and embed in the bundle manifest.")
    parser.add_argument(
        "--audit-bundle",
        action="store_true",
        help="Also write quality_gate.json, pptx_editability_audit.json, design_confirmation_board.png, design_zoom_inspection_sheet.png, design_decision_sheet.png, visual_acceptance_revision_matrix.md, semantic_layer_matrix.md/json, narrative_storyboard.md/json, design_review_gate.md/json, visual_self_critique.md/json, ppt_self_correction_report.md/json, objective_completion_matrix.md/json, preacceptance_safety_audit.md/json, confirmation_handoff_audit.md/json, completion_evidence_audit.md/json, post_acceptance_dry_run_audit.md/json, readiness_pending.json, review_index.html, and review_index_audit.json.",
    )
    args = parser.parse_args()
    try:
        build(
            args.outdir,
            asset_provider=args.asset_provider,
            imagegen_cli=args.imagegen_cli,
            audit_bundle_outputs=args.audit_bundle,
            prompt_file=args.prompt_file,
        )
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"Wrote layered fatigue graphical abstract to {args.outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
