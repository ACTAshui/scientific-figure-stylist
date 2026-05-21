#!/usr/bin/env python
"""Audit a PowerPoint figure for editable native structure and raster scope."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from collections import Counter
from datetime import datetime, timezone
from html import unescape
from pathlib import Path


REQUIRED_TEXT = {
    "ct_specimen": ("CT specimen",),
    "dic": ("DIC",),
    "sem": ("SEM",),
    "micro_ct": ("micro-CT",),
    "experiment_traces": ("experiment traces",),
    "feature_interpretation": ("feature interpretation",),
    "model": ("physics-informed ML",),
    "fatigue_life": ("fatigue life",),
    "cyclic_load": ("cyclic load",),
    "crack_length": ("crack length",),
}

PANEL_LETTERS = ["a", "b", "c", "d", "e", "f"]
PPT_LAYER_PREFIX = "ppt-layer-"
REQUIRED_PPT_SEMANTIC_LAYERS = {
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
EMU_PER_INCH = 914400
DEFAULT_SLIDE_CX = int(13.333 * EMU_PER_INCH)
DEFAULT_SLIDE_CY = int(7.5 * EMU_PER_INCH)


def read_pptx_xml(path: Path) -> tuple[str, list[str], list[str]]:
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        slides = [name for name in names if name.startswith("ppt/slides/slide") and name.endswith(".xml")]
        media = [name for name in names if name.startswith("ppt/media/")]
        xml = "\n".join(archive.read(slide).decode("utf-8", errors="ignore") for slide in slides)
    return xml, slides, media


def extract_text(xml: str) -> list[str]:
    values = re.findall(r"<a:t>(.*?)</a:t>", xml, flags=re.S)
    return [unescape(re.sub(r"\s+", " ", value).strip()) for value in values if value.strip()]


def extract_shape_names(xml: str) -> list[str]:
    values = re.findall(r"<p:cNvPr\b[^>]*\bname=\"(.*?)\"", xml, flags=re.S)
    return [unescape(value).strip() for value in values if value.strip()]


def extract_picture_areas(xml: str) -> list[float]:
    areas = []
    for pic in re.findall(r"<p:pic\b.*?</p:pic>", xml, flags=re.S):
        ext = re.search(r"<a:ext\b[^>]*\bcx=\"(\d+)\"[^>]*\bcy=\"(\d+)\"", pic)
        if not ext:
            areas.append(0.0)
            continue
        cx = int(ext.group(1))
        cy = int(ext.group(2))
        areas.append((cx * cy) / (DEFAULT_SLIDE_CX * DEFAULT_SLIDE_CY))
    return areas


def check_native_structure(xml: str) -> dict:
    shape_count = xml.count("<p:sp>")
    connector_count = xml.count("<p:cxnSp>")
    failures = []
    if shape_count < 140:
        failures.append(f"Too few native shapes: {shape_count} < 140")
    if connector_count < 60:
        failures.append(f"Too few native connectors: {connector_count} < 60")
    return {
        "passed": not failures,
        "failures": failures,
        "shape_count": shape_count,
        "connector_count": connector_count,
    }


def check_raster_scope(xml: str, media: list[str]) -> dict:
    picture_count = xml.count("<p:pic>")
    areas = extract_picture_areas(xml)
    max_area = max(areas) if areas else 0.0
    total_area = sum(areas)
    failures = []
    if picture_count != len(media):
        failures.append(f"Picture count {picture_count} does not match media count {len(media)}")
    if not (1 <= picture_count <= 4):
        failures.append(f"Expected 1-4 movable raster texture pictures, got {picture_count}")
    if max_area >= 0.35:
        failures.append(f"Detected full-slide or large raster picture; max area fraction={max_area:.3f}")
    if total_area >= 0.18:
        failures.append(f"Raster pictures occupy too much of the slide; total area fraction={total_area:.3f}")
    return {
        "passed": not failures,
        "failures": failures,
        "picture_count": picture_count,
        "media_count": len(media),
        "max_picture_area_fraction": round(max_area, 5),
        "total_picture_area_fraction": round(total_area, 5),
    }


def check_semantic_text(text_values: list[str]) -> dict:
    joined = " | ".join(text_values)
    required_hits = {}
    for role, phrases in REQUIRED_TEXT.items():
        required_hits[role] = any(phrase in joined for phrase in phrases)
    panel_letter_counts = Counter(value for value in text_values if value in PANEL_LETTERS)
    panel_letters_present = [letter for letter in PANEL_LETTERS if panel_letter_counts.get(letter, 0) > 0]
    failures = []
    missing = [role for role, ok in required_hits.items() if not ok]
    if missing:
        failures.append("Missing semantic text labels: " + ", ".join(missing))
    missing_panels = [letter for letter in PANEL_LETTERS if letter not in panel_letters_present]
    if missing_panels:
        failures.append("Missing panel letters: " + ", ".join(missing_panels))
    duplicate_panels = [letter for letter in PANEL_LETTERS if panel_letter_counts.get(letter, 0) > 1]
    if duplicate_panels:
        failures.append("Duplicate panel letters: " + ", ".join(duplicate_panels))
    return {
        "passed": not failures,
        "failures": failures,
        "required_text_hits": required_hits,
        "panel_letters_present": panel_letters_present,
        "panel_letter_counts": {letter: panel_letter_counts.get(letter, 0) for letter in PANEL_LETTERS},
        "text_item_count": len(text_values),
    }


def check_semantic_layers(shape_names: list[str]) -> dict:
    semantic_layers = sorted(
        name.removeprefix(PPT_LAYER_PREFIX)
        for name in shape_names
        if name.startswith(PPT_LAYER_PREFIX)
    )
    semantic_layer_set = set(semantic_layers)
    missing_layers = sorted(REQUIRED_PPT_SEMANTIC_LAYERS - semantic_layer_set)
    failures = []
    if missing_layers:
        failures.append("Missing PPTX semantic layer names: " + ", ".join(missing_layers))
    return {
        "passed": not failures,
        "failures": failures,
        "semantic_layers_present": semantic_layers,
        "missing_semantic_layers": missing_layers,
        "semantic_layer_count": len(semantic_layer_set),
    }


def audit_pptx(path: Path) -> dict:
    failures = []
    try:
        xml, slides, media = read_pptx_xml(path)
    except Exception as exc:
        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "pptx": str(path),
            "summary": {"passed": False, "failure_count": 1, "failures": [f"Could not read PPTX: {exc}"]},
            "checks": {},
        }
    text_values = extract_text(xml)
    shape_names = extract_shape_names(xml)
    checks = {
        "native_structure": check_native_structure(xml),
        "raster_scope": check_raster_scope(xml, media),
        "semantic_text": check_semantic_text(text_values),
        "semantic_layers": check_semantic_layers(shape_names),
        "slides": {"passed": bool(slides), "failures": [] if slides else ["No slide XML found"], "slide_count": len(slides)},
    }
    for name, check in checks.items():
        failures.extend(f"{name}: {failure}" for failure in check.get("failures", []))
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "pptx": str(path),
        "summary": {"passed": not failures, "failure_count": len(failures), "failures": failures},
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    report = audit_pptx(args.pptx)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    if report["summary"]["failures"]:
        print("; ".join(report["summary"]["failures"]))
    return 0 if report["summary"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
