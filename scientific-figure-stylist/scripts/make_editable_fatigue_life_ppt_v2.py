#!/usr/bin/env python
"""Generate a PPT-first editable metal-fatigue life figure.

This script is intentionally simpler than the earlier dense graphical-abstract
prototype. The PPTX is the source of truth: scientific panels are native
PowerPoint shapes, editable text, line charts, connectors, and movable texture
sub-assets. Semantic layer names live in object metadata, not as visible layer
scaffolds on the slide.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_DEPS = SCRIPT_DIR.parent / ".local_py_deps"
FIGURE_NAME = "editable_metal_fatigue_life_v2"

COLORS = {
    "ink": "17202A",
    "muted": "667085",
    "line": "CCD5DF",
    "soft": "F6F8FA",
    "steel": "AEB8C2",
    "steel_dark": "44515E",
    "blue": "0072B2",
    "cyan": "56B4E9",
    "orange": "E69F00",
    "red": "D55E00",
    "green": "009E73",
    "violet": "6F4CC3",
    "gold": "C9961A",
}


def _ensure_python_pptx() -> None:
    if WORKSPACE_DEPS.exists():
        sys.path.insert(0, str(WORKSPACE_DEPS))
    if importlib.util.find_spec("pptx") is not None:
        return
    WORKSPACE_DEPS.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "python-pptx",
            "--disable-pip-version-check",
            "--no-input",
            "--target",
            str(WORKSPACE_DEPS),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout).strip())
    sys.path.insert(0, str(WORKSPACE_DEPS))


def _rgb(hex_color: str):
    from pptx.dml.color import RGBColor

    value = hex_color.strip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def _make_texture_assets(asset_dir: Path) -> dict[str, Path]:
    asset_dir.mkdir(parents=True, exist_ok=True)
    assets = {
        "metal": asset_dir / "brushed_metal_ct_specimen.png",
        "dic": asset_dir / "dic_strain_field.png",
        "sem": asset_dir / "sem_fracture_striations.png",
        "ct": asset_dir / "micro_ct_crack_slice.png",
    }
    _make_metal_texture(assets["metal"])
    _make_dic_texture(assets["dic"])
    _make_sem_texture(assets["sem"])
    _make_ct_texture(assets["ct"])
    return assets


def _make_metal_texture(path: Path) -> None:
    rng = np.random.default_rng(512)
    w, h = 1200, 700
    base = np.zeros((h, w, 3), dtype=np.uint8)
    x = np.linspace(0, 1, w)
    y = np.linspace(0, 1, h)[:, None]
    tone = 175 + 26 * x + 12 * np.sin(22 * x)[None, :] - 18 * y
    noise = rng.normal(0, 7, (h, w))
    for c, offset in enumerate([0, 2, 5]):
        base[:, :, c] = np.clip(tone + noise + offset, 105, 230)
    image = Image.fromarray(base).filter(ImageFilter.GaussianBlur(0.7))
    draw = ImageDraw.Draw(image, "RGBA")
    for yy in range(40, h - 40, 34):
        alpha = int(rng.integers(18, 38))
        draw.line([(40, yy), (w - 40, yy + rng.integers(-4, 4))], fill=(255, 255, 255, alpha), width=2)
    crack = [(720, 360), (790, 342), (848, 370), (925, 350), (1010, 384), (1120, 350)]
    draw.line(crack, fill=(52, 58, 66, 230), width=8)
    draw.line(crack, fill=(218, 78, 32, 190), width=3)
    for x0, y0 in crack[1:-1]:
        draw.line([(x0, y0), (x0 + rng.integers(34, 95), y0 + rng.integers(-55, 55))], fill=(52, 58, 66, 135), width=3)
    image.save(path)


def _make_dic_texture(path: Path) -> None:
    rng = np.random.default_rng(211)
    w, h = 600, 360
    xx, yy = np.meshgrid(np.linspace(-2.4, 2.4, w), np.linspace(-1.4, 1.4, h))
    field = np.exp(-((xx - 0.7) ** 2 / 0.55 + (yy + 0.1) ** 2 / 0.22))
    field += 0.5 * np.exp(-((xx + 0.8) ** 2 / 1.7 + (yy - 0.2) ** 2 / 0.6))
    field = (field - field.min()) / (field.max() - field.min())
    rgb = np.zeros((h, w, 3), dtype=np.uint8)
    rgb[:, :, 0] = np.clip(35 + 210 * field, 0, 255)
    rgb[:, :, 1] = np.clip(80 + 125 * (1 - np.abs(field - 0.55)), 0, 255)
    rgb[:, :, 2] = np.clip(190 - 165 * field, 0, 255)
    image = Image.fromarray(rgb)
    draw = ImageDraw.Draw(image, "RGBA")
    for _ in range(260):
        x0 = int(rng.integers(10, w - 10))
        y0 = int(rng.integers(10, h - 10))
        r = int(rng.integers(1, 3))
        draw.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=(15, 24, 35, 145))
    draw.line([(70, 210), (210, 185), (350, 198), (510, 150)], fill=(255, 255, 255, 210), width=4)
    draw.line([(70, 210), (210, 185), (350, 198), (510, 150)], fill=(23, 83, 130, 230), width=2)
    image.save(path)


def _make_sem_texture(path: Path) -> None:
    rng = np.random.default_rng(73)
    w, h = 650, 390
    base = rng.normal(140, 18, (h, w)).clip(65, 220).astype(np.uint8)
    image = Image.fromarray(base).filter(ImageFilter.GaussianBlur(1.2)).convert("RGB")
    draw = ImageDraw.Draw(image, "RGBA")
    for i in range(18):
        y = 32 + i * 18 + rng.integers(-5, 6)
        points = []
        for x in range(20, w - 20, 18):
            points.append((x, int(y + math.sin(x * 0.035 + i) * 6 + rng.integers(-2, 3))))
        draw.line(points, fill=(42, 42, 42, 150), width=2)
        draw.line([(px, py + 7) for px, py in points], fill=(235, 235, 235, 55), width=1)
    for _ in range(30):
        x = int(rng.integers(30, w - 30))
        y = int(rng.integers(35, h - 35))
        r = int(rng.integers(3, 10))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(35, 35, 35, 45))
    image.save(path)


def _make_ct_texture(path: Path) -> None:
    rng = np.random.default_rng(91)
    w, h = 650, 390
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    bg[:] = np.array([220, 231, 238], dtype=np.uint8)
    yy, xx = np.indices((h, w))
    for cx, cy, rx, ry, color in [
        (270, 190, 230, 115, [185, 202, 214]),
        (385, 205, 180, 95, [150, 173, 190]),
        (230, 230, 150, 62, [236, 241, 244]),
    ]:
        mask = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
        bg[mask] = color
    image = Image.fromarray(bg).filter(ImageFilter.GaussianBlur(0.55))
    draw = ImageDraw.Draw(image, "RGBA")
    crack = [(65, 215), (165, 198), (255, 235), (350, 205), (455, 245), (575, 210)]
    draw.line(crack, fill=(204, 78, 35, 220), width=7)
    draw.line(crack, fill=(70, 78, 92, 160), width=2)
    for _ in range(12):
        x = int(rng.integers(70, 580))
        y = int(rng.integers(80, 320))
        r = int(rng.integers(5, 18))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(74, 93, 108, 70))
    image.save(path)


def _shape(slide, kind, x, y, w, h, fill, line=None, lw=0.8, transparency=0, name=None):
    from pptx.util import Inches, Pt

    shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = _rgb(fill)
    shp.fill.transparency = transparency
    shp.line.color.rgb = _rgb(line or fill)
    shp.line.width = Pt(lw)
    if name:
        shp.name = name
    return shp


def _textbox(slide, x, y, w, h, text, size=9, bold=False, color="17202A", align="center", name=None):
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.clear()
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = _rgb(color)
    p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}.get(align, PP_ALIGN.CENTER)
    return box


def _line(slide, x1, y1, x2, y2, color="17202A", width=1.0, name=None):
    from pptx.enum.shapes import MSO_CONNECTOR
    from pptx.util import Inches, Pt

    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = _rgb(color)
    ln.line.width = Pt(width)
    if name:
        ln.name = name
    return ln


def _arrow(slide, x1, y1, x2, y2, color="0072B2", width=1.5, name=None):
    from pptx.enum.shapes import MSO_SHAPE

    _line(slide, x1, y1, x2, y2, color, width, name=name)
    angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
    size = 0.22 + width * 0.03
    head = _shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE, x2 - size / 2, y2 - size / 2, size, size, color, color, lw=0.2, name=name)
    head.rotation = angle + 90
    return head


def _add_picture(slide, path: Path, x, y, w, h, name=None):
    from pptx.util import Inches

    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        pic.name = name
    return pic


def _chart_frame(slide, x, y, w, h, title, name):
    from pptx.enum.shapes import MSO_SHAPE

    _shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, "FFFFFF", "D9E1EA", lw=0.8, name=name)
    _textbox(slide, x + 0.14, y + 0.10, w - 0.28, 0.22, title, size=7.4, bold=True, color=COLORS["muted"], name=name)


def _draw_native_curve(slide, xs, ys, color, width, name, markers=True):
    from pptx.enum.shapes import MSO_SHAPE

    for (x1, y1), (x2, y2) in zip(zip(xs[:-1], ys[:-1]), zip(xs[1:], ys[1:])):
        _line(slide, x1, y1, x2, y2, color, width, name=name)
    if markers:
        for x, y in zip(xs, ys):
            _shape(slide, MSO_SHAPE.OVAL, x - 0.035, y - 0.035, 0.07, 0.07, "FFFFFF", color, lw=1.0, name=name)


def _draw_specimen(slide, assets: dict[str, Path]) -> None:
    from pptx.enum.shapes import MSO_SHAPE

    _textbox(slide, 0.55, 0.76, 3.6, 0.26, "instrumented CT specimen", size=10, bold=True, align="left", name="ppt-layer-engineering_structure")
    _shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.50, 1.10, 3.80, 3.10, "F4F7FA", "D4DDE7", lw=0.8, name="ppt-layer-engineering_structure")
    _add_picture(slide, assets["metal"], 0.74, 1.34, 3.25, 2.40, name="ppt-layer-evidence_textures-metal_surface")
    _shape(slide, MSO_SHAPE.RECTANGLE, 0.74, 1.34, 3.25, 2.40, "FFFFFF", "44515E", lw=1.1, transparency=100, name="ppt-layer-engineering_structure")
    for x in [0.95, 1.36, 1.77]:
        rib = _shape(slide, MSO_SHAPE.PARALLELOGRAM, x, 1.36, 0.22, 2.34, "FFFFFF", "FFFFFF", lw=0.1, transparency=18, name="ppt-layer-engineering_structure")
        rib.rotation = 22
    notch = _shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE, 3.76, 2.37, 0.30, 0.30, "FFFFFF", "FFFFFF", lw=0.1, name="ppt-layer-engineering_structure")
    notch.rotation = 270
    for cx, cy, r in [(1.36, 2.54, 0.42), (2.90, 2.54, 0.34)]:
        _shape(slide, MSO_SHAPE.OVAL, cx - r, cy - r, 2 * r, 2 * r, "FFFFFF", "44515E", lw=1.1, name="ppt-layer-engineering_structure")
        _shape(slide, MSO_SHAPE.OVAL, cx - 0.09, cy - 0.09, 0.18, 0.18, "DCE3EA", "44515E", lw=0.5, name="ppt-layer-engineering_structure")
    for x, y, w, h, color, alpha in [
        (2.83, 2.12, 1.05, 0.64, COLORS["red"], 72),
        (2.62, 1.94, 1.36, 0.92, COLORS["orange"], 79),
        (2.35, 1.75, 1.65, 1.20, COLORS["cyan"], 87),
    ]:
        _shape(slide, MSO_SHAPE.OVAL, x, y, w, h, color, color, lw=0.1, transparency=alpha, name="ppt-layer-dic_field")
    crack_points = [(3.34, 2.50), (3.02, 2.44), (2.75, 2.58), (2.48, 2.52)]
    for a, b in zip(crack_points[:-1], crack_points[1:]):
        _line(slide, a[0], a[1], b[0], b[1], COLORS["red"], 2.2, name="ppt-layer-engineering_structure")
    _arrow(slide, 0.50, 2.54, 0.10, 2.54, COLORS["blue"], 2.0, name="ppt-layer-engineering_structure")
    _arrow(slide, 3.98, 2.54, 4.38, 2.54, COLORS["blue"], 2.0, name="ppt-layer-engineering_structure")
    _textbox(slide, 0.75, 3.88, 3.35, 0.24, "crack tip strain field and sensor nodes remain editable", size=7.4, color=COLORS["muted"], name="ppt-layer-dic_field")


def _draw_evidence_corridor(slide, assets: dict[str, Path]) -> None:
    from pptx.enum.shapes import MSO_SHAPE

    _textbox(slide, 4.55, 0.76, 4.50, 0.26, "multiscale evidence corridor", size=10, bold=True, align="left", name="ppt-layer-parallel_evidence_bands")
    lanes = [
        (1.10, "DIC field", COLORS["cyan"], assets["dic"], "ppt-layer-dic_field"),
        (2.52, "SEM fracture striations", COLORS["blue"], assets["sem"], "ppt-layer-multiscale_evidence_stack"),
        (3.94, "micro-CT crack slice", COLORS["orange"], assets["ct"], "ppt-layer-multiscale_evidence_stack"),
    ]
    for y, label, color, path, layer in lanes:
        _shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 4.50, y, 4.35, 1.10, "FFFFFF", "D7E0EA", lw=0.8, name="ppt-layer-parallel_evidence_bands")
        _shape(slide, MSO_SHAPE.RECTANGLE, 4.66, y + 0.16, 0.08, 0.78, color, color, lw=0.1, name="ppt-layer-parallel_evidence_bands")
        _textbox(slide, 4.82, y + 0.12, 1.18, 0.20, label, size=7.2, bold=True, align="left", color=COLORS["ink"], name=layer)
        _add_picture(slide, path, 4.82, y + 0.38, 1.20, 0.55, name=f"{layer}-texture")
        for i in range(5):
            x0 = 6.22 + 0.43 * i
            _shape(slide, MSO_SHAPE.RECTANGLE, x0, y + 0.48, 0.28, 0.08, color, color, lw=0.1, transparency=20 + i * 8, name=layer)
            _line(slide, x0 + 0.14, y + 0.74, x0 + 0.42, y + 0.54, color, 0.7, name=layer)
        _textbox(slide, 7.92, y + 0.38, 0.65, 0.35, "features\nextracted", size=6.4, color=COLORS["muted"], name="ppt-layer-feature_streams")
    _chart_frame(slide, 4.50, 5.42, 1.70, 0.92, "cyclic load", "ppt-layer-experiment_traces")
    xs = [4.66 + i * 0.19 for i in range(8)]
    ys = [5.98 - 0.26 * math.sin(i * math.pi / 1.5) for i in range(8)]
    _draw_native_curve(slide, xs, ys, COLORS["blue"], 1.3, "ppt-layer-experiment_traces", markers=False)
    _chart_frame(slide, 6.42, 5.42, 1.70, 0.92, "crack growth", "ppt-layer-experiment_traces")
    xs2 = [6.57, 6.83, 7.10, 7.37, 7.64, 7.90]
    ys2 = [6.12, 6.09, 6.00, 5.86, 5.66, 5.48]
    _draw_native_curve(slide, xs2, ys2, COLORS["red"], 1.3, "ppt-layer-experiment_traces", markers=True)
    _textbox(slide, 4.52, 6.44, 3.70, 0.20, "load cycles, crack extension, local strain, CT voids", size=7.0, color=COLORS["muted"], align="left", name="ppt-layer-experiment_traces")


def _draw_model_and_prediction(slide) -> None:
    from pptx.enum.shapes import MSO_SHAPE

    _textbox(slide, 8.92, 0.76, 1.58, 0.26, "features", size=10, bold=True, align="left", name="ppt-layer-feature_streams")
    _shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 8.90, 1.12, 1.58, 2.10, "FFFFFF", "D7E0EA", lw=0.8, name="ppt-layer-feature_streams")
    features = [
        ("Delta K", COLORS["blue"], 0.80),
        ("eps_xx", COLORS["cyan"], 0.63),
        ("CT void", COLORS["orange"], 0.52),
        ("striations", COLORS["green"], 0.44),
        ("path", COLORS["violet"], 0.35),
    ]
    for i, (label, color, frac) in enumerate(features):
        y = 1.38 + i * 0.31
        _textbox(slide, 9.04, y - 0.03, 0.48, 0.16, label, size=5.8, align="right", color=COLORS["muted"], name="ppt-layer-feature_streams")
        _shape(slide, MSO_SHAPE.RECTANGLE, 9.62, y, 0.68 * frac, 0.08, color, color, lw=0.1, name="ppt-layer-feature_streams")
    _textbox(slide, 9.02, 2.88, 1.32, 0.20, "mechanism-aware descriptors", size=6.4, color=COLORS["muted"], name="ppt-layer-feature_streams")

    _textbox(slide, 10.12, 0.76, 1.58, 0.26, "physics-informed model", size=10, bold=True, align="left", name="ppt-layer-model_reasoning")
    _shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 10.06, 1.12, 1.72, 2.10, "FFFFFF", "D7E0EA", lw=0.8, name="ppt-layer-model_reasoning")
    nodes_left = [(10.32, 1.58), (10.32, 2.12), (10.32, 2.66)]
    nodes_mid = [(10.86, 1.42), (10.86, 1.94), (10.86, 2.46), (10.86, 2.94)]
    nodes_right = [(11.42, 1.78), (11.42, 2.52)]
    for a in nodes_left:
        for b in nodes_mid:
            _line(slide, a[0], a[1], b[0], b[1], "B8C0CA", 0.6, name="ppt-layer-model_reasoning")
    for a in nodes_mid:
        for b in nodes_right:
            _line(slide, a[0], a[1], b[0], b[1], "B8C0CA", 0.6, name="ppt-layer-model_reasoning")
    for x, y in nodes_left + nodes_mid + nodes_right:
        _shape(slide, MSO_SHAPE.OVAL, x - 0.095, y - 0.095, 0.19, 0.19, COLORS["violet"], COLORS["violet"], lw=0.2, name="ppt-layer-model_reasoning")
    _textbox(slide, 10.18, 3.00, 1.45, 0.18, "constraint: da/dN = C(DeltaK)^m", size=6.2, color=COLORS["muted"], name="ppt-layer-model_reasoning")

    _textbox(slide, 12.02, 0.76, 1.10, 0.26, "fatigue life", size=10, bold=True, align="left", name="ppt-layer-prediction_output")
    _shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 11.94, 1.12, 1.08, 2.10, "FFFFFF", "D7E0EA", lw=0.8, name="ppt-layer-prediction_output")
    _line(slide, 12.14, 2.88, 12.86, 2.88, COLORS["ink"], 1.0, name="ppt-layer-prediction_output")
    _line(slide, 12.14, 2.88, 12.14, 1.42, COLORS["ink"], 1.0, name="ppt-layer-prediction_output")
    x3 = [12.18, 12.32, 12.46, 12.60, 12.74, 12.86]
    y3 = [1.52, 1.88, 2.12, 2.30, 2.44, 2.56]
    _draw_native_curve(slide, x3, y3, COLORS["blue"], 1.5, "ppt-layer-prediction_output", markers=True)
    _line(slide, 12.18, 2.34, 12.86, 2.34, COLORS["orange"], 1.0, name="ppt-layer-prediction_output")
    _textbox(slide, 12.14, 3.00, 0.72, 0.14, "cycles", size=5.8, color=COLORS["muted"], name="ppt-layer-prediction_output")
    _textbox(slide, 12.05, 3.36, 0.86, 0.30, "remaining life\nwith uncertainty", size=6.5, color=COLORS["muted"], name="ppt-layer-prediction_output")


def _draw_main_flow(slide) -> None:
    from pptx.enum.shapes import MSO_SHAPE

    _shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 4.30, 2.30, 0.12, 0.52, COLORS["blue"], COLORS["blue"], lw=0.1, transparency=20, name="ppt-layer-feature_streams")
    _arrow(slide, 4.10, 2.54, 4.48, 1.65, COLORS["blue"], 1.4, name="ppt-layer-feature_streams")
    _line(slide, 8.56, 1.66, 8.56, 4.48, COLORS["blue"], 1.6, name="ppt-layer-feature_streams")
    for y in [1.66, 3.08, 4.50]:
        _arrow(slide, 8.18, y, 8.56, y, COLORS["blue"], 1.1, name="ppt-layer-feature_streams")
    _arrow(slide, 8.56, 2.68, 8.90, 2.12, COLORS["blue"], 1.7, name="ppt-layer-feature_streams")
    _arrow(slide, 10.48, 2.12, 10.04, 2.12, COLORS["green"], 1.3, name="ppt-layer-model_reasoning")
    _arrow(slide, 11.78, 2.12, 11.94, 2.12, COLORS["violet"], 1.8, name="ppt-layer-prediction_output")
    _textbox(slide, 8.08, 4.76, 0.82, 0.20, "evidence bus", size=6.8, color=COLORS["muted"], align="center", name="ppt-layer-feature_streams")


def build_pptx(outdir: Path, assets: dict[str, Path]) -> Path:
    _ensure_python_pptx()
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches

    outdir.mkdir(parents=True, exist_ok=True)
    pptx_path = outdir / f"{FIGURE_NAME}.pptx"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, "FFFFFF", "FFFFFF")
    _textbox(slide, 0.50, 0.28, 12.35, 0.36, "Multiscale fatigue evidence links crack growth to life prediction", size=18, bold=True, name="ppt-layer-title")
    _textbox(slide, 0.58, 6.72, 12.10, 0.24, "All main panels are native PowerPoint objects; SEM/DIC/CT textures are movable sub-assets with editable overlays.", size=7.6, color=COLORS["muted"], name="ppt-layer-editability_note")
    _draw_specimen(slide, assets)
    _draw_evidence_corridor(slide, assets)
    _draw_model_and_prediction(slide)
    _draw_main_flow(slide)
    prs.save(pptx_path)
    return pptx_path


def export_preview_with_powerpoint(pptx_path: Path, outdir: Path) -> Path | None:
    try:
        import win32com.client as win32  # type: ignore
    except Exception:
        return None
    app = None
    presentation = None
    try:
        app = win32.Dispatch("PowerPoint.Application")
        app.Visible = False
        presentation = app.Presentations.Open(str(pptx_path.resolve()), WithWindow=False)
        export_dir = outdir / "_ppt_export"
        export_dir.mkdir(parents=True, exist_ok=True)
        presentation.Slides(1).Export(str(export_dir / "slide.png"), "PNG", 1920, 1080)
        target = outdir / f"{FIGURE_NAME}.png"
        exported = export_dir / "slide.png"
        if exported.exists():
            target.write_bytes(exported.read_bytes())
            return target
        return None
    except Exception:
        return None
    finally:
        if presentation is not None:
            presentation.Close()
        if app is not None:
            app.Quit()


def _font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        try:
            from PIL import ImageFont

            return ImageFont.truetype(candidate, size)
        except Exception:
            continue
    from PIL import ImageFont

    return ImageFont.load_default()


def render_fallback_preview(outdir: Path, assets: dict[str, Path]) -> Path:
    """Render a review PNG with the same design intent as the PPTX.

    This is a preview aid only. The `.pptx` remains the editable source of truth.
    """

    scale = 144
    width, height = int(13.333 * scale), int(7.5 * scale)
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image, "RGBA")

    def pt(x: float, y: float) -> tuple[int, int]:
        return int(x * scale), int(y * scale)

    def box(x: float, y: float, w: float, h: float, fill: str, outline: str = "D7E0EA", radius: int = 18, lw: int = 2) -> None:
        x0, y0 = pt(x, y)
        x1, y1 = pt(x + w, y + h)
        draw.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill="#" + fill, outline="#" + outline, width=lw)

    def label(x: float, y: float, text: str, size: int = 18, bold: bool = False, fill: str = "17202A", anchor: str = "la") -> None:
        draw.text(pt(x, y), text, font=_font(size, bold), fill="#" + fill, anchor=anchor)

    def paste(path: Path, x: float, y: float, w: float, h: float) -> None:
        asset = Image.open(path).convert("RGB").resize((int(w * scale), int(h * scale)))
        image.paste(asset, pt(x, y))

    def line(x1: float, y1: float, x2: float, y2: float, color: str, lw: int = 3) -> None:
        draw.line((*pt(x1, y1), *pt(x2, y2)), fill="#" + color, width=lw)

    def arrow(x1: float, y1: float, x2: float, y2: float, color: str, lw: int = 4) -> None:
        line(x1, y1, x2, y2, color, lw)
        angle = math.atan2(y2 - y1, x2 - x1)
        head = 0.16
        p1 = (x2, y2)
        p2 = (x2 - head * math.cos(angle - 0.55), y2 - head * math.sin(angle - 0.55))
        p3 = (x2 - head * math.cos(angle + 0.55), y2 - head * math.sin(angle + 0.55))
        draw.polygon([pt(*p1), pt(*p2), pt(*p3)], fill="#" + color)

    label(0.50, 0.47, "Multiscale fatigue evidence links crack growth to life prediction", 29, True, anchor="lm")
    label(0.55, 0.89, "instrumented CT specimen", 16, True)
    box(0.50, 1.10, 3.80, 3.10, "F4F7FA")
    paste(assets["metal"], 0.74, 1.34, 3.25, 2.40)
    draw.rectangle((*pt(0.74, 1.34), *pt(3.99, 3.74)), outline="#44515E", width=3)
    for cx, cy, r in [(1.36, 2.54, 0.42), (2.90, 2.54, 0.34)]:
        draw.ellipse((*pt(cx - r, cy - r), *pt(cx + r, cy + r)), fill="white", outline="#44515E", width=3)
    draw.polygon([pt(3.78, 2.38), pt(4.08, 2.53), pt(3.78, 2.68)], fill="white")
    for a, b in zip([(3.34, 2.50), (3.02, 2.44), (2.75, 2.58)], [(3.02, 2.44), (2.75, 2.58), (2.48, 2.52)]):
        line(a[0], a[1], b[0], b[1], COLORS["red"], 5)
    draw.ellipse((*pt(2.35, 1.75), *pt(4.00, 2.95)), fill=(86, 180, 233, 48), outline="#56B4E9", width=2)
    arrow(0.50, 2.54, 0.12, 2.54, COLORS["blue"], 5)
    arrow(3.98, 2.54, 4.38, 2.54, COLORS["blue"], 5)

    label(4.55, 0.89, "multiscale evidence corridor", 16, True)
    lanes = [
        (1.10, "DIC field", COLORS["cyan"], assets["dic"]),
        (2.52, "SEM fracture striations", COLORS["blue"], assets["sem"]),
        (3.94, "micro-CT crack slice", COLORS["orange"], assets["ct"]),
    ]
    for y, text, color, path in lanes:
        box(4.50, y, 4.35, 1.10, "FFFFFF")
        draw.rectangle((*pt(4.66, y + 0.16), *pt(4.74, y + 0.94)), fill="#" + color)
        label(4.82, y + 0.25, text, 11, True)
        paste(path, 4.82, y + 0.38, 1.20, 0.55)
        for i in range(5):
            x0 = 6.22 + 0.43 * i
            draw.rectangle((*pt(x0, y + 0.48), *pt(x0 + 0.28, y + 0.56)), fill="#" + color)
            line(x0 + 0.14, y + 0.74, x0 + 0.42, y + 0.54, color, 2)
        label(7.92, y + 0.46, "features\nextracted", 9, False, COLORS["muted"])
    box(4.50, 5.42, 1.70, 0.92, "FFFFFF")
    box(6.42, 5.42, 1.70, 0.92, "FFFFFF")
    label(4.66, 5.64, "cyclic load", 9, True, COLORS["muted"])
    label(6.58, 5.64, "crack growth", 9, True, COLORS["muted"])
    for i in range(7):
        x1 = 4.66 + i * 0.19
        x2 = 4.66 + (i + 1) * 0.19
        y1 = 5.98 - 0.26 * math.sin(i * math.pi / 1.5)
        y2 = 5.98 - 0.26 * math.sin((i + 1) * math.pi / 1.5)
        line(x1, y1, x2, y2, COLORS["blue"], 3)
    xs2 = [6.57, 6.83, 7.10, 7.37, 7.64, 7.90]
    ys2 = [6.12, 6.09, 6.00, 5.86, 5.66, 5.48]
    for (x1, y1), (x2, y2) in zip(zip(xs2[:-1], ys2[:-1]), zip(xs2[1:], ys2[1:])):
        line(x1, y1, x2, y2, COLORS["red"], 3)

    box(8.90, 1.12, 1.58, 2.10, "FFFFFF")
    label(8.92, 0.89, "features", 16, True)
    for i, (text, color, frac) in enumerate([
        ("Delta K", COLORS["blue"], 0.80),
        ("eps_xx", COLORS["cyan"], 0.63),
        ("CT void", COLORS["orange"], 0.52),
        ("striations", COLORS["green"], 0.44),
        ("path", COLORS["violet"], 0.35),
    ]):
        y = 1.38 + i * 0.31
        label(9.04, y + 0.05, text, 8, False, COLORS["muted"])
        draw.rectangle((*pt(9.62, y), *pt(9.62 + 0.68 * frac, y + 0.08)), fill="#" + color)
    box(10.06, 1.12, 1.72, 2.10, "FFFFFF")
    label(10.12, 0.89, "physics-informed model", 16, True)
    left = [(10.32, 1.58), (10.32, 2.12), (10.32, 2.66)]
    mid = [(10.86, 1.42), (10.86, 1.94), (10.86, 2.46), (10.86, 2.94)]
    right = [(11.42, 1.78), (11.42, 2.52)]
    for a in left:
        for b in mid:
            line(a[0], a[1], b[0], b[1], "B8C0CA", 2)
    for a in mid:
        for b in right:
            line(a[0], a[1], b[0], b[1], "B8C0CA", 2)
    for x, y in left + mid + right:
        draw.ellipse((*pt(x - 0.095, y - 0.095), *pt(x + 0.095, y + 0.095)), fill="#" + COLORS["violet"])
    box(11.94, 1.12, 1.08, 2.10, "FFFFFF")
    label(12.02, 0.89, "fatigue life", 16, True)
    line(12.14, 2.88, 12.86, 2.88, COLORS["ink"], 3)
    line(12.14, 2.88, 12.14, 1.42, COLORS["ink"], 3)
    xs3 = [12.18, 12.32, 12.46, 12.60, 12.74, 12.86]
    ys3 = [1.52, 1.88, 2.12, 2.30, 2.44, 2.56]
    for (x1, y1), (x2, y2) in zip(zip(xs3[:-1], ys3[:-1]), zip(xs3[1:], ys3[1:])):
        line(x1, y1, x2, y2, COLORS["blue"], 3)
    line(12.18, 2.34, 12.86, 2.34, COLORS["orange"], 2)
    label(12.05, 3.50, "remaining life\nwith uncertainty", 10, False, COLORS["muted"])

    line(8.56, 1.66, 8.56, 4.48, COLORS["blue"], 4)
    for y in [1.66, 3.08, 4.50]:
        arrow(8.18, y, 8.56, y, COLORS["blue"], 3)
    arrow(8.56, 2.68, 8.88, 2.12, COLORS["blue"], 4)
    arrow(11.78, 2.12, 11.94, 2.12, COLORS["violet"], 4)
    label(8.08, 4.88, "evidence bus", 10, False, COLORS["muted"])
    label(0.58, 6.86, "All main panels are native PowerPoint objects; SEM/DIC/CT textures are movable sub-assets with editable overlays.", 11, False, COLORS["muted"])

    target = outdir / f"{FIGURE_NAME}.png"
    image.save(target)
    return target


def write_manifest(outdir: Path, assets: dict[str, Path], pptx_path: Path, preview_path: Path | None) -> None:
    manifest = {
        "figure": FIGURE_NAME,
        "pptx": str(pptx_path),
        "preview_png": str(preview_path) if preview_path else None,
        "editable_delivery": {
            "ppt_first": True,
            "visible_semantic_scaffolds": False,
            "native_powerpoint_objects": [
                "specimen overlays",
                "evidence lane frames",
                "main data-flow ribbon",
                "feature bars",
                "model network",
                "fatigue-life curve",
                "labels",
            ],
            "movable_texture_subassets": {key: str(path) for key, path in assets.items()},
        },
        "semantic_layers": [
            "ppt-layer-engineering_structure",
            "ppt-layer-dic_field",
            "ppt-layer-multiscale_evidence_stack",
            "ppt-layer-experiment_traces",
            "ppt-layer-feature_streams",
            "ppt-layer-model_reasoning",
            "ppt-layer-prediction_output",
        ],
        "revision_reason": "Replaces the noisy visible-layer prototype with a cleaner PPT-first editable scientific narrative.",
    }
    (outdir / "layer_manifest_v2.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, default=Path("fatigue_life_output_v2"))
    args = parser.parse_args()
    try:
        assets = _make_texture_assets(args.outdir / "texture_assets")
        pptx_path = build_pptx(args.outdir, assets)
        preview_path = export_preview_with_powerpoint(pptx_path, args.outdir)
        if preview_path is None:
            preview_path = render_fallback_preview(args.outdir, assets)
        write_manifest(args.outdir, assets, pptx_path, preview_path)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"Wrote editable fatigue-life PPTX to {args.outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
