#!/usr/bin/env python
"""Audit a layered graphical-abstract bundle against the anti-flowchart gate."""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image, ImageFilter

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from audit_pptx_editability import PANEL_LETTERS, audit_pptx  # noqa: E402


REQUIRED_LAYERS = {
    "engineering_structure",
    "dic_field",
    "multiscale_evidence_stack",
    "evidence_textures",
    "experiment_traces",
    "feature_interpretation",
    "model_reasoning",
    "prediction",
}

SVG_LAYER_PREFIX = "svg-layer-"
REQUIRED_SVG_SEMANTIC_LAYERS = {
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
}


def read_json(path: Path) -> tuple[dict, str | None]:
    if not path.exists():
        return {}, f"Missing {path.name}"
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except Exception as exc:
        return {}, f"Could not read {path.name}: {exc}"


def find_pptx(bundle: Path) -> Path | None:
    preferred = bundle / "ct_dic_fatigue_graphical_abstract.pptx"
    if preferred.exists():
        return preferred
    matches = sorted(bundle.glob("*.pptx"))
    return matches[0] if matches else None


def find_preview_png(bundle: Path) -> Path | None:
    preferred = bundle / "ct_dic_fatigue_graphical_abstract.png"
    if preferred.exists():
        return preferred
    matches = sorted(bundle.glob("*.png"))
    return matches[0] if matches else None


def find_svg(bundle: Path) -> Path | None:
    preferred = bundle / "ct_dic_fatigue_graphical_abstract.svg"
    if preferred.exists():
        return preferred
    matches = sorted(bundle.glob("*.svg"))
    return matches[0] if matches else None


def pptx_counts(path: Path | None) -> tuple[dict, list[str]]:
    if path is None:
        return {"shape_count": 0, "connector_count": 0, "picture_count": 0, "media_count": 0}, ["Missing PPTX output"]
    try:
        with zipfile.ZipFile(path) as archive:
            media = [name for name in archive.namelist() if name.startswith("ppt/media/")]
            slides = [name for name in archive.namelist() if name.startswith("ppt/slides/slide") and name.endswith(".xml")]
            if not slides:
                return {"shape_count": 0, "connector_count": 0, "picture_count": 0, "media_count": len(media)}, ["PPTX has no slide XML"]
            xml = "\n".join(archive.read(slide).decode("utf-8", errors="ignore") for slide in slides)
    except Exception as exc:
        return {"shape_count": 0, "connector_count": 0, "picture_count": 0, "media_count": 0}, [f"Could not inspect PPTX: {exc}"]
    return {
        "shape_count": xml.count("<p:sp>"),
        "connector_count": xml.count("<p:cxnSp>"),
        "picture_count": xml.count("<p:pic>"),
        "media_count": len(media),
    }, []


def check_manifest(manifest: dict) -> dict:
    failures: list[str] = []
    layers = manifest.get("layers", [])
    layer_names = {layer.get("name") for layer in layers}
    missing_layers = sorted(REQUIRED_LAYERS - layer_names)
    evidence_types = manifest.get("evidence_types", [])

    if manifest.get("mode") != "layered-editable":
        failures.append("Bundle is not marked as layered-editable")
    if manifest.get("whole_canvas_imagegen") is not False:
        failures.append("Whole-canvas imagegen must be false")
    if manifest.get("pptx_primary_editable") is not True:
        failures.append("PPTX must be marked as the primary editable artifact")
    if missing_layers:
        failures.append("Missing required composite layers: " + ", ".join(missing_layers))
    if len(evidence_types) < 8:
        failures.append(f"Too few evidence/readout types: {len(evidence_types)} < 8")
    if manifest.get("style_basis", {}).get("corpus_profile") != "top-journal-composite-patterns":
        failures.append("Style basis must reference top-journal-composite-patterns")
    if not all(layer.get("movable") for layer in layers):
        failures.append("All recorded layers must be movable")

    return {
        "passed": not failures,
        "failures": failures,
        "missing_layers": missing_layers,
        "evidence_type_count": len(evidence_types),
        "layer_count": len(layers),
    }


def check_composite_evidence_depth(manifest: dict) -> dict:
    evidence_types = manifest.get("evidence_types", [])
    names = {str(item).lower() for item in evidence_types}
    expected_keywords = {
        "dic": ("dic", "strain"),
        "crack": ("crack",),
        "sem_or_ct": ("sem", "micro-ct", "ct"),
        "experiment_trace": ("waveform", "growth", "trace", "cyclic"),
        "feature_layer": ("feature", "importance"),
        "prediction": ("life", "uncertainty", "prediction"),
    }
    covered = {}
    for role, keywords in expected_keywords.items():
        covered[role] = any(any(keyword in name for keyword in keywords) for name in names)
    failures = []
    if len(evidence_types) < 8:
        failures.append(f"Need at least 8 evidence/readout types, got {len(evidence_types)}")
    missing_roles = [role for role, ok in covered.items() if not ok]
    if missing_roles:
        failures.append("Missing evidence roles: " + ", ".join(missing_roles))
    return {
        "passed": not failures,
        "failures": failures,
        "evidence_type_count": len(evidence_types),
        "covered_roles": covered,
    }


def check_ppt_editability(counts: dict) -> dict:
    failures: list[str] = []
    if counts["shape_count"] < 140:
        failures.append(f"Too few native PPT shapes: {counts['shape_count']} < 140")
    if counts["connector_count"] < 60:
        failures.append(f"Too few PPT connectors: {counts['connector_count']} < 60")
    if not (1 <= counts["picture_count"] <= 4):
        failures.append(f"Texture picture count should be 1-4, got {counts['picture_count']}")
    if counts["picture_count"] != counts["media_count"]:
        failures.append("PPT picture count does not match media count")
    if counts["picture_count"] and counts["shape_count"] / counts["picture_count"] < 35:
        failures.append("PPT appears too raster-heavy relative to native shapes")
    return {"passed": not failures, "failures": failures, **counts}


def display_units(text: str) -> float:
    return sum(1.0 if ord(char) < 128 else 1.8 for char in text)


def check_text_layout_hygiene(path: Path | None) -> dict:
    failures: list[str] = []
    if path is None:
        return {
            "passed": False,
            "failures": ["Missing PPTX output for text layout hygiene audit"],
            "text_box_count": 0,
            "too_narrow_count": 0,
            "too_short_count": 0,
            "overlap_count": 0,
            "min_width_ratio": 0.0,
            "min_height_ratio": 0.0,
        }

    ns = {
        "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    }
    emu_per_inch = 914400.0
    boxes: list[dict] = []
    try:
        with zipfile.ZipFile(path) as archive:
            slides = [name for name in archive.namelist() if name.startswith("ppt/slides/slide") and name.endswith(".xml")]
            for slide_name in slides:
                root = ET.fromstring(archive.read(slide_name))
                for shape in root.findall(".//p:sp", ns):
                    text = "".join(node.text or "" for node in shape.findall(".//a:t", ns)).strip()
                    if not text:
                        continue
                    off = shape.find(".//a:xfrm/a:off", ns)
                    ext = shape.find(".//a:xfrm/a:ext", ns)
                    if off is None or ext is None:
                        continue
                    sizes = []
                    for run_props in shape.findall(".//a:rPr", ns):
                        size = run_props.get("sz")
                        if size:
                            try:
                                sizes.append(float(size) / 100.0)
                            except ValueError:
                                pass
                    font_pt = max(sizes) if sizes else 8.0
                    x = float(off.get("x", "0")) / emu_per_inch
                    y = float(off.get("y", "0")) / emu_per_inch
                    w = float(ext.get("cx", "0")) / emu_per_inch
                    h = float(ext.get("cy", "0")) / emu_per_inch
                    required_w = max(0.08, display_units(text) * font_pt * 0.006)
                    required_h = max(0.05, font_pt / 72.0 * 0.90)
                    boxes.append(
                        {
                            "text": text,
                            "x": x,
                            "y": y,
                            "w": w,
                            "h": h,
                            "font_pt": font_pt,
                            "width_ratio": w / required_w if required_w else 0.0,
                            "height_ratio": h / required_h if required_h else 0.0,
                        }
                    )
    except Exception as exc:
        return {
            "passed": False,
            "failures": [f"Could not inspect PPTX text layout: {exc}"],
            "text_box_count": 0,
            "too_narrow_count": 0,
            "too_short_count": 0,
            "overlap_count": 0,
            "min_width_ratio": 0.0,
            "min_height_ratio": 0.0,
        }

    too_narrow = [box for box in boxes if box["width_ratio"] < 1.10 and len(box["text"]) > 2]
    too_short = [box for box in boxes if box["height_ratio"] < 1.10 and len(box["text"]) > 2]
    if too_narrow:
        failures.append(
            "Text boxes are too narrow for their labels: "
            + ", ".join(f"{box['text']!r} ({box['width_ratio']:.2f}x)" for box in too_narrow[:5])
        )
    if too_short:
        failures.append(
            "Text boxes are too short for their labels: "
            + ", ".join(f"{box['text']!r} ({box['height_ratio']:.2f}x)" for box in too_short[:5])
        )

    def overlap_relevant(text: str) -> bool:
        compact = text.strip().lower()
        if len(compact) <= 4:
            return False
        return compact not in {"1 mm", "2 um", "200um", "200 μm", "n", "nf"}

    overlaps = []
    for index, first in enumerate(boxes):
        if not overlap_relevant(first["text"]):
            continue
        for second in boxes[index + 1 :]:
            if not overlap_relevant(second["text"]):
                continue
            ix = max(0.0, min(first["x"] + first["w"], second["x"] + second["w"]) - max(first["x"], second["x"]))
            iy = max(0.0, min(first["y"] + first["h"], second["y"] + second["h"]) - max(first["y"], second["y"]))
            overlap_area = ix * iy
            if overlap_area <= 0:
                continue
            smaller_area = min(first["w"] * first["h"], second["w"] * second["h"])
            overlap_fraction = overlap_area / smaller_area if smaller_area else 0.0
            if overlap_area > 0.020 and overlap_fraction > 0.35:
                overlaps.append((first["text"], second["text"], overlap_fraction))
    if overlaps:
        failures.append(
            "Text boxes overlap too much: "
            + ", ".join(f"{a!r}/{b!r} ({fraction:.0%})" for a, b, fraction in overlaps[:5])
        )

    return {
        "passed": not failures,
        "failures": failures,
        "text_box_count": len(boxes),
        "too_narrow_count": len(too_narrow),
        "too_short_count": len(too_short),
        "overlap_count": len(overlaps),
        "min_width_ratio": round(min((box["width_ratio"] for box in boxes), default=0.0), 3),
        "min_height_ratio": round(min((box["height_ratio"] for box in boxes), default=0.0), 3),
    }


def check_user_style_alignment(manifest: dict, counts: dict) -> dict:
    contract = manifest.get("user_style_contract") or {}
    expected = {
        "background": "clean-white-or-pale",
        "editability_target": "pptx-svg-layered-editable",
        "raster_policy": "movable-texture-subassets-only",
        "imagegen_scope": "texture-subassets-only",
        "visual_strategy": "composite-evidence-not-flowchart",
        "composition_layout": "filled-horizontal-parallel-bands",
        "band_segment_coverage": "distributed-across-width",
        "material_focus": "metal-fatigue-first",
    }
    failures: list[str] = []
    for key, value in expected.items():
        if contract.get(key) != value:
            failures.append(f"User style contract {key} must be {value!r}")
    for key in ["ppt_native_structure", "avoid_decorative_background", "avoid_whole_canvas_bitmap", "avoid_top_bottom_scatter"]:
        if contract.get(key) is not True:
            failures.append(f"User style contract {key} must be true")
    if manifest.get("whole_canvas_imagegen") is not False:
        failures.append("Whole-canvas imagegen is not allowed by the user style contract")
    if counts["picture_count"] > 4:
        failures.append("Too many raster/image layers for the requested editable workflow")
    if counts["shape_count"] < 140 or counts["connector_count"] < 60:
        failures.append("PPT native structure is not dense enough for the requested editable workflow")
    return {
        "passed": not failures,
        "failures": failures,
        "contract": contract,
        "picture_count": counts["picture_count"],
        "shape_count": counts["shape_count"],
        "connector_count": counts["connector_count"],
    }


def check_parallel_band_fullness(manifest: dict) -> dict:
    bands = manifest.get("parallel_evidence_bands") or []
    failures: list[str] = []
    expected_roles = {
        "sem_striation_band",
        "dic_crack_band",
        "ct_growth_band",
        "feature_prediction_band",
    }
    roles = {str(band.get("role")) for band in bands if isinstance(band, dict)}
    missing_roles = sorted(expected_roles - roles)
    x_coverages: list[float] = []
    y_coverages: list[float] = []

    if len(bands) < 4:
        failures.append(f"Need at least 4 filled parallel evidence bands, got {len(bands)}")
    if missing_roles:
        failures.append("Missing required evidence band roles: " + ", ".join(missing_roles))

    for index, band in enumerate(bands):
        if not isinstance(band, dict):
            failures.append(f"Evidence band {index} is not an object")
            continue
        if not band.get("label"):
            failures.append(f"Evidence band {index} is missing a label")
        x_range = band.get("x_range")
        y_range = band.get("y_range")
        if not (isinstance(x_range, list) and len(x_range) == 2 and isinstance(y_range, list) and len(y_range) == 2):
            failures.append(f"Evidence band {band.get('role', index)} needs x_range and y_range")
            continue
        try:
            x0, x1 = float(x_range[0]), float(x_range[1])
            y0, y1 = float(y_range[0]), float(y_range[1])
        except (TypeError, ValueError):
            failures.append(f"Evidence band {band.get('role', index)} has non-numeric ranges")
            continue
        x_coverage = max(0.0, x1 - x0) / 100.0
        y_coverage = max(0.0, y1 - y0) / 48.0
        x_coverages.append(x_coverage)
        y_coverages.append(y_coverage)
        if x_coverage < 0.60:
            failures.append(f"Evidence band {band.get('role', index)} covers only {x_coverage:.2f} of the width")
        if y_coverage < 0.10:
            failures.append(f"Evidence band {band.get('role', index)} is too shallow to feel visually filled")

    min_x_coverage = min(x_coverages) if x_coverages else 0.0
    total_y_coverage = sum(y_coverages)
    if total_y_coverage < 0.50:
        failures.append(f"Parallel evidence bands fill too little vertical space: {total_y_coverage:.2f} < 0.50")

    return {
        "passed": not failures,
        "failures": failures,
        "band_count": len(bands),
        "roles": sorted(roles),
        "missing_roles": missing_roles,
        "min_x_coverage": round(min_x_coverage, 3),
        "total_y_coverage": round(total_y_coverage, 3),
    }


def check_visual_parallel_band_occupancy(preview_path: Path | None, manifest: dict) -> dict:
    bands = manifest.get("parallel_evidence_bands") or []
    failures: list[str] = []
    band_metrics: list[dict] = []
    segment_count = 10

    if preview_path is None:
        return {
            "passed": False,
            "failures": ["Missing PNG preview for visual parallel-band occupancy audit"],
            "band_count": len(bands),
            "min_edge_density": 0.0,
            "min_nonwhite_fraction": 0.0,
            "bands": [],
        }

    try:
        image = Image.open(preview_path).convert("RGB")
    except Exception as exc:
        return {
            "passed": False,
            "failures": [f"Could not inspect PNG preview: {exc}"],
            "band_count": len(bands),
            "min_edge_density": 0.0,
            "min_nonwhite_fraction": 0.0,
            "bands": [],
        }

    width, height = image.size
    for index, band in enumerate(bands):
        x_range = band.get("x_range") if isinstance(band, dict) else None
        y_range = band.get("y_range") if isinstance(band, dict) else None
        role = band.get("role", index) if isinstance(band, dict) else index
        if not (isinstance(x_range, list) and len(x_range) == 2 and isinstance(y_range, list) and len(y_range) == 2):
            failures.append(f"Cannot visually audit evidence band {role}: missing ranges")
            continue
        x0, x1 = float(x_range[0]), float(x_range[1])
        y0, y1 = float(y_range[0]), float(y_range[1])
        left = max(0, min(width - 1, int(width * x0 / 100.0)))
        right = max(left + 1, min(width, int(width * x1 / 100.0)))
        top = max(0, min(height - 1, int(height * (1.0 - y1 / 48.0))))
        bottom = max(top + 1, min(height, int(height * (1.0 - y0 / 48.0))))
        crop = image.crop((left, top, right, bottom))
        arr = np.asarray(crop, dtype=np.int32)
        distance_from_white = np.sqrt(np.sum((255 - arr) ** 2, axis=2))
        nonwhite_fraction = float(np.mean(distance_from_white > 20.0))
        edges = np.asarray(crop.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.uint8)
        edge_density = float(np.mean(edges > 22))
        segment_metrics = []
        occupied_segments = 0
        for segment_index in range(segment_count):
            seg_left = int(crop.width * segment_index / segment_count)
            seg_right = int(crop.width * (segment_index + 1) / segment_count)
            segment_distance = distance_from_white[:, seg_left:seg_right]
            segment_edges = edges[:, seg_left:seg_right]
            segment_nonwhite = float(np.mean(segment_distance > 20.0))
            segment_edge = float(np.mean(segment_edges > 22))
            occupied = segment_nonwhite >= 0.045 or segment_edge >= 0.045
            occupied_segments += int(occupied)
            segment_metrics.append(
                {
                    "index": segment_index,
                    "nonwhite_fraction": round(segment_nonwhite, 4),
                    "edge_density": round(segment_edge, 4),
                    "occupied": occupied,
                }
            )
        segment_coverage = occupied_segments / segment_count
        metrics = {
            "role": str(role),
            "crop_box": [left, top, right, bottom],
            "edge_density": round(edge_density, 4),
            "nonwhite_fraction": round(nonwhite_fraction, 4),
            "occupied_segments": occupied_segments,
            "segment_count": segment_count,
            "segment_coverage": round(segment_coverage, 4),
            "segments": segment_metrics,
        }
        band_metrics.append(metrics)
        if nonwhite_fraction < 0.08:
            failures.append(f"Evidence band {role} has too little visible content/nonwhite area: {nonwhite_fraction:.3f} < 0.080")
        if edge_density < 0.004:
            failures.append(f"Evidence band {role} has too little visual structure/edge density: {edge_density:.4f} < 0.0040")
        if segment_coverage < 0.65:
            failures.append(
                f"Evidence band {role} has poor segment coverage across the horizontal strip: {segment_coverage:.2f} < 0.65"
            )

    min_edge_density = min((item["edge_density"] for item in band_metrics), default=0.0)
    min_nonwhite_fraction = min((item["nonwhite_fraction"] for item in band_metrics), default=0.0)
    min_segment_coverage = min((item["segment_coverage"] for item in band_metrics), default=0.0)
    if len(band_metrics) < 4:
        failures.append(f"Need visual occupancy metrics for at least 4 bands, got {len(band_metrics)}")

    return {
        "passed": not failures,
        "failures": failures,
        "band_count": len(band_metrics),
        "min_edge_density": min_edge_density,
        "min_nonwhite_fraction": min_nonwhite_fraction,
        "min_segment_coverage": min_segment_coverage,
        "bands": band_metrics,
    }


def check_main_canvas_fullness(preview_path: Path | None) -> dict:
    failures: list[str] = []
    if preview_path is None:
        return {
            "passed": False,
            "failures": ["Missing PNG preview for main canvas fullness audit"],
            "content_bbox_width_fraction": 0.0,
            "content_bbox_height_fraction": 0.0,
            "center_nonwhite_fraction": 0.0,
            "middle_content_share": 0.0,
            "top_bottom_content_share": 0.0,
            "foreground_occupancy": 0.0,
        }

    try:
        image = Image.open(preview_path).convert("RGB")
    except Exception as exc:
        return {
            "passed": False,
            "failures": [f"Could not inspect PNG preview for canvas fullness: {exc}"],
            "content_bbox_width_fraction": 0.0,
            "content_bbox_height_fraction": 0.0,
            "center_nonwhite_fraction": 0.0,
            "middle_content_share": 0.0,
            "top_bottom_content_share": 0.0,
            "foreground_occupancy": 0.0,
        }

    arr = np.asarray(image, dtype=np.int32)
    distance_from_white = np.sqrt(np.sum((255 - arr) ** 2, axis=2))
    mask = distance_from_white > 22.0
    foreground_occupancy = float(np.mean(mask))
    if not np.any(mask):
        return {
            "passed": False,
            "failures": ["Canvas has no detectable nonwhite content"],
            "content_bbox_width_fraction": 0.0,
            "content_bbox_height_fraction": 0.0,
            "center_nonwhite_fraction": 0.0,
            "middle_content_share": 0.0,
            "top_bottom_content_share": 0.0,
            "foreground_occupancy": round(foreground_occupancy, 4),
        }

    height, width = mask.shape
    ys, xs = np.where(mask)
    bbox_width_fraction = float((xs.max() - xs.min() + 1) / width)
    bbox_height_fraction = float((ys.max() - ys.min() + 1) / height)
    center = mask[int(height * 0.18) : int(height * 0.82), int(width * 0.08) : int(width * 0.96)]
    center_nonwhite_fraction = float(np.mean(center)) if center.size else 0.0
    total_content = float(np.sum(mask))
    middle_content = float(np.sum(mask[int(height * 0.18) : int(height * 0.82), :]))
    middle_content_share = middle_content / total_content if total_content else 0.0
    top_bottom_content_share = 1.0 - middle_content_share

    if bbox_width_fraction < 0.85:
        failures.append(f"Main content spans too little canvas width: {bbox_width_fraction:.2f} < 0.85")
    if bbox_height_fraction < 0.68:
        failures.append(f"Main content spans too little canvas height: {bbox_height_fraction:.2f} < 0.68")
    if center_nonwhite_fraction < 0.16:
        failures.append(f"Center working area is too empty: {center_nonwhite_fraction:.2f} < 0.16")
    if middle_content_share < 0.62:
        failures.append(f"Content is too concentrated in top/bottom regions: middle share {middle_content_share:.2f} < 0.62")
    if foreground_occupancy < 0.16:
        failures.append(f"Overall figure occupancy is too sparse: {foreground_occupancy:.2f} < 0.16")

    return {
        "passed": not failures,
        "failures": failures,
        "content_bbox_width_fraction": round(bbox_width_fraction, 4),
        "content_bbox_height_fraction": round(bbox_height_fraction, 4),
        "center_nonwhite_fraction": round(center_nonwhite_fraction, 4),
        "middle_content_share": round(middle_content_share, 4),
        "top_bottom_content_share": round(top_bottom_content_share, 4),
        "foreground_occupancy": round(foreground_occupancy, 4),
    }


def check_metal_anchor_prominence(preview_path: Path | None, manifest: dict) -> dict:
    anchor = manifest.get("dominant_metal_anchor") or {}
    failures: list[str] = []
    if not anchor:
        return {
            "passed": False,
            "failures": ["Missing dominant_metal_anchor manifest entry"],
            "role": "",
            "region_area_fraction": 0.0,
            "nonwhite_fraction": 0.0,
            "edge_density": 0.0,
        }
    if preview_path is None:
        return {
            "passed": False,
            "failures": ["Missing PNG preview for metal anchor prominence audit"],
            "role": str(anchor.get("role", "")),
            "region_area_fraction": 0.0,
            "nonwhite_fraction": 0.0,
            "edge_density": 0.0,
        }
    try:
        image = Image.open(preview_path).convert("RGB")
    except Exception as exc:
        return {
            "passed": False,
            "failures": [f"Could not inspect PNG preview for metal anchor prominence: {exc}"],
            "role": str(anchor.get("role", "")),
            "region_area_fraction": 0.0,
            "nonwhite_fraction": 0.0,
            "edge_density": 0.0,
        }

    x_range = anchor.get("x_range")
    y_range = anchor.get("y_range")
    if not (isinstance(x_range, list) and len(x_range) == 2 and isinstance(y_range, list) and len(y_range) == 2):
        return {
            "passed": False,
            "failures": ["dominant_metal_anchor needs x_range and y_range"],
            "role": str(anchor.get("role", "")),
            "region_area_fraction": 0.0,
            "nonwhite_fraction": 0.0,
            "edge_density": 0.0,
        }

    width, height = image.size
    x0, x1 = float(x_range[0]), float(x_range[1])
    y0, y1 = float(y_range[0]), float(y_range[1])
    left = max(0, min(width - 1, int(width * x0 / 100.0)))
    right = max(left + 1, min(width, int(width * x1 / 100.0)))
    top = max(0, min(height - 1, int(height * (1.0 - y1 / 48.0))))
    bottom = max(top + 1, min(height, int(height * (1.0 - y0 / 48.0))))
    crop = image.crop((left, top, right, bottom))
    arr = np.asarray(crop, dtype=np.int32)
    distance_from_white = np.sqrt(np.sum((255 - arr) ** 2, axis=2))
    nonwhite_fraction = float(np.mean(distance_from_white > 22.0))
    edges = np.asarray(crop.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.uint8)
    edge_density = float(np.mean(edges > 22))
    region_area_fraction = float((right - left) * (bottom - top) / (width * height))
    min_area = float(anchor.get("min_canvas_area_fraction", 0.12))
    min_nonwhite = float(anchor.get("min_nonwhite_fraction", 0.32))
    min_edge = float(anchor.get("min_edge_density", 0.025))

    if region_area_fraction < min_area:
        failures.append(f"Metal anchor region is too small on canvas: {region_area_fraction:.3f} < {min_area:.3f}")
    if nonwhite_fraction < min_nonwhite:
        failures.append(f"Metal anchor region lacks visible specimen content: {nonwhite_fraction:.3f} < {min_nonwhite:.3f}")
    if edge_density < min_edge:
        failures.append(f"Metal anchor region lacks structural detail/edges: {edge_density:.3f} < {min_edge:.3f}")
    if x0 > 18.0 or x1 < 32.0:
        failures.append("Metal anchor should be a left-side dominant engineering anchor, not a small central/right decoration")

    return {
        "passed": not failures,
        "failures": failures,
        "role": str(anchor.get("role", "")),
        "label": str(anchor.get("label", "")),
        "crop_box": [left, top, right, bottom],
        "region_area_fraction": round(region_area_fraction, 4),
        "nonwhite_fraction": round(nonwhite_fraction, 4),
        "edge_density": round(edge_density, 4),
        "min_canvas_area_fraction": min_area,
        "min_nonwhite_fraction": min_nonwhite,
        "min_edge_density": min_edge,
    }


def check_prompt_understanding(bundle: Path, manifest: dict) -> dict:
    recorded = manifest.get("prompt_understanding")
    if not recorded:
        return {"passed": True, "failures": [], "present": False}

    failures: list[str] = []
    plan_name = recorded.get("plan_file") or "prompt_plan.json"
    plan_path = bundle / plan_name
    plan, error = read_json(plan_path)
    if error:
        return {"passed": False, "failures": [error], "present": True, "plan_file": plan_name}

    summary = plan.get("summary", {})
    contract = plan.get("composition_contract", {})
    imagegen_prompts = plan.get("imagegen_subasset_prompts", [])
    ready = bool(summary.get("ready_for_layered_generator"))
    role_count = int(summary.get("role_count") or 0)
    layer_count = int(summary.get("layer_count") or 0)
    imagegen_subasset_count = len(imagegen_prompts)

    if not ready:
        failures.append("Prompt plan is not ready for layered generator")
    if role_count < 6:
        failures.append(f"Prompt plan recognizes too few scientific roles: {role_count} < 6")
    if layer_count < 6:
        failures.append(f"Prompt plan creates too few evidence layers: {layer_count} < 6")
    if contract.get("composition_layout") != "filled-horizontal-parallel-bands":
        failures.append("Prompt plan must preserve filled horizontal parallel evidence bands")
    if contract.get("imagegen_scope") != "texture-subassets-only":
        failures.append("Prompt plan must restrict imagegen to texture sub-assets")
    if contract.get("editability_target") != "pptx-svg-layered-editable":
        failures.append("Prompt plan must target PPTX/SVG layered editability")
    if contract.get("avoid_whole_canvas_bitmap") is not True:
        failures.append("Prompt plan must reject whole-canvas bitmap/imagegen output")
    for item in imagegen_prompts:
        policy = str(item.get("policy", "")).lower()
        if "whole canvas" not in policy and "sub-asset" not in policy:
            failures.append(f"Imagegen prompt {item.get('key')} is missing a sub-asset-only policy")

    return {
        "passed": not failures,
        "failures": failures,
        "present": True,
        "plan_file": plan_name,
        "ready_for_layered_generator": ready,
        "role_count": role_count,
        "layer_count": layer_count,
        "imagegen_subasset_count": imagegen_subasset_count,
        "composition_layout": contract.get("composition_layout"),
        "imagegen_scope": contract.get("imagegen_scope"),
        "editability_target": contract.get("editability_target"),
    }


def check_svg_editability(svg_path: Path | None) -> dict:
    failures: list[str] = []
    empty_panel_counts = {letter: 0 for letter in PANEL_LETTERS}
    empty_semantic_layers = {
        "semantic_layers_present": [],
        "missing_semantic_layers": sorted(REQUIRED_SVG_SEMANTIC_LAYERS),
        "semantic_layer_count": 0,
    }
    if svg_path is None:
        return {
            "passed": False,
            "failures": ["Missing SVG output"],
            "path_count": 0,
            "text_count": 0,
            "image_count": 0,
            "group_count": 0,
            "shape_count": 0,
            "panel_letters_present": [],
            "panel_letter_counts": empty_panel_counts,
            **empty_semantic_layers,
        }

    try:
        root = ET.parse(svg_path).getroot()
    except Exception as exc:
        return {
            "passed": False,
            "failures": [f"Could not parse SVG: {exc}"],
            "path_count": 0,
            "text_count": 0,
            "image_count": 0,
            "group_count": 0,
            "shape_count": 0,
            "panel_letters_present": [],
            "panel_letter_counts": empty_panel_counts,
            **empty_semantic_layers,
        }

    def local_name(tag: str) -> str:
        return tag.rsplit("}", 1)[-1] if "}" in tag else tag

    counts = {"path": 0, "text": 0, "image": 0, "g": 0, "rect": 0, "circle": 0, "ellipse": 0, "line": 0, "polyline": 0, "polygon": 0}
    text_values: list[str] = []
    semantic_layers = set()
    for elem in root.iter():
        name = local_name(elem.tag)
        if name in counts:
            counts[name] += 1
        if name == "g":
            elem_id = elem.get("id", "")
            if elem_id.startswith(SVG_LAYER_PREFIX):
                semantic_layers.add(elem_id.removeprefix(SVG_LAYER_PREFIX))
        if name == "text":
            text = " ".join("".join(elem.itertext()).split())
            if text:
                text_values.append(text)

    shape_count = counts["path"] + counts["rect"] + counts["circle"] + counts["ellipse"] + counts["line"] + counts["polyline"] + counts["polygon"]
    panel_letter_counts = Counter(value for value in text_values if value in PANEL_LETTERS)
    panel_letters_present = [letter for letter in PANEL_LETTERS if panel_letter_counts.get(letter, 0) > 0]
    if counts["image"] > 4:
        failures.append(f"Too many raster images embedded in SVG: {counts['image']} > 4")
    if counts["path"] < 120:
        failures.append(f"Too few editable SVG paths: {counts['path']} < 120")
    if counts["text"] < 20:
        failures.append(f"Too few editable SVG text elements: {counts['text']} < 20")
    if shape_count < 140:
        failures.append(f"Too few editable SVG vector shapes: {shape_count} < 140")
    if counts["image"] and shape_count / counts["image"] < 35:
        failures.append("SVG appears too raster-heavy relative to vector geometry")
    missing_panels = [letter for letter in PANEL_LETTERS if letter not in panel_letters_present]
    if missing_panels:
        failures.append("Missing SVG panel letters: " + ", ".join(missing_panels))
    duplicate_panels = [letter for letter in PANEL_LETTERS if panel_letter_counts.get(letter, 0) > 1]
    if duplicate_panels:
        failures.append("Duplicate SVG panel letters: " + ", ".join(duplicate_panels))
    missing_semantic_layers = sorted(REQUIRED_SVG_SEMANTIC_LAYERS - semantic_layers)
    if missing_semantic_layers:
        failures.append("Missing SVG semantic layer ids: " + ", ".join(missing_semantic_layers))

    return {
        "passed": not failures,
        "failures": failures,
        "path_count": counts["path"],
        "text_count": counts["text"],
        "image_count": counts["image"],
        "group_count": counts["g"],
        "shape_count": shape_count,
        "panel_letters_present": panel_letters_present,
        "panel_letter_counts": {letter: panel_letter_counts.get(letter, 0) for letter in PANEL_LETTERS},
        "semantic_layers_present": sorted(semantic_layers),
        "missing_semantic_layers": missing_semantic_layers,
        "semantic_layer_count": len(semantic_layers),
    }


def resolve_bundle_path(bundle: Path, value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    candidates = [
        path,
        bundle / path,
        bundle / path.name,
        bundle / "texture_assets" / path.name,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def svg_path_count(path: Path) -> tuple[int, str | None]:
    try:
        root = ET.parse(path).getroot()
    except Exception as exc:
        return 0, f"Could not parse SVG companion {path}: {exc}"

    def local_name(tag: str) -> str:
        return tag.rsplit("}", 1)[-1] if "}" in tag else tag

    count = 0
    for elem in root.iter():
        if local_name(elem.tag) in {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}:
            count += 1
    return count, None


def check_texture_vector_companions(bundle: Path, manifest: dict) -> dict:
    failures: list[str] = []
    texture_status = manifest.get("texture_asset_provider") or {}
    companions = texture_status.get("vectorized_svg") or {}
    expected = {"sem", "ct"}
    missing = sorted(expected - set(companions))
    companion_metrics: dict[str, dict] = {}
    min_path_count = 15

    if missing:
        failures.append("Missing vectorized SVG texture companions: " + ", ".join(missing))
    for key in sorted(expected & set(companions)):
        entry = companions.get(key) or {}
        svg_value = entry.get("svg")
        if not svg_value:
            failures.append(f"Texture companion {key} is missing an SVG path")
            companion_metrics[key] = {"exists": False, "path_count": 0}
            continue
        svg_path = resolve_bundle_path(bundle, str(svg_value))
        exists = svg_path.exists()
        parsed_count = 0
        parse_error = None
        if exists:
            parsed_count, parse_error = svg_path_count(svg_path)
        else:
            failures.append(f"Texture companion SVG does not exist: {svg_value}")
        if parse_error:
            failures.append(parse_error)
        reported_count = int(entry.get("path_count") or 0)
        effective_count = max(reported_count, parsed_count)
        if effective_count < min_path_count:
            failures.append(f"Texture companion {key} has too little vector detail: {effective_count} < {min_path_count}")
        companion_metrics[key] = {
            "exists": exists,
            "svg": str(svg_path),
            "reported_path_count": reported_count,
            "parsed_shape_count": parsed_count,
            "effective_path_count": effective_count,
            "width": entry.get("width"),
            "height": entry.get("height"),
        }

    return {
        "passed": not failures,
        "failures": failures,
        "companion_count": len([item for item in companion_metrics.values() if item.get("exists")]),
        "min_effective_path_count": min((item["effective_path_count"] for item in companion_metrics.values()), default=0),
        "companions": companion_metrics,
    }


def check_directionality(direction: dict) -> dict:
    summary = direction.get("summary", {})
    failures: list[str] = []
    if summary.get("warning_count", 1) != 0:
        failures.append("Directionality audit has warnings")
    if int(summary.get("arrow_count") or 0) < 10:
        failures.append(f"Too few recorded semantic arrows: {summary.get('arrow_count')}")
    return {"passed": not failures, "failures": failures, "arrow_count": summary.get("arrow_count", 0), "warning_count": summary.get("warning_count")}


def check_left_to_right_narrative_flow(direction_manifest: dict) -> dict:
    figures = direction_manifest.get("figures", {})
    payload = figures.get("ct_dic_fatigue_graphical_abstract") or next(iter(figures.values()), {})
    arrows = payload.get("arrows", [])
    narrative_roles = {"feature_stream", "prediction"}
    narrative = []
    failures: list[str] = []
    for arrow in arrows:
        role = arrow.get("role")
        if role not in narrative_roles:
            continue
        start = arrow.get("start") or [0, 0]
        end = arrow.get("end") or [0, 0]
        try:
            sx, sy = float(start[0]), float(start[1])
            ex, ey = float(end[0]), float(end[1])
        except (TypeError, ValueError, IndexError):
            failures.append(f"Narrative arrow {arrow.get('label', '')!r} has invalid coordinates")
            continue
        narrative.append(
            {
                "role": role,
                "label": str(arrow.get("label", "")),
                "start": [sx, sy],
                "end": [ex, ey],
                "dx": ex - sx,
                "dy": ey - sy,
            }
        )

    rightward = [arrow for arrow in narrative if arrow["dx"] > 0.5]
    rightward_ratio = len(rightward) / len(narrative) if narrative else 0.0
    min_start_x = min((arrow["start"][0] for arrow in narrative), default=0.0)
    max_end_x = max((arrow["end"][0] for arrow in narrative), default=0.0)
    x_span = max_end_x - min_start_x
    has_early_evidence_flow = any(arrow["role"] == "feature_stream" and arrow["start"][0] <= 40.5 and arrow["end"][0] >= 44.0 and arrow["dx"] > 0 for arrow in narrative)
    has_evidence_to_model = any(arrow["role"] == "feature_stream" and arrow["start"][0] <= 61.0 and arrow["end"][0] >= 65.0 and arrow["dx"] > 0 for arrow in narrative)
    has_feature_to_model_or_matrix = any(arrow["role"] == "feature_stream" and 58.0 <= arrow["start"][0] <= 73.0 and arrow["end"][0] >= 65.0 and arrow["dx"] > 0 for arrow in narrative)
    has_model_to_prediction = any(arrow["role"] == "prediction" and arrow["start"][0] >= 80.0 and arrow["end"][0] >= 88.0 and arrow["dx"] > 0 for arrow in narrative)

    if len(narrative) < 7:
        failures.append(f"Too few narrative feature/prediction arrows: {len(narrative)} < 7")
    if rightward_ratio < 0.75:
        failures.append(f"Narrative arrows are not predominantly left-to-right: {rightward_ratio:.2f} < 0.75")
    if x_span < 48.0:
        failures.append(f"Narrative flow spans too little horizontal distance: {x_span:.1f} < 48.0")
    if not has_early_evidence_flow:
        failures.append("Missing left-side evidence flow from the specimen/DIC region into evidence panels")
    if not has_evidence_to_model:
        failures.append("Missing evidence-to-model feature stream")
    if not has_feature_to_model_or_matrix:
        failures.append("Missing feature interpretation/model transition")
    if not has_model_to_prediction:
        failures.append("Missing model-to-prediction output arrow")

    return {
        "passed": not failures,
        "failures": failures,
        "narrative_arrow_count": len(narrative),
        "rightward_arrow_count": len(rightward),
        "rightward_ratio": round(rightward_ratio, 4),
        "x_span": round(x_span, 4),
        "has_early_evidence_flow": has_early_evidence_flow,
        "has_evidence_to_model": has_evidence_to_model,
        "has_feature_to_model_or_matrix": has_feature_to_model_or_matrix,
        "has_model_to_prediction": has_model_to_prediction,
    }


def check_visual_audit(schematic: dict) -> dict:
    summary = schematic.get("summary", {})
    failures: list[str] = []
    score = int(summary.get("schematic_quality_score") or 0)
    warning_count = int(summary.get("warning_count") or 0)
    if warning_count:
        failures.append("Schematic visual audit has warnings")
    if score < 85:
        failures.append(f"Schematic quality score is below 85: {score}")
    return {"passed": not failures, "failures": failures, "schematic_quality_score": score, "warning_count": warning_count}


def check_not_flowchart_like(manifest_check: dict, ppt_check: dict, direction_check: dict) -> dict:
    failures: list[str] = []
    evidence_count = manifest_check["evidence_type_count"]
    layer_count = manifest_check["layer_count"]
    shape_count = ppt_check["shape_count"]
    connector_count = ppt_check["connector_count"]
    arrow_count = direction_check["arrow_count"]

    if evidence_count < 8:
        failures.append("Composite evidence depth is too low for a top-journal-style graphical abstract")
    if layer_count < 8:
        failures.append("Too few semantic layers; output may be a simple flowchart")
    if shape_count < 140 or connector_count < 60:
        failures.append("Native PPT structure is too sparse for the required layered composite figure")
    if arrow_count < 10:
        failures.append("Semantic directionality is too sparse")
    return {
        "passed": not failures,
        "failures": failures,
        "evidence_type_count": evidence_count,
        "layer_count": layer_count,
        "shape_count": shape_count,
        "connector_count": connector_count,
        "arrow_count": arrow_count,
    }


def audit_bundle(bundle: Path) -> dict:
    manifest, manifest_error = read_json(bundle / "layer_manifest.json")
    direction, direction_error = read_json(bundle / "directionality_audit.json")
    direction_manifest, direction_manifest_error = read_json(bundle / "directionality_manifest.json")
    schematic, schematic_error = read_json(bundle / "schematic_audit.json")
    pptx_path = find_pptx(bundle)
    preview_path = find_preview_png(bundle)
    svg_path = find_svg(bundle)
    ppt_counts, ppt_errors = pptx_counts(pptx_path)

    checks = {}
    checks["manifest"] = check_manifest(manifest)
    checks["composite_evidence_depth"] = check_composite_evidence_depth(manifest)
    checks["ppt_editability"] = check_ppt_editability(ppt_counts)
    checks["text_layout_hygiene"] = check_text_layout_hygiene(pptx_path)
    checks["pptx_layer_semantics"] = audit_pptx(pptx_path)["checks"] if pptx_path else {"summary": {"passed": False, "failures": ["Missing PPTX output"]}}
    checks["user_style_alignment"] = check_user_style_alignment(manifest, ppt_counts)
    checks["parallel_band_fullness"] = check_parallel_band_fullness(manifest)
    checks["visual_parallel_band_occupancy"] = check_visual_parallel_band_occupancy(preview_path, manifest)
    checks["main_canvas_fullness"] = check_main_canvas_fullness(preview_path)
    checks["metal_anchor_prominence"] = check_metal_anchor_prominence(preview_path, manifest)
    checks["prompt_understanding"] = check_prompt_understanding(bundle, manifest)
    checks["svg_editability"] = check_svg_editability(svg_path)
    checks["texture_vector_companions"] = check_texture_vector_companions(bundle, manifest)
    checks["directionality"] = check_directionality(direction)
    checks["left_to_right_narrative_flow"] = check_left_to_right_narrative_flow(direction_manifest)
    checks["visual_audit"] = check_visual_audit(schematic)
    checks["not_flowchart_like"] = check_not_flowchart_like(
        checks["manifest"],
        checks["ppt_editability"],
        checks["directionality"],
    )

    failures = []
    for error in [manifest_error, direction_error, direction_manifest_error, schematic_error, *ppt_errors]:
        if error:
            failures.append(error)
    for name, check in checks.items():
        if name == "pptx_layer_semantics":
            for sub_name, sub_check in check.items():
                failures.extend(f"{name}.{sub_name}: {failure}" for failure in sub_check.get("failures", []))
        else:
            failures.extend(f"{name}: {failure}" for failure in check.get("failures", []))

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle),
        "summary": {
            "passed": not failures,
            "failure_count": len(failures),
            "failures": failures,
        },
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    report = audit_bundle(args.bundle)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    if report["summary"]["failures"]:
        print("; ".join(report["summary"]["failures"]))
    return 0 if report["summary"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
