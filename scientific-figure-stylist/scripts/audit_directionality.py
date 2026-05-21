#!/usr/bin/env python
"""Audit arrow and directed-line metadata for generated schematics."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


REQUIRED_ROLES = {
    "demo_crystal_lattice": {"transport", "callout"},
    "demo_fluid_streamlines": {"flow_field", "callout"},
    "demo_explanation_flow": {"process", "feedback", "confidence_axis"},
    "demo_metal_multiscale": {"force", "scale_transition", "callout"},
}


LEFT_TO_RIGHT_ROLES = {"process", "confidence_axis", "transport", "secretion", "scale_transition"}
MIN_LENGTH_BY_FIGURE = {
    "demo_fluid_streamlines": 0.35,
}


def audit_manifest(manifest: dict) -> dict:
    figures = manifest.get("figures", {})
    figure_reports = []
    warnings = []

    for figure_name, payload in sorted(figures.items()):
        arrows = payload.get("arrows", [])
        figure_warnings = []
        if not arrows:
            figure_warnings.append("No directed arrows recorded for this figure")

        roles = {arrow.get("role") for arrow in arrows}
        missing = REQUIRED_ROLES.get(figure_name, set()) - roles
        if missing:
            figure_warnings.append(f"Missing required directional roles: {', '.join(sorted(missing))}")

        for index, arrow in enumerate(arrows):
            role = arrow.get("role") or "unlabeled"
            length = float(arrow.get("length") or 0)
            dx = float(arrow.get("dx") or 0)
            start = arrow.get("start")
            end = arrow.get("end")
            if not start or not end:
                figure_warnings.append(f"Arrow {index} has missing start/end")
            min_length = MIN_LENGTH_BY_FIGURE.get(figure_name, 1.8)
            if length < min_length:
                figure_warnings.append(f"Arrow {index} is too short to read direction reliably")
            if role == "unlabeled":
                figure_warnings.append(f"Arrow {index} has no semantic role")
            if role in LEFT_TO_RIGHT_ROLES and dx <= 0:
                figure_warnings.append(f"Arrow {index} role {role} should read left-to-right but has dx={dx}")

        figure_reports.append(
            {
                "figure": figure_name,
                "arrow_count": len(arrows),
                "roles": sorted(role for role in roles if role),
                "warnings": figure_warnings,
            }
        )
        warnings.extend(f"{figure_name}: {warning}" for warning in figure_warnings)

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "figure_count": len(figures),
            "arrow_count": sum(len(payload.get("arrows", [])) for payload in figures.values()),
            "warning_count": len(warnings),
            "warnings": warnings,
        },
        "figures": figure_reports,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    report = audit_manifest(manifest)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {args.out}")
    if report["summary"]["warnings"]:
        print("; ".join(report["summary"]["warnings"]))
    return 1 if report["summary"]["warning_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
