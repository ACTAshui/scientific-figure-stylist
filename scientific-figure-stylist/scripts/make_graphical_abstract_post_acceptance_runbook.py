#!/usr/bin/env python
"""Write the explicit post-acceptance runbook for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from make_graphical_abstract_confirmation_packet import machine_summary


DEFAULT_OUT = "post_acceptance_finalization_runbook.md"


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def code(value: object) -> str:
    if value in (None, ""):
        return "`missing`"
    return f"`{value}`"


def command_block(command: str) -> list[str]:
    return ["```bash", command, "```"] if command else ["`missing command`"]


def yes_no(value: bool) -> str:
    return "true" if value else "false"


def build_markdown(bundle: Path) -> str:
    summary = machine_summary(bundle)
    human_gate = summary.get("human_review_gate", {})
    readiness = summary.get("readiness", {})
    goal = read_json(bundle / "goal_completion_audit.json")
    style_application = read_json(bundle / "style_contract_application_report.json")
    finalization = read_json(bundle / "post_acceptance_finalization_report.json")
    completion_evidence = read_json(bundle / "completion_evidence_audit.json")
    decision_path = bundle / "design_decision.json"
    pending = summary.get("pending_requirements") or []
    failed = summary.get("failed_requirements") or []
    style_application_status = style_application.get("status") or "not_written"
    style_application_blockers = style_application.get("blockers") or []

    lines = [
        "# Post-Acceptance Finalization Runbook",
        "",
        f"Generated: `{datetime.now(timezone.utc).isoformat()}`",
        f"Bundle: `{bundle.resolve()}`",
        "",
        "Current state:",
        "",
        f"- Machine ready for human review: `{yes_no(summary.get('machine_ready_for_human_review', False))}`",
        f"- Goal completion: `{yes_no(bool(goal.get('ready_for_goal_completion')) if goal else False)}`",
        f"- Failed requirements: `{len(failed)}`",
        f"- Pending requirements: `{', '.join(pending) if pending else 'none'}`",
        f"- design_decision.json: {'present' if decision_path.exists() else 'not present'}",
        f"- post_acceptance_finalization_report.json: `{finalization.get('status') or 'not present until an accepted decision is recorded'}`",
        f"- style_contract_application_report.json: `{style_application_status}`",
        f"- completion_evidence_audit.json: `{completion_evidence.get('summary', {}).get('completion_blocker') or 'not written'}`",
        f"- style contract application blockers: `{', '.join(style_application_blockers) if style_application_blockers else 'none'}`",
        "",
    ]

    if not decision_path.exists():
        lines.extend(
            [
                "design_decision.json is intentionally absent until the user accepts or requests revision.",
                "",
            ]
        )

    lines.extend(
        [
            "## If Accepted",
            "",
            "Run these commands in order after the user explicitly accepts the current visual direction:",
            "",
            *command_block(human_gate.get("record_acceptance_command", "")),
            "",
            *command_block(human_gate.get("finalize_after_acceptance_command") or human_gate.get("post_acceptance_command", "")),
            "",
            *command_block(human_gate.get("apply_style_contract_command", "")),
            "",
            *command_block(human_gate.get("run_goal_completion_audit_command", "")),
            "",
            "Important: finalizer alone is not goal completion. The finalizer refreshes accepted bundle evidence, but the goal remains blocked until the accepted style seed is written to the managed skill-contract blocks.",
            "",
            "Expected accepted state after finalizer + guarded contract application:",
            "",
            "| Artifact | Expected State |",
            "| --- | --- |",
            "| `design_decision.json` | `accepted=true` and includes `candidate_identity` SHA-256 hashes for the exact accepted visual-decision artifacts |",
            "| `readiness_pending.json` | `ready_for_completion=true` |",
            "| `style_seed_candidate.json` | `status=accepted_style_seed`, `promotable_to_contract=true` |",
            "| `style_contract_promotion_plan.json` | `ready_to_apply=true` |",
            "| `post_acceptance_finalization_report.json` | `status=accepted_finalized` and accepted visual-decision artifact hashes preserved |",
            "| `style_contract_application_report.json` | `status=applied`, `applied=true`, no blockers |",
            "| `goal_completion_audit.json` | after finalizer: blocked by `style_contract_application`; after contract application: `ready_for_goal_completion=true` |",
            "| `artifact_hash_manifest.json` | hashes refreshed for the accepted bundle |",
            "| `semantic_layer_matrix.md` | refreshed as the human-readable PPT/SVG per-role editability check |",
            "| `semantic_layer_matrix.json` | refreshed as the structured PPT/SVG per-role editability evidence |",
            "| `narrative_storyboard.md` | refreshed as the human-readable left-to-right scientific story map |",
            "| `narrative_storyboard.json` | refreshed as the structured narrative-to-layer evidence |",
            "| `design_review_gate.md` | refreshed as the human visual judgement checklist for the accepted state |",
            "| `design_review_gate.json` | refreshed as the structured human visual design-review gate |",
            "| `review_index.html` | refreshed so the single visual handoff hub reflects the accepted state and remaining contract-application gate |",
            "| `review_index_audit.json` | refreshed so the HTML handoff hub's machine check matches the accepted state |",
            "| `review_index_browser_audit.json` | if browser evidence already exists, refreshed as the browser-rendered accepted review state so stale pre-acceptance browser evidence cannot survive acceptance |",
            "| `objective_completion_matrix.json` | after finalizer: user confirmation passed and post-acceptance contract application still pending; after contract application: `ready_for_goal_completion=true` |",
            "| `completion_evidence_audit.json` | Completion evidence audit after finalizer: blocked by post-acceptance contract application; after contract application: `completion_claim_allowed=true` |",
            "",
            "Only after the contract-application report is `applied`, the fresh goal audit is completion-ready, and `completion_evidence_audit.json` reports `completion_claim_allowed=true` should the thread goal be marked complete.",
            "Do not mark the thread goal complete while `user_design_confirmation` or `style_contract_application` remains the completion blocker.",
            "",
            "Do not regenerate the preview, PPTX, SVG, design board, zoom sheet, design_decision_sheet.png, or acceptance/revision matrix after acceptance; these files are part of the accepted candidate identity. If any visual-decision artifact is edited after acceptance, record a new explicit decision for the revised candidate; the readiness audit, contract-promotion plan, finalizer, and goal audit reject stale accepted decisions whose recorded hashes no longer match the bundle.",
            "",
            "## If Revision Is Requested",
            "",
            "Record the rejection before making visual changes:",
            "",
            *command_block(human_gate.get("record_revision_command", "")),
            "",
            *command_block(human_gate.get("run_readiness_audit_command", "")),
            "",
            "Expected state after revision request:",
            "",
            "- `readiness_pending.json`: not completion-ready",
            "- `goal_completion_audit.json`: not completion-ready",
            "- Revision notes preserved in `design_decision.json`",
            "",
            "After revising the figure, regenerate the bundle, review board, zoom sheet, acceptance/revision matrix, semantic layer matrix, narrative storyboard, design review gate, review index, review-index audit, confirmation packet, design-decision sheet, style seed candidate, contract-promotion plan, style-contract application report, artifact hash manifest, and goal completion audit for the new candidate.",
            "",
            "## Current Evidence",
            "",
            "| Evidence | Value |",
            "| --- | --- |",
            f"| Readiness ready | {code(readiness.get('ready_for_completion'))} |",
            f"| Goal ready | {code(goal.get('ready_for_goal_completion') if goal else None)} |",
            f"| Goal blocker | {code(goal.get('completion_blocker') if goal else None)} |",
            f"| Style application status | {code(style_application_status)} |",
            f"| Style application applied | {code(style_application.get('applied'))} |",
            f"| Style application blockers | {code(', '.join(style_application_blockers) if style_application_blockers else 'none')} |",
            f"| Completion evidence claim allowed | {code(completion_evidence.get('summary', {}).get('completion_claim_allowed'))} |",
            f"| Completion evidence blocker | {code(completion_evidence.get('summary', {}).get('completion_blocker'))} |",
        ]
    )
    return "\n".join(lines) + "\n"


def write_runbook(bundle: Path, out: Path | None = None) -> Path:
    target = out or bundle / DEFAULT_OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(build_markdown(bundle), encoding="utf-8")
    return target


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    out = write_runbook(args.bundle, args.out)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
