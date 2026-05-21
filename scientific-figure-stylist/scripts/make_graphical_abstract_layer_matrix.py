#!/usr/bin/env python
"""Write a PPT/SVG semantic-layer matrix for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


REQUIRED_ROLES = [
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

PPT_LAYER_PREFIX = "ppt-layer-"
SVG_LAYER_PREFIX = "svg-layer-"


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def unique_role_set(values: object) -> set[str]:
    if not isinstance(values, list):
        return set()
    return {str(value) for value in values}


def semantic_layer_sources(quality: dict) -> tuple[set[str], set[str]]:
    checks = quality.get("checks", {})
    ppt_layers = (
        checks.get("pptx_layer_semantics", {})
        .get("semantic_layers", {})
        .get("semantic_layers_present", [])
    )
    svg_layers = checks.get("svg_editability", {}).get("semantic_layers_present", [])
    return unique_role_set(ppt_layers), unique_role_set(svg_layers)


def build_matrix(bundle: Path) -> dict:
    quality_path = bundle / "quality_gate.json"
    quality = read_json(quality_path)
    ppt_present, svg_present = semantic_layer_sources(quality)

    rows = []
    for role in REQUIRED_ROLES:
        in_ppt = role in ppt_present
        in_svg = role in svg_present
        if in_ppt and in_svg:
            status = "present_in_ppt_and_svg"
        elif in_ppt:
            status = "missing_svg_layer"
        elif in_svg:
            status = "missing_ppt_layer"
        else:
            status = "missing_ppt_and_svg_layers"
        rows.append(
            {
                "role": role,
                "ppt_layer": f"{PPT_LAYER_PREFIX}{role}",
                "svg_layer": f"{SVG_LAYER_PREFIX}{role}",
                "ppt_present": in_ppt,
                "svg_present": in_svg,
                "status": status,
            }
        )

    missing_roles = [
        row["role"]
        for row in rows
        if not row["ppt_present"] or not row["svg_present"]
    ]
    both_present_count = sum(1 for row in rows if row["ppt_present"] and row["svg_present"])
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "quality_gate_path": str(quality_path.resolve()),
        "summary": {
            "passed": bool(quality) and not missing_roles,
            "required_role_count": len(REQUIRED_ROLES),
            "ppt_present_count": len(ppt_present.intersection(REQUIRED_ROLES)),
            "svg_present_count": len(svg_present.intersection(REQUIRED_ROLES)),
            "both_present_count": both_present_count,
            "missing_roles": missing_roles,
        },
        "rows": rows,
        "decision_gate": {
            "design_decision_path": str((bundle / "design_decision.json").resolve()),
            "design_decision_exists": (bundle / "design_decision.json").exists(),
            "note": "design_decision.json is intentionally absent until explicit user acceptance or revision request.",
        },
    }


def yes_no(value: bool) -> str:
    return "yes" if value else "no"


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    gate = report["decision_gate"]
    lines = [
        "# PPT/SVG Semantic Layer Matrix",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        f"Quality gate: `{report['quality_gate_path']}`",
        "",
        "## Summary",
        "",
        f"- Passed: `{summary['passed']}`",
        f"- Required roles: `{summary['required_role_count']}`",
        f"- Present in PPT: `{summary['ppt_present_count']}`",
        f"- Present in SVG: `{summary['svg_present_count']}`",
        f"- Present in both: `{summary['both_present_count']}`",
        f"- Missing roles: `{', '.join(summary['missing_roles']) if summary['missing_roles'] else 'none'}`",
        "",
        "## Matrix",
        "",
        "| Scientific role | PPT named layer | PPT present | SVG named layer | SVG present | Status |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            "| "
            f"`{row['role']}` | "
            f"`{row['ppt_layer']}` | "
            f"{yes_no(row['ppt_present'])} | "
            f"`{row['svg_layer']}` | "
            f"{yes_no(row['svg_present'])} | "
            f"`{row['status']}` |"
        )
    lines.extend(
        [
            "",
            "## Decision Gate",
            "",
            f"- Decision record: `{gate['design_decision_path']}`",
            f"- Decision record exists: `{gate['design_decision_exists']}`",
            f"- {gate['note']}",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_layer_matrix(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_matrix(bundle)
    json_path = out_json or bundle / "semantic_layer_matrix.json"
    md_path = out_md or bundle / "semantic_layer_matrix.md"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(report, md_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--out-md", type=Path)
    args = parser.parse_args()

    report = write_layer_matrix(args.bundle, args.out_json, args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'semantic_layer_matrix.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'semantic_layer_matrix.md'}")
    if not report["summary"]["passed"]:
        missing = ", ".join(report["summary"]["missing_roles"]) or "quality_gate.json"
        print(f"missing_roles: {missing}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
