#!/usr/bin/env python
"""Audit current evidence before claiming graphical-abstract goal completion."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from graphical_abstract_browser_state import browser_decision_state_evidence


USER_GATE_ID = "user_design_confirmation"
POST_ACCEPTANCE_ID = "post_acceptance_finalization_and_contract_application"
VISUAL_REVISION_ID = "visual_revision_requested"

CURRENT_STATE_SOURCES = [
    "objective_completion_matrix.json",
    "goal_completion_audit.json",
    "readiness_pending.json",
    "confirmation_evidence.json",
    "review_index_audit.json",
    "preacceptance_safety_audit.json",
    "confirmation_handoff_audit.json",
    "review_index_browser_audit.json",
    "style_contract_application_report.json",
    "artifact_hash_manifest.json",
]

OPTIONAL_PROOF_FILES = {
    "review_index_browser_audit.json",
    "review_index_browser_snapshot.png",
}


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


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


def file_exists_for_proof(bundle: Path, skill_root: Path, proof_file: str) -> bool:
    if not proof_file:
        return False
    normalized = proof_file.replace("\\", "/").rstrip("/")
    if normalized == "scripts":
        return (skill_root / "scripts").exists()
    if normalized.startswith("scripts/"):
        return (skill_root / normalized).exists()
    if normalized == "SKILL.md" or normalized.startswith("references/"):
        return (skill_root / normalized).exists()
    return (bundle / proof_file).exists()


def missing_proof_files(bundle: Path, skill_root: Path, item: dict) -> list[str]:
    if item.get("id") == "post_acceptance_closure_dry_run" and (bundle / "design_decision.json").exists():
        return []
    return [
        proof
        for proof in item.get("proof_files", [])
        if proof not in OPTIONAL_PROOF_FILES
        if not file_exists_for_proof(bundle, skill_root, proof)
    ]


def goal_waiting_for_contract_application(goal: dict) -> bool:
    return (
        goal.get("ready_for_goal_completion") is False
        and goal.get("completion_blocker") == "style_contract_application"
        and goal.get("summary", {}).get("failed_requirements") == ["style_contract_application"]
        and not goal.get("summary", {}).get("pending_requirements", [])
    )


def source_consistency_failure(bundle: Path, item: dict) -> str:
    item_id = item.get("id", "")
    readiness = read_json(bundle / "readiness_pending.json").get("summary", {})
    goal = read_json(bundle / "goal_completion_audit.json")
    goal_summary = goal.get("summary", {})
    preacceptance = read_json(bundle / "preacceptance_safety_audit.json").get("summary", {})
    handoff = read_json(bundle / "confirmation_handoff_audit.json").get("summary", {})
    confirmation = read_json(bundle / "confirmation_evidence.json")
    review_index = read_json(bundle / "review_index_audit.json")
    browser = read_json(bundle / "review_index_browser_audit.json")
    app_report = read_json(bundle / "style_contract_application_report.json")

    if item_id == "skill_validation_guard":
        failures = []
        if not (bundle / "design_decision.json").exists():
            if goal.get("completion_blocker") != USER_GATE_ID:
                failures.append(f"goal completion_blocker={goal.get('completion_blocker')}")
            if goal_summary.get("failed_requirement_count") != 0:
                failures.append(f"goal failed_requirement_count={goal_summary.get('failed_requirement_count')}")
            if goal_summary.get("pending_requirements") != [USER_GATE_ID]:
                failures.append(f"goal pending_requirements={goal_summary.get('pending_requirements')}")
            if readiness.get("failed_requirement_count") != 0:
                failures.append(f"readiness failed_requirement_count={readiness.get('failed_requirement_count')}")
            if readiness.get("pending_requirements") != [USER_GATE_ID]:
                failures.append(f"readiness pending_requirements={readiness.get('pending_requirements')}")
            return "; ".join(failures)
        if app_report.get("status") == "applied":
            if goal.get("ready_for_goal_completion") is not True:
                failures.append(f"goal ready_for_goal_completion={goal.get('ready_for_goal_completion')}")
            if goal_summary.get("failed_requirement_count") != 0:
                failures.append(f"goal failed_requirement_count={goal_summary.get('failed_requirement_count')}")
            if goal_summary.get("pending_requirements"):
                failures.append(f"goal pending_requirements={goal_summary.get('pending_requirements')}")
            if readiness.get("ready_for_completion") is not True:
                failures.append(f"readiness ready_for_completion={readiness.get('ready_for_completion')}")
            return "; ".join(failures)
        if not goal_waiting_for_contract_application(goal):
            failures.append(
                "goal is not waiting only for style_contract_application: "
                f"blocker={goal.get('completion_blocker')}; "
                f"failed={goal_summary.get('failed_requirements')}; "
                f"pending={goal_summary.get('pending_requirements')}"
            )
        if readiness.get("ready_for_completion") is not True:
            failures.append(f"readiness ready_for_completion={readiness.get('ready_for_completion')}")
        return "; ".join(failures)

    if item_id == "preacceptance_boundary_preserved":
        failures = []
        if preacceptance.get("passed") is not True:
            failures.append(f"preacceptance passed={preacceptance.get('passed')}")
        if preacceptance.get("completion_blocker") != USER_GATE_ID:
            failures.append(f"completion_blocker={preacceptance.get('completion_blocker')}")
        if preacceptance.get("decision_record_exists") is not False:
            failures.append(f"decision_record_exists={preacceptance.get('decision_record_exists')}")
        if preacceptance.get("post_acceptance_finalization_report_exists") is not False:
            failures.append(
                "post_acceptance_finalization_report_exists="
                f"{preacceptance.get('post_acceptance_finalization_report_exists')}"
            )
        if preacceptance.get("not_a_design_decision") is not True:
            failures.append(f"not_a_design_decision={preacceptance.get('not_a_design_decision')}")
        return "; ".join(failures)

    if item_id == "confirmation_handoff_synchronized":
        failures = []
        if handoff.get("passed") is not True:
            failures.append(f"handoff passed={handoff.get('passed')}")
        if handoff.get("mode") != "preacceptance-confirmation-handoff-audit":
            failures.append(f"mode={handoff.get('mode')}")
        if handoff.get("pending_user_gate") != [USER_GATE_ID]:
            failures.append(f"pending_user_gate={handoff.get('pending_user_gate')}")
        if handoff.get("failed_check_count") != 0:
            failures.append(f"failed_check_count={handoff.get('failed_check_count')}")
        if handoff.get("decision_record_exists") is not False:
            failures.append(f"decision_record_exists={handoff.get('decision_record_exists')}")
        if handoff.get("post_acceptance_finalization_report_exists") is not False:
            failures.append(
                "post_acceptance_finalization_report_exists="
                f"{handoff.get('post_acceptance_finalization_report_exists')}"
            )
        if handoff.get("not_a_design_decision") is not True:
            failures.append(f"not_a_design_decision={handoff.get('not_a_design_decision')}")
        return "; ".join(failures)

    if item_id == "visual_review_handoff":
        failures = []
        confirmation_ready = confirmation.get("machine_ready_for_human_review")
        review_summary = review_index.get("summary", {})
        review_status = review_index.get("checks", {}).get("design_decision_sheet_status_visible", {})
        review_index_passed = review_summary.get("passed")
        review_index_status_visible = review_status.get("passed")
        if confirmation_ready is not True:
            failures.append(f"confirmation_ready={confirmation_ready}")
        if review_index_passed is not True:
            failures.append(f"review_index_passed={review_index_passed}")
        if review_index_status_visible is not True:
            failures.append(f"review_index_status_visible={review_index_status_visible}")
        browser_path = bundle / "review_index_browser_audit.json"
        if browser_path.exists():
            browser_summary = browser.get("summary", {})
            browser_passed = browser_summary.get("passed")
            browser_status_visible = browser_summary.get("design_decision_sheet_status_visible")
            if browser_passed is not True:
                failures.append(f"browser_passed={browser_passed}")
            if browser_status_visible is not True:
                failures.append(f"browser_status_visible={browser_status_visible}")
            state_evidence, state_failures = browser_decision_state_evidence(bundle, browser_summary)
            failures.extend(state_failures)
            evidence = str(item.get("evidence") or "")
        else:
            state_evidence = []
            evidence = str(item.get("evidence") or "")
        required_evidence_tokens = [
            "confirmation_ready=True",
            "review_index_passed=True",
            "review_index_status_visible=True",
        ]
        if browser_path.exists():
            required_evidence_tokens.extend(["browser_passed=True", "browser_status_visible=True"])
            required_evidence_tokens.extend(
                token.replace("=True", "=True")
                for token in state_evidence
                if token.endswith("=True")
            )
        for token in required_evidence_tokens:
            if token not in evidence:
                failures.append(f"objective_evidence_missing={token}")
        return "; ".join(failures)

    if item_id == POST_ACCEPTANCE_ID:
        finalized = (bundle / "post_acceptance_finalization_report.json").exists()
        applied = app_report.get("status") == "applied"
        goal_ready = goal.get("ready_for_goal_completion") is True
        if finalized and applied and goal_ready:
            return ""
        return (
            f"post_acceptance_finalization_report_exists={finalized}; "
            f"style_contract_application={app_report.get('status')}; "
            f"goal_ready={goal.get('ready_for_goal_completion')}"
        )

    return ""


def classify_requirement(bundle: Path, skill_root: Path, item: dict) -> dict:
    item_id = item.get("id", "")
    original_status = item.get("status", "")
    missing = missing_proof_files(bundle, skill_root, item)
    consistency_failure = source_consistency_failure(bundle, item)

    if original_status == "passed":
        if missing:
            audit_status = "failed"
            assessment = "current_evidence_missing"
            failure = "Missing current proof file(s): " + ", ".join(missing)
        elif consistency_failure:
            audit_status = "failed"
            assessment = "current_evidence_contradicts_summary"
            failure = consistency_failure
        else:
            audit_status = "proved"
            assessment = "proved_by_current_state"
            failure = ""
    elif item_id == USER_GATE_ID:
        revision = revision_decision(bundle)
        if revision:
            audit_status = "failed"
            assessment = "human_requested_visual_revision"
            failure = (
                "Human review requested visual revision; regenerate the candidate before completion. "
                f"Revision notes: {revision.get('notes') or 'none'}"
            )
        else:
            audit_status = "blocked"
            assessment = "missing_required_human_decision"
            failure = "Explicit user design confirmation has not been recorded."
    elif item_id == POST_ACCEPTANCE_ID:
        audit_status = "blocked"
        assessment = (
            "post_acceptance_actions_incomplete_after_user_confirmation"
            if (bundle / "design_decision.json").exists()
            else "post_acceptance_actions_not_allowed_before_user_confirmation"
        )
        failure = consistency_failure or "Post-acceptance finalization and contract application are not complete."
    elif str(original_status).startswith("pending"):
        audit_status = "blocked"
        assessment = "pending_required_gate"
        failure = item.get("blocker") or "Pending requirement"
    else:
        audit_status = "failed"
        assessment = "objective_matrix_reports_failure"
        failure = item.get("blocker") or item.get("evidence") or "Objective matrix row is not passed."

    return {
        "id": item_id,
        "objective_phrase": item.get("objective_phrase", ""),
        "objective_matrix_status": original_status,
        "audit_status": audit_status,
        "evidence_assessment": assessment,
        "current_state_evidence": item.get("evidence", ""),
        "proof_files": item.get("proof_files", []),
        "missing_current_proof_files": missing,
        "failure": failure,
        "human_judgment_required": bool(item.get("human_judgment_required")),
    }


def build_report(bundle: Path) -> dict:
    skill_root = Path(__file__).resolve().parents[1]
    objective = read_json(bundle / "objective_completion_matrix.json")
    objective_summary = objective.get("summary", {})
    goal = read_json(bundle / "goal_completion_audit.json")
    requirements = [
        classify_requirement(bundle, skill_root, item)
        for item in objective.get("requirements", [])
        if isinstance(item, dict)
    ]

    proved = [item["id"] for item in requirements if item["audit_status"] == "proved"]
    blocked = [item["id"] for item in requirements if item["audit_status"] == "blocked"]
    failed = [item["id"] for item in requirements if item["audit_status"] == "failed"]
    weak = [item["id"] for item in requirements if item["audit_status"] == "weak_or_missing"]
    decision_record_exists = (bundle / "design_decision.json").exists()
    revision = revision_decision(bundle)
    decision_state = design_decision_state(bundle, revision)
    post_acceptance_exists = (bundle / "post_acceptance_finalization_report.json").exists()
    goal_achieved = (
        goal.get("ready_for_goal_completion") is True
        and objective_summary.get("ready_for_goal_completion") is True
        and not blocked
        and not failed
        and not weak
    )
    blocker = VISUAL_REVISION_ID if revision else (blocked[0] if blocked else (failed[0] if failed else (weak[0] if weak else "")))
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "summary": {
            "goal_achieved": goal_achieved,
            "decision_state": decision_state,
            "completion_claim_allowed": goal_achieved,
            "completion_blocker": blocker,
            "proved_requirement_count": len(proved),
            "blocked_requirement_count": len(blocked),
            "failed_requirement_count": len(failed),
            "weak_or_missing_evidence_count": len(weak),
            "proved_requirements": proved,
            "blocking_requirements": blocked,
            "failed_requirements": failed,
            "weak_or_missing_evidence_requirements": weak,
            "decision_record_exists": decision_record_exists,
            "post_acceptance_finalization_report_exists": post_acceptance_exists,
            "revision_requested": bool(revision),
            "revision_notes": str(revision.get("notes") or ""),
            "not_a_design_decision": True,
            "current_state_sources_inspected": CURRENT_STATE_SOURCES,
            "source_goal_ready_for_completion": goal.get("ready_for_goal_completion"),
            "source_objective_ready_for_goal_completion": objective_summary.get("ready_for_goal_completion"),
        },
        "requirements": requirements,
    }


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    verdict = "goal is complete" if summary["goal_achieved"] else "goal is not complete"
    lines = [
        "# Completion Evidence Audit",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "This audit inspects current-state evidence before any completion claim. It is not a design decision and does not create acceptance artifacts.",
        "",
        "## Summary",
        "",
        f"- Verdict: `{verdict}`",
        f"- Decision state: `{summary['decision_state']}`",
        f"- Completion claim allowed: `{summary['completion_claim_allowed']}`",
        f"- Completion blocker: `{summary['completion_blocker'] or 'none'}`",
        f"- Proved requirements: `{summary['proved_requirement_count']}`",
        f"- Blocked requirements: `{summary['blocked_requirement_count']}`",
        f"- Failed requirements: `{summary['failed_requirement_count']}`",
        f"- Weak or missing evidence: `{summary['weak_or_missing_evidence_count']}`",
        f"- Decision record exists: `{summary['decision_record_exists']}`",
        f"- Post-acceptance finalization report exists: `{summary['post_acceptance_finalization_report_exists']}`",
        "",
        "## Current-State Sources",
        "",
    ]
    for source in summary["current_state_sources_inspected"]:
        lines.append(f"- `{source}`")
    lines.extend(
        [
            "",
            "## Requirement Evidence",
            "",
            "| Requirement | Audit status | Evidence assessment | Failure/blocker |",
            "| --- | --- | --- | --- |",
        ]
    )
    for item in report["requirements"]:
        failure = str(item["failure"]).replace("|", "/") or "none"
        lines.append(
            f"| `{item['id']}` | `{item['audit_status']}` | "
            f"`{item['evidence_assessment']}` | {failure} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "Do not call `update_goal` while this audit says the goal is not complete. The expected pre-acceptance blocker is `user_design_confirmation`; post-acceptance finalization and guarded contract application come only after explicit acceptance.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_completion_evidence_audit(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_report(bundle)
    json_path = out_json or bundle / "completion_evidence_audit.json"
    md_path = out_md or bundle / "completion_evidence_audit.md"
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

    report = write_completion_evidence_audit(args.bundle, out_json=args.out_json, out_md=args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'completion_evidence_audit.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'completion_evidence_audit.md'}")
    if not report["summary"]["goal_achieved"]:
        print(f"completion_blocker: {report['summary']['completion_blocker']}")
    return 0 if report["summary"]["goal_achieved"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
