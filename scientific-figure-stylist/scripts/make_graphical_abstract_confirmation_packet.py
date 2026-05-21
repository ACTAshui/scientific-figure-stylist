#!/usr/bin/env python
"""Write a final human-confirmation packet for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"


LOCALIZED_DECISION_PROMPTS = {
    "accept_reply_zh": "接受当前视觉方向",
    "revision_reply_zh": "需要修改：<说明具体视觉问题>",
    "accept_reply_en": "accept_current_visual_direction",
    "revision_reply_en": "request_visual_revision",
    "safety_note": "This is a user-facing reply prompt only; it does not create design_decision.json.",
}


ARTIFACTS = {
    "preview_png": f"{FIGURE_NAME}.png",
    "editable_pptx": f"{FIGURE_NAME}.pptx",
    "editable_svg": f"{FIGURE_NAME}.svg",
    "review_board": "design_confirmation_board.png",
    "zoom_inspection_sheet": "design_zoom_inspection_sheet.png",
    "acceptance_matrix": "visual_acceptance_revision_matrix.md",
    "design_review_gate": "design_review_gate.md",
    "design_review_gate_json": "design_review_gate.json",
    "narrative_storyboard": "narrative_storyboard.md",
    "narrative_storyboard_json": "narrative_storyboard.json",
    "quality_gate": "quality_gate.json",
    "pptx_editability": "pptx_editability_audit.json",
    "readiness": "readiness_pending.json",
}

OPTIONAL_ARTIFACTS = {
    "prompt_plan": "prompt_plan.json",
    "design_decision": "design_decision.json",
    "design_decision_sheet": "design_decision_sheet.md",
    "design_decision_sheet_image": "design_decision_sheet.png",
    "semantic_layer_matrix": "semantic_layer_matrix.md",
    "semantic_layer_matrix_json": "semantic_layer_matrix.json",
    "visual_self_critique": "visual_self_critique.md",
    "visual_self_critique_json": "visual_self_critique.json",
    "ppt_self_correction_report": "ppt_self_correction_report.md",
    "ppt_self_correction_report_json": "ppt_self_correction_report.json",
    "objective_completion_matrix": "objective_completion_matrix.md",
    "objective_completion_matrix_json": "objective_completion_matrix.json",
    "preacceptance_safety_audit": "preacceptance_safety_audit.md",
    "preacceptance_safety_audit_json": "preacceptance_safety_audit.json",
    "confirmation_handoff_audit": "confirmation_handoff_audit.md",
    "confirmation_handoff_audit_json": "confirmation_handoff_audit.json",
    "completion_evidence_audit": "completion_evidence_audit.md",
    "completion_evidence_audit_json": "completion_evidence_audit.json",
    "post_acceptance_dry_run_audit": "post_acceptance_dry_run_audit.md",
    "post_acceptance_dry_run_audit_json": "post_acceptance_dry_run_audit.json",
    "style_seed_candidate": "style_seed_candidate.json",
    "contract_promotion_plan": "style_contract_promotion_plan.json",
    "contract_promotion_plan_markdown": "style_contract_promotion_plan.md",
    "style_contract_application_report": "style_contract_application_report.json",
    "post_acceptance_runbook": "post_acceptance_finalization_runbook.md",
    "goal_completion_audit": "goal_completion_audit.json",
    "artifact_hash_manifest": "artifact_hash_manifest.json",
    "review_index": "review_index.html",
    "review_index_audit": "review_index_audit.json",
    "review_index_browser_snapshot": "review_index_browser_snapshot.png",
    "review_index_browser_audit": "review_index_browser_audit.json",
}


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def artifact_table(bundle: Path) -> dict:
    table = {}
    for key, filename in {**ARTIFACTS, **OPTIONAL_ARTIFACTS}.items():
        path = bundle / filename
        table[key] = {
            "filename": filename,
            "path": str(path.resolve()),
            "exists": path.exists(),
            "size_bytes": path.stat().st_size if path.exists() else 0,
            "required": key in ARTIFACTS,
        }
    return table


def revision_decision(bundle: Path) -> dict:
    decision = read_json(bundle / "design_decision.json")
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return decision
    return {}


def design_decision_state(bundle: Path, revision: dict | None = None) -> str:
    if revision:
        return "visual_revision_requested"
    if (bundle / "design_decision.json").exists():
        return "accepted_current_visual_direction"
    return "pending_user_design_confirmation"


def nature_ppt_review(bundle: Path) -> dict:
    manifest = read_json(bundle / "layer_manifest.json")
    design_gate = read_json(bundle / "design_review_gate.json")
    style_basis = manifest.get("style_basis", {})
    ppt_self_correction = manifest.get("ppt_self_correction", {})
    criteria = {
        item.get("id"): item.get("machine_status")
        for item in design_gate.get("criteria", [])
        if isinstance(item, dict)
    }
    return {
        "nature_reference": style_basis.get("nature_reference", "missing"),
        "nature_visual_direction": style_basis.get("nature_visual_direction", "missing"),
        "nature_usage_policy": style_basis.get("nature_usage_policy", "missing"),
        "ppt_layout_policy": ppt_self_correction.get("policy", "missing"),
        "ppt_applied_corrections": ppt_self_correction.get("applied_corrections", []),
        "design_gate_criteria": {
            "nature_guided_visual_direction": criteria.get("nature_guided_visual_direction", "missing"),
            "ppt_layout_self_correction": criteria.get("ppt_layout_self_correction", "missing"),
        },
    }


def machine_summary(bundle: Path) -> dict:
    quality = read_json(bundle / "quality_gate.json")
    pptx = read_json(bundle / "pptx_editability_audit.json")
    readiness = read_json(bundle / "readiness_pending.json")
    direction = read_json(bundle / "directionality_audit.json")
    schematic = read_json(bundle / "schematic_audit.json")
    prompt = read_json(bundle / "prompt_plan.json")
    goal_completion = read_json(bundle / "goal_completion_audit.json")
    quality_summary = quality.get("summary", {})
    pptx_summary = pptx.get("summary", {})
    readiness_summary = readiness.get("summary", {})
    direction_summary = direction.get("summary", {})
    schematic_summary = schematic.get("summary", {})
    prompt_summary = prompt.get("summary", {})
    artifacts = artifact_table(bundle)

    missing_artifacts = [key for key, record in artifacts.items() if record["required"] and not record["exists"]]
    failed_requirements = readiness_summary.get("failed_requirements", [])
    pending_requirements = readiness_summary.get("pending_requirements", [])
    machine_ready = (
        not missing_artifacts
        and quality_summary.get("passed") is True
        and pptx_summary.get("passed") is True
        and int(direction_summary.get("warning_count", 1)) == 0
        and int(schematic_summary.get("warning_count", 1)) == 0
        and int(readiness_summary.get("failed_requirement_count", 1)) == 0
    )

    revision = revision_decision(bundle)
    decision_state = design_decision_state(bundle, revision)
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "decision_state": decision_state,
        "artifacts": artifacts,
        "missing_artifacts": missing_artifacts,
        "machine_ready_for_human_review": machine_ready,
        "ready_for_completion": bool(readiness_summary.get("ready_for_completion")),
        "pending_requirements": pending_requirements,
        "failed_requirements": failed_requirements,
        "quality_gate": quality_summary,
        "pptx_editability": pptx_summary,
        "directionality": direction_summary,
        "schematic_visual_audit": schematic_summary,
        "readiness": readiness_summary,
        "goal_completion_audit": {
            "ready_for_goal_completion": goal_completion.get("ready_for_goal_completion"),
            "completion_blocker": goal_completion.get("completion_blocker"),
            "summary": goal_completion.get("summary", {}),
        },
        "prompt_understanding": {
            "summary": prompt_summary,
            "quality_gate_check": quality.get("checks", {}).get("prompt_understanding", {}),
        },
        "style_metrics": {
            "user_style_alignment": quality.get("checks", {}).get("user_style_alignment", {}),
            "parallel_band_fullness": quality.get("checks", {}).get("parallel_band_fullness", {}),
            "visual_parallel_band_occupancy": quality.get("checks", {}).get("visual_parallel_band_occupancy", {}),
            "main_canvas_fullness": quality.get("checks", {}).get("main_canvas_fullness", {}),
            "metal_anchor_prominence": quality.get("checks", {}).get("metal_anchor_prominence", {}),
            "left_to_right_narrative_flow": quality.get("checks", {}).get("left_to_right_narrative_flow", {}),
            "svg_editability": quality.get("checks", {}).get("svg_editability", {}),
            "texture_vector_companions": quality.get("checks", {}).get("texture_vector_companions", {}),
            "pptx_layer_semantics": quality.get("checks", {}).get("pptx_layer_semantics", {}),
            "ppt_editability": quality.get("checks", {}).get("ppt_editability", {}),
            "text_layout_hygiene": quality.get("checks", {}).get("text_layout_hygiene", {}),
            "not_flowchart_like": quality.get("checks", {}).get("not_flowchart_like", {}),
        },
        "nature_ppt_review": nature_ppt_review(bundle),
    }
    summary["human_review_gate"] = human_review_gate(
        bundle,
        machine_ready,
        bool(readiness_summary.get("ready_for_completion")),
        pending_requirements,
        failed_requirements,
        revision=revision,
        decision_state=decision_state,
    )
    return summary


def human_review_gate(
    bundle: Path,
    machine_ready: bool,
    ready_for_completion: bool,
    pending_requirements: list[str],
    failed_requirements: list[str],
    *,
    revision: dict | None = None,
    decision_state: str = "",
) -> dict:
    readiness_script = Path(__file__).with_name("audit_graphical_abstract_readiness.py").resolve().as_posix()
    decision_script = Path(__file__).with_name("record_graphical_abstract_design_decision.py").resolve().as_posix()
    zoom_script = Path(__file__).with_name("make_graphical_abstract_zoom_inspection_sheet.py").resolve().as_posix()
    matrix_script = Path(__file__).with_name("make_graphical_abstract_acceptance_matrix.py").resolve().as_posix()
    layer_matrix_script = Path(__file__).with_name("make_graphical_abstract_layer_matrix.py").resolve().as_posix()
    storyboard_script = Path(__file__).with_name("make_graphical_abstract_narrative_storyboard.py").resolve().as_posix()
    design_gate_script = Path(__file__).with_name("make_graphical_abstract_design_review_gate.py").resolve().as_posix()
    visual_self_critique_script = Path(__file__).with_name("make_graphical_abstract_visual_self_critique.py").resolve().as_posix()
    ppt_self_correction_script = Path(__file__).with_name("make_graphical_abstract_ppt_self_correction_report.py").resolve().as_posix()
    objective_matrix_script = Path(__file__).with_name("make_graphical_abstract_objective_completion_matrix.py").resolve().as_posix()
    preacceptance_safety_script = Path(__file__).with_name("make_graphical_abstract_preacceptance_safety_audit.py").resolve().as_posix()
    confirmation_handoff_audit_script = Path(__file__).with_name("make_graphical_abstract_confirmation_handoff_audit.py").resolve().as_posix()
    completion_evidence_audit_script = Path(__file__).with_name("make_graphical_abstract_completion_evidence_audit.py").resolve().as_posix()
    post_acceptance_dry_run_script = Path(__file__).with_name("make_graphical_abstract_post_acceptance_dry_run_audit.py").resolve().as_posix()
    style_seed_script = Path(__file__).with_name("make_graphical_abstract_style_seed_candidate.py").resolve().as_posix()
    decision_sheet_script = Path(__file__).with_name("make_graphical_abstract_design_decision_sheet.py").resolve().as_posix()
    decision_sheet_image_script = Path(__file__).with_name("make_graphical_abstract_design_decision_sheet_image.py").resolve().as_posix()
    review_index_script = Path(__file__).with_name("make_graphical_abstract_review_index.py").resolve().as_posix()
    review_index_audit_script = Path(__file__).with_name("audit_graphical_abstract_review_index.py").resolve().as_posix()
    review_index_browser_script = Path(__file__).with_name("make_graphical_abstract_review_index_browser_snapshot.py").resolve().as_posix()
    promotion_plan_script = Path(__file__).with_name("make_graphical_abstract_contract_promotion_plan.py").resolve().as_posix()
    style_contract_applier_script = Path(__file__).with_name("apply_graphical_abstract_style_contract.py").resolve().as_posix()
    runbook_script = Path(__file__).with_name("make_graphical_abstract_post_acceptance_runbook.py").resolve().as_posix()
    goal_audit_script = Path(__file__).with_name("audit_graphical_abstract_goal_completion.py").resolve().as_posix()
    artifact_manifest_script = Path(__file__).with_name("make_graphical_abstract_artifact_manifest.py").resolve().as_posix()
    finalizer_script = Path(__file__).with_name("finalize_graphical_abstract_after_acceptance.py").resolve().as_posix()
    bundle_path = bundle.resolve().as_posix()
    readiness_out = (bundle / "readiness_pending.json").resolve().as_posix()
    decision_out = (bundle / "design_decision.json").resolve().as_posix()
    zoom_out = (bundle / "design_zoom_inspection_sheet.png").resolve().as_posix()
    matrix_out = (bundle / "visual_acceptance_revision_matrix.md").resolve().as_posix()
    layer_matrix_md = (bundle / "semantic_layer_matrix.md").resolve().as_posix()
    layer_matrix_json = (bundle / "semantic_layer_matrix.json").resolve().as_posix()
    storyboard_md = (bundle / "narrative_storyboard.md").resolve().as_posix()
    storyboard_json = (bundle / "narrative_storyboard.json").resolve().as_posix()
    design_gate_md = (bundle / "design_review_gate.md").resolve().as_posix()
    design_gate_json = (bundle / "design_review_gate.json").resolve().as_posix()
    visual_self_critique_md = (bundle / "visual_self_critique.md").resolve().as_posix()
    visual_self_critique_json = (bundle / "visual_self_critique.json").resolve().as_posix()
    ppt_self_correction_md = (bundle / "ppt_self_correction_report.md").resolve().as_posix()
    ppt_self_correction_json = (bundle / "ppt_self_correction_report.json").resolve().as_posix()
    objective_matrix_md = (bundle / "objective_completion_matrix.md").resolve().as_posix()
    objective_matrix_json = (bundle / "objective_completion_matrix.json").resolve().as_posix()
    preacceptance_safety_md = (bundle / "preacceptance_safety_audit.md").resolve().as_posix()
    preacceptance_safety_json = (bundle / "preacceptance_safety_audit.json").resolve().as_posix()
    confirmation_handoff_audit_md = (bundle / "confirmation_handoff_audit.md").resolve().as_posix()
    confirmation_handoff_audit_json = (bundle / "confirmation_handoff_audit.json").resolve().as_posix()
    completion_evidence_audit_md = (bundle / "completion_evidence_audit.md").resolve().as_posix()
    completion_evidence_audit_json = (bundle / "completion_evidence_audit.json").resolve().as_posix()
    post_acceptance_dry_run_audit_md = (bundle / "post_acceptance_dry_run_audit.md").resolve().as_posix()
    post_acceptance_dry_run_audit_json = (bundle / "post_acceptance_dry_run_audit.json").resolve().as_posix()
    decision_sheet_out = (bundle / "design_decision_sheet.md").resolve().as_posix()
    decision_sheet_image_out = (bundle / "design_decision_sheet.png").resolve().as_posix()
    review_index_out = (bundle / "review_index.html").resolve().as_posix()
    review_index_audit_out = (bundle / "review_index_audit.json").resolve().as_posix()
    review_index_browser_snapshot = (bundle / "review_index_browser_snapshot.png").resolve().as_posix()
    review_index_browser_audit = (bundle / "review_index_browser_audit.json").resolve().as_posix()
    style_seed_out = (bundle / "style_seed_candidate.json").resolve().as_posix()
    promotion_plan_json = (bundle / "style_contract_promotion_plan.json").resolve().as_posix()
    promotion_plan_md = (bundle / "style_contract_promotion_plan.md").resolve().as_posix()
    style_contract_application_report = (bundle / "style_contract_application_report.json").resolve().as_posix()
    runbook_out = (bundle / "post_acceptance_finalization_runbook.md").resolve().as_posix()
    goal_audit_out = (bundle / "goal_completion_audit.json").resolve().as_posix()
    artifact_manifest_out = (bundle / "artifact_hash_manifest.json").resolve().as_posix()
    finalization_report_out = (bundle / "post_acceptance_finalization_report.json").resolve().as_posix()
    if revision is None:
        revision = revision_decision(bundle)
    if not decision_state:
        decision_state = design_decision_state(bundle, revision)
    if revision:
        status = "revision_requested"
    elif failed_requirements or not machine_ready:
        status = "blocked_by_machine_requirements"
    elif ready_for_completion:
        status = "accepted_completion_ready"
    elif "user_design_confirmation" in pending_requirements:
        status = "pending_user_design_confirmation"
    else:
        status = "pending_review"
    return {
        "status": status,
        "decision_state": decision_state,
        "revision_notes": revision.get("notes", ""),
        "revision_record_path": decision_out if revision else "",
        "acceptance_record_required": "Explicit user acceptance of the current candidate visual direction.",
        "revision_record_required": "If rejected, record the named visual issue before regenerating the bundle.",
        "decision_record_path": decision_out,
        "design_decision_sheet_path": decision_sheet_out,
        "design_decision_sheet_image_path": decision_sheet_image_out,
        "review_index_path": review_index_out,
        "review_index_audit_path": review_index_audit_out,
        "review_index_browser_snapshot_path": review_index_browser_snapshot,
        "review_index_browser_audit_path": review_index_browser_audit,
        "zoom_inspection_sheet_path": zoom_out,
        "acceptance_matrix_path": matrix_out,
        "semantic_layer_matrix_path": layer_matrix_md,
        "semantic_layer_matrix_json_path": layer_matrix_json,
        "narrative_storyboard_path": storyboard_md,
        "narrative_storyboard_json_path": storyboard_json,
        "design_review_gate_path": design_gate_md,
        "design_review_gate_json_path": design_gate_json,
        "visual_self_critique_path": visual_self_critique_md,
        "visual_self_critique_json_path": visual_self_critique_json,
        "ppt_self_correction_report_path": ppt_self_correction_md,
        "ppt_self_correction_report_json_path": ppt_self_correction_json,
        "objective_completion_matrix_path": objective_matrix_md,
        "objective_completion_matrix_json_path": objective_matrix_json,
        "preacceptance_safety_audit_path": preacceptance_safety_md,
        "preacceptance_safety_audit_json_path": preacceptance_safety_json,
        "confirmation_handoff_audit_path": confirmation_handoff_audit_md,
        "confirmation_handoff_audit_json_path": confirmation_handoff_audit_json,
        "completion_evidence_audit_path": completion_evidence_audit_md,
        "completion_evidence_audit_json_path": completion_evidence_audit_json,
        "post_acceptance_dry_run_audit_path": post_acceptance_dry_run_audit_md,
        "post_acceptance_dry_run_audit_json_path": post_acceptance_dry_run_audit_json,
        "style_seed_candidate_path": style_seed_out,
        "contract_promotion_plan_path": promotion_plan_json,
        "contract_promotion_plan_markdown_path": promotion_plan_md,
        "style_contract_application_report_path": style_contract_application_report,
        "post_acceptance_runbook_path": runbook_out,
        "goal_completion_audit_path": goal_audit_out,
        "artifact_hash_manifest_path": artifact_manifest_out,
        "post_acceptance_finalization_report_path": finalization_report_out,
        "decision_options": [
            "accept_current_visual_direction",
            "request_visual_revision",
        ],
        "localized_decision_prompts": LOCALIZED_DECISION_PROMPTS,
        "acceptance_criteria": [
            "Reads as a high-end metal-fatigue research introduction image, not a simple flowchart.",
            "Preserves a left-to-right evidence-to-model-to-prediction narrative.",
            "Shows a dominant metal specimen plus DIC, SEM, CT, feature, model, and fatigue outcome evidence.",
            "Keeps the main canvas visually filled with horizontal evidence bands.",
            "Maintains PPT/SVG layered editability with raster/imagegen limited to movable texture sub-assets.",
        ],
        "make_zoom_inspection_sheet_command": f"python {zoom_script} {bundle_path} --out {zoom_out}",
        "make_acceptance_matrix_command": f"python {matrix_script} {bundle_path} --out {matrix_out}",
        "make_semantic_layer_matrix_command": (
            f"python {layer_matrix_script} {bundle_path} "
            f"--out-md {layer_matrix_md} --out-json {layer_matrix_json}"
        ),
        "make_narrative_storyboard_command": (
            f"python {storyboard_script} {bundle_path} "
            f"--out-md {storyboard_md} --out-json {storyboard_json}"
        ),
        "make_design_review_gate_command": (
            f"python {design_gate_script} {bundle_path} "
            f"--out-md {design_gate_md} --out-json {design_gate_json}"
        ),
        "make_visual_self_critique_command": (
            f"python {visual_self_critique_script} {bundle_path} "
            f"--out-md {visual_self_critique_md} --out-json {visual_self_critique_json}"
        ),
        "make_ppt_self_correction_report_command": (
            f"python {ppt_self_correction_script} {bundle_path} "
            f"--out-md {ppt_self_correction_md} --out-json {ppt_self_correction_json}"
        ),
        "make_objective_completion_matrix_command": (
            f"python {objective_matrix_script} {bundle_path} "
            f"--out-md {objective_matrix_md} --out-json {objective_matrix_json}"
        ),
        "make_preacceptance_safety_audit_command": (
            f"python {preacceptance_safety_script} {bundle_path} "
            f"--out-md {preacceptance_safety_md} --out-json {preacceptance_safety_json}"
        ),
        "make_confirmation_handoff_audit_command": (
            f"python {confirmation_handoff_audit_script} {bundle_path} "
            f"--out-md {confirmation_handoff_audit_md} --out-json {confirmation_handoff_audit_json}"
        ),
        "make_completion_evidence_audit_command": (
            f"python {completion_evidence_audit_script} {bundle_path} "
            f"--out-md {completion_evidence_audit_md} --out-json {completion_evidence_audit_json}"
        ),
        "make_post_acceptance_dry_run_audit_command": (
            f"python {post_acceptance_dry_run_script} {bundle_path} "
            f"--out-md {post_acceptance_dry_run_audit_md} --out-json {post_acceptance_dry_run_audit_json}"
        ),
        "make_contract_promotion_plan_command": (
            f"python {promotion_plan_script} {bundle_path} "
            f"--out-json {promotion_plan_json} --out-md {promotion_plan_md}"
        ),
        "apply_style_contract_command": (
            f"python {style_contract_applier_script} {bundle_path} "
            f"--out {style_contract_application_report}"
        ),
        "make_post_acceptance_runbook_command": f"python {runbook_script} {bundle_path} --out {runbook_out}",
        "record_acceptance_command": (
            f"python {decision_script} {bundle_path} --decision accept_current_visual_direction "
            f"--reviewer user --notes \"Accepted as the reusable metal-fatigue introduction style.\""
        ),
        "record_revision_command": (
            f"python {decision_script} {bundle_path} --decision request_visual_revision "
            f"--reviewer user --notes \"Describe the required visual revision.\""
        ),
        "record_localized_acceptance_command": (
            f"python {decision_script} {bundle_path} --decision \"{LOCALIZED_DECISION_PROMPTS['accept_reply_zh']}\" "
            f"--reviewer user --notes \"Accepted as the reusable metal-fatigue introduction style.\""
        ),
        "record_localized_revision_command": (
            f"python {decision_script} {bundle_path} --decision \"{LOCALIZED_DECISION_PROMPTS['revision_reply_zh']}\" "
            "--reviewer user"
        ),
        "record_localized_revision_command_requires_replacement": True,
        "make_style_seed_candidate_command": f"python {style_seed_script} {bundle_path} --out {style_seed_out}",
        "make_design_decision_sheet_command": f"python {decision_sheet_script} {bundle_path} --out {decision_sheet_out}",
        "make_design_decision_sheet_image_command": (
            f"python {decision_sheet_image_script} {bundle_path} --out {decision_sheet_image_out}"
        ),
        "make_review_index_command": f"python {review_index_script} {bundle_path} --out {review_index_out}",
        "audit_review_index_command": f"python {review_index_audit_script} {bundle_path} --out {review_index_audit_out}",
        "make_review_index_browser_snapshot_command": (
            f"python {review_index_browser_script} {bundle_path} "
            f"--out-png {review_index_browser_snapshot} --out-json {review_index_browser_audit}"
        ),
        "run_goal_completion_audit_command": f"python {goal_audit_script} {bundle_path} --out {goal_audit_out}",
        "make_artifact_hash_manifest_command": f"python {artifact_manifest_script} {bundle_path} --out {artifact_manifest_out}",
        "run_readiness_audit_command": f"python {readiness_script} {bundle_path} --out {readiness_out} --design-decision {decision_out}",
        "finalize_after_acceptance_command": f"python {finalizer_script} {bundle_path} --design-decision {decision_out} --out {finalization_report_out}",
        "post_acceptance_command": (
            f"python {finalizer_script} {bundle_path} --design-decision {decision_out} --out {finalization_report_out}\n"
            f"python {style_contract_applier_script} {bundle_path} --out {style_contract_application_report}"
        ),
    }


def md_link(record: dict, label: str) -> str:
    path = Path(record["path"]).as_posix()
    return f"[{label}]({path})"


def yes_no(value: bool) -> str:
    return "yes" if value else "no"


def write_markdown(summary: dict, out: Path) -> None:
    artifacts = summary["artifacts"]
    style = summary["style_metrics"]
    ppt_semantic_layers = style.get("pptx_layer_semantics", {}).get("semantic_layers", {})
    prompt = summary["prompt_understanding"]
    readiness = summary["readiness"]
    goal_completion = summary["goal_completion_audit"]
    pending = summary["pending_requirements"]
    failed = summary["failed_requirements"]
    human_gate = summary["human_review_gate"]
    nature_ppt = summary.get("nature_ppt_review", {})
    nature_criteria = nature_ppt.get("design_gate_criteria", {})

    lines = [
        "# Metal-Fatigue Graphical Abstract Confirmation Packet",
        "",
        f"Generated: {summary['generated_at']}",
        f"Bundle: `{summary['bundle']}`",
        "",
        "## Visuals",
        "",
        f"![candidate preview]({Path(artifacts['preview_png']['path']).as_posix()})",
        "",
        f"![design confirmation board]({Path(artifacts['review_board']['path']).as_posix()})",
        "",
        f"![zoom inspection sheet]({Path(artifacts['zoom_inspection_sheet']['path']).as_posix()})",
        "",
        "## Decision Status",
        "",
        f"- Machine evidence ready for human review: **{yes_no(summary['machine_ready_for_human_review'])}**",
        f"- Ready for goal completion: **{yes_no(summary['ready_for_completion'])}**",
        f"- Pending requirements: `{', '.join(pending) if pending else 'none'}`",
        f"- Failed requirements: `{', '.join(failed) if failed else 'none'}`",
        "",
        "The remaining gate should be visual/design acceptance of this exact candidate. If the design is accepted, record `design_decision.json`, run the post-acceptance finalizer, apply the accepted style contract, and verify the goal audit; if not, record the named visual issue and regenerate this packet after revision.",
        "",
        "## 中文设计确认",
        "",
        f"- 如果接受当前候选图，请直接回复：`{human_gate['localized_decision_prompts']['accept_reply_zh']}`",
        f"- 如果需要修改，请直接回复：`{human_gate['localized_decision_prompts']['revision_reply_zh']}`",
        "- 这只是给用户的回复提示，不会自动创建 `design_decision.json`；只有记录脚本在明确决定后才会写入决定记录。",
        "",
        "## Human Review Gate",
        "",
        f"- Current status: `{human_gate['status']}`",
        f"- Decision state: `{human_gate['decision_state']}`",
        f"- Revision notes: `{human_gate.get('revision_notes') or 'none'}`",
        f"- Acceptance record required: {human_gate['acceptance_record_required']}",
        f"- Revision record required: {human_gate['revision_record_required']}",
        f"- Decision record path: `{human_gate['decision_record_path']}`",
        f"- Design decision sheet: `{human_gate['design_decision_sheet_path']}`",
        f"- Design decision sheet image: `{human_gate['design_decision_sheet_image_path']}`",
        f"- Review index: `{human_gate['review_index_path']}`",
        f"- Review index audit: `{human_gate['review_index_audit_path']}`",
        f"- Browser-rendered review snapshot: `{human_gate['review_index_browser_snapshot_path']}`",
        f"- Browser-rendered review audit: `{human_gate['review_index_browser_audit_path']}`",
        f"- Zoom inspection sheet: `{human_gate['zoom_inspection_sheet_path']}`",
        f"- Acceptance / revision matrix: `{human_gate['acceptance_matrix_path']}`",
        f"- PPT/SVG semantic layer matrix: `{human_gate['semantic_layer_matrix_path']}`",
        f"- PPT/SVG semantic layer matrix JSON: `{human_gate['semantic_layer_matrix_json_path']}`",
        f"- Narrative storyboard: `{human_gate['narrative_storyboard_path']}`",
        f"- Narrative storyboard JSON: `{human_gate['narrative_storyboard_json_path']}`",
        f"- Human visual design-review gate: `{human_gate['design_review_gate_path']}`",
        f"- Human visual design-review gate JSON: `{human_gate['design_review_gate_json_path']}`",
        f"- Visual self-critique: `{human_gate['visual_self_critique_path']}`",
        f"- Visual self-critique JSON: `{human_gate['visual_self_critique_json_path']}`",
        f"- PPT self-correction report: `{human_gate['ppt_self_correction_report_path']}`",
      f"- PPT self-correction report JSON: `{human_gate['ppt_self_correction_report_json_path']}`",
      f"- Objective completion matrix: `{human_gate['objective_completion_matrix_path']}`",
      f"- Objective completion matrix JSON: `{human_gate['objective_completion_matrix_json_path']}`",
      f"- Pre-acceptance safety audit: `{human_gate['preacceptance_safety_audit_path']}`",
    f"- Pre-acceptance safety audit JSON: `{human_gate['preacceptance_safety_audit_json_path']}`",
    f"- Confirmation handoff audit: `{human_gate['confirmation_handoff_audit_path']}`",
    f"- Confirmation handoff audit JSON: `{human_gate['confirmation_handoff_audit_json_path']}`",
    f"- Completion evidence audit: `{human_gate['completion_evidence_audit_path']}`",
    f"- Completion evidence audit JSON: `{human_gate['completion_evidence_audit_json_path']}`",
    f"- Post-acceptance dry-run audit: `{human_gate['post_acceptance_dry_run_audit_path']}`",
    f"- Post-acceptance dry-run audit JSON: `{human_gate['post_acceptance_dry_run_audit_json_path']}`",
    f"- Style seed candidate: `{human_gate['style_seed_candidate_path']}`",
        f"- Contract promotion plan: `{human_gate['contract_promotion_plan_path']}`",
        f"- Style contract application report: `{human_gate['style_contract_application_report_path']}`",
        f"- Post-acceptance runbook: `{human_gate['post_acceptance_runbook_path']}`",
        f"- Goal completion audit: `{human_gate['goal_completion_audit_path']}`",
        f"- Artifact hash manifest: `{human_gate['artifact_hash_manifest_path']}`",
        f"- Post-acceptance finalization report: `{human_gate['post_acceptance_finalization_report_path']}`",
        "- Accept when:",
        *[f"  - {criterion}" for criterion in human_gate["acceptance_criteria"]],
        "",
        "## Nature / PPT Self-Correction Review",
        "",
        f"- Nature-guided drawing direction: `{nature_ppt.get('nature_reference', 'missing')}`",
        f"- Nature visual contract: `{nature_ppt.get('nature_visual_direction', 'missing')}`",
        f"- Nature use policy: {nature_ppt.get('nature_usage_policy', 'missing')}",
        f"- Nature gate status: `{nature_criteria.get('nature_guided_visual_direction', 'missing')}`",
        f"- PPT layout self-correction: `{nature_ppt.get('ppt_layout_policy', 'missing')}`",
        f"- PPT gate status: `{nature_criteria.get('ppt_layout_self_correction', 'missing')}`",
        f"- PPT applied corrections: `{', '.join(nature_ppt.get('ppt_applied_corrections', [])) or 'none'}`",
        "",
        "Make zoom inspection sheet:",
        "",
        "```bash",
        human_gate["make_zoom_inspection_sheet_command"],
        "```",
        "",
        "Make acceptance / revision matrix:",
        "",
        "```bash",
        human_gate["make_acceptance_matrix_command"],
        "```",
        "",
        "Make PPT/SVG semantic layer matrix:",
        "",
        "```bash",
        human_gate["make_semantic_layer_matrix_command"],
        "```",
        "",
        "Make narrative storyboard:",
        "",
        "```bash",
        human_gate["make_narrative_storyboard_command"],
        "```",
        "",
        "Make human visual design-review gate:",
        "",
        "```bash",
        human_gate["make_design_review_gate_command"],
        "```",
        "",
        "Make visual self-critique:",
        "",
        "```bash",
        human_gate["make_visual_self_critique_command"],
        "```",
        "",
        "Make PPT self-correction report:",
        "",
        "```bash",
        human_gate["make_ppt_self_correction_report_command"],
        "```",
        "",
      "Make objective completion matrix:",
      "",
      "```bash",
      human_gate["make_objective_completion_matrix_command"],
      "```",
      "",
      "Make pre-acceptance safety audit:",
      "",
      "```bash",
      human_gate["make_preacceptance_safety_audit_command"],
      "```",
      "",
    "Make confirmation handoff audit:",
    "",
    "```bash",
    human_gate["make_confirmation_handoff_audit_command"],
    "```",
    "",
    "Make completion evidence audit:",
    "",
    "```bash",
    human_gate["make_completion_evidence_audit_command"],
    "```",
    "",
    "Make post-acceptance dry-run audit:",
    "",
    "```bash",
    human_gate["make_post_acceptance_dry_run_audit_command"],
    "```",
    "",
    "Make post-acceptance runbook:",
        "",
        "```bash",
        human_gate["make_post_acceptance_runbook_command"],
        "```",
        "",
        "Make contract promotion plan:",
        "",
        "```bash",
        human_gate["make_contract_promotion_plan_command"],
        "```",
        "",
        "Apply accepted style contract:",
        "",
        "```bash",
        human_gate["apply_style_contract_command"],
        "```",
        "",
        "Make style seed candidate:",
        "",
        "```bash",
        human_gate["make_style_seed_candidate_command"],
        "```",
        "",
        "Make design decision sheet:",
        "",
        "```bash",
        human_gate["make_design_decision_sheet_command"],
        "```",
        "",
        "Make design decision sheet image:",
        "",
        "```bash",
        human_gate["make_design_decision_sheet_image_command"],
        "```",
        "",
        "Make review index:",
        "",
        "```bash",
        human_gate["make_review_index_command"],
        "```",
        "",
        "Audit review index:",
        "",
        "```bash",
        human_gate["audit_review_index_command"],
        "```",
        "",
        "Make browser-rendered review snapshot:",
        "",
        "```bash",
        human_gate["make_review_index_browser_snapshot_command"],
        "```",
        "",
        "Run goal completion audit:",
        "",
        "```bash",
        human_gate["run_goal_completion_audit_command"],
        "```",
        "",
        "Make artifact hash manifest:",
        "",
        "```bash",
        human_gate["make_artifact_hash_manifest_command"],
        "```",
        "",
        "Finalize after acceptance:",
        "",
        "```bash",
        human_gate["finalize_after_acceptance_command"],
        "```",
        "",
        "Record acceptance:",
        "",
        "```bash",
        human_gate["record_acceptance_command"],
        "```",
        "",
      "Record revision request:",
      "",
      "```bash",
      human_gate["record_revision_command"],
      "```",
      "",
      "Record localized acceptance:",
      "",
      "```bash",
      human_gate["record_localized_acceptance_command"],
      "```",
      "",
      "Record localized revision request:",
      "",
      "```bash",
      human_gate["record_localized_revision_command"],
      "```",
      "",
      "Replace `<说明具体视觉问题>` before running the localized revision command.",
      "",
      "Post-acceptance command sequence:",
        "",
        "```bash",
        human_gate["post_acceptance_command"],
        "```",
        "",
        "Important: finalizer alone is not goal completion; apply the accepted style contract and rerun the goal audit before closure.",
        "",
        "## Editable Artifacts",
        "",
        f"- Preview PNG: {md_link(artifacts['preview_png'], 'open')}",
        f"- Editable PPTX: {md_link(artifacts['editable_pptx'], 'open')}",
        f"- Editable SVG: {md_link(artifacts['editable_svg'], 'open')}",
        f"- Design board: {md_link(artifacts['review_board'], 'open')}",
        f"- Zoom inspection sheet: {md_link(artifacts['zoom_inspection_sheet'], 'open')}",
        f"- Acceptance / revision matrix: {md_link(artifacts['acceptance_matrix'], 'open')}",
        f"- PPT/SVG semantic layer matrix: {md_link(artifacts['semantic_layer_matrix'], 'open')}",
        f"- PPT/SVG semantic layer matrix JSON: {md_link(artifacts['semantic_layer_matrix_json'], 'open')}",
        f"- Narrative storyboard: {md_link(artifacts['narrative_storyboard'], 'open')}",
        f"- Narrative storyboard JSON: {md_link(artifacts['narrative_storyboard_json'], 'open')}",
        f"- Human visual design-review gate: {md_link(artifacts['design_review_gate'], 'open')}",
        f"- Human visual design-review gate JSON: {md_link(artifacts['design_review_gate_json'], 'open')}",
        f"- Visual self-critique: {md_link(artifacts['visual_self_critique'], 'open')}",
        f"- Visual self-critique JSON: {md_link(artifacts['visual_self_critique_json'], 'open')}",
        f"- PPT self-correction report: {md_link(artifacts['ppt_self_correction_report'], 'open')}",
      f"- PPT self-correction report JSON: {md_link(artifacts['ppt_self_correction_report_json'], 'open')}",
      f"- Objective completion matrix: {md_link(artifacts['objective_completion_matrix'], 'open')}",
      f"- Objective completion matrix JSON: {md_link(artifacts['objective_completion_matrix_json'], 'open')}",
      f"- Pre-acceptance safety audit: {md_link(artifacts['preacceptance_safety_audit'], 'open')}",
    f"- Pre-acceptance safety audit JSON: {md_link(artifacts['preacceptance_safety_audit_json'], 'open')}",
    f"- Confirmation handoff audit: {md_link(artifacts['confirmation_handoff_audit'], 'open')}",
    f"- Confirmation handoff audit JSON: {md_link(artifacts['confirmation_handoff_audit_json'], 'open')}",
    f"- Completion evidence audit: {md_link(artifacts['completion_evidence_audit'], 'open')}",
    f"- Completion evidence audit JSON: {md_link(artifacts['completion_evidence_audit_json'], 'open')}",
    f"- Post-acceptance dry-run audit: {md_link(artifacts['post_acceptance_dry_run_audit'], 'open')}",
    f"- Post-acceptance dry-run audit JSON: {md_link(artifacts['post_acceptance_dry_run_audit_json'], 'open')}",
    f"- Design decision sheet: {md_link(artifacts['design_decision_sheet'], 'open')}",
    f"- Design decision sheet image: {md_link(artifacts['design_decision_sheet_image'], 'open')}",
        f"- Review index: {md_link(artifacts['review_index'], 'open')}",
        f"- Review index audit: {md_link(artifacts['review_index_audit'], 'open')}",
        f"- Browser-rendered review snapshot: {md_link(artifacts['review_index_browser_snapshot'], 'open')}",
        f"- Browser-rendered review audit: {md_link(artifacts['review_index_browser_audit'], 'open')}",
        f"- Post-acceptance runbook: {md_link(artifacts['post_acceptance_runbook'], 'open')}",
        f"- Contract promotion plan: {md_link(artifacts['contract_promotion_plan'], 'open')}",
        f"- Style contract application report: {md_link(artifacts['style_contract_application_report'], 'open')}",
        f"- Quality gate: {md_link(artifacts['quality_gate'], 'open')}",
        f"- PPTX editability audit: {md_link(artifacts['pptx_editability'], 'open')}",
        f"- Readiness audit: {md_link(artifacts['readiness'], 'open')}",
        "",
        "## Evidence Snapshot",
        "",
        f"- Quality gate passed: `{summary['quality_gate'].get('passed')}`",
        f"- PPTX editability passed: `{summary['pptx_editability'].get('passed')}`",
        f"- Directionality warnings: `{summary['directionality'].get('warning_count')}`",
        f"- Visual audit warnings: `{summary['schematic_visual_audit'].get('warning_count')}`",
        f"- Prompt roles/layers: `{prompt['summary'].get('role_count')} roles`, `{prompt['summary'].get('layer_count')} layers`",
        f"- Imagegen sub-assets: `{prompt['summary'].get('imagegen_subasset_count')}`",
        f"- Band segment coverage: `{style['visual_parallel_band_occupancy'].get('min_segment_coverage')}`",
        f"- Main canvas center occupancy: `{style['main_canvas_fullness'].get('center_nonwhite_fraction')}`",
        f"- Metal anchor area / nonwhite / edge: `{style['metal_anchor_prominence'].get('region_area_fraction')}` / `{style['metal_anchor_prominence'].get('nonwhite_fraction')}` / `{style['metal_anchor_prominence'].get('edge_density')}`",
        f"- Narrative rightward arrows / span: `{style['left_to_right_narrative_flow'].get('rightward_arrow_count')}` / `{style['left_to_right_narrative_flow'].get('x_span')}`",
        f"- SVG paths/text/images: `{style['svg_editability'].get('path_count')}` / `{style['svg_editability'].get('text_count')}` / `{style['svg_editability'].get('image_count')}`",
        f"- SVG semantic layers / missing: `{style['svg_editability'].get('semantic_layer_count')}` / `{', '.join(style['svg_editability'].get('missing_semantic_layers') or []) or 'none'}`",
        f"- Texture SVG companions / min vector detail: `{style['texture_vector_companions'].get('companion_count')}` / `{style['texture_vector_companions'].get('min_effective_path_count')}`",
        f"- PPT native shapes/connectors/pictures: `{style['ppt_editability'].get('shape_count')}` / `{style['ppt_editability'].get('connector_count')}` / `{style['ppt_editability'].get('picture_count')}`",
        f"- PPT semantic layers / missing: `{ppt_semantic_layers.get('semantic_layer_count')}` / `{', '.join(ppt_semantic_layers.get('missing_semantic_layers') or []) or 'none'}`",
        f"- PPT text boxes / narrow / overlaps: `{style['text_layout_hygiene'].get('text_box_count')}` / `{style['text_layout_hygiene'].get('too_narrow_count')}` / `{style['text_layout_hygiene'].get('overlap_count')}`",
        f"- Goal completion ready / blocker: `{goal_completion.get('ready_for_goal_completion')}` / `{goal_completion.get('completion_blocker')}`",
        "",
    ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-md", type=Path)
    parser.add_argument("--out-json", type=Path)
    args = parser.parse_args()

    summary = machine_summary(args.bundle)
    out_md = args.out_md or args.bundle / "confirmation_packet.md"
    out_json = args.out_json or args.bundle / "confirmation_evidence.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(summary, out_md)
    print(f"Wrote {out_md}")
    print(f"Wrote {out_json}")
    if summary["failed_requirements"] or summary["missing_artifacts"] or not summary["machine_ready_for_human_review"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
