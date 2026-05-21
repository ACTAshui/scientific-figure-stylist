#!/usr/bin/env python
"""Write a PPT-specific self-correction report for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


POLICY = "self-correct-editable-ppt-structure-do-not-copy-nature-layout"
REQUIRED_CORRECTIONS = {
    "claim_title_shortened",
    "feature_importance_spacing",
    "model_prediction_alignment",
    "second_texture_layer_named_for_ppt_selection",
}


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def status(passed: bool) -> str:
    return "passed" if passed else "failed"


def check_item(
    item_id: str,
    label: str,
    item_status: str,
    evidence: str,
    correction_basis: str,
) -> dict:
    return {
        "id": item_id,
        "label": label,
        "status": item_status,
        "evidence": evidence,
        "correction_basis": correction_basis,
    }


def build_report(bundle: Path) -> dict:
    manifest = read_json(bundle / "layer_manifest.json")
    pptx = read_json(bundle / "pptx_editability_audit.json")
    quality = read_json(bundle / "quality_gate.json")
    readiness = read_json(bundle / "readiness_pending.json")
    gate = read_json(bundle / "design_review_gate.json")

    style_basis = manifest.get("style_basis", {})
    ppt_self = manifest.get("ppt_self_correction", {})
    pptx_checks = pptx.get("checks", {})
    quality_checks = quality.get("checks", {})
    text = quality_checks.get("text_layout_hygiene", {})
    ppt_semantic = quality_checks.get("pptx_layer_semantics", {}).get("semantic_layers", {})
    raster = pptx_checks.get("raster_scope", {})
    native = pptx_checks.get("native_structure", {})
    semantic_layers = pptx_checks.get("semantic_layers", {})
    pending = readiness.get("summary", {}).get("pending_requirements", [])
    applied = set(ppt_self.get("applied_corrections", []))

    nature_guard_ok = (
        style_basis.get("nature_reference") == "nature-portfolio-playbook"
        and "do not copy protected figure layouts" in style_basis.get("nature_usage_policy", "")
        and ppt_self.get("policy") == POLICY
    )
    applied_ok = REQUIRED_CORRECTIONS.issubset(applied)
    native_ok = native.get("passed") is True
    semantic_ok = (
        semantic_layers.get("passed") is True
        and ppt_semantic.get("semantic_layer_count") == 10
        and not ppt_semantic.get("missing_semantic_layers")
    )
    text_ok = text.get("passed") is True and text.get("too_narrow_count") == 0 and text.get("overlap_count") == 0
    raster_ok = (
        raster.get("passed") is True
        and 1 <= int(raster.get("picture_count", 0)) <= 4
        and float(raster.get("max_picture_area_fraction", 1.0)) < 0.35
        and float(raster.get("total_picture_area_fraction", 1.0)) < 0.18
    )
    human_boundary_ok = pending == ["user_design_confirmation"] and not (bundle / "design_decision.json").exists()

    checks = [
        check_item(
            "nature_layout_copy_guard",
            "Nature layout copy guard",
            status(nature_guard_ok),
            (
                f"nature_reference={style_basis.get('nature_reference')}; "
                f"nature_usage_policy={style_basis.get('nature_usage_policy')}; "
                f"ppt_policy={ppt_self.get('policy')}"
            ),
            "Nature is used as broad-reader evidence-chain guidance only; PPT geometry is independently corrected.",
        ),
        check_item(
            "applied_corrections_recorded",
            "Applied corrections recorded",
            status(applied_ok),
            f"applied_corrections={', '.join(ppt_self.get('applied_corrections', []))}",
            "The manifest records the concrete PPT layout corrections that were made after visual review.",
        ),
        check_item(
            "native_ppt_structure",
            "Native PPT structure",
            status(native_ok),
            f"shape_count={native.get('shape_count')}; connector_count={native.get('connector_count')}",
            "The slide remains editable as native PowerPoint geometry instead of a flattened bitmap.",
        ),
        check_item(
            "ppt_semantic_layer_selectability",
            "PPT semantic layer selectability",
            status(semantic_ok),
            (
                f"semantic_layer_count={ppt_semantic.get('semantic_layer_count')}; "
                f"missing={', '.join(ppt_semantic.get('missing_semantic_layers') or []) or 'none'}"
            ),
            "PowerPoint users can select objects by scientific role through named `ppt-layer-*` objects.",
        ),
        check_item(
            "ppt_text_layout_hygiene",
            "PPT text layout hygiene",
            status(text_ok),
            (
                f"text_box_count={text.get('text_box_count')}; "
                f"too_narrow_count={text.get('too_narrow_count')}; overlap_count={text.get('overlap_count')}"
            ),
            "The lower feature/model/prediction labels were checked as editable text boxes, not copied layout art.",
        ),
        check_item(
            "raster_scope_as_movable_subassets",
            "Raster scope as movable sub-assets",
            status(raster_ok),
            (
                f"picture_count={raster.get('picture_count')}; media_count={raster.get('media_count')}; "
                f"max_picture_area_fraction={raster.get('max_picture_area_fraction')}; "
                f"total_picture_area_fraction={raster.get('total_picture_area_fraction')}"
            ),
            "Raster content stays limited to SEM/CT texture sub-assets that can be moved or replaced in PPT.",
        ),
        check_item(
            "human_ppt_decision_boundary",
            "Human PPT decision boundary",
            "needs_human_judgment" if human_boundary_ok else "failed",
            (
                f"pending_requirements={', '.join(pending) or 'none'}; "
                f"decision_record_exists={(bundle / 'design_decision.json').exists()}"
            ),
            "The report can prove editable PPT self-correction, but only the user can accept the visual direction.",
        ),
    ]

    failed = [item["id"] for item in checks if item["status"] == "failed"]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "summary": {
            "passed": not failed,
            "failed_check_count": len(failed),
            "failed_checks": failed,
            "mode": ppt_self.get("mode"),
            "policy": ppt_self.get("policy"),
            "design_gate_ppt_status": next(
                (
                    item.get("machine_status")
                    for item in gate.get("criteria", [])
                    if isinstance(item, dict) and item.get("id") == "ppt_layout_self_correction"
                ),
                "missing",
            ),
            "pending_user_gate": pending,
            "decision_record_exists": (bundle / "design_decision.json").exists(),
            "not_a_design_decision": True,
        },
        "checks": checks,
        "decision_safety": {
            "does_not_create_design_decision": True,
            "design_decision_path": str((bundle / "design_decision.json").resolve()),
            "message": "This PPT self-correction report is not a design decision.",
        },
    }


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    lines = [
        "# PPT Self-Correction Report",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "This is not a design decision. It documents independent PPT layout judgement and editable PowerPoint structure before user acceptance.",
        "",
        "## Summary",
        "",
        f"- Passed: `{summary['passed']}`",
        f"- Mode: `{summary['mode']}`",
        f"- Policy: `{summary['policy']}`",
        f"- Design gate PPT status: `{summary['design_gate_ppt_status']}`",
        f"- Pending user gate: `{', '.join(summary['pending_user_gate']) or 'none'}`",
        f"- Failed checks: `{', '.join(summary['failed_checks']) or 'none'}`",
        "",
        "## Checks",
        "",
        "| Check | Status | Evidence | Correction basis |",
        "| --- | --- | --- | --- |",
    ]
    for item in report["checks"]:
        evidence = str(item["evidence"]).replace("|", "/")
        basis = str(item["correction_basis"]).replace("|", "/")
        lines.append(f"| {item['label']} | `{item['status']}` | {evidence} | {basis} |")
    lines.extend(
        [
            "",
            "`design_decision.json` remains absent until explicit user acceptance or revision request.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_ppt_self_correction_report(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_report(bundle)
    json_path = out_json or bundle / "ppt_self_correction_report.json"
    md_path = out_md or bundle / "ppt_self_correction_report.md"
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

    report = write_ppt_self_correction_report(args.bundle, out_json=args.out_json, out_md=args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'ppt_self_correction_report.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'ppt_self_correction_report.md'}")
    return 0 if report["summary"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
