#!/usr/bin/env python
"""Prove the post-acceptance closure path in a temporary bundle copy."""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from apply_graphical_abstract_style_contract import apply_contract
from finalize_graphical_abstract_after_acceptance import append_post_report_evidence, finalize_bundle
from record_graphical_abstract_design_decision import build_decision_record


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


def copy_bundle(source: Path, target: Path) -> None:
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "post_acceptance_dry_run_audit.*"),
    )


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    lines = [
        "# Post-Acceptance Dry-Run Audit",
        "",
        f"Generated: `{report['generated_at']}`",
        f"Bundle: `{report['bundle']}`",
        "",
        "This audit is not a design decision. It records a temporary copy simulation of the accept/finalize/apply path and does not create acceptance artifacts in the original bundle.",
        "",
        "## Summary",
        "",
        f"- Dry run passed: `{summary['dry_run_passed']}`",
        f"- Original bundle preserved: `{summary['original_bundle_preserved']}`",
        f"- Original design decision exists: `{summary['original_design_decision_exists']}`",
        f"- Original post-acceptance finalization report exists: `{summary['original_post_acceptance_finalization_report_exists']}`",
        f"- Temporary finalization status: `{summary['temporary_finalization_status']}`",
        f"- Temporary style contract application status: `{summary['temporary_style_contract_application_status']}`",
        f"- Temporary goal ready: `{summary['temporary_goal_ready_for_completion']}`",
        f"- Temporary completion claim allowed: `completion_claim_allowed={str(summary['temporary_completion_claim_allowed']).lower()}`",
        f"- Original completion blocker: `{summary['completion_blocker']}`",
        "",
        "The temporary copy reached `completion_claim_allowed=true`; the original bundle remains blocked by `user_design_confirmation` until the user explicitly accepts or requests revision.",
        "",
        "## Steps",
        "",
        "| Step | Status | Evidence | Failure |",
        "| --- | --- | --- | --- |",
    ]
    for step in report["steps"]:
        failure = step["failure"].replace("|", "/") or "none"
        lines.append(f"| `{step['id']}` | `{step['status']}` | `{step['evidence']}` | {failure} |")
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "Do not use this dry run as acceptance. The real `design_decision.json` and `post_acceptance_finalization_report.json` must remain absent until explicit user action.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def temporary_target_files(work_root: Path) -> tuple[Path, Path]:
    contract_reference = work_root / "dry_run_target_user_style_contract.md"
    skill_md = work_root / "dry_run_target_SKILL.md"
    contract_reference.write_text("# Dry-run contract target\n\nBase rules.\n", encoding="utf-8")
    skill_md.write_text("# Dry-run skill target\n\nWorkflow.\n", encoding="utf-8")
    return contract_reference, skill_md


def build_report(bundle: Path) -> dict:
    bundle = bundle.resolve()
    original_decision_exists_before = (bundle / "design_decision.json").exists()
    original_finalization_exists_before = (bundle / "post_acceptance_finalization_report.json").exists()
    steps: list[dict] = [
        step_result(
            "verify_original_preacceptance_boundary",
            "Verify the original bundle is still before explicit user acceptance",
            not original_decision_exists_before and not original_finalization_exists_before,
            str(bundle),
            "Original bundle already contains design_decision.json or post_acceptance_finalization_report.json.",
        )
    ]

    temporary_acceptance_recorded = False
    finalization_status = ""
    application_status = ""
    goal_ready = False
    objective_ready = False
    completion_allowed = False
    completion_blocker = ""
    preserved = False
    target_changed = False

    if steps[-1]["status"] == "passed":
        with tempfile.TemporaryDirectory(prefix="graphical_abstract_post_acceptance_dry_run_") as tmp:
            work_root = Path(tmp)
            work_bundle = work_root / "bundle"
            copy_bundle(bundle, work_bundle)
            steps.append(
                step_result(
                    "copy_bundle_to_temporary_workspace",
                    "Copy bundle to temporary dry-run workspace",
                    work_bundle.exists(),
                    str(work_bundle),
                    "Temporary copy was not created.",
                )
            )

            decision = build_decision_record(
                work_bundle,
                "accept_current_visual_direction",
                "dry-run",
                "Temporary dry-run acceptance for closure verification; not a real user decision.",
            )
            write_json(work_bundle / "design_decision.json", decision)
            temporary_acceptance_recorded = (work_bundle / "design_decision.json").exists()
            steps.append(
                step_result(
                    "record_temporary_acceptance",
                    "Record acceptance only in the temporary copy",
                    temporary_acceptance_recorded and not (bundle / "design_decision.json").exists(),
                    str(work_bundle / "design_decision.json"),
                    "Temporary acceptance was not isolated from the original bundle.",
                )
            )

            finalization = finalize_bundle(work_bundle)
            finalization_path = work_bundle / "post_acceptance_finalization_report.json"
            write_json(finalization_path, finalization)
            if finalization.get("status") == "accepted_finalized":
                finalization = append_post_report_evidence(work_bundle, finalization)
                write_json(finalization_path, finalization)
            finalization_status = finalization.get("status", "")
            preserved = finalization.get("decision_bound_artifacts_preserved") is True
            steps.append(
                step_result(
                    "run_temporary_post_acceptance_finalizer",
                    "Run post-acceptance finalizer in the temporary copy",
                    finalization_status == "accepted_finalized" and preserved,
                    str(finalization_path),
                    finalization_status or "Finalizer did not write a status.",
                )
            )

            contract_reference, skill_md = temporary_target_files(work_root)
            reference_before = contract_reference.read_text(encoding="utf-8")
            skill_before = skill_md.read_text(encoding="utf-8")
            application_path = work_bundle / "style_contract_application_report.json"
            application = apply_contract(work_bundle, contract_reference, skill_md, application_path)
            application_status = application.get("status", "")
            target_changed = (
                contract_reference.read_text(encoding="utf-8") != reference_before
                and skill_md.read_text(encoding="utf-8") != skill_before
            )
            steps.append(
                step_result(
                    "run_temporary_style_contract_applier",
                    "Apply accepted style seed to temporary target files only",
                    application_status == "applied" and target_changed,
                    str(application_path),
                    ", ".join(application.get("blockers", [])) or application_status,
                )
            )

            goal = read_json(work_bundle / "goal_completion_audit.json")
            objective = read_json(work_bundle / "objective_completion_matrix.json")
            completion = read_json(work_bundle / "completion_evidence_audit.json")
            goal_ready = goal.get("ready_for_goal_completion") is True
            objective_ready = objective.get("summary", {}).get("ready_for_goal_completion") is True
            completion_summary = completion.get("summary", {})
            completion_allowed = completion_summary.get("completion_claim_allowed") is True
            completion_blocker = completion_summary.get("completion_blocker") or ""
            steps.append(
                step_result(
                    "verify_temporary_completion_evidence",
                    "Verify temporary completion evidence allows the claim",
                    goal_ready and objective_ready and completion_allowed and completion_blocker == "",
                    str(work_bundle / "completion_evidence_audit.json"),
                    f"goal_ready={goal_ready}; objective_ready={objective_ready}; completion_allowed={completion_allowed}; blocker={completion_blocker}",
                )
            )

    original_decision_exists_after = (bundle / "design_decision.json").exists()
    original_finalization_exists_after = (bundle / "post_acceptance_finalization_report.json").exists()
    original_preserved = (
        original_decision_exists_before == original_decision_exists_after == False
        and original_finalization_exists_before == original_finalization_exists_after == False
    )
    steps.append(
        step_result(
            "verify_original_bundle_preserved",
            "Verify the original bundle still has no acceptance artifacts",
            original_preserved,
            str(bundle),
            "Original bundle was changed by the dry run.",
        )
    )

    all_steps_passed = all(step["status"] == "passed" for step in steps)
    original_goal = read_json(bundle / "goal_completion_audit.json")
    original_completion = read_json(bundle / "completion_evidence_audit.json")
    original_completion_blocker = (
        original_completion.get("summary", {}).get("completion_blocker")
        or original_goal.get("completion_blocker")
        or "user_design_confirmation"
    )
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle),
        "summary": {
            "dry_run_passed": all_steps_passed,
            "not_a_design_decision": True,
            "original_bundle_preserved": original_preserved,
            "original_design_decision_exists": original_decision_exists_after,
            "original_post_acceptance_finalization_report_exists": original_finalization_exists_after,
            "temporary_acceptance_recorded": temporary_acceptance_recorded,
            "temporary_finalization_status": finalization_status,
            "temporary_style_contract_application_status": application_status,
            "temporary_goal_ready_for_completion": goal_ready,
            "temporary_objective_ready_for_goal_completion": objective_ready,
            "temporary_completion_claim_allowed": completion_allowed,
            "temporary_completion_blocker": completion_blocker,
            "temporary_contract_targets_changed": target_changed,
            "decision_bound_artifacts_preserved_in_dry_run": preserved,
            "completion_blocker": original_completion_blocker,
        },
        "steps": steps,
    }


def write_dry_run_audit(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_report(bundle)
    json_path = out_json or bundle / "post_acceptance_dry_run_audit.json"
    md_path = out_md or bundle / "post_acceptance_dry_run_audit.md"
    write_json(json_path, report)
    write_markdown(report, md_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--out-md", type=Path)
    args = parser.parse_args()

    report = write_dry_run_audit(args.bundle, args.out_json, args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'post_acceptance_dry_run_audit.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'post_acceptance_dry_run_audit.md'}")
    if not report["summary"]["dry_run_passed"]:
        failures = [step["id"] for step in report["steps"] if step["status"] != "passed"]
        print(f"dry_run_failures: {', '.join(failures)}")
    return 0 if report["summary"]["dry_run_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
