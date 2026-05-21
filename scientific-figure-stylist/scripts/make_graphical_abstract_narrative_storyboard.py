#!/usr/bin/env python
"""Write a left-to-right narrative storyboard for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


STAGES = [
    {
        "id": "material_anchor",
        "label": "Material anchor",
        "claim": "Start with the physical metal specimen / CT geometry as the engineering object under fatigue.",
        "roles": ["engineering_structure"],
        "human_review_question": "Does the left side establish a dominant metal-fatigue object before any model language appears?",
    },
    {
        "id": "field_evidence",
        "label": "DIC field evidence",
        "claim": "Show full-field deformation evidence as the first experimental readout.",
        "roles": ["dic_field", "parallel_evidence_bands"],
        "human_review_question": "Does the DIC band read as measured strain evidence rather than decoration?",
    },
    {
        "id": "multiscale_evidence",
        "label": "SEM / CT multiscale evidence",
        "claim": "Add local crack, striation, and internal-damage evidence from SEM and micro-CT texture panels.",
        "roles": ["multiscale_evidence_stack", "evidence_textures"],
        "human_review_question": "Do the SEM/CT panels enrich the mechanism story without becoming a whole-canvas bitmap?",
    },
    {
        "id": "experiment_traces",
        "label": "Experiment traces",
        "claim": "Connect raw observations to crack-growth and loading traces.",
        "roles": ["experiment_traces"],
        "human_review_question": "Do the small curves/traces make the evidence quantitative enough for a research-introduction figure?",
    },
    {
        "id": "feature_reasoning",
        "label": "Feature reasoning",
        "claim": "Transform evidence into feature streams and feature-importance interpretation.",
        "roles": ["feature_streams", "feature_interpretation"],
        "human_review_question": "Does the middle of the image clearly show evidence becoming model-ready features?",
    },
    {
        "id": "model_reasoning",
        "label": "Model reasoning",
        "claim": "Show the learning or inference layer as a reasoning bridge, not a disconnected AI icon.",
        "roles": ["model_reasoning"],
        "human_review_question": "Does the model panel feel causally connected to the measurements and features?",
    },
    {
        "id": "prediction_output",
        "label": "Prediction output",
        "claim": "End with fatigue-life / damage prediction as the consequence of the evidence chain.",
        "roles": ["prediction"],
        "human_review_question": "Does the right side resolve the story into a fatigue outcome or prediction?",
    },
]


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def semantic_roles(bundle: Path) -> dict[str, dict]:
    matrix = read_json(bundle / "semantic_layer_matrix.json")
    rows = {}
    for row in matrix.get("rows", []):
        role = row.get("role")
        if role:
            rows[str(role)] = row
    return rows


def build_storyboard(bundle: Path) -> dict:
    quality = read_json(bundle / "quality_gate.json")
    checks = quality.get("checks", {})
    flow = checks.get("left_to_right_narrative_flow", {})
    layer_rows = semantic_roles(bundle)

    stages = []
    missing_stage_ids = []
    uneditable_stage_ids = []
    for order, stage in enumerate(STAGES, start=1):
        role_rows = [layer_rows.get(role, {}) for role in stage["roles"]]
        missing_roles = [role for role, row in zip(stage["roles"], role_rows) if not row]
        uneditable_roles = [
            role
            for role, row in zip(stage["roles"], role_rows)
            if row and row.get("status") != "present_in_ppt_and_svg"
        ]
        editable = not missing_roles and not uneditable_roles
        if missing_roles:
            missing_stage_ids.append(stage["id"])
        if uneditable_roles:
            uneditable_stage_ids.append(stage["id"])
        stages.append(
            {
                "order": order,
                "id": stage["id"],
                "label": stage["label"],
                "claim": stage["claim"],
                "roles": stage["roles"],
                "ppt_layers": [f"ppt-layer-{role}" for role in stage["roles"] if role not in missing_roles],
                "svg_layers": [f"svg-layer-{role}" for role in stage["roles"] if role not in missing_roles],
                "missing_roles": missing_roles,
                "uneditable_roles": uneditable_roles,
                "editable_in_ppt_and_svg": editable,
                "human_review_question": stage["human_review_question"],
            }
        )

    flow_required = [
        "has_early_evidence_flow",
        "has_evidence_to_model",
        "has_feature_to_model_or_matrix",
        "has_model_to_prediction",
    ]
    missing_flow_checks = [key for key in flow_required if flow.get(key) is not True]
    flow_passed = flow.get("passed") is True and not missing_flow_checks
    all_editable = not missing_stage_ids and not uneditable_stage_ids
    passed = bool(quality) and flow_passed and all_editable and len(stages) >= 7
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "quality_gate_path": str((bundle / "quality_gate.json").resolve()),
        "semantic_layer_matrix_path": str((bundle / "semantic_layer_matrix.json").resolve()),
        "summary": {
            "passed": passed,
            "stage_count": len(stages),
            "left_to_right_flow_passed": flow_passed,
            "all_stage_roles_editable": all_editable,
            "missing_stage_ids": missing_stage_ids,
            "uneditable_stage_ids": uneditable_stage_ids,
            "missing_flow_checks": missing_flow_checks,
        },
        "flow_evidence": {
            "narrative_arrow_count": flow.get("narrative_arrow_count", 0),
            "rightward_arrow_count": flow.get("rightward_arrow_count", 0),
            "rightward_ratio": flow.get("rightward_ratio", 0.0),
            "x_span": flow.get("x_span", 0.0),
            "has_early_evidence_flow": flow.get("has_early_evidence_flow") is True,
            "has_evidence_to_model": flow.get("has_evidence_to_model") is True,
            "has_feature_to_model_or_matrix": flow.get("has_feature_to_model_or_matrix") is True,
            "has_model_to_prediction": flow.get("has_model_to_prediction") is True,
        },
        "stages": stages,
        "decision_gate": {
            "design_decision_path": str((bundle / "design_decision.json").resolve()),
            "design_decision_exists": (bundle / "design_decision.json").exists(),
            "note": "design_decision.json is intentionally absent until explicit user acceptance or revision request.",
        },
    }


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    flow = report["flow_evidence"]
    gate = report["decision_gate"]
    lines = [
        "# Metal-Fatigue Narrative Storyboard",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "## Summary",
        "",
        f"- Passed: `{summary['passed']}`",
        f"- Stage count: `{summary['stage_count']}`",
        f"- Left-to-right flow passed: `{summary['left_to_right_flow_passed']}`",
        f"- All stage roles editable in PPT/SVG: `{summary['all_stage_roles_editable']}`",
        f"- Missing stages: `{', '.join(summary['missing_stage_ids']) if summary['missing_stage_ids'] else 'none'}`",
        f"- Uneditable stages: `{', '.join(summary['uneditable_stage_ids']) if summary['uneditable_stage_ids'] else 'none'}`",
        "",
        "## Flow Evidence",
        "",
        f"- Narrative arrows: `{flow['narrative_arrow_count']}`",
        f"- Rightward arrows: `{flow['rightward_arrow_count']}`",
        f"- Rightward ratio: `{flow['rightward_ratio']}`",
        f"- X span: `{flow['x_span']}`",
        f"- Evidence to model: `{flow['has_evidence_to_model']}`",
        f"- Model to prediction: `{flow['has_model_to_prediction']}`",
        "",
        "## Storyboard",
        "",
        "| Order | Stage | Claim | PPT layers | SVG layers | Human review question |",
        "| ---: | --- | --- | --- | --- | --- |",
    ]
    for stage in report["stages"]:
        ppt = ", ".join(f"`{value}`" for value in stage["ppt_layers"])
        svg = ", ".join(f"`{value}`" for value in stage["svg_layers"])
        lines.append(
            f"| {stage['order']} | `{stage['id']}` | {stage['claim']} | {ppt} | {svg} | {stage['human_review_question']} |"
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


def write_storyboard(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_storyboard(bundle)
    json_path = out_json or bundle / "narrative_storyboard.json"
    md_path = out_md or bundle / "narrative_storyboard.md"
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

    report = write_storyboard(args.bundle, args.out_json, args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'narrative_storyboard.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'narrative_storyboard.md'}")
    if not report["summary"]["passed"]:
        failures = report["summary"]["missing_stage_ids"] + report["summary"]["uneditable_stage_ids"] + report["summary"]["missing_flow_checks"]
        print("failed: " + ", ".join(failures or ["narrative_storyboard"]))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
