#!/usr/bin/env python
"""Analyze raster scientific figure layout features.

This is a heuristic audit helper, not a publication authority. Font sizes from
PNG/JPG/TIFF are estimates unless the image has meaningful DPI metadata.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}


JOURNAL_RULES = {
    "nature": {
        "min_text_pt": 5.0,
        "max_text_pt": 7.0,
        "max_foreground_occupancy": 0.55,
        "min_foreground_occupancy": 0.06,
    },
    "general": {
        "min_text_pt": 6.0,
        "max_text_pt": 10.0,
        "max_foreground_occupancy": 0.60,
        "min_foreground_occupancy": 0.05,
    },
}


def iter_images(path: Path) -> list[Path]:
    if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
        return [path]
    if path.is_dir():
        return sorted(p for p in path.rglob("*") if p.suffix.lower() in IMAGE_EXTENSIONS)
    return []


def hex_color(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def quantized_palette(rgb: np.ndarray, limit: int = 8) -> list[str]:
    pixels = rgb.reshape(-1, 3)
    if len(pixels) > 200_000:
        idx = np.linspace(0, len(pixels) - 1, 200_000).astype(int)
        pixels = pixels[idx]
    quantized = (pixels // 24) * 24
    counts = Counter(map(tuple, quantized.astype(int)))
    return [hex_color(tuple(min(255, c + 12) for c in color)) for color, _ in counts.most_common(limit)]


def foreground_bbox(gray: np.ndarray) -> tuple[list[int] | None, float]:
    mask = gray < 245
    occupancy = float(mask.mean())
    ys, xs = np.where(mask)
    if xs.size == 0 or ys.size == 0:
        return None, occupancy
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], occupancy


def text_like_components(gray: np.ndarray) -> tuple[int, float | None]:
    binary = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        31,
        12,
    )
    count, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    heights: list[int] = []
    h, w = gray.shape
    area_total = h * w
    for idx in range(1, count):
        x, y, bw, bh, area = stats[idx]
        if area < 4 or area > area_total * 0.01:
            continue
        if bh < 4 or bw < 2:
            continue
        if bh > h * 0.08 or bw > w * 0.25:
            continue
        aspect = bw / max(1, bh)
        if 0.08 <= aspect <= 12:
            heights.append(int(bh))
    if not heights:
        return 0, None
    return len(heights), float(statistics.median(heights))


def edge_density(gray: np.ndarray) -> float:
    edges = cv2.Canny(gray, 80, 180)
    return float((edges > 0).mean())


def image_dpi(image: Image.Image) -> tuple[float, float] | None:
    dpi = image.info.get("dpi")
    if not dpi or len(dpi) < 2:
        return None
    try:
        return float(dpi[0]), float(dpi[1])
    except Exception:
        return None


def warnings_for(features: dict, journal: str) -> list[str]:
    rules = JOURNAL_RULES.get(journal, JOURNAL_RULES["general"])
    warnings: list[str] = []
    text_pt = features.get("estimated_text_size_pt")
    if text_pt is not None:
        if text_pt < rules["min_text_pt"]:
            warnings.append(f"Estimated text may be below {rules['min_text_pt']} pt")
        if text_pt > rules["max_text_pt"] * 1.8:
            warnings.append("Text may be disproportionately large for a dense journal figure")
    else:
        warnings.append("Could not estimate text size from raster components")
    occ = features["foreground_occupancy"]
    if occ > rules["max_foreground_occupancy"]:
        warnings.append("High foreground occupancy suggests clutter or insufficient whitespace")
    if occ < rules["min_foreground_occupancy"]:
        warnings.append("Low foreground occupancy suggests excessive whitespace or faint content")
    if features["edge_density"] > 0.18:
        warnings.append("High edge density suggests visual clutter; inspect at final size")
    return warnings


def analyze_one(path: Path, journal: str) -> dict:
    image = Image.open(path).convert("RGB")
    rgb = np.asarray(image)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    bbox, occupancy = foreground_bbox(gray)
    component_count, text_height_px = text_like_components(gray)
    dpi = image_dpi(image)
    text_pt = None
    if text_height_px is not None and dpi is not None and dpi[1] > 0:
        # Connected components usually capture x-height/cap-height, not the
        # full em box. 0.52 is a practical sans-serif x-height approximation.
        text_pt = (text_height_px / 0.52) / dpi[1] * 72.0
    features = {
        "path": str(path),
        "width_px": image.width,
        "height_px": image.height,
        "dpi": list(dpi) if dpi else None,
        "aspect_ratio": round(image.width / image.height, 4) if image.height else None,
        "foreground_bbox_px": bbox,
        "foreground_occupancy": round(occupancy, 5),
        "estimated_whitespace": round(1.0 - occupancy, 5),
        "text_like_component_count": component_count,
        "estimated_text_height_px": round(text_height_px, 2) if text_height_px is not None else None,
        "estimated_text_size_method": "connected-component x-height converted to approximate point size" if text_height_px is not None else None,
        "estimated_text_size_pt": round(text_pt, 2) if text_pt is not None else None,
        "edge_density": round(edge_density(gray), 5),
        "top_colors_hex": quantized_palette(rgb),
    }
    features["warnings"] = warnings_for(features, journal)
    return features


def summarize(figures: list[dict]) -> dict:
    occupancies = [fig["foreground_occupancy"] for fig in figures]
    text_pts = [fig["estimated_text_size_pt"] for fig in figures if fig["estimated_text_size_pt"] is not None]
    colors: Counter[str] = Counter()
    for fig in figures:
        colors.update(fig["top_colors_hex"][:5])
    return {
        "figure_count": len(figures),
        "median_foreground_occupancy": round(statistics.median(occupancies), 5) if occupancies else None,
        "median_estimated_text_size_pt": round(statistics.median(text_pts), 2) if text_pts else None,
        "common_colors_hex": [color for color, _ in colors.most_common(8)],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("figure_features.json"))
    parser.add_argument("--journal", default="general", choices=sorted(JOURNAL_RULES))
    args = parser.parse_args()

    images = iter_images(args.input)
    if not images:
        raise SystemExit(f"No supported images found in {args.input}")

    figures = [analyze_one(path, args.journal) for path in images]
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input": str(args.input),
        "journal": args.journal,
        "figures": figures,
        "summary": summarize(figures),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out} with {len(figures)} figure(s)")
    for fig in figures[:5]:
        if fig["warnings"]:
            print(Path(fig["path"]).name + ": " + "; ".join(fig["warnings"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
