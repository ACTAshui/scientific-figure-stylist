#!/usr/bin/env python
"""Audit whether the metal-fatigue graphical-abstract skill iteration can close."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from audit_graphical_abstract_readiness import check_decision_candidate_identity
from graphical_abstract_browser_state import browser_decision_state_evidence


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def requirement(status: str, evidence: str, failure: str = "") -> dict:
    return {
        "status": status,
        "evidence": evidence,
        "failure": failure,
    }


def pass_if(ok: bool, evidence: str, failure: str) -> dict:
    return requirement("passed" if ok else "failed", evidence, "" if ok else failure)


def file_exists(bundle: Path, filename: str) -> bool:
    return (bundle / filename).exists()


def artifact_requirements(bundle: Path) -> dict:
    required = [
        f"{FIGURE_NAME}.png",
        f"{FIGURE_NAME}.pptx",
        f"{FIGURE_NAME}.svg",
        "quality_gate.json",
        "pptx_editability_audit.json",
        "directionality_audit.json",
        "schematic_audit.json",
        "design_confirmation_board.png",
        "design_zoom_inspection_sheet.png",
        "visual_acceptance_revision_matrix.md",
        "semantic_layer_matrix.md",
        "semantic_layer_matrix.json",
        "narrative_storyboard.md",
        "narrative_storyboard.json",
        "design_review_gate.md",
        "design_review_gate.json",
        "confirmation_packet.md",
        "confirmation_evidence.json",
        "style_seed_candidate.json",
    ]
    missing = [name for name in required if not file_exists(bundle, name)]
    return pass_if(not missing, ", ".join(required), f"Missing artifacts: {', '.join(missing)}")


def quality_requirements(quality: dict) -> dict:
    checks = quality.get("checks", {})
    mandatory = [
        "user_style_alignment",
        "parallel_band_fullness",
        "visual_parallel_band_occupancy",
        "main_canvas_fullness",
        "left_to_right_narrative_flow",
        "metal_anchor_prominence",
        "text_layout_hygiene",
        "texture_vector_companions",
        "pptx_layer_semantics",
        "svg_editability",
        "ppt_editability",
        "not_flowchart_like",
    ]
    failed = []
    for key in mandatory:
        if key == "pptx_layer_semantics":
            pptx_layers = checks.get(key, {})
            if not pptx_layers:
                failed.append(key)
                continue
            for sub_key, sub_check in pptx_layers.items():
                if sub_check.get("passed") is not True:
                    failed.append(f"{key}.{sub_key}")
            continue
        if checks.get(key, {}).get("passed") is not True:
            failed.append(key)
    ok = quality.get("summary", {}).get("passed") is True and not failed
    return pass_if(ok, "quality_gate.json summary and mandatory checks", f"Failed quality checks: {', '.join(failed)}")


def prompt_requirement(quality: dict, prompt: dict) -> dict:
    prompt_check = quality.get("checks", {}).get("prompt_understanding", {})
    summary = prompt.get("summary", {})
    ok = (
        prompt_check.get("passed") is True
        and summary.get("ready_for_layered_generator") is True
        and "left_to_right_narrative_flow" in prompt.get("required_audits", [])
    )
    return pass_if(ok, "prompt_plan.json and quality_gate.json checks.prompt_understanding", "Complex prompt understanding is missing or incomplete")


def readiness_requirement(bundle: Path, readiness: dict) -> tuple[dict, dict]:
    summary = readiness.get("summary", {})
    failed = summary.get("failed_requirements", [])
    pending = summary.get("pending_requirements", [])
    machine_ok = summary.get("failed_requirement_count") == 0
    readiness_gate = pass_if(machine_ok, "readiness_pending.json failed_requirement_count", f"Failed readiness requirements: {', '.join(failed)}")
    if "user_design_confirmation" in pending:
        user_gate = requirement(
            "pending",
            "readiness_pending.json pending_requirements",
            "Awaiting explicit user design confirmation",
        )
    elif summary.get("ready_for_completion") is True:
        decision = read_json(bundle / "design_decision.json")
        identity_failure = check_decision_candidate_identity(bundle, decision)
        if identity_failure:
            user_gate = requirement(
                "failed",
                "design_decision.json candidate_identity",
                identity_failure,
            )
        else:
            user_gate = requirement("passed", "readiness_pending.json ready_for_completion")
    elif failed:
        user_gate = requirement("failed", "readiness_pending.json failed_requirements", f"Failed: {', '.join(failed)}")
    else:
        user_gate = requirement("pending", "readiness_pending.json", "Readiness is not completion-ready")
    return readiness_gate, user_gate


def confirmation_requirement(confirmation: dict) -> dict:
    ok = confirmation.get("machine_ready_for_human_review") is True and not confirmation.get("failed_requirements")
    return pass_if(ok, "confirmation_evidence.json", "Confirmation packet is not machine-ready")


def visual_review_handoff_requirement(bundle: Path, confirmation: dict, review_index: dict, browser: dict) -> dict:
    failures = []
    evidence_parts = []

    confirmation_ready = confirmation.get("machine_ready_for_human_review")
    evidence_parts.append(f"confirmation_ready={confirmation_ready}")
    if confirmation_ready is not True:
        failures.append(f"confirmation_ready={confirmation_ready}")

    review_summary = review_index.get("summary", {})
    review_status = review_index.get("checks", {}).get("design_decision_sheet_status_visible", {})
    review_index_passed = review_summary.get("passed")
    review_index_status_visible = review_status.get("passed")
    evidence_parts.extend(
        [
            f"review_index_passed={review_index_passed}",
            f"review_index_status_visible={review_index_status_visible}",
        ]
    )
    if review_index_passed is not True:
        failures.append(f"review_index_passed={review_index_passed}")
    if review_index_status_visible is not True:
        failures.append(f"review_index_status_visible={review_index_status_visible}")

    if (bundle / "review_index_browser_audit.json").exists():
        browser_summary = browser.get("summary", {})
        browser_passed = browser_summary.get("passed")
        browser_status_visible = browser_summary.get("design_decision_sheet_status_visible")
        evidence_parts.extend(
            [
                f"browser_passed={browser_passed}",
                f"browser_status_visible={browser_status_visible}",
            ]
        )
        if browser_passed is not True:
            failures.append(f"browser_passed={browser_passed}")
        if browser_status_visible is not True:
            failures.append(f"browser_status_visible={browser_status_visible}")
        state_evidence, state_failures = browser_decision_state_evidence(bundle, browser_summary)
        evidence_parts.extend(state_evidence)
        failures.extend(state_failures)

    return pass_if(
        not failures,
        "; ".join(evidence_parts),
        "; ".join(failures),
    )


def semantic_layer_matrix_requirement(matrix: dict) -> dict:
    if not matrix:
        return requirement("failed", "semantic_layer_matrix.json", "Missing semantic layer matrix")
    summary = matrix.get("summary", {})
    ok = summary.get("passed") is True and not summary.get("missing_roles")
    failure = "; ".join(
        part
        for part in [
            "summary.passed is not true" if summary.get("passed") is not True else "",
            "missing_roles=" + ", ".join(summary.get("missing_roles", [])) if summary.get("missing_roles") else "",
        ]
        if part
    )
    return pass_if(ok, "semantic_layer_matrix.json summary", failure)


def narrative_storyboard_requirement(storyboard: dict) -> dict:
    if not storyboard:
        return requirement("failed", "narrative_storyboard.json", "Missing narrative storyboard")
    summary = storyboard.get("summary", {})
    missing = summary.get("missing_stage_ids", [])
    uneditable = summary.get("uneditable_stage_ids", [])
    missing_flow = summary.get("missing_flow_checks", [])
    ok = (
        summary.get("passed") is True
        and summary.get("left_to_right_flow_passed") is True
        and summary.get("all_stage_roles_editable") is True
        and not missing
        and not uneditable
        and not missing_flow
    )
    failure = "; ".join(
        part
        for part in [
            "summary.passed is not true" if summary.get("passed") is not True else "",
            "missing_stage_ids=" + ", ".join(missing) if missing else "",
            "uneditable_stage_ids=" + ", ".join(uneditable) if uneditable else "",
            "missing_flow_checks=" + ", ".join(missing_flow) if missing_flow else "",
        ]
        if part
    )
    return pass_if(ok, "narrative_storyboard.json summary", failure)


def design_review_gate_requirement(gate: dict) -> dict:
    if not gate:
        return requirement("failed", "design_review_gate.json", "Missing design review gate")
    summary = gate.get("summary", {})
    ok = (
        summary.get("machine_gate_passed") is True
        and not summary.get("missing_review_artifacts")
        and not summary.get("failed_criteria")
    )
    failure = "; ".join(
        part
        for part in [
            "machine_gate_passed is not true" if summary.get("machine_gate_passed") is not True else "",
            "missing_review_artifacts=" + ", ".join(summary.get("missing_review_artifacts", []))
            if summary.get("missing_review_artifacts")
            else "",
            "failed_criteria=" + ", ".join(summary.get("failed_criteria", [])) if summary.get("failed_criteria") else "",
        ]
        if part
    )
    return pass_if(ok, "design_review_gate.json summary", failure)


def style_seed_requirement(seed: dict, user_status: str) -> dict:
    if not seed:
        return requirement("failed", "style_seed_candidate.json", "Missing style seed candidate")
    if user_status == "passed":
        checklist = seed.get("promotion_checklist", {})
        ok = (
            seed.get("promotable_to_contract") is True
            and seed.get("status") == "accepted_style_seed"
            and checklist.get("ready_for_contract_update") is True
            and not checklist.get("blockers")
        )
        return pass_if(ok, "style_seed_candidate.json", "Style seed promotion_checklist is not ready after acceptance")
    ok = seed.get("machine_ready_for_human_review") is True and seed.get("status") == "pending_user_design_confirmation"
    return pass_if(ok, "style_seed_candidate.json", "Style seed candidate is not ready for human review")


def contract_promotion_requirement(plan: dict, user_status: str) -> dict:
    if not plan:
        return requirement("failed", "style_contract_promotion_plan.json", "Missing contract promotion plan")

    identity_check = plan.get("candidate_identity_check", {})
    blockers = plan.get("blockers", [])
    if user_status == "passed":
        failures = []
        if plan.get("status") != "accepted_style_seed":
            failures.append(f"status={plan.get('status')}")
        if plan.get("ready_to_apply") is not True:
            failures.append("ready_to_apply is not true")
        if blockers:
            failures.append("blockers=" + ", ".join(blockers))
        if identity_check.get("status") != "passed" or identity_check.get("passed") is not True:
            failures.append(identity_check.get("failure") or f"candidate_identity_check={identity_check.get('status')}")
        ok = not failures
        return pass_if(ok, "style_contract_promotion_plan.json", "; ".join(failures))

    ok = (
        plan.get("status") == "pending_user_design_confirmation"
        and plan.get("ready_to_apply") is False
        and blockers == ["user_design_confirmation"]
        and identity_check.get("status") == "pending_design_decision"
    )
    failure = (
        f"Expected pending non-applying plan blocked only by user_design_confirmation; "
        f"status={plan.get('status')}, ready_to_apply={plan.get('ready_to_apply')}, "
        f"blockers={blockers}, candidate_identity_check={identity_check.get('status')}"
    )
    return pass_if(ok, "style_contract_promotion_plan.json", failure)


def style_contract_application_requirement(application: dict, user_status: str) -> dict:
    if user_status == "passed":
        if not application:
            return requirement(
                "failed",
                "style_contract_application_report.json",
                "Missing style contract application report after acceptance",
            )
        failures = []
        if application.get("status") != "applied":
            failures.append(f"status={application.get('status')}")
        if application.get("applied") is not True:
            failures.append("applied is not true")
        if application.get("plan_ready_to_apply") is not True:
            failures.append("plan_ready_to_apply is not true")
        if application.get("post_acceptance_finalized") is not True:
            failures.append("post_acceptance_finalized is not true")
        if application.get("blockers"):
            failures.append("blockers=" + ", ".join(application.get("blockers", [])))
        targets = application.get("targets", [])
        roles = {target.get("role") for target in targets}
        if not {"primary_style_contract", "workflow_entrypoint"}.issubset(roles):
            failures.append("missing managed contract target records")
        return pass_if(not failures, "style_contract_application_report.json", "; ".join(failures))

    if not application:
        return requirement("passed", "style_contract_application_report.json", "Application report may be generated after review handoff.")
    ok = (
        application.get("status") == "blocked_plan_not_ready"
        and application.get("applied") is False
        and application.get("blockers") == ["user_design_confirmation"]
        and application.get("targets", []) == []
    )
    failure = (
        f"Expected blocked pending application with only user_design_confirmation; "
        f"status={application.get('status')}, applied={application.get('applied')}, "
        f"blockers={application.get('blockers')}, targets={len(application.get('targets', []))}"
    )
    return pass_if(ok, "style_contract_application_report.json", failure)


def artifact_hash_manifest_requirement(manifest: dict) -> dict:
    if not manifest:
        return requirement("failed", "artifact_hash_manifest.json", "Missing artifact hash manifest")

    summary = manifest.get("summary", {})
    missing = manifest.get("missing_artifacts", [])
    artifact_count = int(summary.get("artifact_count", 0))
    hashed_count = int(summary.get("hashed_artifact_count", 0))
    missing_count = int(summary.get("missing_artifact_count", len(missing)))
    ok = (
        manifest.get("hash_algorithm") == "sha256"
        and summary.get("core_artifacts_complete") is True
        and artifact_count > 0
        and hashed_count == artifact_count
        and missing_count == 0
        and not missing
    )
    failure = "; ".join(
        part
        for part in [
            "hash_algorithm is not sha256" if manifest.get("hash_algorithm") != "sha256" else "",
            "core_artifacts_complete is not true" if summary.get("core_artifacts_complete") is not True else "",
            f"artifact_count={artifact_count}" if artifact_count <= 0 else "",
            f"hashed_artifact_count={hashed_count}, artifact_count={artifact_count}" if hashed_count != artifact_count else "",
            f"missing_artifacts={', '.join(missing)}" if missing else "",
            f"missing_artifact_count={missing_count}" if missing_count != 0 else "",
        ]
        if part
    )
    return pass_if(ok, "artifact_hash_manifest.json", failure)


def audit_goal_completion(bundle: Path) -> dict:
    quality = read_json(bundle / "quality_gate.json")
    prompt = read_json(bundle / "prompt_plan.json")
    readiness = read_json(bundle / "readiness_pending.json")
    confirmation = read_json(bundle / "confirmation_evidence.json")
    semantic_matrix = read_json(bundle / "semantic_layer_matrix.json")
    narrative_storyboard = read_json(bundle / "narrative_storyboard.json")
    design_gate = read_json(bundle / "design_review_gate.json")
    review_index = read_json(bundle / "review_index_audit.json")
    browser = read_json(bundle / "review_index_browser_audit.json")
    seed = read_json(bundle / "style_seed_candidate.json")
    contract_plan = read_json(bundle / "style_contract_promotion_plan.json")
    style_contract_application = read_json(bundle / "style_contract_application_report.json")
    artifact_manifest = read_json(bundle / "artifact_hash_manifest.json")
    readiness_gate, user_gate = readiness_requirement(bundle, readiness)

    requirements = {
        "required_artifacts": artifact_requirements(bundle),
        "quality_gate": quality_requirements(quality),
        "complex_prompt_understanding": prompt_requirement(quality, prompt),
        "readiness_machine_requirements": readiness_gate,
        "confirmation_packet": confirmation_requirement(confirmation),
        "visual_review_handoff": visual_review_handoff_requirement(bundle, confirmation, review_index, browser),
        "semantic_layer_matrix": semantic_layer_matrix_requirement(semantic_matrix),
        "narrative_storyboard": narrative_storyboard_requirement(narrative_storyboard),
        "design_review_gate": design_review_gate_requirement(design_gate),
        "user_design_confirmation": user_gate,
    }
    requirements["style_seed_candidate"] = style_seed_requirement(seed, user_gate["status"])
    requirements["contract_promotion_plan"] = contract_promotion_requirement(contract_plan, user_gate["status"])
    requirements["style_contract_application"] = style_contract_application_requirement(style_contract_application, user_gate["status"])
    requirements["artifact_hash_manifest"] = artifact_hash_manifest_requirement(artifact_manifest)

    failed = [key for key, value in requirements.items() if value["status"] == "failed"]
    pending = [key for key, value in requirements.items() if value["status"] == "pending"]
    passed = [key for key, value in requirements.items() if value["status"] == "passed"]
    ready = not failed and not pending

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "ready_for_goal_completion": ready,
        "completion_blocker": pending[0] if pending else (failed[0] if failed else ""),
        "summary": {
            "passed_requirement_count": len(passed),
            "failed_requirement_count": len(failed),
            "pending_requirement_count": len(pending),
            "passed_requirements": passed,
            "failed_requirements": failed,
            "pending_requirements": pending,
        },
        "requirements": requirements,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    report = audit_goal_completion(args.bundle)
    out = args.out or args.bundle / "goal_completion_audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out}")
    if not report["ready_for_goal_completion"]:
        print(f"completion_blocker: {report['completion_blocker']}")
    return 0 if report["ready_for_goal_completion"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
