#!/usr/bin/env python
"""Heuristic audit for explanatory scientific schematics."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def make_bad_example(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1400, 620), "white")
    draw = ImageDraw.Draw(image)
    colors = ["red", "green", "blue", "purple", "orange", "brown", "cyan", "magenta"]
    try:
        font = ImageFont.truetype("arial.ttf", 16)
        small = ImageFont.truetype("arial.ttf", 11)
    except Exception:
        font = ImageFont.load_default()
        small = ImageFont.load_default()
    for i in range(32):
        x = 30 + (i % 8) * 165
        y = 40 + (i // 8) * 125
        draw.rectangle([x, y, x + 135, y + 85], outline=colors[i % len(colors)], width=3)
        draw.text((x + 8, y + 6), f"Process {i + 1}", fill=colors[(i + 3) % len(colors)], font=font)
        draw.text((x + 8, y + 32), "tiny ambiguous label with too much text", fill="black", font=small)
        if i < 31:
            draw.line([x + 135, y + 42, x + 160, y + 42], fill=colors[(i + 1) % len(colors)], width=3)
            draw.polygon([(x + 160, y + 42), (x + 150, y + 36), (x + 150, y + 48)], fill=colors[(i + 1) % len(colors)])
    image.save(path, dpi=(300, 300))


def palette(rgb: np.ndarray, limit: int = 12) -> list[str]:
    pixels = rgb.reshape(-1, 3)
    if len(pixels) > 180_000:
        pixels = pixels[np.linspace(0, len(pixels) - 1, 180_000).astype(int)]
    quantized = (pixels // 32) * 32
    counts = Counter(map(tuple, quantized.astype(int)))
    return ["#{:02x}{:02x}{:02x}".format(*(min(255, c + 16) for c in color)) for color, _ in counts.most_common(limit)]


def saturated_color_groups(rgb: np.ndarray) -> int:
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    hue = hsv[:, :, 0]
    sat = hsv[:, :, 1]
    val = hsv[:, :, 2]
    mask = (sat > 55) & (val > 60) & (val < 250)
    if not np.any(mask):
        return 0
    bins = (hue[mask] // 12).astype(int)
    counts = Counter(bins.tolist())
    total = sum(counts.values())
    return sum(1 for _, count in counts.items() if count / total > 0.015)


def component_stats(gray: np.ndarray):
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 12)
    count, _, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    areas = []
    text_heights = []
    small_components = 0
    total_area = gray.shape[0] * gray.shape[1]
    for idx in range(1, count):
        x, y, w, h, area = stats[idx]
        if area < 3:
            continue
        areas.append(int(area))
        if 4 <= h <= gray.shape[0] * 0.08 and 2 <= w <= gray.shape[1] * 0.35 and area < total_area * 0.01:
            text_heights.append(int(h))
        if area < 16:
            small_components += 1
    median_text_height = float(np.median(text_heights)) if text_heights else None
    return count - 1, small_components, median_text_height


def foreground_occupancy(gray: np.ndarray) -> float:
    return float((gray < 245).mean())


def edge_density(gray: np.ndarray) -> float:
    edges = cv2.Canny(gray, 70, 170)
    return float((edges > 0).mean())


def estimate_text_pt(height_px: float | None, image: Image.Image) -> float | None:
    if height_px is None:
        return None
    dpi = image.info.get("dpi") or (300, 300)
    try:
        ydpi = float(dpi[1])
    except Exception:
        ydpi = 300.0
    return (height_px / 0.52) / ydpi * 72.0


def component_overload_threshold(image: Image.Image, occ: float, edges: float, small_components: int) -> int:
    """Allow dense high-tech link meshes when global crowding metrics stay controlled."""
    large_canvas = image.width >= 1600 and image.height >= 800
    moderate_density = occ < 0.50 and edges < 0.07 and small_components < 450
    return 1400 if large_canvas and moderate_density else 950


def audit(path: Path) -> dict:
    image = Image.open(path).convert("RGB")
    rgb = np.asarray(image)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    comp_count, small_components, text_height = component_stats(gray)
    text_pt = estimate_text_pt(text_height, image)
    occ = foreground_occupancy(gray)
    edges = edge_density(gray)
    colors = palette(rgb)
    color_groups = saturated_color_groups(rgb)
    component_threshold = component_overload_threshold(image, occ, edges, small_components)

    warnings = []
    if text_pt is None:
        warnings.append("Could not estimate label size")
    elif text_pt < 6.0:
        warnings.append("Labels may be too small for explanatory schematics")
    if color_groups > 7:
        warnings.append("Too many dominant colors; color hierarchy may be unclear")
    if occ > 0.58 and edges > 0.08:
        warnings.append("High foreground occupancy; schematic may be crowded")
    if occ < 0.05:
        warnings.append("Very low foreground occupancy; figure may be sparse or unfinished")
    if edges > 0.13:
        warnings.append("High edge density; simplify linework or split panels")
    if comp_count > component_threshold:
        warnings.append("Many visual components; check for cognitive overload")
    if small_components > 500:
        warnings.append("Many small components; labels or symbols may be noisy")

    score = 100
    score -= 12 * len(warnings)
    if color_groups > 6:
        score -= min(18, (color_groups - 6) * 3)
    if comp_count > 750:
        component_penalty_start = 1150 if component_threshold > 950 else 750
        score -= min(20, max(0, comp_count - component_penalty_start) // 40)
    score = max(0, int(score))

    return {
        "path": str(path),
        "width_px": image.width,
        "height_px": image.height,
        "foreground_occupancy": round(occ, 5),
        "edge_density": round(edges, 5),
        "component_count": int(comp_count),
        "component_overload_threshold": int(component_threshold),
        "small_component_count": int(small_components),
        "estimated_text_size_pt": round(text_pt, 2) if text_pt is not None else None,
        "dominant_colors": colors,
        "saturated_color_group_count": color_groups,
        "warnings": warnings,
        "schematic_quality_score": score,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--make-bad-example", type=Path)
    args = parser.parse_args()

    target = args.input
    if args.make_bad_example:
        make_bad_example(args.make_bad_example)
        target = args.make_bad_example
    if target is None:
        raise SystemExit("Provide an input image or --make-bad-example")

    result = audit(target)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "schematic_quality_score": result["schematic_quality_score"],
            "warning_count": len(result["warnings"]),
            "warnings": result["warnings"],
        },
        "figures": [result],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    if result["warnings"]:
        print("; ".join(result["warnings"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
