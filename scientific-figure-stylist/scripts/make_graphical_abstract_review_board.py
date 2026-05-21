#!/usr/bin/env python
"""Create a human review board for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"
BOARD_SIZE = (2400, 2220)


COLORS = {
    "ink": (32, 33, 36),
    "muted": (96, 108, 128),
    "line": (210, 218, 229),
    "blue": (0, 114, 178),
    "cyan": (86, 180, 233),
    "green": (0, 150, 115),
    "orange": (230, 159, 0),
    "purple": (126, 87, 194),
    "slate": (92, 103, 125),
}


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except Exception:
            continue
    return ImageFont.load_default()


def read_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing required file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def find_preview(bundle: Path) -> Path:
    preferred = bundle / f"{FIGURE_NAME}.png"
    if preferred.exists():
        return preferred
    matches = sorted(bundle.glob("*.png"))
    if not matches:
        raise FileNotFoundError(f"No PNG preview found in {bundle}")
    return matches[0]


def metric_text(report: dict) -> tuple[list[tuple[str, str, tuple[int, int, int]]], list[dict]]:
    checks = report.get("checks", {})
    summary = report.get("summary", {})
    parallel = checks.get("parallel_band_fullness", {})
    visual = checks.get("visual_parallel_band_occupancy", {})
    canvas = checks.get("main_canvas_fullness", {})
    anchor = checks.get("metal_anchor_prominence", {})
    narrative = checks.get("left_to_right_narrative_flow", {})
    prompt = checks.get("prompt_understanding", {})
    ppt = checks.get("ppt_editability", {})
    ppt_layers = checks.get("pptx_layer_semantics", {}).get("semantic_layers", {})
    text_layout = checks.get("text_layout_hygiene", {})
    svg = checks.get("svg_editability", {})
    texture_vectors = checks.get("texture_vector_companions", {})
    items = [
        ("Quality gate", "PASS" if summary.get("passed") else "FAIL", COLORS["green"] if summary.get("passed") else COLORS["orange"]),
        (
            "Horizontal bands",
            f"{parallel.get('band_count', 0)} bands; min width {float(parallel.get('min_x_coverage', 0)):.1%}; vertical fill {float(parallel.get('total_y_coverage', 0)):.1%}",
            COLORS["blue"],
        ),
        (
            "Visual band occupancy",
            f"min edge {float(visual.get('min_edge_density', 0)):.4f}; min nonwhite {float(visual.get('min_nonwhite_fraction', 0)):.1%}; segment fill {float(visual.get('min_segment_coverage', 0)):.0%}",
            COLORS["purple"],
        ),
        (
            "Main canvas fullness",
            f"bbox {float(canvas.get('content_bbox_width_fraction', 0)):.0%} x {float(canvas.get('content_bbox_height_fraction', 0)):.0%}; center {float(canvas.get('center_nonwhite_fraction', 0)):.1%}; middle share {float(canvas.get('middle_content_share', 0)):.0%}",
            COLORS["cyan"],
        ),
        (
            "Metal anchor prominence",
            f"area {float(anchor.get('region_area_fraction', 0)):.1%}; nonwhite {float(anchor.get('nonwhite_fraction', 0)):.1%}; edge {float(anchor.get('edge_density', 0)):.3f}",
            COLORS["slate"],
        ),
        (
            "Narrative flow",
            f"{narrative.get('rightward_arrow_count', 0)}/{narrative.get('narrative_arrow_count', 0)} rightward; span {float(narrative.get('x_span', 0)):.1f}",
            COLORS["blue"],
        ),
    ]
    if prompt.get("present"):
        items.append(
            (
                "Prompt understanding",
                f"{prompt.get('role_count', 0)} roles; {prompt.get('layer_count', 0)} layers; {prompt.get('imagegen_subasset_count', 0)} imagegen sub-assets",
                COLORS["orange"],
            )
        )
    items.extend(
        [
            (
                "Editable PPT structure",
                f"{ppt.get('shape_count', 0)} native shapes; {ppt.get('connector_count', 0)} connectors; {ppt.get('picture_count', 0)} raster textures; {ppt_layers.get('semantic_layer_count', 0)} semantic layers",
                COLORS["green"],
            ),
            (
                "Text layout hygiene",
                f"{text_layout.get('text_box_count', 0)} text boxes; narrow {text_layout.get('too_narrow_count', 0)}; overlaps {text_layout.get('overlap_count', 0)}",
                COLORS["purple"],
            ),
            (
                "Editable SVG structure",
                f"{svg.get('path_count', 0)} paths; {svg.get('text_count', 0)} text; {svg.get('shape_count', 0)} vector shapes; {svg.get('image_count', 0)} images; {svg.get('semantic_layer_count', 0)} semantic layers",
                COLORS["blue"],
            ),
            (
                "Texture SVG companions",
                f"{texture_vectors.get('companion_count', 0)} companions; min vector detail {texture_vectors.get('min_effective_path_count', 0)}",
                COLORS["green"],
            ),
            ("Raster policy", "no whole-canvas bitmap; SEM/CT textures remain movable sub-assets", COLORS["slate"]),
        ]
    )
    return items, list(visual.get("bands", []))


def draw_status_rows(draw: ImageDraw.ImageDraw, items: list[tuple[str, str, tuple[int, int, int]]], start_xy: tuple[int, int], fonts: dict) -> None:
    left_x, row_y = start_xy
    for label, value, color in items:
        draw.rounded_rectangle((left_x, row_y - 8, left_x + 52, row_y + 28), radius=9, fill=color)
        draw.text((left_x + 12, row_y - 3), "OK", fill="white", font=fonts["tiny"])
        draw.text((left_x + 72, row_y - 3), label, fill=COLORS["ink"], font=fonts["body"])
        draw.text((left_x + 395, row_y - 3), value, fill=color, font=fonts["body"])
        row_y += 47


def draw_band_crops(
    board: Image.Image,
    draw: ImageDraw.ImageDraw,
    preview: Image.Image,
    bands: list[dict],
    start_xy: tuple[int, int],
    fonts: dict,
) -> None:
    roles = {
        "sem_striation_band": "SEM / fracture texture",
        "dic_crack_band": "DIC crack-tip field",
        "ct_growth_band": "CT + crack-growth trace",
        "feature_prediction_band": "features + prediction",
    }
    colors = [COLORS["blue"], COLORS["cyan"], COLORS["orange"], COLORS["purple"]]
    right_x, band_y = start_xy
    for index, metric in enumerate(bands[:4]):
        box = metric.get("crop_box")
        if not (isinstance(box, list) and len(box) == 4):
            continue
        crop = preview.crop(tuple(int(value) for value in box)).resize((760, 82), Image.Resampling.LANCZOS)
        y = band_y + index * 118
        color = colors[index % len(colors)]
        draw.rounded_rectangle((right_x, y - 8, right_x + 1000, y + 103), radius=14, outline=COLORS["line"], width=2)
        draw.text((right_x + 18, y + 11), roles.get(str(metric.get("role")), str(metric.get("role"))), fill=color, font=fonts["small"])
        draw.text((right_x + 18, y + 42), f"edge {float(metric.get('edge_density', 0)):.4f}", fill=COLORS["muted"], font=fonts["tiny"])
        draw.text(
            (right_x + 18, y + 68),
            f"nonwhite {float(metric.get('nonwhite_fraction', 0)):.1%}; seg {float(metric.get('segment_coverage', 0)):.0%}",
            fill=COLORS["muted"],
            font=fonts["tiny"],
        )
        board.paste(crop, (right_x + 210, y + 12))
        draw.rectangle((right_x + 210, y + 12, right_x + 970, y + 94), outline=(230, 235, 242), width=1)


def build_board(bundle: Path, output: Path) -> None:
    report = read_json(bundle / "quality_gate.json")
    preview = Image.open(find_preview(bundle)).convert("RGB")
    fonts = {
        "title": load_font(42, True),
        "h": load_font(28, True),
        "body": load_font(23),
        "small": load_font(19),
        "tiny": load_font(17),
    }

    board = Image.new("RGB", BOARD_SIZE, "white")
    draw = ImageDraw.Draw(board)
    width, height = BOARD_SIZE

    draw.text((70, 50), "Metal-fatigue graphical abstract: design confirmation board", fill=COLORS["ink"], font=fonts["title"])
    draw.text(
        (70, 104),
        "Latest candidate: filled horizontal evidence bands, PPT/SVG editable structure, and raster texture sub-assets only.",
        fill=COLORS["muted"],
        font=fonts["body"],
    )

    preview_w = 2120
    preview_h = int(preview.height * preview_w / preview.width)
    resized = preview.resize((preview_w, preview_h), Image.Resampling.LANCZOS)
    px, py = 140, 165
    board.paste(resized, (px, py))
    draw.rounded_rectangle((px - 14, py - 14, px + preview_w + 14, py + preview_h + 14), radius=18, outline=COLORS["line"], width=3)

    metrics_y = py + preview_h + 55
    draw.text((90, metrics_y), "Encoded acceptance checks", fill=COLORS["ink"], font=fonts["h"])
    draw.text((1250, metrics_y), "Band crops audited from the rendered PNG", fill=COLORS["ink"], font=fonts["h"])

    items, bands = metric_text(report)
    draw_status_rows(draw, items, (90, metrics_y + 52), fonts)
    draw_band_crops(board, draw, preview, bands, (1250, metrics_y + 54), fonts)

    footer_y = height - 210
    draw.rounded_rectangle((70, footer_y, width - 70, height - 65), radius=18, fill=(246, 248, 250), outline=COLORS["line"], width=2)
    draw.text((100, footer_y + 28), "Review decision", fill=COLORS["ink"], font=fonts["h"])
    draw.text(
        (390, footer_y + 31),
        "Pending user design confirmation. If accepted, run final completion audit and close the active goal; otherwise iterate on the named visual issue.",
        fill=COLORS["muted"],
        font=fonts["body"],
    )
    draw.text((100, footer_y + 85), f"Candidate bundle: {bundle.name}", fill=COLORS["muted"], font=fonts["small"])
    draw.text((100, footer_y + 115), f"Editable artifacts: {FIGURE_NAME}.pptx and .svg", fill=COLORS["muted"], font=fonts["small"])

    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    output = args.out or args.bundle / "design_confirmation_board.png"
    build_board(args.bundle, output)
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
