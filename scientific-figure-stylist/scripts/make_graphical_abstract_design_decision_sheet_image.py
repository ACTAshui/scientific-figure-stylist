#!/usr/bin/env python
"""Render a one-page visual design-decision sheet PNG."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"
SHEET_SIZE = (2400, 2600)

COLORS = {
    "ink": (31, 35, 43),
    "muted": (88, 99, 115),
    "line": (210, 218, 229),
    "panel": (246, 248, 251),
    "blue": (0, 114, 178),
    "green": (0, 135, 95),
    "orange": (220, 130, 0),
    "slate": (78, 91, 112),
    "soft_blue": (232, 243, 250),
    "soft_orange": (255, 246, 232),
}

ZH_TITLE = "\u4e2d\u6587\u8bbe\u8ba1\u786e\u8ba4"
ZH_ACCEPT = "\u63a5\u53d7\u5f53\u524d\u89c6\u89c9\u65b9\u5411"
ZH_REVISION = "\u9700\u8981\u4fee\u6539\uff1a<\u8bf4\u660e\u5177\u4f53\u89c6\u89c9\u95ee\u9898>"
ZH_SAFETY = "\u4e0d\u4f1a\u81ea\u52a8\u521b\u5efa design_decision.json"


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except Exception:
            continue
    return ImageFont.load_default()


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [text]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if text_width(draw, candidate, font) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    max_width: int,
    line_gap: int = 8,
) -> int:
    x, y = xy
    for line in wrap_text(draw, text, font, max_width):
        draw.text((x, y), line, fill=fill, font=font)
        box = draw.textbbox((x, y), line, font=font)
        y = box[3] + line_gap
    return y


def paste_framed(
    sheet: Image.Image,
    draw: ImageDraw.ImageDraw,
    image_path: Path,
    box: tuple[int, int, int, int],
    caption: str,
    fonts: dict[str, ImageFont.ImageFont],
) -> None:
    left, top, right, bottom = box
    draw.rounded_rectangle((left, top, right, bottom), radius=18, fill="white", outline=COLORS["line"], width=2)
    caption_y = bottom - 42
    image_area = (left + 18, top + 18, right - 18, caption_y - 12)
    if image_path.exists():
        image = Image.open(image_path).convert("RGB")
        fitted = ImageOps.contain(image, (image_area[2] - image_area[0], image_area[3] - image_area[1]), Image.Resampling.LANCZOS)
        paste_x = image_area[0] + ((image_area[2] - image_area[0]) - fitted.width) // 2
        paste_y = image_area[1] + ((image_area[3] - image_area[1]) - fitted.height) // 2
        sheet.paste(fitted, (paste_x, paste_y))
    else:
        draw.text((left + 32, top + 80), "Missing image", fill=COLORS["orange"], font=fonts["body_bold"])
    draw.text((left + 24, caption_y), caption, fill=COLORS["muted"], font=fonts["small"])


def style_value(report: dict, path: list[str], default: object = "missing") -> object:
    current: object = report
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return default if current is None else current


def build_status_pills(goal: dict, seed: dict, plan: dict) -> list[dict]:
    blocker = goal.get("completion_blocker") or "none"
    seed_status = str(seed.get("status") or "missing")
    ready_to_apply = plan.get("ready_to_apply")
    return [
        {
            "label": "Machine review",
            "badge": "READY",
            "value": "ready for human decision",
            "color": COLORS["green"],
        },
        {
            "label": "Goal blocker",
            "badge": "READY" if blocker == "none" else "WAIT",
            "value": str(blocker),
            "color": COLORS["green"] if blocker == "none" else COLORS["orange"],
        },
        {
            "label": "Style seed",
            "badge": "READY" if seed_status == "accepted_style_seed" else "PENDING",
            "value": seed_status,
            "color": COLORS["green"] if seed_status == "accepted_style_seed" else COLORS["blue"],
        },
        {
            "label": "Contract apply",
            "badge": "READY" if ready_to_apply is True else "BLOCKED",
            "value": "ready=true" if ready_to_apply is True else "ready=false",
            "color": COLORS["green"] if ready_to_apply is True else COLORS["slate"],
        },
    ]


def status_pill(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    badge: str,
    label: str,
    value: str,
    color: tuple[int, int, int],
    fonts: dict[str, ImageFont.ImageFont],
) -> None:
    x, y = xy
    draw.rounded_rectangle((x, y, x + 520, y + 82), radius=18, fill=COLORS["panel"], outline=COLORS["line"], width=2)
    badge_font = fonts["tiny_bold"]
    badge_width = max(68, text_width(draw, badge, badge_font) + 34)
    badge_left = x + 18
    badge_right = badge_left + badge_width
    draw.rounded_rectangle((badge_left, y + 22, badge_right, y + 60), radius=12, fill=color)
    draw.text(
        (badge_left + (badge_width - text_width(draw, badge, badge_font)) // 2, y + 27),
        badge,
        fill="white",
        font=badge_font,
    )
    text_x = badge_right + 20
    draw.text((text_x, y + 13), label, fill=COLORS["ink"], font=fonts["small_bold"])
    draw.text((text_x, y + 45), value, fill=color, font=fonts["tiny"])


def build_sheet_image(bundle: Path, output: Path) -> None:
    quality = read_json(bundle / "quality_gate.json")
    goal = read_json(bundle / "goal_completion_audit.json")
    seed = read_json(bundle / "style_seed_candidate.json")
    plan = read_json(bundle / "style_contract_promotion_plan.json")
    completion = read_json(bundle / "completion_evidence_audit.json")
    checks = quality.get("checks", {})

    fonts = {
        "title": load_font(48, True),
        "h": load_font(32, True),
        "body": load_font(25),
        "body_bold": load_font(25, True),
        "small": load_font(21),
        "small_bold": load_font(21, True),
        "tiny": load_font(18),
        "tiny_bold": load_font(18, True),
    }

    sheet = Image.new("RGB", SHEET_SIZE, "white")
    draw = ImageDraw.Draw(sheet)
    width, height = SHEET_SIZE

    draw.text((72, 54), "Metal-fatigue graphical abstract decision sheet", fill=COLORS["ink"], font=fonts["title"])
    draw.text(
        (72, 116),
        "One-page visual handoff for accepting or revising the current PPT/SVG editable candidate.",
        fill=COLORS["muted"],
        font=fonts["body"],
    )

    for xy, pill in zip(
        [(72, 178), (602, 178), (1132, 178), (1662, 178)],
        build_status_pills(goal=goal, seed=seed, plan=plan),
    ):
        status_pill(
            draw,
            xy,
            pill["badge"],
            pill["label"],
            pill["value"],
            pill["color"],
            fonts,
        )

    preview = bundle / f"{FIGURE_NAME}.png"
    board = bundle / "design_confirmation_board.png"
    zoom = bundle / "design_zoom_inspection_sheet.png"
    paste_framed(sheet, draw, preview, (72, 306, 2328, 930), "Candidate preview: full graphical abstract", fonts)
    paste_framed(sheet, draw, board, (72, 970, 1180, 1610), "Design confirmation board", fonts)
    paste_framed(sheet, draw, zoom, (1220, 970, 2328, 1610), "Zoom inspection sheet", fonts)

    gate_top = 1652
    draw.rounded_rectangle((72, gate_top, 2328, gate_top + 320), radius=22, fill=COLORS["soft_orange"], outline=COLORS["line"], width=2)
    draw.text((112, gate_top + 34), ZH_TITLE, fill=COLORS["ink"], font=fonts["h"])
    draw.text((112, gate_top + 88), f"{ZH_ACCEPT}", fill=COLORS["green"], font=fonts["body_bold"])
    draw.text((112, gate_top + 136), f"{ZH_REVISION}", fill=COLORS["orange"], font=fonts["body_bold"])
    draw.text((112, gate_top + 188), ZH_SAFETY, fill=COLORS["muted"], font=fonts["body"])
    draw_wrapped(
        draw,
        (112, gate_top + 238),
        "Acceptance records are written only by record_graphical_abstract_design_decision.py after explicit user action.",
        fonts["small"],
        COLORS["muted"],
        2100,
    )

    evidence_top = 2010
    draw.text((72, evidence_top), "Evidence checklist", fill=COLORS["ink"], font=fonts["h"])
    metric_rows = [
        (
            "Band coverage",
            f"{style_value(checks, ['visual_parallel_band_occupancy', 'min_segment_coverage'])}",
            "Bands should feel filled across the canvas.",
        ),
        (
            "Canvas fullness",
            f"center={style_value(checks, ['main_canvas_fullness', 'center_nonwhite_fraction'])}",
            "The middle workspace should not feel empty.",
        ),
        (
            "Metal anchor",
            (
                f"area={style_value(checks, ['metal_anchor_prominence', 'region_area_fraction'])}; "
                f"nonwhite={style_value(checks, ['metal_anchor_prominence', 'nonwhite_fraction'])}"
            ),
            "The specimen should read as the physical anchor.",
        ),
        (
            "Narrative flow",
            (
                f"rightward={style_value(checks, ['left_to_right_narrative_flow', 'rightward_arrow_count'])}/"
                f"{style_value(checks, ['left_to_right_narrative_flow', 'narrative_arrow_count'])}"
            ),
            "Evidence should lead to features, model, and fatigue output.",
        ),
        (
            "Layer editability",
            (
                f"PPT={style_value(checks, ['pptx_layer_semantics', 'semantic_layers', 'semantic_layer_count'])}; "
                f"SVG={style_value(checks, ['svg_editability', 'semantic_layer_count'])}"
            ),
            "PPT/SVG roles must remain independently selectable.",
        ),
        (
            "Completion claim",
            str(completion.get("summary", {}).get("completion_claim_allowed")),
            "Still blocked until explicit design confirmation.",
        ),
    ]
    y = evidence_top + 58
    for index, (label, value, check) in enumerate(metric_rows):
        x = 72 + (index % 2) * 1138
        if index and index % 2 == 0:
            y += 126
        draw.rounded_rectangle((x, y, x + 1090, y + 104), radius=16, fill=COLORS["panel"], outline=COLORS["line"], width=2)
        draw.text((x + 24, y + 18), label, fill=COLORS["ink"], font=fonts["small_bold"])
        draw.text((x + 320, y + 18), value, fill=COLORS["blue"], font=fonts["small_bold"])
        draw_wrapped(draw, (x + 24, y + 54), check, fonts["tiny"], COLORS["muted"], 1010)

    footer_top = height - 178
    draw.rounded_rectangle((72, footer_top, 2328, height - 62), radius=18, fill=COLORS["soft_blue"], outline=COLORS["line"], width=2)
    draw.text((112, footer_top + 28), "Editable artifacts", fill=COLORS["ink"], font=fonts["small_bold"])
    draw.text(
        (360, footer_top + 29),
        f"{FIGURE_NAME}.pptx  |  {FIGURE_NAME}.svg  |  review_index.html  |  design_decision_sheet.md",
        fill=COLORS["muted"],
        font=fonts["small"],
    )
    draw.text((112, footer_top + 72), f"Bundle: {bundle.resolve()}", fill=COLORS["muted"], font=fonts["tiny"])

    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    out = args.out or args.bundle / "design_decision_sheet.png"
    build_sheet_image(args.bundle, out)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
