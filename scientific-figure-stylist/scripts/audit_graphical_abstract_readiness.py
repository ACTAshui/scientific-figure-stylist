#!/usr/bin/env python
"""Audit whether a metal-fatigue graphical-abstract bundle is ready to close."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from graphical_abstract_browser_state import browser_decision_state_evidence
from record_graphical_abstract_design_decision import build_candidate_identity


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"


def read_json(path: Path) -> tuple[dict, str | None]:
    if not path.exists():
        return {}, f"Missing {path.name}"
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except Exception as exc:
        return {}, f"Could not read {path.name}: {exc}"


def item(requirement_id: str, label: str, ok: bool, evidence: str, failure: str = "") -> dict:
    return {
        "id": requirement_id,
        "label": label,
        "status": "passed" if ok else "failed",
        "evidence": evidence,
        "failure": "" if ok else failure,
    }


def pending_item(requirement_id: str, label: str, evidence: str) -> dict:
    return {
        "id": requirement_id,
        "label": label,
        "status": "pending",
        "evidence": evidence,
        "failure": "",
    }


def file_item(bundle: Path, filename: str, requirement_id: str, label: str) -> dict:
    path = bundle / filename
    return item(requirement_id, label, path.exists(), str(path), f"Missing required artifact: {filename}")


def check_quality_gate(report: dict, error: str | None) -> list[dict]:
    checks = report.get("checks", {})
    summary = report.get("summary", {})
    requirements = [
        item(
            "quality_gate",
            "Bundle quality gate passes",
            error is None and summary.get("passed") is True,
            "quality_gate.json summary.passed",
            error or "; ".join(summary.get("failures", [])),
        )
    ]
    for key, label in [
        ("user_style_alignment", "User style contract passes"),
        ("parallel_band_fullness", "Horizontal evidence-band fullness passes"),
        ("visual_parallel_band_occupancy", "Rendered band visual occupancy passes"),
        ("main_canvas_fullness", "Main canvas and center workspace fullness passes"),
        ("metal_anchor_prominence", "Dominant metal engineering anchor prominence passes"),
        ("svg_editability", "SVG vector/text editability passes"),
        ("texture_vector_companions", "SEM/CT texture SVG companions pass"),
        ("ppt_editability", "PPT native editability passes"),
        ("text_layout_hygiene", "PPT text layout hygiene passes"),
        ("not_flowchart_like", "Anti-flowchart composite check passes"),
        ("left_to_right_narrative_flow", "Left-to-right evidence-to-prediction narrative flow passes"),
        ("visual_audit", "Schematic visual audit passes"),
        ("directionality", "Directionality audit passes"),
    ]:
        check = checks.get(key, {})
        requirements.append(
            item(
                key,
                label,
                bool(check.get("passed")),
                f"quality_gate.json checks.{key}",
                "; ".join(check.get("failures", [])) or f"Missing or failed check: {key}",
            )
        )
    pptx_layers = checks.get("pptx_layer_semantics", {})
    pptx_layer_failures = []
    if not pptx_layers:
        pptx_layer_failures.append("Missing or failed check: pptx_layer_semantics")
    else:
        for sub_key, sub_check in pptx_layers.items():
            if sub_check.get("passed") is not True:
                failures = "; ".join(sub_check.get("failures", [])) or f"Missing or failed subcheck: {sub_key}"
                pptx_layer_failures.append(f"{sub_key}: {failures}")
    requirements.append(
        item(
            "pptx_layer_semantics",
            "PPTX named semantic layer semantics pass",
            not pptx_layer_failures,
            "quality_gate.json checks.pptx_layer_semantics",
            "; ".join(pptx_layer_failures),
        )
    )
    prompt_check = checks.get("prompt_understanding", {})
    if prompt_check.get("present"):
        requirements.append(
            item(
                "prompt_understanding",
                "Complex prompt understanding passes",
                bool(prompt_check.get("passed")),
                "quality_gate.json checks.prompt_understanding",
                "; ".join(prompt_check.get("failures", [])) or "Missing or failed check: prompt_understanding",
            )
        )
    return requirements


def check_auxiliary_audits(direction: dict, direction_error: str | None, schematic: dict, schematic_error: str | None) -> list[dict]:
    direction_summary = direction.get("summary", {})
    schematic_summary = schematic.get("summary", {})
    direction_warning_count = int(direction_summary.get("warning_count", 1))
    schematic_warning_count = int(schematic_summary.get("warning_count", 1))
    schematic_score = int(schematic_summary.get("schematic_quality_score", 0))
    return [
        item(
            "directionality_audit_file",
            "Directionality file has zero warnings",
            direction_error is None and direction_warning_count == 0,
            "directionality_audit.json summary.warning_count",
            direction_error or "; ".join(direction_summary.get("warnings", [])),
        ),
        item(
            "schematic_audit_file",
            "Visual audit file has no warnings and sufficient score",
            schematic_error is None
            and schematic_warning_count == 0
            and schematic_score >= 85,
            "schematic_audit.json summary",
            schematic_error or "; ".join(schematic_summary.get("warnings", [])),
        ),
    ]


def check_pptx_audit_file(pptx_audit: dict, pptx_audit_error: str | None) -> list[dict]:
    summary = pptx_audit.get("summary", {})
    return [
        item(
            "pptx_editability_audit_file",
            "Standalone PPTX editability audit passes",
            pptx_audit_error is None and summary.get("passed") is True,
            "pptx_editability_audit.json summary.passed",
            pptx_audit_error or "; ".join(summary.get("failures", [])),
        )
    ]


def check_semantic_layer_matrix(matrix: dict, matrix_error: str | None) -> list[dict]:
    summary = matrix.get("summary", {})
    missing_roles = summary.get("missing_roles", [])
    return [
        item(
            "semantic_layer_matrix_summary",
            "PPT/SVG semantic layer matrix passes",
            matrix_error is None and summary.get("passed") is True,
            "semantic_layer_matrix.json summary.passed",
            matrix_error or f"Missing PPT/SVG roles: {', '.join(missing_roles) if missing_roles else 'unknown'}",
        )
    ]


def check_narrative_storyboard(storyboard: dict, storyboard_error: str | None) -> list[dict]:
    summary = storyboard.get("summary", {})
    missing = summary.get("missing_stage_ids", [])
    uneditable = summary.get("uneditable_stage_ids", [])
    missing_flow = summary.get("missing_flow_checks", [])
    ok = (
        storyboard_error is None
        and summary.get("passed") is True
        and summary.get("left_to_right_flow_passed") is True
        and summary.get("all_stage_roles_editable") is True
        and not missing
        and not uneditable
        and not missing_flow
    )
    failure = storyboard_error or "; ".join(
        part
        for part in [
            "summary.passed is not true" if summary.get("passed") is not True else "",
            "missing_stage_ids=" + ", ".join(missing) if missing else "",
            "uneditable_stage_ids=" + ", ".join(uneditable) if uneditable else "",
            "missing_flow_checks=" + ", ".join(missing_flow) if missing_flow else "",
        ]
        if part
    )
    return [
        item(
            "narrative_storyboard_summary",
            "Narrative storyboard maps the evidence-to-prediction story to editable layers",
            ok,
            "narrative_storyboard.json summary.passed",
            failure,
        )
    ]


def check_design_review_gate(gate: dict, gate_error: str | None) -> list[dict]:
    summary = gate.get("summary", {})
    missing = summary.get("missing_review_artifacts", [])
    failed = summary.get("failed_criteria", [])
    ok = (
        gate_error is None
        and summary.get("machine_gate_passed") is True
        and not missing
        and not failed
    )
    failure = gate_error or "; ".join(
        part
        for part in [
            "machine_gate_passed is not true" if summary.get("machine_gate_passed") is not True else "",
            "missing_review_artifacts=" + ", ".join(missing) if missing else "",
            "failed_criteria=" + ", ".join(failed) if failed else "",
        ]
        if part
    )
    return [
        item(
            "design_review_gate_summary",
            "Human visual design-review gate machine evidence passes",
            ok,
            "design_review_gate.json summary.machine_gate_passed",
            failure,
        )
    ]


def check_confirmation_handoff_audit(handoff: dict, handoff_error: str | None) -> list[dict]:
    summary = handoff.get("summary", {})
    failed_checks = summary.get("failed_checks", [])
    ok = (
        handoff_error is None
        and summary.get("passed") is True
        and summary.get("mode") == "preacceptance-confirmation-handoff-audit"
        and summary.get("pending_user_gate") == ["user_design_confirmation"]
        and summary.get("failed_check_count") == 0
        and summary.get("decision_record_exists") is False
        and summary.get("post_acceptance_finalization_report_exists") is False
        and summary.get("not_a_design_decision") is True
    )
    failure = handoff_error or "; ".join(
        part
        for part in [
            "summary.passed is not true" if summary.get("passed") is not True else "",
            f"mode={summary.get('mode')}" if summary.get("mode") != "preacceptance-confirmation-handoff-audit" else "",
            f"pending_user_gate={summary.get('pending_user_gate')}"
            if summary.get("pending_user_gate") != ["user_design_confirmation"]
            else "",
            f"failed_checks={', '.join(failed_checks)}" if failed_checks else "",
            "decision_record_exists is not false" if summary.get("decision_record_exists") is not False else "",
            "post_acceptance_finalization_report_exists is not false"
            if summary.get("post_acceptance_finalization_report_exists") is not False
            else "",
            "not_a_design_decision is not true" if summary.get("not_a_design_decision") is not True else "",
        ]
        if part
    )
    return [
        item(
            "confirmation_handoff_audit_summary",
            "Confirmation handoff audit passes before user acceptance",
            ok,
            "confirmation_handoff_audit.json summary.passed",
            failure,
        )
    ]


def check_visual_review_handoff_sources(
    bundle: Path,
    review_index: dict,
    review_index_error: str | None,
    browser: dict,
    browser_error: str | None,
) -> list[dict]:
    source_files = [
        bundle / "review_index_audit.json",
        bundle / "review_index_browser_audit.json",
    ]
    if not any(path.exists() for path in source_files):
        return []

    failures = []
    review_summary = review_index.get("summary", {}) if review_index_error is None else {}
    review_status = review_index.get("checks", {}).get("design_decision_sheet_status_visible", {})
    review_index_passed = review_summary.get("passed")
    review_index_status_visible = review_status.get("passed")
    if review_index_error is not None:
        failures.append(review_index_error)
    elif review_index_passed is not True:
        failures.append(f"review_index_passed={review_index_passed}")
    if review_index_error is None and review_index_status_visible is not True:
        failures.append(f"review_index_status_visible={review_index_status_visible}")

    evidence_parts = [
        f"review_index_passed={review_index_passed}",
        f"review_index_status_visible={review_index_status_visible}",
    ]
    if (bundle / "review_index_browser_audit.json").exists():
        browser_summary = browser.get("summary", {}) if browser_error is None else {}
        browser_passed = browser_summary.get("passed")
        browser_status_visible = browser_summary.get("design_decision_sheet_status_visible")
        evidence_parts.extend(
            [
                f"browser_passed={browser_passed}",
                f"browser_status_visible={browser_status_visible}",
            ]
        )
        if browser_error is not None:
            failures.append(browser_error)
        elif browser_passed is not True:
            failures.append(f"browser_passed={browser_passed}")
        if browser_error is None and browser_status_visible is not True:
            failures.append(f"browser_status_visible={browser_status_visible}")
        if browser_error is None:
            state_evidence, state_failures = browser_decision_state_evidence(bundle, browser_summary)
            evidence_parts.extend(state_evidence)
            failures.extend(state_failures)

    return [
        item(
            "visual_review_handoff_sources",
            "Readiness visual review handoff sources pass",
            not failures,
            "; ".join(evidence_parts),
            "; ".join(failures),
        )
    ]


def check_user_design_confirmation(bundle: Path, user_confirmed: bool, design_decision_path: Path | None) -> dict:
    if user_confirmed:
        return item(
            "user_design_confirmation",
            "User has accepted the visual direction",
            True,
            "--user-confirmed flag supplied after external human review",
        )

    decision_path = design_decision_path or bundle / "design_decision.json"
    if not decision_path.exists():
        return pending_item(
            "user_design_confirmation",
            "User has accepted the visual direction",
            "Awaiting explicit user acceptance of the design-confirmation board or latest preview",
        )

    decision, error = read_json(decision_path)
    evidence = str(decision_path.resolve())
    if error is not None:
        return item(
            "user_design_confirmation",
            "User has accepted the visual direction",
            False,
            evidence,
            error,
        )

    expected_bundle = str(bundle.resolve())
    if decision.get("bundle") != expected_bundle:
        return item(
            "user_design_confirmation",
            "User has accepted the visual direction",
            False,
            evidence,
            f"Design decision belongs to another bundle: {decision.get('bundle')}",
        )

    if decision.get("decision") == "accept_current_visual_direction" and decision.get("accepted") is True:
        identity_failure = check_decision_candidate_identity(bundle, decision)
        if identity_failure:
            return item(
                "user_design_confirmation",
                "User has accepted the visual direction",
                False,
                evidence,
                identity_failure,
            )
        reviewer = decision.get("reviewer") or "user"
        return item(
            "user_design_confirmation",
            "User has accepted the visual direction",
            True,
            f"{evidence}; accepted by {reviewer}",
        )

    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        notes = decision.get("notes") or "no revision notes recorded"
        return item(
            "user_design_confirmation",
            "User has accepted the visual direction",
            False,
            evidence,
            f"Human review decision request_visual_revision: {notes}",
        )

    return item(
        "user_design_confirmation",
        "User has accepted the visual direction",
        False,
        evidence,
        f"Unrecognized design decision: {decision.get('decision')}",
    )


def check_decision_candidate_identity(bundle: Path, decision: dict) -> str:
    recorded_identity = decision.get("candidate_identity", {})
    recorded_artifacts = recorded_identity.get("artifacts", {}) if isinstance(recorded_identity, dict) else {}
    if not recorded_artifacts:
        return "Accepted design decision is missing candidate_identity artifact hashes."

    current_identity = build_candidate_identity(bundle)
    current_artifacts = current_identity.get("artifacts", {})
    changed: list[str] = []
    for key, recorded in recorded_artifacts.items():
        if not isinstance(recorded, dict) or not recorded.get("exists"):
            continue
        current = current_artifacts.get(key, {})
        if not current.get("exists"):
            changed.append(f"{key} missing")
            continue
        if current.get("sha256") != recorded.get("sha256"):
            changed.append(key)
    if changed:
        return "Candidate artifact changed after design decision: " + ", ".join(changed)
    return ""


def audit_readiness(bundle: Path, user_confirmed: bool, design_decision_path: Path | None = None) -> dict:
    quality, quality_error = read_json(bundle / "quality_gate.json")
    direction, direction_error = read_json(bundle / "directionality_audit.json")
    schematic, schematic_error = read_json(bundle / "schematic_audit.json")
    pptx_audit, pptx_audit_error = read_json(bundle / "pptx_editability_audit.json")
    semantic_matrix, semantic_matrix_error = read_json(bundle / "semantic_layer_matrix.json")
    narrative_storyboard, narrative_storyboard_error = read_json(bundle / "narrative_storyboard.json")
    design_gate, design_gate_error = read_json(bundle / "design_review_gate.json")
    handoff_audit, handoff_audit_error = read_json(bundle / "confirmation_handoff_audit.json")
    review_index, review_index_error = read_json(bundle / "review_index_audit.json")
    browser, browser_error = read_json(bundle / "review_index_browser_audit.json")

    requirements: list[dict] = [
        file_item(bundle, f"{FIGURE_NAME}.png", "preview_png", "PNG preview exists"),
        file_item(bundle, f"{FIGURE_NAME}.pptx", "editable_pptx", "Editable PPTX exists"),
        file_item(bundle, f"{FIGURE_NAME}.svg", "editable_svg", "Editable SVG exists"),
        file_item(bundle, "quality_gate.json", "quality_gate_file", "Quality gate report exists"),
        file_item(bundle, "pptx_editability_audit.json", "pptx_editability_audit_file_exists", "Standalone PPTX audit report exists"),
        file_item(bundle, "design_confirmation_board.png", "design_confirmation_board", "Human design-confirmation board exists"),
        file_item(bundle, "design_zoom_inspection_sheet.png", "design_zoom_inspection_sheet", "Human zoom-inspection sheet exists"),
        file_item(bundle, "visual_acceptance_revision_matrix.md", "acceptance_matrix", "Human acceptance/revision matrix exists"),
        file_item(bundle, "semantic_layer_matrix.md", "semantic_layer_matrix", "Human PPT/SVG semantic layer matrix exists"),
        file_item(bundle, "semantic_layer_matrix.json", "semantic_layer_matrix_json", "Structured PPT/SVG semantic layer matrix exists"),
        file_item(bundle, "narrative_storyboard.md", "narrative_storyboard", "Human narrative storyboard exists"),
        file_item(bundle, "narrative_storyboard.json", "narrative_storyboard_json", "Structured narrative storyboard exists"),
        file_item(bundle, "design_review_gate.md", "design_review_gate", "Human visual design-review gate exists"),
        file_item(bundle, "design_review_gate.json", "design_review_gate_json", "Structured visual design-review gate exists"),
        file_item(bundle, "confirmation_handoff_audit.md", "confirmation_handoff_audit", "Confirmation handoff audit exists"),
        file_item(bundle, "confirmation_handoff_audit.json", "confirmation_handoff_audit_json", "Structured confirmation handoff audit exists"),
    ]
    requirements.extend(check_quality_gate(quality, quality_error))
    requirements.extend(check_pptx_audit_file(pptx_audit, pptx_audit_error))
    requirements.extend(check_semantic_layer_matrix(semantic_matrix, semantic_matrix_error))
    requirements.extend(check_narrative_storyboard(narrative_storyboard, narrative_storyboard_error))
    requirements.extend(check_design_review_gate(design_gate, design_gate_error))
    requirements.extend(check_confirmation_handoff_audit(handoff_audit, handoff_audit_error))
    requirements.extend(
        check_visual_review_handoff_sources(
            bundle,
            review_index,
            review_index_error,
            browser,
            browser_error,
        )
    )
    requirements.extend(check_auxiliary_audits(direction, direction_error, schematic, schematic_error))
    requirements.append(check_user_design_confirmation(bundle, user_confirmed, design_decision_path))

    failed = [entry for entry in requirements if entry["status"] == "failed"]
    pending = [entry for entry in requirements if entry["status"] == "pending"]
    passed = [entry for entry in requirements if entry["status"] == "passed"]
    ready = not failed and not pending

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle),
        "summary": {
            "ready_for_completion": ready,
            "passed_requirement_count": len(passed),
            "failed_requirement_count": len(failed),
            "pending_requirement_count": len(pending),
            "failed_requirements": [entry["id"] for entry in failed],
            "pending_requirements": [entry["id"] for entry in pending],
        },
        "requirements": requirements,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--design-decision", type=Path, help="Optional explicit design_decision.json path.")
    parser.add_argument("--user-confirmed", action="store_true", help="Mark external human design confirmation as complete.")
    args = parser.parse_args()

    report = audit_readiness(args.bundle, args.user_confirmed, args.design_decision)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    if not report["summary"]["ready_for_completion"]:
        pending = ", ".join(report["summary"]["pending_requirements"])
        failed = ", ".join(report["summary"]["failed_requirements"])
        details = "; ".join(part for part in [f"pending: {pending}" if pending else "", f"failed: {failed}" if failed else ""] if part)
        print(details)
    return 0 if report["summary"]["ready_for_completion"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
