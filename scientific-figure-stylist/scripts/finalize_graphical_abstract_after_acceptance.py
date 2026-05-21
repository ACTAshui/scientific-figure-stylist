#!/usr/bin/env python
"""Refresh post-acceptance evidence for an accepted graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from audit_graphical_abstract_goal_completion import audit_goal_completion
from audit_graphical_abstract_readiness import audit_readiness, check_decision_candidate_identity
from audit_graphical_abstract_review_index import audit_review_index
from make_graphical_abstract_artifact_manifest import build_manifest
from make_graphical_abstract_confirmation_packet import machine_summary, write_markdown as write_confirmation_markdown
from make_graphical_abstract_contract_promotion_plan import build_plan, write_markdown as write_promotion_markdown
from make_graphical_abstract_completion_evidence_audit import write_completion_evidence_audit
from make_graphical_abstract_design_decision_sheet import write_markdown as write_decision_sheet_markdown
from make_graphical_abstract_design_review_gate import write_design_review_gate
from make_graphical_abstract_layer_matrix import write_layer_matrix
from make_graphical_abstract_narrative_storyboard import write_storyboard
from make_graphical_abstract_objective_completion_matrix import write_objective_completion_matrix
from make_graphical_abstract_post_acceptance_runbook import write_runbook
from make_graphical_abstract_review_index import write_review_index
from make_graphical_abstract_review_index_browser_snapshot import write_snapshot as write_browser_snapshot
from make_graphical_abstract_style_seed_candidate import build_seed


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def step_result(step_id: str, label: str, ok: bool, evidence: str, failure: str = "") -> dict:
    return {
        "id": step_id,
        "label": label,
        "status": "passed" if ok else "failed",
        "evidence": evidence,
        "failure": "" if ok else failure,
    }


def blocked_report(bundle: Path, status: str, step: dict, decision_path: Path) -> dict:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "design_decision_path": str(decision_path.resolve()),
        "status": status,
        "ready_for_goal_completion": False,
        "decision_bound_artifacts_preserved": False,
        "steps": [step],
        "summaries": {},
    }


def append_post_report_evidence(bundle: Path, report: dict) -> dict:
    objective_json_path = bundle / "objective_completion_matrix.json"
    objective_md_path = bundle / "objective_completion_matrix.md"
    objective = write_objective_completion_matrix(
        bundle,
        out_json=objective_json_path,
        out_md=objective_md_path,
    )
    objective_summary = objective.get("summary", {})
    objective_ok = (
        objective_summary.get("failed_requirement_count") == 0
        and objective_summary.get("pending_requirements") == [
            "post_acceptance_finalization_and_contract_application"
        ]
        and objective_summary.get("decision_record_exists") is True
        and objective_summary.get("post_acceptance_finalization_report_exists") is True
    )
    report["steps"].append(
        step_result(
            "refresh_objective_completion_matrix",
            "Refresh objective matrix after accepted finalization report is written",
            objective_ok,
            str(objective_json_path.resolve()),
            ", ".join(objective_summary.get("failed_requirements", []) + objective_summary.get("pending_requirements", [])),
        )
    )
    report.setdefault("summaries", {})["objective_completion_matrix"] = {
        "path": str(objective_json_path.resolve()),
        "summary": objective_summary,
    }

    completion_json_path = bundle / "completion_evidence_audit.json"
    completion_md_path = bundle / "completion_evidence_audit.md"
    completion = write_completion_evidence_audit(
        bundle,
        out_json=completion_json_path,
        out_md=completion_md_path,
    )
    completion_summary = completion.get("summary", {})
    completion_ok = (
        completion_summary.get("goal_achieved") is False
        and completion_summary.get("completion_claim_allowed") is False
        and completion_summary.get("completion_blocker") == "post_acceptance_finalization_and_contract_application"
        and completion_summary.get("failed_requirement_count") == 0
        and completion_summary.get("blocking_requirements") == [
            "post_acceptance_finalization_and_contract_application"
        ]
    )
    report["steps"].append(
        step_result(
            "refresh_completion_evidence_audit",
            "Refresh completion evidence audit after accepted finalization",
            completion_ok,
            str(completion_json_path.resolve()),
            completion_summary.get("completion_blocker", "Completion evidence audit did not match post-acceptance state."),
        )
    )
    report.setdefault("summaries", {})["completion_evidence_audit"] = {
        "path": str(completion_json_path.resolve()),
        "summary": completion_summary,
    }
    if report.get("status") == "accepted_finalized" and not (objective_ok and completion_ok):
        report["status"] = "blocked_refresh_failure"
    report["ready_for_goal_completion"] = False
    return report


def validate_decision(bundle: Path, decision_path: Path) -> tuple[dict, dict | None]:
    if not decision_path.exists():
        step = step_result(
            "validate_accepted_design_decision",
            "Accepted design decision exists",
            False,
            str(decision_path.resolve()),
            "Missing design_decision.json; finalization cannot create visual acceptance.",
        )
        return blocked_report(bundle, "blocked_missing_design_decision", step, decision_path), None

    decision = read_json(decision_path)
    evidence = str(decision_path.resolve())
    if decision.get("bundle") != str(bundle.resolve()):
        step = step_result(
            "validate_accepted_design_decision",
            "Accepted design decision belongs to this bundle",
            False,
            evidence,
            f"Design decision belongs to another bundle: {decision.get('bundle')}",
        )
        return blocked_report(bundle, "blocked_design_decision_bundle_mismatch", step, decision_path), None

    if decision.get("decision") != "accept_current_visual_direction" or decision.get("accepted") is not True:
        step = step_result(
            "validate_accepted_design_decision",
            "Accepted visual direction is recorded",
            False,
            evidence,
            f"Design decision is not accepted: {decision.get('decision')}",
        )
        return blocked_report(bundle, "blocked_unaccepted_design_decision", step, decision_path), None

    identity_failure = check_decision_candidate_identity(bundle, decision)
    if identity_failure:
        step = step_result(
            "validate_accepted_design_decision",
            "Accepted candidate hashes still match",
            False,
            evidence,
            identity_failure,
        )
        return blocked_report(bundle, "blocked_candidate_identity_mismatch", step, decision_path), None

    return {}, decision


def finalize_bundle(bundle: Path, decision_path: Path | None = None) -> dict:
    resolved_decision_path = decision_path or bundle / "design_decision.json"
    blocked, decision = validate_decision(bundle, resolved_decision_path)
    if decision is None:
        return blocked

    browser_audit_path = bundle / "review_index_browser_audit.json"
    browser_snapshot_path = bundle / "review_index_browser_snapshot.png"
    had_browser_evidence = browser_audit_path.exists() or browser_snapshot_path.exists()
    if had_browser_evidence:
        browser_audit_path.unlink(missing_ok=True)
        browser_snapshot_path.unlink(missing_ok=True)

    steps: list[dict] = [
        step_result(
            "validate_accepted_design_decision",
            "Accepted design decision and candidate hashes are valid",
            True,
            str(resolved_decision_path.resolve()),
        )
    ]

    write_design_review_gate(bundle, bundle / "design_review_gate.json", bundle / "design_review_gate.md")
    readiness = audit_readiness(bundle, user_confirmed=False, design_decision_path=resolved_decision_path)
    readiness_path = bundle / "readiness_pending.json"
    write_json(readiness_path, readiness)
    readiness_ok = readiness.get("summary", {}).get("ready_for_completion") is True
    steps.append(
        step_result(
            "refresh_readiness_audit",
            "Refresh readiness with accepted design decision",
            readiness_ok,
            str(readiness_path.resolve()),
            "; ".join(readiness.get("summary", {}).get("failed_requirements", []) + readiness.get("summary", {}).get("pending_requirements", [])),
        )
    )

    seed = build_seed(bundle, resolved_decision_path)
    seed_path = bundle / "style_seed_candidate.json"
    write_json(seed_path, seed)
    seed_ok = seed.get("status") == "accepted_style_seed" and seed.get("promotable_to_contract") is True
    steps.append(
        step_result(
            "refresh_style_seed_candidate",
            "Refresh accepted style seed candidate",
            seed_ok,
            str(seed_path.resolve()),
            seed.get("promotion_gate", {}).get("blocking_reason", "Style seed is not promotable."),
        )
    )

    # The goal audit treats the contract promotion plan as closure evidence, so
    # refresh a current non-applying preview before asking the objective audit to
    # decide whether the accepted style seed can close.
    manifest_path = bundle / "artifact_hash_manifest.json"
    plan_json_path = bundle / "style_contract_promotion_plan.json"
    plan_md_path = bundle / "style_contract_promotion_plan.md"
    write_json(manifest_path, build_manifest(bundle))
    preliminary_plan = build_plan(bundle)
    write_json(plan_json_path, preliminary_plan)
    write_promotion_markdown(preliminary_plan, plan_md_path)

    goal = audit_goal_completion(bundle)
    goal_path = bundle / "goal_completion_audit.json"
    write_json(goal_path, goal)
    goal_ok = goal.get("ready_for_goal_completion") is True
    goal_waiting_for_contract_application = (
        goal.get("ready_for_goal_completion") is False
        and goal.get("completion_blocker") == "style_contract_application"
        and goal.get("summary", {}).get("failed_requirements") == ["style_contract_application"]
        and not goal.get("summary", {}).get("pending_requirements", [])
    )
    steps.append(
        step_result(
            "refresh_goal_completion_audit",
            "Refresh objective-level completion audit",
            goal_ok or goal_waiting_for_contract_application,
            str(goal_path.resolve()),
            goal.get("completion_blocker", "Goal completion audit is not ready."),
        )
    )

    manifest = build_manifest(bundle)
    write_json(manifest_path, manifest)
    manifest_ok = manifest.get("summary", {}).get("core_artifacts_complete") is True
    steps.append(
        step_result(
            "refresh_artifact_hash_manifest",
            "Refresh candidate artifact hash manifest",
            manifest_ok,
            str(manifest_path.resolve()),
            ", ".join(manifest.get("missing_artifacts", [])),
        )
    )

    plan = build_plan(bundle)
    write_json(plan_json_path, plan)
    write_promotion_markdown(plan, plan_md_path)
    plan_ok = plan.get("ready_to_apply") is True
    steps.append(
        step_result(
            "refresh_contract_promotion_plan",
            "Refresh non-applying contract promotion preview",
            plan_ok,
            str(plan_json_path.resolve()),
            ", ".join(plan.get("blockers", [])),
        )
    )

    layer_matrix_json_path = bundle / "semantic_layer_matrix.json"
    layer_matrix_md_path = bundle / "semantic_layer_matrix.md"
    layer_matrix = write_layer_matrix(bundle, layer_matrix_json_path, layer_matrix_md_path)
    layer_matrix_ok = (
        layer_matrix.get("summary", {}).get("passed") is True
        and layer_matrix.get("decision_gate", {}).get("design_decision_exists") is True
    )
    steps.append(
        step_result(
            "refresh_semantic_layer_matrix",
            "Refresh PPT/SVG semantic layer matrix",
            layer_matrix_ok,
            str(layer_matrix_json_path.resolve()),
            ", ".join(layer_matrix.get("summary", {}).get("missing_roles", [])),
        )
    )

    storyboard_json_path = bundle / "narrative_storyboard.json"
    storyboard_md_path = bundle / "narrative_storyboard.md"
    storyboard = write_storyboard(bundle, storyboard_json_path, storyboard_md_path)
    storyboard_ok = (
        storyboard.get("summary", {}).get("passed") is True
        and storyboard.get("decision_gate", {}).get("design_decision_exists") is True
    )
    steps.append(
        step_result(
            "refresh_narrative_storyboard",
            "Refresh left-to-right narrative storyboard",
            storyboard_ok,
            str(storyboard_json_path.resolve()),
            "; ".join(
                storyboard.get("summary", {}).get("missing_stage_ids", [])
                + storyboard.get("summary", {}).get("uneditable_stage_ids", [])
                + storyboard.get("summary", {}).get("missing_flow_checks", [])
            ),
        )
    )

    design_gate_json_path = bundle / "design_review_gate.json"
    design_gate_md_path = bundle / "design_review_gate.md"
    design_gate = write_design_review_gate(bundle, design_gate_json_path, design_gate_md_path)
    design_gate_ok = (
        design_gate.get("summary", {}).get("machine_gate_passed") is True
        and design_gate.get("summary", {}).get("human_confirmation_status") == "accepted_current_visual_direction"
    )
    steps.append(
        step_result(
            "refresh_design_review_gate",
            "Refresh human visual design-review gate",
            design_gate_ok,
            str(design_gate_json_path.resolve()),
            "; ".join(design_gate.get("summary", {}).get("failed_criteria", [])),
        )
    )

    confirmation = machine_summary(bundle)
    confirmation_json_path = bundle / "confirmation_evidence.json"
    confirmation_md_path = bundle / "confirmation_packet.md"
    write_json(confirmation_json_path, confirmation)
    write_confirmation_markdown(confirmation, confirmation_md_path)
    confirmation_ok = (
        confirmation.get("ready_for_completion") is True
        and confirmation.get("human_review_gate", {}).get("status") == "accepted_completion_ready"
    )
    steps.append(
        step_result(
            "refresh_confirmation_packet",
            "Refresh final human-confirmation packet",
            confirmation_ok,
            str(confirmation_json_path.resolve()),
            ", ".join(confirmation.get("failed_requirements", []) + confirmation.get("pending_requirements", [])),
        )
    )

    decision_sheet_path = bundle / "design_decision_sheet.md"
    write_decision_sheet_markdown(bundle, decision_sheet_path)
    decision_sheet_text = decision_sheet_path.read_text(encoding="utf-8")
    decision_sheet_ok = (
        "Decision record present: `true`" in decision_sheet_text
        and (
            "Goal ready for completion: `true`" in decision_sheet_text
            or "Completion blocker: `style_contract_application`" in decision_sheet_text
        )
    )
    steps.append(
        step_result(
            "refresh_design_decision_sheet",
            "Refresh accepted design-decision sheet",
            decision_sheet_ok,
            str(decision_sheet_path.resolve()),
            "Decision sheet did not reflect accepted completion-ready state.",
        )
    )

    review_index_path = bundle / "review_index.html"
    write_review_index(bundle, review_index_path)
    review_index_text = review_index_path.read_text(encoding="utf-8")
    review_index_ok = (
        "accepted_completion_ready" in review_index_text
        and "design_decision.json is intentionally absent" not in review_index_text
        and "style_contract_application" in review_index_text
    )
    steps.append(
        step_result(
            "refresh_review_index",
            "Refresh local HTML review index",
            review_index_ok,
            str(review_index_path.resolve()),
            "Review index did not reflect accepted state and the remaining style-contract application gate.",
        )
    )

    review_index_audit_path = bundle / "review_index_audit.json"
    review_index_audit = audit_review_index(bundle)
    write_json(review_index_audit_path, review_index_audit)
    review_index_audit_ok = review_index_audit.get("summary", {}).get("passed") is True
    steps.append(
        step_result(
            "refresh_review_index_audit",
            "Refresh machine audit for the HTML review index",
            review_index_audit_ok,
            str(review_index_audit_path.resolve()),
            ", ".join(review_index_audit.get("summary", {}).get("failed_checks", [])),
        )
    )

    browser_report = {}
    browser_audit_ok = None
    if had_browser_evidence or browser_audit_path.exists() or browser_snapshot_path.exists():
        browser_report = write_browser_snapshot(bundle, browser_snapshot_path, browser_audit_path)
        browser_summary = browser_report.get("summary", {})
        browser_audit_ok = (
            browser_summary.get("passed") is True
            and browser_summary.get("accepted_gate_visible") is True
            and browser_summary.get("decision_presence_visible") is True
        )
        steps.append(
            step_result(
                "refresh_review_index_browser_audit",
                "Refresh optional browser-rendered review index audit for the accepted state",
                bool(browser_audit_ok),
                str(browser_audit_path.resolve()),
                ", ".join(browser_summary.get("failures", [])) or browser_summary.get("failure", "Browser audit did not match accepted state."),
            )
        )

    runbook_path = bundle / "post_acceptance_finalization_runbook.md"
    write_runbook(bundle, runbook_path)
    runbook_text = runbook_path.read_text(encoding="utf-8")
    runbook_ok = (
        "finalizer alone is not goal completion" in runbook_text
        and "apply_graphical_abstract_style_contract.py" in runbook_text
        and "style_contract_application_report.json" in runbook_text
    )
    steps.append(
        step_result(
            "refresh_post_acceptance_runbook",
            "Refresh explicit post-acceptance runbook",
            runbook_ok,
            str(runbook_path.resolve()),
            "Runbook did not describe the guarded contract-application closure step.",
        )
    )

    post_identity_failure = check_decision_candidate_identity(bundle, decision)
    preserved = not post_identity_failure
    if not preserved:
        steps.append(
            step_result(
                "verify_decision_bound_artifacts_preserved",
                "Verify finalization did not edit accepted visual-decision artifacts",
                False,
                str(resolved_decision_path.resolve()),
                post_identity_failure,
            )
        )

    all_steps_ok = all(step["status"] == "passed" for step in steps)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "design_decision_path": str(resolved_decision_path.resolve()),
        "status": "accepted_finalized" if all_steps_ok and preserved else "blocked_refresh_failure",
        "ready_for_goal_completion": bool(goal_ok and all_steps_ok and preserved),
        "decision_bound_artifacts_preserved": preserved,
        "steps": steps,
        "summaries": {
            "readiness": readiness.get("summary", {}),
            "style_seed": {
                "status": seed.get("status"),
                "promotable_to_contract": seed.get("promotable_to_contract"),
                "promotion_checklist": seed.get("promotion_checklist", {}),
            },
            "goal_completion": {
                "ready_for_goal_completion": goal.get("ready_for_goal_completion"),
                "completion_blocker": goal.get("completion_blocker"),
                "summary": goal.get("summary", {}),
            },
            "artifact_manifest": manifest.get("summary", {}),
            "contract_promotion_plan": {
                "ready_to_apply": plan.get("ready_to_apply"),
                "blockers": plan.get("blockers", []),
                "candidate_identity_check": plan.get("candidate_identity_check", {}),
            },
            "semantic_layer_matrix": {
                "path": str(layer_matrix_json_path.resolve()),
                "summary": layer_matrix.get("summary", {}),
                "decision_gate": layer_matrix.get("decision_gate", {}),
            },
            "narrative_storyboard": {
                "path": str(storyboard_json_path.resolve()),
                "summary": storyboard.get("summary", {}),
                "decision_gate": storyboard.get("decision_gate", {}),
            },
            "design_review_gate": {
                "path": str(design_gate_json_path.resolve()),
                "summary": design_gate.get("summary", {}),
            },
            "confirmation_packet": {
                "ready_for_completion": confirmation.get("ready_for_completion"),
                "human_review_gate": confirmation.get("human_review_gate", {}),
            },
            "review_index": {
                "path": str(review_index_path.resolve()),
                "refreshed": review_index_ok,
            },
            "review_index_audit": {
                "path": str(review_index_audit_path.resolve()),
                "passed": review_index_audit_ok,
                "summary": review_index_audit.get("summary", {}),
            },
            "review_index_browser_audit": {
                "path": str(browser_audit_path.resolve()),
                "refreshed": browser_audit_ok,
                "summary": browser_report.get("summary", {}),
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--design-decision", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    report = finalize_bundle(args.bundle, args.design_decision)
    out = args.out or args.bundle / "post_acceptance_finalization_report.json"
    write_json(out, report)
    if report["status"] == "accepted_finalized":
        report = append_post_report_evidence(args.bundle, report)
        write_json(out, report)
    print(f"Wrote {out}")
    if report["status"] != "accepted_finalized":
        print(f"status: {report['status']}")
    return 0 if report["status"] == "accepted_finalized" else 1


if __name__ == "__main__":
    raise SystemExit(main())
