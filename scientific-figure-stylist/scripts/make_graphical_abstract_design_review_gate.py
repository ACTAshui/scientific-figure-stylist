#!/usr/bin/env python
"""Write a machine-readable human visual-design review gate."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from make_graphical_abstract_confirmation_packet import FIGURE_NAME, machine_summary


REQUIRED_REVIEW_ARTIFACTS = [
    f"{FIGURE_NAME}.png",
    "design_confirmation_board.png",
    "design_zoom_inspection_sheet.png",
    "visual_acceptance_revision_matrix.md",
    "semantic_layer_matrix.md",
    "semantic_layer_matrix.json",
    "narrative_storyboard.md",
    "narrative_storyboard.json",
    "quality_gate.json",
    "pptx_editability_audit.json",
]

SUPPORTING_REVIEW_ARTIFACTS = [
    f"{FIGURE_NAME}.pptx",
    f"{FIGURE_NAME}.svg",
    f"{FIGURE_NAME}.pdf",
    "review_index.html",
    "review_index_audit.json",
    "confirmation_packet.md",
    "confirmation_evidence.json",
    "design_decision_sheet.md",
    "artifact_hash_manifest.json",
    "style_seed_candidate.json",
    "style_contract_promotion_plan.md",
    "goal_completion_audit.json",
]


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def path_exists(bundle: Path, filename: str) -> bool:
    return (bundle / filename).exists()


def style_value(style: dict, path: list[str], default: object = None) -> object:
    current: object = style
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return default if current is None else current


def check_passed(style: dict, path: list[str]) -> bool:
    value = style_value(style, path, {})
    return isinstance(value, dict) and value.get("passed") is True


def ppt_layer_semantics_passed(style: dict) -> bool:
    layers = style_value(style, ["pptx_layer_semantics"], {})
    if not isinstance(layers, dict) or not layers:
        return False
    return all(isinstance(check, dict) and check.get("passed") is True for check in layers.values())


def decision_status(bundle: Path) -> tuple[str, bool]:
    decision_path = bundle / "design_decision.json"
    if not decision_path.exists():
        return "pending_user_design_confirmation", False
    decision = read_json(decision_path)
    if decision.get("decision") == "accept_current_visual_direction" and decision.get("accepted") is True:
        return "accepted_current_visual_direction", True
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return "revision_requested", True
    return "unrecognized_design_decision", True


def evidence(status: bool, source: str, detail: str) -> dict:
    return {
        "source": source,
        "passed": bool(status),
        "detail": detail,
    }


def criterion(
    criterion_id: str,
    label: str,
    decision_question: str,
    review_artifacts: list[str],
    evidence_items: list[dict],
    human_status: str,
) -> dict:
    machine_passed = all(item["passed"] for item in evidence_items)
    return {
        "id": criterion_id,
        "label": label,
        "machine_status": "passed" if machine_passed else "failed",
        "human_status": "pending_user_judgment" if machine_passed and human_status == "pending_user_design_confirmation" else human_status,
        "decision_question": decision_question,
        "review_artifacts": review_artifacts,
        "machine_evidence_sources": [item["source"] for item in evidence_items],
        "machine_evidence": evidence_items,
    }


def build_criteria(bundle: Path, summary: dict, human_status: str) -> list[dict]:
    style = summary.get("style_metrics", {})
    quality = summary.get("quality_gate", {})
    manifest = read_json(bundle / "artifact_hash_manifest.json")
    manifest_summary = manifest.get("summary", {})
    layer_matrix = read_json(bundle / "semantic_layer_matrix.json")
    layer_summary = layer_matrix.get("summary", {})
    layer_manifest = read_json(bundle / "layer_manifest.json")
    style_basis = layer_manifest.get("style_basis", {})
    ppt_self_correction = layer_manifest.get("ppt_self_correction", {})
    script_dir = Path(__file__).resolve().parent
    decision_script = script_dir / "record_graphical_abstract_design_decision.py"
    core_identity_artifacts = [
        f"{FIGURE_NAME}.png",
        f"{FIGURE_NAME}.pptx",
        f"{FIGURE_NAME}.svg",
        f"{FIGURE_NAME}.pdf",
        "design_confirmation_board.png",
        "design_zoom_inspection_sheet.png",
        "visual_acceptance_revision_matrix.md",
        "layer_manifest.json",
        "quality_gate.json",
        "pptx_editability_audit.json",
        "directionality_audit.json",
        "schematic_audit.json",
    ]
    missing_identity_artifacts = [name for name in core_identity_artifacts if not path_exists(bundle, name)]
    manifest_complete = (
        manifest_summary.get("core_artifacts_complete") is True
        and manifest_summary.get("missing_artifact_count") == 0
    )

    return [
        criterion(
            "advanced_visual_narrative",
            "Advanced visual narrative",
            "Does the full image read as a rich metal-fatigue research introduction rather than a decorated list?",
            [
                f"{FIGURE_NAME}.png",
                "design_confirmation_board.png",
                "design_zoom_inspection_sheet.png",
                "visual_acceptance_revision_matrix.md",
                "narrative_storyboard.md",
            ],
            [
                evidence(quality.get("passed") is True, "quality_gate.json summary.passed", "Overall graphical-abstract quality gate."),
                evidence(
                    check_passed(style, ["user_style_alignment"]),
                    "quality_gate.json checks.user_style_alignment",
                    "User metal-fatigue style contract alignment.",
                ),
                evidence(
                    path_exists(bundle, "design_confirmation_board.png"),
                    "design_confirmation_board.png",
                    "Side-by-side human review board exists.",
                ),
            ],
            human_status,
        ),
        criterion(
            "nature_guided_visual_direction",
            "Nature-guided drawing direction",
            "Does the drawing use the Nature playbook as broad-claim and evidence-chain guidance without copying a protected journal layout?",
            [
                f"{FIGURE_NAME}.png",
                "design_confirmation_board.png",
                "narrative_storyboard.md",
                "layer_manifest.json",
            ],
            [
                evidence(
                    style_basis.get("nature_reference") == "nature-portfolio-playbook",
                    "layer_manifest.json style_basis.nature_reference",
                    "Nature playbook is recorded as the editorial drawing-direction source.",
                ),
                evidence(
                    style_basis.get("nature_visual_direction") == "broad-reader-claim-supported-by-evidence-chain",
                    "layer_manifest.json style_basis.nature_visual_direction",
                    "Nature guidance is translated into a broad reader claim supported by evidence chain.",
                ),
                evidence(
                    "do not copy" in str(style_basis.get("nature_usage_policy", "")).lower(),
                    "layer_manifest.json style_basis.nature_usage_policy",
                    "The manifest explicitly forbids copying a Nature layout.",
                ),
            ],
            human_status,
        ),
        criterion(
            "anti_flowchart_composition",
            "Anti-flowchart composition",
            "Does the candidate avoid a sparse four-step workflow and instead use dense scientific evidence bands?",
            [f"{FIGURE_NAME}.png", "design_confirmation_board.png", "visual_acceptance_revision_matrix.md"],
            [
                evidence(
                    check_passed(style, ["not_flowchart_like"]),
                    "quality_gate.json checks.not_flowchart_like",
                    "Composite anti-flowchart check.",
                ),
                evidence(
                    check_passed(style, ["main_canvas_fullness"]),
                    "quality_gate.json checks.main_canvas_fullness",
                    "Canvas fullness supports figure-like composition.",
                ),
            ],
            human_status,
        ),
        criterion(
            "parallel_evidence_band_fullness",
            "Parallel evidence-band fullness",
            "Are the horizontal DIC/SEM/CT/evidence bands visually filled across the main canvas?",
            [f"{FIGURE_NAME}.png", "design_confirmation_board.png", "design_zoom_inspection_sheet.png"],
            [
                evidence(
                    check_passed(style, ["parallel_band_fullness"]),
                    "quality_gate.json checks.parallel_band_fullness",
                    "Horizontal evidence-band layout check.",
                ),
                evidence(
                    check_passed(style, ["visual_parallel_band_occupancy"]),
                    "quality_gate.json checks.visual_parallel_band_occupancy",
                    "Rendered segment coverage check.",
                ),
            ],
            human_status,
        ),
        criterion(
            "metal_anchor_prominence",
            "Metal anchor prominence",
            "Does the metal specimen / CT component dominate the left-side physical story?",
            [f"{FIGURE_NAME}.png", "design_zoom_inspection_sheet.png"],
            [
                evidence(
                    check_passed(style, ["metal_anchor_prominence"]),
                    "quality_gate.json checks.metal_anchor_prominence",
                    "Dominant engineering anchor check.",
                ),
                evidence(
                    path_exists(bundle, "design_zoom_inspection_sheet.png"),
                    "design_zoom_inspection_sheet.png",
                    "Local close-read crop sheet exists.",
                ),
            ],
            human_status,
        ),
        criterion(
            "left_to_right_causality",
            "Left-to-right evidence-to-prediction causality",
            "Does the eye move from experiment evidence to features, model reasoning, and fatigue-life output?",
            [f"{FIGURE_NAME}.png", "design_confirmation_board.png", "directionality_audit.json"],
            [
                evidence(
                    check_passed(style, ["left_to_right_narrative_flow"]),
                    "quality_gate.json checks.left_to_right_narrative_flow",
                    "Narrative arrow direction and span check.",
                ),
                evidence(
                    summary.get("directionality", {}).get("warning_count") == 0,
                    "directionality_audit.json summary.warning_count",
                    "Directionality audit has no warnings.",
                ),
            ],
            human_status,
        ),
        criterion(
            "ppt_layout_self_correction",
            "PPT layout self-correction",
            "Does the PowerPoint version show independent editable-layout judgment instead of copying Nature or flattening the design?",
            [
                f"{FIGURE_NAME}.pptx",
                "semantic_layer_matrix.md",
                "pptx_editability_audit.json",
                "layer_manifest.json",
            ],
            [
                evidence(
                    ppt_self_correction.get("policy") == "self-correct-editable-ppt-structure-do-not-copy-nature-layout",
                    "layer_manifest.json ppt_self_correction.policy",
                    "PPT correction policy is recorded.",
                ),
                evidence(
                    len(ppt_self_correction.get("applied_corrections", [])) >= 3,
                    "layer_manifest.json ppt_self_correction.applied_corrections",
                    "PPT-specific corrections are listed.",
                ),
                evidence(
                    ppt_layer_semantics_passed(style),
                    "quality_gate.json checks.pptx_layer_semantics",
                    "PowerPoint remains editable by semantic layer after correction.",
                ),
            ],
            human_status,
        ),
        criterion(
            "ppt_svg_semantic_layer_editability",
            "PPT/SVG semantic layer editability",
            "Can a reviewer edit scientific roles separately in PowerPoint and SVG?",
            [
                f"{FIGURE_NAME}.pptx",
                f"{FIGURE_NAME}.svg",
                "semantic_layer_matrix.md",
                "semantic_layer_matrix.json",
            ],
            [
                evidence(
                    ppt_layer_semantics_passed(style),
                    "quality_gate.json checks.pptx_layer_semantics",
                    "PowerPoint named semantic-layer checks.",
                ),
                evidence(
                    check_passed(style, ["svg_editability"]),
                    "quality_gate.json checks.svg_editability",
                    "SVG vector/text/named-layer editability.",
                ),
                evidence(
                    layer_summary.get("passed") is True and not layer_summary.get("missing_roles"),
                    "semantic_layer_matrix.json summary.passed",
                    "Per-role PPT/SVG layer matrix.",
                ),
            ],
            human_status,
        ),
        criterion(
            "texture_subasset_policy",
            "Texture sub-asset policy",
            "Are SEM/CT textures local movable sub-assets with vector companions rather than a flattened full-canvas bitmap?",
            [f"{FIGURE_NAME}.pptx", f"{FIGURE_NAME}.svg", "design_zoom_inspection_sheet.png"],
            [
                evidence(
                    check_passed(style, ["texture_vector_companions"]),
                    "quality_gate.json checks.texture_vector_companions",
                    "Texture companion vector detail check.",
                ),
                evidence(
                    check_passed(style, ["svg_editability"]),
                    "quality_gate.json checks.svg_editability",
                    "SVG image count and editability policy.",
                ),
            ],
            human_status,
        ),
        criterion(
            "text_layout_hygiene",
            "Text layout hygiene",
            "Do labels stay readable and non-overlapping in the board, zoom sheet, PPTX, and SVG?",
            ["design_confirmation_board.png", "design_zoom_inspection_sheet.png", f"{FIGURE_NAME}.pptx"],
            [
                evidence(
                    check_passed(style, ["text_layout_hygiene"]),
                    "quality_gate.json checks.text_layout_hygiene",
                    "PPT text box width and overlap check.",
                ),
                evidence(
                    path_exists(bundle, "design_confirmation_board.png") and path_exists(bundle, "design_zoom_inspection_sheet.png"),
                    "design board and zoom sheet",
                    "Human text review visuals exist.",
                ),
            ],
            human_status,
        ),
        criterion(
            "candidate_identity_traceability",
            "Candidate identity traceability",
            "Can acceptance be bound to exact visual-decision artifacts before promoting the style?",
            [
                "artifact_hash_manifest.json",
                "style_seed_candidate.json",
                "style_contract_promotion_plan.md",
                "design_decision_sheet.md",
            ],
            [
                evidence(
                    manifest_complete or not missing_identity_artifacts,
                    "record_graphical_abstract_design_decision.py candidate_identity",
                    "Core visual-decision artifacts are present for acceptance-bound hashes.",
                ),
                evidence(
                    decision_script.exists(),
                    "record_graphical_abstract_design_decision.py",
                    "Decision recorder exists and binds acceptance to candidate artifact hashes.",
                ),
                evidence(
                    manifest_complete or not path_exists(bundle, "artifact_hash_manifest.json"),
                    "artifact_hash_manifest.json summary",
                    "Optional manifest is complete when present; record script remains the acceptance identity source.",
                ),
            ],
            human_status,
        ),
    ]


def command_paths(bundle: Path) -> dict:
    script_dir = Path(__file__).resolve().parent
    bundle_path = bundle.resolve().as_posix()
    decision_script = (script_dir / "record_graphical_abstract_design_decision.py").as_posix()
    finalizer_script = (script_dir / "finalize_graphical_abstract_after_acceptance.py").as_posix()
    applier_script = (script_dir / "apply_graphical_abstract_style_contract.py").as_posix()
    goal_script = (script_dir / "audit_graphical_abstract_goal_completion.py").as_posix()
    decision_path = (bundle / "design_decision.json").resolve().as_posix()
    finalization_report = (bundle / "post_acceptance_finalization_report.json").resolve().as_posix()
    application_report = (bundle / "style_contract_application_report.json").resolve().as_posix()
    goal_report = (bundle / "goal_completion_audit.json").resolve().as_posix()
    return {
        "record_acceptance_command": (
            f"python {decision_script} {bundle_path} --decision accept_current_visual_direction "
            f"--reviewer user --notes \"Accepted as the reusable metal-fatigue introduction style.\""
        ),
        "record_revision_command": (
            f"python {decision_script} {bundle_path} --decision request_visual_revision "
            f"--reviewer user --notes \"Describe the required visual revision.\""
        ),
        "finalize_after_acceptance_command": (
            f"python {finalizer_script} {bundle_path} --design-decision {decision_path} --out {finalization_report}"
        ),
        "apply_style_contract_command": f"python {applier_script} {bundle_path} --out {application_report}",
        "run_goal_completion_audit_command": f"python {goal_script} {bundle_path} --out {goal_report}",
    }


def build_gate(bundle: Path) -> dict:
    summary = machine_summary(bundle)
    human_status, decision_exists = decision_status(bundle)
    criteria = build_criteria(bundle, summary, human_status)
    missing_required = [filename for filename in REQUIRED_REVIEW_ARTIFACTS if not path_exists(bundle, filename)]
    failed_criteria = [item["id"] for item in criteria if item["machine_status"] != "passed"]
    machine_gate_passed = not missing_required and not failed_criteria
    actions = command_paths(bundle)
    pending_user_gate = ["user_design_confirmation"] if human_status == "pending_user_design_confirmation" else []

    all_review_artifacts = REQUIRED_REVIEW_ARTIFACTS + SUPPORTING_REVIEW_ARTIFACTS
    artifact_records = {
        filename: {
            "path": str((bundle / filename).resolve()),
            "exists": path_exists(bundle, filename),
            "required": filename in REQUIRED_REVIEW_ARTIFACTS,
        }
        for filename in all_review_artifacts
    }
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "summary": {
            "machine_gate_passed": machine_gate_passed,
            "ready_for_human_design_confirmation": machine_gate_passed and human_status == "pending_user_design_confirmation",
            "human_confirmation_status": human_status,
            "decision_record_exists": decision_exists,
            "criteria_count": len(criteria),
            "criteria_machine_passed_count": len(criteria) - len(failed_criteria),
            "failed_criteria": failed_criteria,
            "required_review_artifacts": REQUIRED_REVIEW_ARTIFACTS,
            "missing_review_artifacts": missing_required,
            "pending_user_gate": pending_user_gate,
        },
        "review_artifacts": artifact_records,
        "criteria": criteria,
        "decision_actions": {
            **actions,
            "post_acceptance_sequence": "\n".join(
                [
                    actions["finalize_after_acceptance_command"],
                    actions["apply_style_contract_command"],
                    actions["run_goal_completion_audit_command"],
                ]
            ),
        },
    }


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    actions = report["decision_actions"]
    lines = [
        "# Human Visual Design Review Gate",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "## Status",
        "",
        f"- Machine gate passed: `{str(summary['machine_gate_passed']).lower()}`",
        f"- Ready for human design confirmation: `{str(summary['ready_for_human_design_confirmation']).lower()}`",
        f"- Human confirmation status: `{summary['human_confirmation_status']}`",
        f"- Pending user gate: `{', '.join(summary['pending_user_gate']) if summary['pending_user_gate'] else 'none'}`",
        f"- Missing review artifacts: `{', '.join(summary['missing_review_artifacts']) if summary['missing_review_artifacts'] else 'none'}`",
        "",
    ]
    if not summary["decision_record_exists"]:
        lines.extend(["design_decision.json is intentionally absent until explicit user acceptance or revision request.", ""])
    else:
        lines.extend(["`design_decision.json` is present; verify candidate hashes before refreshing accepted evidence.", ""])

    lines.extend(
        [
            "## Review Artifacts",
            "",
            "- `ct_dic_fatigue_graphical_abstract.png`",
            "- `design_confirmation_board.png`",
            "- `design_zoom_inspection_sheet.png`",
            "- `visual_acceptance_revision_matrix.md`",
            "- `semantic_layer_matrix.md`",
            "- `semantic_layer_matrix.json`",
            "- `narrative_storyboard.md`",
            "- `narrative_storyboard.json`",
            "- `review_index.html`",
            "- `review_index_audit.json`",
            "- `design_decision_sheet.md`",
            "",
            "## Human Criteria",
            "",
            "| Criterion | Machine status | Human status | Review artifacts | Decision question |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for item in report["criteria"]:
        artifacts = ", ".join(f"`{name}`" for name in item["review_artifacts"])
        lines.append(
            f"| `{item['id']}` | `{item['machine_status']}` | `{item['human_status']}` | "
            f"{artifacts} | {item['decision_question']} |"
        )
    lines.extend(
        [
            "",
            "## Decision Actions",
            "",
            "Record acceptance:",
            "",
            "```bash",
            actions["record_acceptance_command"],
            "```",
            "",
            "Record revision request:",
            "",
            "```bash",
            actions["record_revision_command"],
            "```",
            "",
            "Post-acceptance sequence:",
            "",
            "```bash",
            actions["post_acceptance_sequence"],
            "```",
            "",
            "Finalizer alone is not goal completion; the accepted style contract must be applied and the goal audit rerun.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_design_review_gate(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_gate(bundle)
    json_path = out_json or bundle / "design_review_gate.json"
    md_path = out_md or bundle / "design_review_gate.md"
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

    report = write_design_review_gate(args.bundle, args.out_json, args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'design_review_gate.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'design_review_gate.md'}")
    return 0 if report["summary"]["machine_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
