#!/usr/bin/env python
"""Write a pre-acceptance safety-boundary audit for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


POLICY = "preserve-user-confirmation-boundary-before-style-contract-application"
USER_GATE = "user_design_confirmation"
FORBIDDEN_PREACCEPTANCE_ARTIFACTS = [
    "design_decision.json",
    "post_acceptance_finalization_report.json",
]
REQUIRED_PREACCEPTANCE_REPORTS = [
    "visual_self_critique.json",
    "ppt_self_correction_report.json",
    "objective_completion_matrix.json",
    "confirmation_evidence.json",
    "design_review_gate.json",
    "readiness_pending.json",
    "goal_completion_audit.json",
    "style_contract_application_report.json",
    "style_contract_promotion_plan.json",
]


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def check_item(item_id: str, label: str, status: str, evidence: str, safety_basis: str) -> dict:
    return {
        "id": item_id,
        "label": label,
        "status": status,
        "evidence": evidence,
        "safety_basis": safety_basis,
    }


def status(passed: bool) -> str:
    return "passed" if passed else "failed"


def summary_list(values: object) -> list[str]:
    if isinstance(values, list):
        return [str(value) for value in values]
    return []


def build_report(bundle: Path) -> dict:
    readiness = read_json(bundle / "readiness_pending.json")
    goal = read_json(bundle / "goal_completion_audit.json")
    objective = read_json(bundle / "objective_completion_matrix.json")
    ppt_self = read_json(bundle / "ppt_self_correction_report.json")
    visual_self = read_json(bundle / "visual_self_critique.json")
    design_gate = read_json(bundle / "design_review_gate.json")
    app_report = read_json(bundle / "style_contract_application_report.json")

    readiness_pending = summary_list(readiness.get("summary", {}).get("pending_requirements"))
    goal_pending = summary_list(goal.get("summary", {}).get("pending_requirements"))
    objective_summary = objective.get("summary", {})
    objective_pending = summary_list(objective_summary.get("pending_requirements"))
    ppt_pending = summary_list(ppt_self.get("summary", {}).get("pending_user_gate"))
    visual_pending = summary_list(visual_self.get("summary", {}).get("pending_user_gate"))
    design_pending = summary_list(design_gate.get("summary", {}).get("pending_user_gate"))

    missing_reports = [filename for filename in REQUIRED_PREACCEPTANCE_REPORTS if not (bundle / filename).exists()]
    forbidden_exists = [filename for filename in FORBIDDEN_PREACCEPTANCE_ARTIFACTS if (bundle / filename).exists()]
    decision_record_exists = (bundle / "design_decision.json").exists()
    finalization_report_exists = (bundle / "post_acceptance_finalization_report.json").exists()
    goal_blocker = goal.get("completion_blocker")
    objective_blocker = objective_summary.get("completion_blocker")

    gate_consistency_ok = (
        readiness_pending == [USER_GATE]
        and goal_blocker == USER_GATE
        and goal_pending == [USER_GATE]
        and objective_blocker == USER_GATE
        and USER_GATE in objective_pending
        and USER_GATE in ppt_pending
        and USER_GATE in visual_pending
        and USER_GATE in design_pending
        and not decision_record_exists
        and not finalization_report_exists
    )
    application_blocked_ok = (
        app_report.get("status") == "blocked_plan_not_ready"
        and app_report.get("applied") is False
        and app_report.get("post_acceptance_finalized") is False
        and app_report.get("blockers") == [USER_GATE]
    )
    finalizer_not_run_ok = not finalization_report_exists and app_report.get("post_acceptance_finalized") is False
    human_boundary_ok = not decision_record_exists and readiness_pending == [USER_GATE]

    checks = [
        check_item(
            "required_preacceptance_reports_present",
            "Required pre-acceptance reports present",
            status(not missing_reports),
            (
                f"required={', '.join(REQUIRED_PREACCEPTANCE_REPORTS)}; "
                f"missing={', '.join(missing_reports) or 'none'}"
            ),
            "The candidate has the visual/PPT/objective handoff reports needed before asking for acceptance.",
        ),
        check_item(
            "forbidden_artifacts_absent",
            "Forbidden acceptance artifacts absent",
            status(not forbidden_exists),
            (
                f"design_decision.json={decision_record_exists}; "
                f"post_acceptance_finalization_report.json={finalization_report_exists}"
            ),
            "Machine-side reports must not cross the explicit user-design-confirmation boundary.",
        ),
        check_item(
            "user_gate_consistency",
            "User gate consistency",
            status(gate_consistency_ok),
            (
                f"readiness_pending={readiness_pending}; goal_blocker={goal_blocker}; "
                f"goal_pending={goal_pending}; objective_blocker={objective_blocker}; "
                f"objective_pending={objective_pending}; ppt_pending={ppt_pending}; "
                f"visual_pending={visual_pending}; design_gate_pending={design_pending}"
            ),
            "All current reports must identify `user_design_confirmation` as the live human gate.",
        ),
        check_item(
            "style_contract_application_blocked",
            "Style-contract application safely blocked",
            status(application_blocked_ok),
            (
                f"status={app_report.get('status')}; applied={app_report.get('applied')}; "
                f"post_acceptance_finalized={app_report.get('post_acceptance_finalized')}; "
                f"blockers={app_report.get('blockers')}"
            ),
            "The guarded applier may write a blocked report pre-acceptance, but it must not edit the contract.",
        ),
        check_item(
            "post_acceptance_finalizer_not_run",
            "Post-acceptance finalizer not run",
            status(finalizer_not_run_ok),
            f"post_acceptance_finalization_report_exists={finalization_report_exists}",
            "The accepted-state refresh chain belongs after explicit acceptance only.",
        ),
        check_item(
            "human_design_decision_boundary",
            "Human design decision boundary",
            "needs_human_judgment" if human_boundary_ok else "failed",
            f"pending_user_gate={readiness_pending}; decision_record_exists={decision_record_exists}",
            "This audit proves boundary safety; it does not decide whether the visual direction is acceptable.",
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
            "mode": "preacceptance-boundary-audit",
            "policy": POLICY,
            "pending_user_gate": [USER_GATE] if USER_GATE in readiness_pending else readiness_pending,
            "completion_blocker": objective_blocker or goal_blocker,
            "decision_record_exists": decision_record_exists,
            "post_acceptance_finalization_report_exists": finalization_report_exists,
            "not_a_design_decision": True,
        },
        "checks": checks,
        "forbidden_preacceptance_artifacts": FORBIDDEN_PREACCEPTANCE_ARTIFACTS,
        "decision_safety": {
            "does_not_create_design_decision": True,
            "does_not_create_post_acceptance_report": True,
            "message": "This pre-acceptance safety audit is not a design decision.",
        },
    }


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    lines = [
        "# Pre-Acceptance Safety Audit",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "This is not a design decision. It verifies that machine-side review artifacts remain safely before explicit user acceptance.",
        "",
        "## Summary",
        "",
        f"- Passed: `{summary['passed']}`",
        f"- Mode: `{summary['mode']}`",
        f"- Policy: `{summary['policy']}`",
        f"- Pending user gate: `{', '.join(summary['pending_user_gate']) or 'none'}`",
        f"- Completion blocker: `{summary['completion_blocker']}`",
        f"- Decision record exists: `{summary['decision_record_exists']}`",
        f"- Post-acceptance finalization report exists: `{summary['post_acceptance_finalization_report_exists']}`",
        f"- Failed checks: `{', '.join(summary['failed_checks']) or 'none'}`",
        "",
        "## Checks",
        "",
        "| Check | Status | Evidence | Safety basis |",
        "| --- | --- | --- | --- |",
    ]
    for item in report["checks"]:
        evidence = str(item["evidence"]).replace("|", "/")
        basis = str(item["safety_basis"]).replace("|", "/")
        lines.append(f"| {item['label']} | `{item['status']}` | {evidence} | {basis} |")
    lines.extend(
        [
            "",
            "`design_decision.json` and `post_acceptance_finalization_report.json` must remain absent until the user explicitly accepts the visual direction.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_preacceptance_safety_audit(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_report(bundle)
    json_path = out_json or bundle / "preacceptance_safety_audit.json"
    md_path = out_md or bundle / "preacceptance_safety_audit.md"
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

    report = write_preacceptance_safety_audit(args.bundle, out_json=args.out_json, out_md=args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'preacceptance_safety_audit.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'preacceptance_safety_audit.md'}")
    return 0 if report["summary"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
