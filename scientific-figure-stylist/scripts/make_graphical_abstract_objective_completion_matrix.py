#!/usr/bin/env python
"""Write a user-objective completion matrix for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from graphical_abstract_browser_state import browser_decision_state_evidence


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"
USER_GATE_ID = "user_design_confirmation"
POST_ACCEPTANCE_ID = "post_acceptance_finalization_and_contract_application"
VISUAL_REVISION_ID = "visual_revision_requested"


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def revision_decision(bundle: Path) -> dict:
    decision = read_json(bundle / "design_decision.json")
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return decision
    return {}


def design_decision_state(bundle: Path, revision: dict | None = None) -> str:
    if revision:
        return VISUAL_REVISION_ID
    if (bundle / "design_decision.json").exists():
        return "accepted_current_visual_direction"
    return "pending_user_design_confirmation"


def file_exists(bundle: Path, filename: str) -> bool:
    return (bundle / filename).exists()


def all_files_exist(bundle: Path, filenames: list[str]) -> bool:
    return all(file_exists(bundle, filename) for filename in filenames)


def status_from_bool(passed: bool, *, pending_status: str = "", pending: bool = False) -> str:
    if passed:
        return "passed"
    if pending and pending_status:
        return pending_status
    return "failed"


def row(
    item_id: str,
    objective_phrase: str,
    status: str,
    evidence: str,
    proof_files: list[str],
    *,
    blocker: str = "",
    human_judgment_required: bool = False,
) -> dict:
    return {
        "id": item_id,
        "objective_phrase": objective_phrase,
        "status": status,
        "evidence": evidence,
        "proof_files": proof_files,
        "blocker": blocker,
        "human_judgment_required": human_judgment_required,
    }


def design_gate_status(design_gate: dict, item_id: str) -> str:
    for item in design_gate.get("criteria", []):
        if isinstance(item, dict) and item.get("id") == item_id:
            return item.get("machine_status") or "missing"
    return "missing"


def quality_passed(quality: dict, key: str) -> bool:
    check = quality.get("checks", {}).get(key, {})
    if key == "pptx_layer_semantics":
        return bool(check) and all(value.get("passed") is True for value in check.values() if isinstance(value, dict))
    return check.get("passed") is True


def goal_waiting_for_contract_application(goal: dict) -> bool:
    return (
        goal.get("ready_for_goal_completion") is False
        and goal.get("completion_blocker") == "style_contract_application"
        and goal.get("summary", {}).get("failed_requirements") == ["style_contract_application"]
        and not goal.get("summary", {}).get("pending_requirements", [])
    )


def validation_guard_passed(
    *,
    scripts_ok: bool,
    design_decision_exists: bool,
    readiness_summary: dict,
    goal: dict,
    goal_summary: dict,
    app_report: dict,
) -> bool:
    if not scripts_ok:
        return False
    if not design_decision_exists:
        return (
            goal.get("ready_for_goal_completion") is False
            and goal.get("completion_blocker") == USER_GATE_ID
            and goal_summary.get("failed_requirement_count") == 0
            and goal_summary.get("pending_requirements") == [USER_GATE_ID]
            and readiness_summary.get("failed_requirement_count") == 0
            and readiness_summary.get("pending_requirements") == [USER_GATE_ID]
        )
    if app_report.get("status") == "applied":
        return (
            goal.get("ready_for_goal_completion") is True
            and goal_summary.get("failed_requirement_count") == 0
            and not goal_summary.get("pending_requirements", [])
            and readiness_summary.get("ready_for_completion") is True
        )
    return goal_waiting_for_contract_application(goal) and readiness_summary.get("ready_for_completion") is True


def build_requirements(bundle: Path) -> list[dict]:
    skill_dir = Path(__file__).resolve().parents[1]
    skill_md = read_text(skill_dir / "SKILL.md")
    contract_md = read_text(skill_dir / "references" / "user-style-contract-metal-fatigue.md")
    docs = f"{skill_md}\n{contract_md}"

    quality = read_json(bundle / "quality_gate.json")
    pptx = read_json(bundle / "pptx_editability_audit.json")
    direction = read_json(bundle / "directionality_audit.json")
    schematic = read_json(bundle / "schematic_audit.json")
    prompt = read_json(bundle / "prompt_plan.json")
    manifest = read_json(bundle / "layer_manifest.json")
    semantic = read_json(bundle / "semantic_layer_matrix.json")
    storyboard = read_json(bundle / "narrative_storyboard.json")
    design_gate = read_json(bundle / "design_review_gate.json")
    self_critique = read_json(bundle / "visual_self_critique.json")
    ppt_self_report = read_json(bundle / "ppt_self_correction_report.json")
    preacceptance = read_json(bundle / "preacceptance_safety_audit.json")
    handoff_audit = read_json(bundle / "confirmation_handoff_audit.json")
    dry_run = read_json(bundle / "post_acceptance_dry_run_audit.json")
    readiness = read_json(bundle / "readiness_pending.json")
    confirmation = read_json(bundle / "confirmation_evidence.json")
    review_index = read_json(bundle / "review_index_audit.json")
    review_index_status_visible = (
        review_index.get("checks", {}).get("design_decision_sheet_status_visible", {}).get("passed") is True
    )
    browser = read_json(bundle / "review_index_browser_audit.json")
    browser_path_exists = (bundle / "review_index_browser_audit.json").exists()
    browser_summary = browser.get("summary", {}) if isinstance(browser, dict) else {}
    browser_passed = None if not browser_path_exists else browser_summary.get("passed") is True
    browser_status_visible = None if not browser_path_exists else browser_summary.get("design_decision_sheet_status_visible") is True
    browser_state_evidence, browser_state_failures = (
        browser_decision_state_evidence(bundle, browser_summary)
        if browser_path_exists
        else ([], [])
    )
    seed = read_json(bundle / "style_seed_candidate.json")
    plan = read_json(bundle / "style_contract_promotion_plan.json")
    app_report = read_json(bundle / "style_contract_application_report.json")
    goal = read_json(bundle / "goal_completion_audit.json")

    style_basis = manifest.get("style_basis", {})
    ppt_self = manifest.get("ppt_self_correction", {})
    readiness_summary = readiness.get("summary", {})
    goal_summary = goal.get("summary", {})
    prompt_summary = prompt.get("summary", {})
    semantic_summary = semantic.get("summary", {})
    storyboard_summary = storyboard.get("summary", {})
    design_summary = design_gate.get("summary", {})
    self_summary = self_critique.get("summary", {})
    preacceptance_summary = preacceptance.get("summary", {})
    handoff_summary = handoff_audit.get("summary", {})
    dry_run_summary = dry_run.get("summary", {})
    design_decision_exists = (bundle / "design_decision.json").exists()
    revision = revision_decision(bundle)
    revision_requested = bool(revision)
    revision_notes = str(revision.get("notes") or "")
    dry_run_passed = (
        dry_run_summary.get("dry_run_passed") is True
        and dry_run_summary.get("not_a_design_decision") is True
        and dry_run_summary.get("original_bundle_preserved") is True
        and dry_run_summary.get("temporary_finalization_status") == "accepted_finalized"
        and dry_run_summary.get("temporary_style_contract_application_status") == "applied"
        and dry_run_summary.get("temporary_goal_ready_for_completion") is True
        and dry_run_summary.get("temporary_completion_claim_allowed") is True
    )

    docs_tokens = [
        "Nature-guided drawing direction",
        "ppt_layout_self_correction",
        "make_graphical_abstract_visual_self_critique.py",
        "make_graphical_abstract_ppt_self_correction_report.py",
        "make_graphical_abstract_preacceptance_safety_audit.py",
        "preacceptance_safety_audit.md",
        "preacceptance_safety_audit.json",
        "make_graphical_abstract_confirmation_handoff_audit.py",
        "confirmation_handoff_audit.md",
        "confirmation_handoff_audit.json",
        "confirmation_handoff_synchronized",
        "make_graphical_abstract_post_acceptance_dry_run_audit.py",
        "post_acceptance_dry_run_audit.json",
        "post_acceptance_closure_dry_run",
        "goal_completion_audit.json",
        "scripts/quick_validate.py",
    ]
    docs_ok = all(token in docs for token in docs_tokens)
    script_names = [
        "make_graphical_abstract_objective_completion_matrix.py",
        "make_graphical_abstract_ppt_self_correction_report.py",
        "make_graphical_abstract_preacceptance_safety_audit.py",
        "make_graphical_abstract_confirmation_handoff_audit.py",
        "make_graphical_abstract_post_acceptance_dry_run_audit.py",
        "make_layered_fatigue_graphical_abstract.py",
        "make_graphical_abstract_confirmation_packet.py",
        "audit_graphical_abstract_goal_completion.py",
        "quick_validate.py",
    ]
    scripts_ok = all((skill_dir / "scripts" / script_name).exists() for script_name in script_names)

    example_files = [
        f"{FIGURE_NAME}.png",
        f"{FIGURE_NAME}.pdf",
        f"{FIGURE_NAME}.pptx",
        f"{FIGURE_NAME}.svg",
        "layer_manifest.json",
        "quality_gate.json",
        "pptx_editability_audit.json",
    ]
    review_files = [
        "design_confirmation_board.png",
        "design_zoom_inspection_sheet.png",
        "visual_acceptance_revision_matrix.md",
        "semantic_layer_matrix.md",
        "semantic_layer_matrix.json",
        "narrative_storyboard.md",
        "narrative_storyboard.json",
        "design_review_gate.md",
        "design_review_gate.json",
        "visual_self_critique.md",
        "visual_self_critique.json",
        "ppt_self_correction_report.md",
        "ppt_self_correction_report.json",
        "preacceptance_safety_audit.md",
        "preacceptance_safety_audit.json",
        "confirmation_handoff_audit.md",
        "confirmation_handoff_audit.json",
        "confirmation_packet.md",
        "confirmation_evidence.json",
        "review_index.html",
        "review_index_audit.json",
    ]

    requirements = [
        row(
            "style_rules_staged_for_acceptance",
            "Stage the preferred research-introduction style as executable rules without pretending it is accepted.",
            status_from_bool(
                docs_ok
                and seed.get("machine_ready_for_human_review") is True
                and seed.get("status") in {"pending_user_design_confirmation", "accepted_style_seed"}
                and plan.get("status") in {"pending_user_design_confirmation", "accepted_style_seed"}
            ),
            (
                f"style_seed_candidate.status={seed.get('status')}; "
                f"contract_promotion_plan.status={plan.get('status')}; docs_tokens_present={docs_ok}"
            ),
            [
                "SKILL.md",
                "references/user-style-contract-metal-fatigue.md",
                "style_seed_candidate.json",
                "style_contract_promotion_plan.json",
            ],
        ),
        row(
            "nature_guided_drawing_direction",
            "Use the Nature playbook as broad-reader visual direction and evidence-chain guidance.",
            status_from_bool(
                style_basis.get("nature_reference") == "nature-portfolio-playbook"
                and style_basis.get("nature_visual_direction") == "broad-reader-claim-supported-by-evidence-chain"
                and design_gate_status(design_gate, "nature_guided_visual_direction") == "passed"
            ),
            (
                f"nature_reference={style_basis.get('nature_reference')}; "
                f"nature_visual_direction={style_basis.get('nature_visual_direction')}; "
                f"gate={design_gate_status(design_gate, 'nature_guided_visual_direction')}"
            ),
            ["layer_manifest.json", "design_review_gate.json", "prompt_plan.json"],
        ),
        row(
            "advanced_visual_narrative",
            "Create an advanced visual narrative with a readable claim and linked evidence chain.",
            status_from_bool(
                storyboard_summary.get("passed") is True
                and storyboard_summary.get("left_to_right_flow_passed") is True
                and design_summary.get("machine_gate_passed") is True
                and self_summary.get("review_recommendation") == "ready_for_user_confirmation"
            ),
            (
                f"storyboard.passed={storyboard_summary.get('passed')}; "
                f"left_to_right_flow={storyboard_summary.get('left_to_right_flow_passed')}; "
                f"design_gate.machine={design_summary.get('machine_gate_passed')}; "
                f"self_critique={self_summary.get('review_recommendation')}"
            ),
            ["narrative_storyboard.json", "design_review_gate.json", "visual_self_critique.json"],
        ),
        row(
            "metal_fatigue_workflow",
            "Make the workflow specific to metal fatigue, CT/DIC/SEM evidence, feature reasoning, model output, and fatigue-life prediction.",
            status_from_bool(
                prompt_summary.get("ready_for_layered_generator") is True
                and quality_passed(quality, "user_style_alignment")
                and quality_passed(quality, "metal_anchor_prominence")
                and "left_to_right_narrative_flow" in prompt.get("required_audits", [])
            ),
            (
                f"prompt_ready={prompt_summary.get('ready_for_layered_generator')}; "
                f"metal_anchor={quality.get('checks', {}).get('metal_anchor_prominence', {}).get('passed')}; "
                f"required_audits={', '.join(prompt.get('required_audits', []))}"
            ),
            ["prompt_plan.json", "quality_gate.json", "layer_manifest.json"],
        ),
        row(
            "anti_flowchart_composition",
            "Avoid a simple flowchart by requiring composite evidence depth, filled horizontal bands, and canvas occupancy.",
            status_from_bool(
                quality_passed(quality, "not_flowchart_like")
                and quality_passed(quality, "parallel_band_fullness")
                and quality_passed(quality, "visual_parallel_band_occupancy")
                and quality_passed(quality, "main_canvas_fullness")
            ),
            (
                f"not_flowchart_like={quality.get('checks', {}).get('not_flowchart_like', {}).get('passed')}; "
                f"parallel_band_fullness={quality.get('checks', {}).get('parallel_band_fullness', {}).get('passed')}; "
                f"main_canvas_fullness={quality.get('checks', {}).get('main_canvas_fullness', {}).get('passed')}"
            ),
            ["quality_gate.json", "design_confirmation_board.png"],
        ),
        row(
            "ppt_self_corrected_layout",
            "Correct the PPT layout with independent editable-structure judgement rather than copying Nature layouts.",
            status_from_bool(
                ppt_self.get("policy") == "self-correct-editable-ppt-structure-do-not-copy-nature-layout"
                and len(ppt_self.get("applied_corrections", [])) >= 4
                and design_gate_status(design_gate, "ppt_layout_self_correction") == "passed"
                and ppt_self_report.get("summary", {}).get("passed") is True
            ),
            (
                f"policy={ppt_self.get('policy')}; "
                f"applied_corrections={', '.join(ppt_self.get('applied_corrections', []))}; "
                f"gate={design_gate_status(design_gate, 'ppt_layout_self_correction')}; "
                f"ppt_report={ppt_self_report.get('summary', {}).get('passed')}"
            ),
            ["layer_manifest.json", "design_review_gate.json", "ppt_self_correction_report.json", f"{FIGURE_NAME}.pptx"],
        ),
        row(
            "ppt_svg_layered_editability",
            "Preserve PPT/SVG semantic layers and keep raster or imagegen content as movable texture sub-assets.",
            status_from_bool(
                pptx.get("summary", {}).get("passed") is True
                and semantic_summary.get("passed") is True
                and not semantic_summary.get("missing_roles")
                and quality_passed(quality, "ppt_editability")
                and quality_passed(quality, "pptx_layer_semantics")
                and quality_passed(quality, "svg_editability")
                and quality_passed(quality, "texture_vector_companions")
            ),
            (
                f"pptx_editability={pptx.get('summary', {}).get('passed')}; "
                f"semantic_matrix={semantic_summary.get('passed')}; "
                f"svg_layers={quality.get('checks', {}).get('svg_editability', {}).get('semantic_layer_count')}; "
                f"texture_companions={quality.get('checks', {}).get('texture_vector_companions', {}).get('companion_count')}"
            ),
            ["pptx_editability_audit.json", "semantic_layer_matrix.json", "quality_gate.json"],
        ),
        row(
            "skill_docs_scripts_updated",
            "Update the skill documentation and scripts so the workflow is repeatable.",
            status_from_bool(docs_ok and scripts_ok),
            f"docs_tokens_present={docs_ok}; scripts_present={scripts_ok}",
            ["SKILL.md", "references/user-style-contract-metal-fatigue.md", "scripts/"],
        ),
        row(
            "example_generation",
            "Generate a concrete example bundle with visual and editable outputs.",
            status_from_bool(all_files_exist(bundle, example_files)),
            "required example files: " + ", ".join(example_files),
            example_files,
        ),
        row(
            "visual_review_handoff",
            "Provide human visual review artifacts, self-critique, confirmation packet, and a single review index.",
            status_from_bool(
                all_files_exist(bundle, review_files)
                and confirmation.get("machine_ready_for_human_review") is True
                and review_index.get("summary", {}).get("passed") is True
                and review_index_status_visible is True
                and (
                    not browser_path_exists
                    or (
                        browser_passed is True
                        and browser_status_visible is True
                        and not browser_state_failures
                    )
                )
            ),
            (
                f"confirmation_ready={confirmation.get('machine_ready_for_human_review')}; "
                f"review_index_passed={review_index.get('summary', {}).get('passed')}; "
                f"review_index_status_visible={review_index_status_visible}; "
                f"browser_passed={browser_summary.get('passed')}; "
                f"browser_status_visible={browser_status_visible}"
                + ("; " + "; ".join(browser_state_evidence) if browser_state_evidence else "")
            ),
            review_files + ["review_index_browser_audit.json"],
        ),
        row(
            "directionality_audit",
            "Audit and preserve the left-to-right evidence to model to prediction direction.",
            status_from_bool(
                direction.get("summary", {}).get("warning_count") == 0
                and schematic.get("summary", {}).get("warning_count") == 0
                and quality_passed(quality, "left_to_right_narrative_flow")
            ),
            (
                f"direction_warnings={direction.get('summary', {}).get('warning_count')}; "
                f"schematic_warnings={schematic.get('summary', {}).get('warning_count')}; "
                f"rightward_ratio={quality.get('checks', {}).get('left_to_right_narrative_flow', {}).get('rightward_ratio')}"
            ),
            ["directionality_audit.json", "schematic_audit.json", "quality_gate.json"],
        ),
        row(
            "skill_validation_guard",
            "Keep a quick skill validator and objective audit that prove the pending state without crossing the user gate.",
            status_from_bool(
                validation_guard_passed(
                    scripts_ok=scripts_ok,
                    design_decision_exists=(bundle / "design_decision.json").exists(),
                    readiness_summary=readiness_summary,
                    goal=goal,
                    goal_summary=goal_summary,
                    app_report=app_report,
                )
            ),
            (
                f"goal_blocker={goal.get('completion_blocker')}; "
                f"goal_ready={goal.get('ready_for_goal_completion')}; "
                f"goal_failed={goal_summary.get('failed_requirement_count')}; "
                f"readiness_pending={readiness_summary.get('pending_requirements')}; "
                f"readiness_ready={readiness_summary.get('ready_for_completion')}; "
                f"style_application={app_report.get('status')}"
            ),
            ["scripts/quick_validate.py", "goal_completion_audit.json", "readiness_pending.json"],
        ),
        row(
            "preacceptance_boundary_preserved",
            "Prove machine-side review reports remain before explicit user design confirmation.",
            status_from_bool(
                preacceptance_summary.get("passed") is True
                and preacceptance_summary.get("completion_blocker") == USER_GATE_ID
                and preacceptance_summary.get("pending_user_gate") == [USER_GATE_ID]
                and preacceptance_summary.get("decision_record_exists") is False
                and preacceptance_summary.get("post_acceptance_finalization_report_exists") is False
                and preacceptance_summary.get("not_a_design_decision") is True
            ),
            (
                f"preacceptance_passed={preacceptance_summary.get('passed')}; "
                f"completion_blocker={preacceptance_summary.get('completion_blocker')}; "
                f"pending_user_gate={preacceptance_summary.get('pending_user_gate')}; "
                f"decision_record_exists={preacceptance_summary.get('decision_record_exists')}; "
                f"post_acceptance_finalization_report_exists={preacceptance_summary.get('post_acceptance_finalization_report_exists')}"
            ),
            ["preacceptance_safety_audit.json", "preacceptance_safety_audit.md"],
        ),
        row(
            "confirmation_handoff_synchronized",
            "Prove the human-facing accept/revise handoff is synchronized before explicit user confirmation.",
            status_from_bool(
                handoff_summary.get("passed") is True
                and handoff_summary.get("mode") == "preacceptance-confirmation-handoff-audit"
                and handoff_summary.get("pending_user_gate") == [USER_GATE_ID]
                and handoff_summary.get("failed_check_count") == 0
                and handoff_summary.get("decision_record_exists") is False
                and handoff_summary.get("post_acceptance_finalization_report_exists") is False
                and handoff_summary.get("not_a_design_decision") is True
            ),
            (
                f"handoff_passed={handoff_summary.get('passed')}; "
                f"mode={handoff_summary.get('mode')}; "
                f"pending_user_gate={handoff_summary.get('pending_user_gate')}; "
                f"failed_check_count={handoff_summary.get('failed_check_count')}; "
                f"decision_record_exists={handoff_summary.get('decision_record_exists')}; "
                f"post_acceptance_finalization_report_exists={handoff_summary.get('post_acceptance_finalization_report_exists')}"
            ),
            ["confirmation_handoff_audit.json", "confirmation_handoff_audit.md"],
        ),
        row(
            "post_acceptance_closure_dry_run",
            "Prove the accepted-state finalizer, guarded contract applier, and completion-evidence path can close in a temporary copy.",
            status_from_bool(dry_run_passed or design_decision_exists),
            (
                f"dry_run_passed={dry_run_summary.get('dry_run_passed')}; "
                f"temporary_completion_claim_allowed={dry_run_summary.get('temporary_completion_claim_allowed')}; "
                f"temporary_goal_ready={dry_run_summary.get('temporary_goal_ready_for_completion')}; "
                f"temporary_contract_application={dry_run_summary.get('temporary_style_contract_application_status')}; "
                f"original_bundle_preserved={dry_run_summary.get('original_bundle_preserved')}; "
                f"not_a_design_decision={dry_run_summary.get('not_a_design_decision')}; "
                f"design_decision_exists={design_decision_exists}"
            ),
            ["post_acceptance_dry_run_audit.json", "post_acceptance_dry_run_audit.md"],
        ),
    ]

    user_confirmed = (
        readiness_summary.get("ready_for_completion") is True
        and design_decision_exists
        and not revision_requested
    )
    if revision_requested:
        user_status = "failed"
        user_evidence = (
            f"design_decision_exists={design_decision_exists}; "
            f"decision=request_visual_revision; revision_notes={revision_notes}"
        )
        user_blocker = VISUAL_REVISION_ID
    else:
        user_status = "passed" if user_confirmed else "pending_user_confirmation"
        user_evidence = (
            f"design_decision_exists={design_decision_exists}; "
            f"readiness_pending={readiness_summary.get('pending_requirements')}"
        )
        user_blocker = "" if user_confirmed else USER_GATE_ID
    requirements.append(
        row(
            USER_GATE_ID,
            "Get explicit user design confirmation for the current visual direction.",
            user_status,
            user_evidence,
            ["design_decision.json", "readiness_pending.json"],
            blocker=user_blocker,
            human_judgment_required=not user_confirmed and not revision_requested,
        )
    )

    post_acceptance_ready = (
        design_decision_exists
        and not revision_requested
        and (bundle / "post_acceptance_finalization_report.json").exists()
        and app_report.get("status") == "applied"
        and goal.get("ready_for_goal_completion") is True
    )
    requirements.append(
        row(
            POST_ACCEPTANCE_ID,
            "After acceptance, run the finalizer and guarded contract applier before goal closure.",
            "passed" if post_acceptance_ready else "pending_post_acceptance",
            (
                f"post_acceptance_report_exists={(bundle / 'post_acceptance_finalization_report.json').exists()}; "
                f"style_contract_application={app_report.get('status')}; "
                f"goal_ready={goal.get('ready_for_goal_completion')}; "
                "finalizer alone is not goal completion"
            ),
            [
                "post_acceptance_finalization_report.json",
                "style_contract_application_report.json",
                "goal_completion_audit.json",
            ],
            blocker=""
            if post_acceptance_ready
            else (VISUAL_REVISION_ID if revision_requested else (POST_ACCEPTANCE_ID if design_decision_exists else USER_GATE_ID)),
            human_judgment_required=not post_acceptance_ready,
        )
    )
    return requirements


def build_report(bundle: Path) -> dict:
    requirements = build_requirements(bundle)
    failed = [item["id"] for item in requirements if item["status"] == "failed"]
    pending = [item["id"] for item in requirements if item["status"].startswith("pending")]
    passed = [item["id"] for item in requirements if item["status"] == "passed"]
    machine_side = [item for item in requirements if item["id"] not in {USER_GATE_ID, POST_ACCEPTANCE_ID}]
    goal = read_json(bundle / "goal_completion_audit.json")
    revision = revision_decision(bundle)
    decision_state = design_decision_state(bundle, revision)
    blocker = (
        VISUAL_REVISION_ID
        if revision
        else (goal.get("completion_blocker") or (pending[0] if pending else (failed[0] if failed else "")))
    )
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "summary": {
            "ready_for_goal_completion": goal.get("ready_for_goal_completion") is True and not failed and not pending,
            "decision_state": decision_state,
            "completion_blocker": blocker,
            "machine_side_requirements_passed": all(item["status"] == "passed" for item in machine_side),
            "total_requirement_count": len(requirements),
            "passed_requirement_count": len(passed),
            "failed_requirement_count": len(failed),
            "pending_requirement_count": len(pending),
            "passed_requirements": passed,
            "failed_requirements": failed,
            "pending_requirements": pending,
            "decision_record_exists": (bundle / "design_decision.json").exists(),
            "post_acceptance_finalization_report_exists": (bundle / "post_acceptance_finalization_report.json").exists(),
            "revision_requested": bool(revision),
            "revision_notes": str(revision.get("notes") or ""),
            "not_a_design_decision": True,
        },
        "requirements": requirements,
    }


def md_status(status: str) -> str:
    if status == "passed":
        return "passed"
    if status == "failed":
        return "failed"
    return status


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    lines = [
        "# Objective Completion Matrix",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "This matrix maps the active user objective to concrete bundle evidence. It is not a design decision and does not create `design_decision.json`.",
        "",
        "## Summary",
        "",
        f"- Ready for goal completion: `{summary['ready_for_goal_completion']}`",
        f"- Decision state: `{summary['decision_state']}`",
        f"- Completion blocker: `{summary['completion_blocker']}`",
        f"- Machine-side requirements passed: `{summary['machine_side_requirements_passed']}`",
        f"- Failed requirements: `{', '.join(summary['failed_requirements']) if summary['failed_requirements'] else 'none'}`",
        f"- Pending requirements: `{', '.join(summary['pending_requirements']) if summary['pending_requirements'] else 'none'}`",
        f"- Decision record exists: `{summary['decision_record_exists']}`",
        f"- Post-acceptance finalization report exists: `{summary['post_acceptance_finalization_report_exists']}`",
        "",
        "## Requirement Matrix",
        "",
        "| Objective slice | Status | Evidence | Proof files |",
        "| --- | --- | --- | --- |",
    ]
    labels = {
        "nature_guided_drawing_direction": "Nature-guided drawing direction",
        "ppt_self_corrected_layout": "PPT self-corrected layout",
        "preacceptance_boundary_preserved": "Pre-acceptance boundary preserved",
        "confirmation_handoff_synchronized": "Confirmation handoff synchronized",
        "post_acceptance_closure_dry_run": "Post-acceptance closure dry run",
    }
    for item in report["requirements"]:
        label = labels.get(item["id"], item["id"].replace("_", " "))
        proof = ", ".join(f"`{name}`" for name in item["proof_files"])
        evidence = str(item["evidence"]).replace("|", "/")
        lines.append(f"| {label} | `{md_status(item['status'])}` | {evidence} | {proof} |")
    lines.extend(
        [
            "",
            "## Closure Boundary",
            "",
            "The remaining user gate is `user_design_confirmation`. After acceptance, record `design_decision.json`, run the post-acceptance finalizer, run the guarded style-contract applier, and rerun `goal_completion_audit.json`. The finalizer alone is not goal completion.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_objective_completion_matrix(
    bundle: Path,
    out_json: Path | None = None,
    out_md: Path | None = None,
) -> dict:
    report = build_report(bundle)
    json_path = out_json or bundle / "objective_completion_matrix.json"
    md_path = out_md or bundle / "objective_completion_matrix.md"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(report, md_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-md", type=Path)
    parser.add_argument("--out-json", type=Path)
    args = parser.parse_args()

    report = write_objective_completion_matrix(args.bundle, out_json=args.out_json, out_md=args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'objective_completion_matrix.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'objective_completion_matrix.md'}")
    return 0 if report["summary"]["failed_requirement_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
