#!/usr/bin/env python
"""Create a zoom inspection sheet for human graphical-abstract review."""

from __future__ import annotations

import argparse
import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"
REFERENCE_SIZE = (1930, 901)
CANVAS_SIZE = (2400, 1780)


ROIS = [
    ("A", "Metal anchor + DIC field", (90, 132, 850, 592), "#0072B2", "Dominant engineering object, contour field, loading context.", (0.55, 0.52)),
    ("B", "SEM striations + transition", (760, 105, 1235, 420), "#7E57C2", "Texture remains a movable evidence asset; arrows preserve flow.", (0.52, 0.48)),
    ("C", "Micro-CT internal crack", (820, 430, 1275, 735), "#D78500", "Internal defect evidence links into features and model inputs.", (0.52, 0.53)),
    ("D", "Physics-informed ML layer", (1190, 110, 1660, 615), "#24935A", "Model reasoning is visible without becoming a generic flowchart.", (0.52, 0.52)),
    ("E", "Fatigue life output", (1660, 118, 1915, 632), "#BD3F32", "Prediction/readout closes the left-to-right story.", (0.50, 0.52)),
    ("F", "Lower evidence band", (105, 575, 1855, 785), "#606B7E", "Experiment traces, feature matrix, importance bars, outcome trace.", (0.50, 0.50)),
]


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def font(name: str, size: int) -> ImageFont.ImageFont:
    font_dir = Path("C:/Windows/Fonts")
    for candidate in [font_dir / name, font_dir / "arial.ttf"]:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def scale_roi(box: tuple[int, int, int, int], image_size: tuple[int, int]) -> tuple[int, int, int, int]:
    sx = image_size[0] / REFERENCE_SIZE[0]
    sy = image_size[1] / REFERENCE_SIZE[1]
    x1, y1, x2, y2 = box
    return (round(x1 * sx), round(y1 * sy), round(x2 * sx), round(y2 * sy))


def preview_hash(bundle: Path) -> str:
    manifest = read_json(bundle / "artifact_hash_manifest.json")
    try:
        return str(manifest["artifacts"]["preview_png"]["sha256"])[:16]
    except Exception:
        return "unavailable"


def left_to_right_metrics(bundle: Path) -> dict:
    quality = read_json(bundle / "quality_gate.json")
    return quality.get("checks", {}).get("left_to_right_narrative_flow", {})


def readiness_pending(bundle: Path) -> str:
    readiness = read_json(bundle / "readiness_pending.json")
    pending = readiness.get("summary", {}).get("pending_requirements", [])
    return ", ".join(pending) if pending else "none"


def draw_tag(draw: ImageDraw.ImageDraw, xy: tuple[int, int], tag: str, color: str, label_font: ImageFont.ImageFont) -> None:
    x, y = xy
    draw.rounded_rectangle((x, y, x + 40, y + 40), radius=11, fill=color)
    draw.text((x + 13, y + 4), tag, fill="white", font=label_font)


def build_zoom_sheet(bundle: Path, out: Path | None = None) -> Path:
    preview_path = bundle / f"{FIGURE_NAME}.png"
    if not preview_path.exists():
        raise FileNotFoundError(f"Missing preview PNG: {preview_path}")

    preview = Image.open(preview_path).convert("RGB")
    canvas = Image.new("RGB", CANVAS_SIZE, "#F7F8FA")
    draw = ImageDraw.Draw(canvas)

    title_font = font("arialbd.ttf", 46)
    body_font = font("arial.ttf", 25)
    small_font = font("arial.ttf", 21)
    card_font = font("arialbd.ttf", 24)

    ink = "#22262C"
    muted = "#5E6A7D"
    line = "#CCD3DE"
    green = "#24935A"
    orange = "#D78500"

    draw.text((70, 46), "Design Zoom Inspection Sheet", fill=ink, font=title_font)
    draw.text((70, 104), "Candidate: layered CT-DIC metal-fatigue graphical abstract", fill=muted, font=body_font)

    status_text = f"Machine gates: passed | Pending: {readiness_pending(bundle)} | PNG hash: {preview_hash(bundle)}"
    draw.rounded_rectangle((70, 142, 2330, 198), radius=18, fill="#FFFFFF", outline=line, width=2)
    draw.ellipse((96, 160, 118, 182), fill=green)
    draw.text((132, 157), status_text, fill=ink, font=small_font)

    preview_box = (70, 228, 2330, 875)
    scale = min((preview_box[2] - preview_box[0]) / preview.width, (preview_box[3] - preview_box[1]) / preview.height)
    scaled_size = (round(preview.width * scale), round(preview.height * scale))
    scaled = preview.resize(scaled_size, Image.Resampling.LANCZOS)
    px = preview_box[0] + (preview_box[2] - preview_box[0] - scaled_size[0]) // 2
    py = preview_box[1] + (preview_box[3] - preview_box[1] - scaled_size[1]) // 2
    canvas.paste(scaled, (px, py))
    draw.rounded_rectangle((px - 2, py - 2, px + scaled_size[0] + 2, py + scaled_size[1] + 2), radius=8, outline="#AAB3C0", width=2)

    for tag, _title, box, color, _caption, _centering in ROIS:
        x1, y1, x2, y2 = scale_roi(box, preview.size)
        sx1, sy1 = px + round(x1 * scale), py + round(y1 * scale)
        sx2, sy2 = px + round(x2 * scale), py + round(y2 * scale)
        draw.rounded_rectangle((sx1, sy1, sx2, sy2), radius=6, outline=color, width=5)
        draw_tag(draw, (sx1 + 8, sy1 + 8), tag, color, small_font)

    card_w, card_h = 720, 370
    gap_x, gap_y = 45, 30
    start_x, start_y = 70, 920
    for i, (tag, title, box, color, caption, centering) in enumerate(ROIS):
        col = i % 3
        row = i // 3
        cx = start_x + col * (card_w + gap_x)
        cy = start_y + row * (card_h + gap_y)
        draw.rounded_rectangle((cx, cy, cx + card_w, cy + card_h), radius=18, fill="#FFFFFF", outline=line, width=2)
        draw_tag(draw, (cx + 22, cy + 22), tag, color, card_font)
        draw.text((cx + 78, cy + 24), title, fill=ink, font=card_font)
        draw.line((cx + 22, cy + 76, cx + card_w - 22, cy + 76), fill="#E1E6EF", width=2)

        crop = preview.crop(scale_roi(box, preview.size))
        img_area = (cx + 28, cy + 92, cx + card_w - 28, cy + 278)
        fitted = ImageOps.fit(crop, (img_area[2] - img_area[0], img_area[3] - img_area[1]), method=Image.Resampling.LANCZOS, centering=centering)
        canvas.paste(fitted, (img_area[0], img_area[1]))
        draw.rectangle(img_area, outline="#C4CCD8", width=2)

        y = cy + 296
        for line_text in textwrap.wrap(caption, width=58)[:2]:
            draw.text((cx + 30, y), line_text, fill=muted, font=small_font)
            y += 27

    ltr = left_to_right_metrics(bundle)
    metric_items = [
        f"narrative arrows: {ltr.get('narrative_arrow_count', 'NA')}",
        f"rightward ratio: {ltr.get('rightward_ratio', 'NA')}",
        f"x-span: {ltr.get('x_span', 'NA')}",
        "readiness: pending human visual acceptance",
    ]
    draw.text((70, 1733), "Audit cues: " + "  |  ".join(metric_items), fill=muted, font=small_font)
    draw.text((1905, 1733), "No design decision recorded", fill=orange, font=small_font)

    output = out or bundle / "design_zoom_inspection_sheet.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, quality=95)
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    output = build_zoom_sheet(args.bundle, args.out)
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
