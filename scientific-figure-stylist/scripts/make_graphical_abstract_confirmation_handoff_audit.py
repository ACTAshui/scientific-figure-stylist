#!/usr/bin/env python
"""Audit the pending human-confirmation handoff for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from make_graphical_abstract_design_decision_sheet_image import build_status_pills


LOCALIZED_ACCEPT = "\u63a5\u53d7\u5f53\u524d\u89c6\u89c9\u65b9\u5411"
LOCALIZED_REVISION = "\u9700\u8981\u4fee\u6539\uff1a<\u8bf4\u660e\u5177\u4f53\u89c6\u89c9\u95ee\u9898>"
PENDING_GATE = "user_design_confirmation"

HANDOFF_ENTRYPOINTS = [
    "confirmation_packet.md",
    "confirmation_evidence.json",
    "design_decision_sheet.md",
    "review_index.html",
    "visual_acceptance_revision_matrix.md",
]

VISUAL_REVIEW_ASSETS = [
    "ct_dic_fatigue_graphical_abstract.png",
    "design_confirmation_board.png",
    "design_zoom_inspection_sheet.png",
    "design_decision_sheet.png",
    "ct_dic_fatigue_graphical_abstract.pptx",
    "ct_dic_fatigue_graphical_abstract.svg",
]

COMPANION_REPORTS = [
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
    "objective_completion_matrix.md",
    "objective_completion_matrix.json",
    "preacceptance_safety_audit.md",
    "preacceptance_safety_audit.json",
]

TEXT_HANDOFF_FILES = [
    "confirmation_packet.md",
    "design_decision_sheet.md",
    "review_index.html",
    "visual_acceptance_revision_matrix.md",
]


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def file_states(bundle: Path, filenames: list[str]) -> dict[str, bool]:
    return {filename: (bundle / filename).exists() and (bundle / filename).stat().st_size > 0 for filename in filenames}


def status_check(check_id: str, passed: bool, evidence: str, failure: str = "") -> dict:
    return {
        "id": check_id,
        "status": "passed" if passed else "failed",
        "evidence": evidence,
        "failure": "" if passed else failure,
    }


def human_boundary_check() -> dict:
    return {
        "id": "human_confirmation_boundary",
        "status": "needs_human_judgment",
        "evidence": (
            "Machine handoff is synchronized, but visual acceptance still requires explicit "
            f"{PENDING_GATE} from the user."
        ),
        "failure": "",
    }


def summarize_states(states: dict[str, bool]) -> str:
    return "; ".join(f"{filename}={exists}" for filename, exists in states.items())


def all_text(bundle: Path) -> dict[str, str]:
    return {filename: read_text(bundle / filename) for filename in TEXT_HANDOFF_FILES}


def design_decision_sheet_status_check(goal: dict, bundle: Path) -> dict:
    seed = read_json(bundle / "style_seed_candidate.json")
    plan = read_json(bundle / "style_contract_promotion_plan.json")
    pills = build_status_pills(goal=goal, seed=seed, plan=plan)
    badges = [pill["badge"] for pill in pills]
    labels = [pill["label"] for pill in pills]
    values = [pill["value"] for pill in pills]
    expected_badges = ["READY", "WAIT", "PENDING", "BLOCKED"]
    passed = (
        badges == expected_badges
        and values[0] == "ready for human decision"
        and values[1] == PENDING_GATE
        and values[2] != "accepted_style_seed"
        and values[3] == "ready=false"
    )
    return status_check(
        "design_decision_sheet_status_semantics",
        passed,
        (
            f"badge_sequence={','.join(badges)}; "
            f"labels={','.join(labels)}; "
            f"values={','.join(values)}"
        ),
        "Design-decision sheet status labels do not match the pre-acceptance handoff state.",
    )


def decision_state_synchronization_check(bundle: Path) -> dict:
    confirmation = read_json(bundle / "confirmation_evidence.json")
    expected = "pending_user_design_confirmation"
    objective = (
        read_json(bundle / "objective_completion_matrix.json")
        if (bundle / "objective_completion_matrix.json").exists()
        else {"summary": {"decision_state": expected}}
    )
    completion = (
        read_json(bundle / "completion_evidence_audit.json")
        if (bundle / "completion_evidence_audit.json").exists()
        else {"summary": {"decision_state": expected}}
    )
    states = {
        "confirmation_evidence.decision_state": confirmation.get("decision_state"),
        "confirmation_evidence.human_review_gate.decision_state": (
            confirmation.get("human_review_gate", {}).get("decision_state")
        ),
        "objective_completion_matrix.summary.decision_state": objective.get("summary", {}).get("decision_state"),
        "completion_evidence_audit.summary.decision_state": completion.get("summary", {}).get("decision_state"),
    }
    passed = all(value == expected for value in states.values())
    return status_check(
        "decision_state_synchronized",
        passed,
        "expected=pending_user_design_confirmation; "
        + "; ".join(f"{key}={value}" for key, value in states.items()),
        "Confirmation, Objective, and Completion decision states are not synchronized.",
    )


def audit_handoff(bundle: Path) -> dict:
    texts = all_text(bundle)
    combined_text = "\n".join(texts.values())
    handoff_states = file_states(bundle, HANDOFF_ENTRYPOINTS)
    visual_states = file_states(bundle, VISUAL_REVIEW_ASSETS)
    companion_states = file_states(bundle, COMPANION_REPORTS)

    confirmation = read_json(bundle / "confirmation_evidence.json")
    readiness = read_json(bundle / "readiness_pending.json")
    goal = read_json(bundle / "goal_completion_audit.json")
    design_gate = read_json(bundle / "design_review_gate.json")
    objective = read_json(bundle / "objective_completion_matrix.json")
    preacceptance = read_json(bundle / "preacceptance_safety_audit.json")

    acceptance_text = texts.get("visual_acceptance_revision_matrix.md", "")
    pending_sources = {
        "confirmation_evidence.pending_requirements": PENDING_GATE in (confirmation.get("pending_requirements") or []),
        "readiness_pending.summary.pending_requirements": (readiness.get("summary", {}).get("pending_requirements") == [PENDING_GATE]),
        "goal_completion_audit.completion_blocker": goal.get("completion_blocker") == PENDING_GATE,
        "design_review_gate.summary.pending_user_gate": design_gate.get("summary", {}).get("pending_user_gate") == [PENDING_GATE],
        "objective_completion_matrix.summary.completion_blocker": objective.get("summary", {}).get("completion_blocker") == PENDING_GATE,
        "preacceptance_safety_audit.summary.completion_blocker": preacceptance.get("summary", {}).get("completion_blocker") == PENDING_GATE,
        "confirmation_packet_mentions_gate": PENDING_GATE in texts.get("confirmation_packet.md", ""),
        "design_decision_sheet_mentions_gate": PENDING_GATE in texts.get("design_decision_sheet.md", ""),
        "review_index_mentions_gate": PENDING_GATE in texts.get("review_index.html", ""),
        "acceptance_matrix_mentions_pending_decision": (
            PENDING_GATE in acceptance_text or "pending_user_design_confirmation" in acceptance_text
        ),
    }

    localized_tokens = {
        LOCALIZED_ACCEPT: LOCALIZED_ACCEPT in combined_text,
        LOCALIZED_REVISION: LOCALIZED_REVISION in combined_text,
        "accept_current_visual_direction": "accept_current_visual_direction" in combined_text,
        "request_visual_revision": "request_visual_revision" in combined_text,
    }
    command_tokens = {
        "record_graphical_abstract_design_decision.py": "record_graphical_abstract_design_decision.py" in combined_text,
        "accept_current_visual_direction": "accept_current_visual_direction" in combined_text,
        "request_visual_revision": "request_visual_revision" in combined_text,
    }
    companion_links = {
        filename: filename in combined_text and exists
        for filename, exists in companion_states.items()
    }
    forbidden = {
        "design_decision.json": not (bundle / "design_decision.json").exists(),
        "post_acceptance_finalization_report.json": not (bundle / "post_acceptance_finalization_report.json").exists(),
    }

    checks = [
        status_check(
            "handoff_entrypoints_present",
            all(handoff_states.values()),
            summarize_states(handoff_states),
            "One or more human-confirmation entrypoints are missing or empty.",
        ),
        status_check(
            "visual_review_assets_present",
            all(visual_states.values()),
            summarize_states(visual_states),
            "One or more visual review assets are missing or empty.",
        ),
        status_check(
            "pending_gate_consistency",
            all(pending_sources.values()),
            f"pending_gate={PENDING_GATE}; "
            + "; ".join(f"{key}={value}" for key, value in pending_sources.items()),
            "The handoff does not consistently point to user_design_confirmation.",
        ),
        decision_state_synchronization_check(bundle),
        status_check(
            "localized_decision_aliases_visible",
            all(localized_tokens.values()),
            "; ".join(f"{key}={value}" for key, value in localized_tokens.items()),
            "Localized or canonical decision aliases are missing from the handoff text.",
        ),
        status_check(
            "accept_revise_commands_visible",
            all(command_tokens.values()),
            "; ".join(f"{key}={value}" for key, value in command_tokens.items()),
            "Accept/revise command tokens are missing from the handoff text.",
        ),
        design_decision_sheet_status_check(goal, bundle),
        status_check(
            "companion_reports_linked",
            all(companion_links.values()),
            "; ".join(f"{key}={value}" for key, value in companion_links.items()),
            "One or more review companion reports are missing or unlinked.",
        ),
        status_check(
            "forbidden_artifacts_absent",
            all(forbidden.values()),
            "; ".join(f"{key}={value}" for key, value in forbidden.items()),
            "A decision or post-acceptance finalization artifact exists before explicit user confirmation.",
        ),
        human_boundary_check(),
    ]
    failed = [check for check in checks if check["status"] == "failed"]
    decision_record_exists = (bundle / "design_decision.json").exists()
    post_acceptance_exists = (bundle / "post_acceptance_finalization_report.json").exists()
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "summary": {
            "passed": not failed,
            "mode": "preacceptance-confirmation-handoff-audit",
            "pending_user_gate": [PENDING_GATE],
            "decision_record_exists": decision_record_exists,
            "post_acceptance_finalization_report_exists": post_acceptance_exists,
            "not_a_design_decision": True,
            "failed_check_count": len(failed),
            "failed_checks": [check["id"] for check in failed],
        },
        "checks": checks,
    }


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    lines = [
        "# Confirmation Handoff Audit",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "This file is not a design decision. It verifies that the human-facing confirmation handoff is synchronized before explicit user acceptance.",
        "",
        "## Summary",
        "",
        f"- Passed: `{str(summary['passed']).lower()}`",
        f"- Mode: `{summary['mode']}`",
        f"- Pending user gate: `{', '.join(summary['pending_user_gate'])}`",
        f"- Decision record exists: `{str(summary['decision_record_exists']).lower()}`",
        f"- Post-acceptance finalization report exists: `{str(summary['post_acceptance_finalization_report_exists']).lower()}`",
        f"- Not a design decision: `{str(summary['not_a_design_decision']).lower()}`",
        f"- Failed checks: `{summary['failed_check_count']}`",
        "",
        "## Checks",
        "",
        "| Check | Status | Evidence |",
        "| --- | --- | --- |",
    ]
    for check in report["checks"]:
        evidence = str(check["evidence"]).replace("|", "\\|")
        lines.append(f"| `{check['id']}` | `{check['status']}` | {evidence} |")
    lines.extend(
        [
            "",
            "## Decision Boundary",
            "",
            f"The synchronized handoff still waits for `{PENDING_GATE}`. Use `accept_current_visual_direction` only after the user explicitly accepts the current visual direction; use `request_visual_revision` if a visual issue remains.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_confirmation_handoff_audit(bundle: Path, out_json: Path, out_md: Path) -> dict:
    report = audit_handoff(bundle)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(report, out_md)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-md", type=Path)
    parser.add_argument("--out-json", type=Path)
    args = parser.parse_args()
    out_md = args.out_md or args.bundle / "confirmation_handoff_audit.md"
    out_json = args.out_json or args.bundle / "confirmation_handoff_audit.json"
    report = write_confirmation_handoff_audit(args.bundle, out_json=out_json, out_md=out_md)
    return 0 if report["summary"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
