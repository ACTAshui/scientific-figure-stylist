#!/usr/bin/env python
"""Apply an accepted graphical-abstract style seed to managed skill-contract blocks."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from audit_graphical_abstract_goal_completion import audit_goal_completion
from make_graphical_abstract_completion_evidence_audit import write_completion_evidence_audit
from make_graphical_abstract_objective_completion_matrix import write_objective_completion_matrix


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_CONTRACT_REFERENCE = SKILL_ROOT / "references" / "user-style-contract-metal-fatigue.md"
DEFAULT_SKILL_MD = SKILL_ROOT / "SKILL.md"

REFERENCE_BEGIN = "<!-- BEGIN ACCEPTED METAL FATIGUE STYLE SEED -->"
REFERENCE_END = "<!-- END ACCEPTED METAL FATIGUE STYLE SEED -->"
SKILL_BEGIN = "<!-- BEGIN ACCEPTED METAL FATIGUE WORKFLOW ENTRY -->"
SKILL_END = "<!-- END ACCEPTED METAL FATIGUE WORKFLOW ENTRY -->"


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


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def replace_managed_block(text: str, begin: str, end: str, block: str) -> str:
    managed = f"{begin}\n{block.rstrip()}\n{end}"
    if begin in text and end in text:
        start = text.index(begin)
        stop = text.index(end, start) + len(end)
        prefix = text[:start].rstrip()
        suffix = text[stop:].lstrip()
        return "\n\n".join(part for part in [prefix, managed, suffix] if part) + "\n"
    return text.rstrip() + "\n\n" + managed + "\n"


def target_record(path: Path, before: str, after: str, role: str) -> dict:
    return {
        "path": str(path.resolve()),
        "role": role,
        "changed": before != after,
        "before_sha256": sha256_text(before),
        "after_sha256": sha256_text(after),
    }


def readiness_check(bundle: Path, plan: dict, goal: dict, finalization: dict) -> tuple[bool, list[str]]:
    blockers = list(plan.get("blockers", []))
    if plan.get("status") == "pending_user_design_confirmation" and blockers == ["user_design_confirmation"]:
        return False, blockers
    if plan.get("ready_to_apply") is not True:
        blockers.append("plan_not_ready_to_apply")
    if plan.get("candidate_identity_check", {}).get("status") != "passed":
        blockers.append("candidate_identity_check_not_passed")
    goal_blocked_only_by_application = (
        goal.get("ready_for_goal_completion") is False
        and goal.get("completion_blocker") == "style_contract_application"
        and goal.get("summary", {}).get("failed_requirements") == ["style_contract_application"]
        and not goal.get("summary", {}).get("pending_requirements", [])
    )
    if goal.get("ready_for_goal_completion") is not True and not goal_blocked_only_by_application:
        blockers.append(goal.get("completion_blocker") or "goal_completion_not_ready")
    if finalization.get("status") != "accepted_finalized":
        blockers.append("post_acceptance_finalization_not_complete")
    unique_blockers = []
    for blocker in blockers:
        if blocker and blocker not in unique_blockers:
            unique_blockers.append(blocker)
    return not unique_blockers, unique_blockers


def reference_block(plan: dict, bundle: Path) -> str:
    preview = plan.get("contract_patch_preview", "").strip()
    return "\n".join(
        [
            "## Accepted Metal-Fatigue Style Seed",
            "",
            f"Source bundle: `{bundle.resolve()}`",
            f"Applied at: `{datetime.now(timezone.utc).isoformat()}`",
            "",
            "This managed block is written only after explicit visual acceptance, a passed candidate-identity check, a ready goal-completion audit, and an accepted post-acceptance finalization report.",
            "",
            "```text",
            preview,
            "```",
        ]
    )


def skill_block(plan: dict, bundle: Path) -> str:
    thresholds = plan.get("quality_thresholds", {})
    return "\n".join(
        [
            "### Accepted Metal-Fatigue Style Seed",
            "",
            f"Use the accepted metal-fatigue style seed from `{bundle.resolve()}` when the task asks for this user's high-end metal-fatigue introduction-figure style.",
            "",
            "- Keep the workflow PPT/SVG layered-editable.",
            "- Keep raster/imagegen use limited to movable texture sub-assets with vector companions.",
            "- Preserve filled horizontal evidence bands and left-to-right evidence-to-model-to-prediction flow.",
            f"- Enforce `min_rightward_ratio >= {thresholds.get('min_rightward_ratio')}` and `min_segment_coverage >= {thresholds.get('min_segment_coverage')}` through the existing audits.",
            "- Keep `style_contract_application_report.json` as evidence that the contract block was applied only after acceptance.",
        ]
    )


def apply_contract(bundle: Path, contract_reference: Path, skill_md: Path, out: Path) -> dict:
    plan = read_json(bundle / "style_contract_promotion_plan.json")
    goal = read_json(bundle / "goal_completion_audit.json")
    finalization = read_json(bundle / "post_acceptance_finalization_report.json")
    ready, blockers = readiness_check(bundle, plan, goal, finalization)
    base_report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "status": "applied" if ready else "blocked_plan_not_ready",
        "applied": ready,
        "plan_ready_to_apply": plan.get("ready_to_apply") is True,
        "goal_ready_for_completion": goal.get("ready_for_goal_completion") is True,
        "post_acceptance_finalized": finalization.get("status") == "accepted_finalized",
        "blockers": blockers,
        "targets": [],
    }
    if not ready:
        write_json(out, base_report)
        return base_report

    contract_reference.parent.mkdir(parents=True, exist_ok=True)
    skill_md.parent.mkdir(parents=True, exist_ok=True)
    reference_before = contract_reference.read_text(encoding="utf-8") if contract_reference.exists() else ""
    skill_before = skill_md.read_text(encoding="utf-8") if skill_md.exists() else ""
    reference_after = replace_managed_block(reference_before, REFERENCE_BEGIN, REFERENCE_END, reference_block(plan, bundle))
    skill_after = replace_managed_block(skill_before, SKILL_BEGIN, SKILL_END, skill_block(plan, bundle))

    contract_reference.write_text(reference_after, encoding="utf-8")
    skill_md.write_text(skill_after, encoding="utf-8")
    base_report["targets"] = [
        target_record(contract_reference, reference_before, reference_after, "primary_style_contract"),
        target_record(skill_md, skill_before, skill_after, "workflow_entrypoint"),
    ]
    write_json(out, base_report)
    goal_after = audit_goal_completion(bundle)
    write_json(bundle / "goal_completion_audit.json", goal_after)
    objective_after = write_objective_completion_matrix(
        bundle,
        out_json=bundle / "objective_completion_matrix.json",
        out_md=bundle / "objective_completion_matrix.md",
    )
    completion_after = write_completion_evidence_audit(
        bundle,
        out_json=bundle / "completion_evidence_audit.json",
        out_md=bundle / "completion_evidence_audit.md",
    )
    base_report["goal_ready_for_completion"] = goal_after.get("ready_for_goal_completion") is True
    base_report["goal_completion_after_application"] = {
        "ready_for_goal_completion": goal_after.get("ready_for_goal_completion"),
        "completion_blocker": goal_after.get("completion_blocker"),
        "summary": goal_after.get("summary", {}),
    }
    base_report["objective_completion_after_application"] = {
        "ready_for_goal_completion": objective_after.get("summary", {}).get("ready_for_goal_completion"),
        "pending_requirements": objective_after.get("summary", {}).get("pending_requirements", []),
        "failed_requirements": objective_after.get("summary", {}).get("failed_requirements", []),
    }
    base_report["completion_claim_allowed_after_application"] = (
        completion_after.get("summary", {}).get("completion_claim_allowed") is True
    )
    base_report["completion_evidence_after_application"] = {
        "goal_achieved": completion_after.get("summary", {}).get("goal_achieved"),
        "completion_claim_allowed": completion_after.get("summary", {}).get("completion_claim_allowed"),
        "completion_blocker": completion_after.get("summary", {}).get("completion_blocker"),
        "failed_requirement_count": completion_after.get("summary", {}).get("failed_requirement_count"),
        "blocked_requirement_count": completion_after.get("summary", {}).get("blocked_requirement_count"),
    }
    write_json(out, base_report)
    return base_report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--contract-reference", type=Path, default=DEFAULT_CONTRACT_REFERENCE)
    parser.add_argument("--skill-md", type=Path, default=DEFAULT_SKILL_MD)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    out = args.out or args.bundle / "style_contract_application_report.json"
    report = apply_contract(args.bundle, args.contract_reference, args.skill_md, out)
    print(f"Wrote {out}")
    if report["status"] != "applied":
        print(f"status: {report['status']}")
        print(f"blockers: {', '.join(report['blockers']) if report['blockers'] else 'none'}")
    return 0 if report["status"] == "applied" else 1


if __name__ == "__main__":
    raise SystemExit(main())
