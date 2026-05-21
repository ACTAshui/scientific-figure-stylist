#!/usr/bin/env python
"""Write an executable style-seed candidate from an audited graphical abstract."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


MANDATORY_AUDITS = [
    "design_zoom_inspection_sheet.png",
    "visual_acceptance_revision_matrix.md",
    "semantic_layer_matrix.md",
    "narrative_storyboard.md",
    "design_review_gate.md",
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
    "not_flowchart_like",
]

DEFAULT_STYLE_RULES = {
    "background": "clean-white-or-pale",
    "editability_target": "pptx-svg-layered-editable",
    "raster_policy": "movable-texture-subassets-only",
    "imagegen_scope": "texture-subassets-only",
    "visual_strategy": "composite-evidence-not-flowchart",
    "composition_layout": "filled-horizontal-parallel-bands",
    "band_segment_coverage": "distributed-across-width",
    "material_focus": "metal-fatigue-first",
    "avoid_whole_canvas_bitmap": True,
    "avoid_top_bottom_scatter": True,
}


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def compact_check(check: dict, keys: list[str]) -> dict:
    result = {"passed": bool(check.get("passed"))}
    for key in keys:
        if key in check:
            result[key] = check[key]
    return result


def style_contract_rules(manifest: dict) -> dict:
    recorded = manifest.get("user_style_contract", {})
    rules = dict(DEFAULT_STYLE_RULES)
    for key in DEFAULT_STYLE_RULES:
        if key in recorded:
            rules[key] = recorded[key]
    return rules


def observed_metrics(quality: dict) -> dict:
    checks = quality.get("checks", {})
    return {
        "left_to_right_narrative_flow": compact_check(
            checks.get("left_to_right_narrative_flow", {}),
            [
                "narrative_arrow_count",
                "rightward_arrow_count",
                "rightward_ratio",
                "x_span",
                "has_early_evidence_flow",
                "has_evidence_to_model",
                "has_feature_to_model_or_matrix",
                "has_model_to_prediction",
            ],
        ),
        "visual_parallel_band_occupancy": compact_check(
            checks.get("visual_parallel_band_occupancy", {}),
            ["band_count", "min_edge_density", "min_nonwhite_fraction", "min_segment_coverage"],
        ),
        "parallel_band_fullness": compact_check(
            checks.get("parallel_band_fullness", {}),
            ["band_count", "roles", "min_x_coverage", "total_y_coverage"],
        ),
        "main_canvas_fullness": compact_check(
            checks.get("main_canvas_fullness", {}),
            [
                "content_bbox_width_fraction",
                "content_bbox_height_fraction",
                "center_nonwhite_fraction",
                "middle_content_share",
                "foreground_occupancy",
            ],
        ),
        "metal_anchor_prominence": compact_check(
            checks.get("metal_anchor_prominence", {}),
            ["region_area_fraction", "nonwhite_fraction", "edge_density"],
        ),
        "ppt_editability": compact_check(
            checks.get("ppt_editability", {}),
            ["shape_count", "connector_count", "picture_count", "media_count"],
        ),
        "pptx_semantic_layers": compact_check(
            checks.get("pptx_layer_semantics", {}).get("semantic_layers", {}),
            [
                "semantic_layer_count",
                "semantic_layers_present",
                "missing_semantic_layers",
            ],
        ),
        "svg_editability": compact_check(
            checks.get("svg_editability", {}),
            [
                "path_count",
                "text_count",
                "image_count",
                "group_count",
                "shape_count",
                "semantic_layer_count",
                "semantic_layers_present",
                "missing_semantic_layers",
            ],
        ),
        "text_layout_hygiene": compact_check(
            checks.get("text_layout_hygiene", {}),
            ["text_box_count", "too_narrow_count", "too_short_count", "overlap_count"],
        ),
        "texture_vector_companions": compact_check(
            checks.get("texture_vector_companions", {}),
            ["companion_count", "min_effective_path_count"],
        ),
        "not_flowchart_like": compact_check(
            checks.get("not_flowchart_like", {}),
            ["semantic_layer_count", "evidence_readout_count"],
        ),
    }


def required_audits(prompt: dict) -> list[str]:
    audits = list(prompt.get("required_audits", []))
    for audit in MANDATORY_AUDITS:
        if audit not in audits:
            audits.append(audit)
    return audits


def machine_ready(confirmation: dict, quality: dict) -> bool:
    if "machine_ready_for_human_review" in confirmation:
        return bool(confirmation.get("machine_ready_for_human_review"))
    return quality.get("summary", {}).get("passed") is True


def promotion_status(ready: bool, decision: dict, decision_path: Path) -> tuple[str, bool, str]:
    if not ready:
        return "blocked_by_machine_requirements", False, "Machine evidence is not ready for human review."
    if not decision:
        return (
            "pending_user_design_confirmation",
            False,
            f"Missing design decision record: {decision_path.resolve().as_posix()}",
        )
    if decision.get("decision") == "accept_current_visual_direction" and decision.get("accepted") is True:
        return "accepted_style_seed", True, ""
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        notes = decision.get("notes") or "no revision notes recorded"
        return "revision_requested", False, notes
    return "blocked_by_design_decision", False, f"Unrecognized design decision: {decision.get('decision')}"


def checklist_item(item_id: str, label: str, status: str, evidence: str, action: str = "") -> dict:
    return {
        "id": item_id,
        "label": label,
        "status": status,
        "evidence": evidence,
        "action": action,
    }


def file_check(bundle: Path, filename: str, item_id: str, label: str) -> dict:
    path = bundle / filename
    status = "passed" if path.exists() and path.stat().st_size > 0 else "failed"
    return checklist_item(
        item_id,
        label,
        status,
        str(path.resolve()) if path.exists() else f"missing {path.resolve()}",
        "" if status == "passed" else f"Generate {filename} before promoting the style seed.",
    )


def user_confirmation_check(status: str, decision: dict, decision_path: Path) -> dict:
    if status == "accepted_style_seed":
        return checklist_item(
            "user_design_confirmation",
            "User accepted the current visual direction",
            "passed",
            str(decision_path.resolve()),
        )
    if status == "revision_requested":
        return checklist_item(
            "user_design_confirmation",
            "User accepted the current visual direction",
            "failed",
            decision.get("notes", "revision requested"),
            "Revise the visual candidate and regenerate the audited review bundle.",
        )
    return checklist_item(
        "user_design_confirmation",
        "User accepted the current visual direction",
        "pending",
        f"Missing accepted decision at {decision_path.resolve()}",
        "Record accept_current_visual_direction only after explicit user approval.",
    )


def promotion_blockers(status: str, ready: bool, items: list[dict]) -> list[str]:
    blockers: list[str] = []
    if not ready:
        blockers.append("machine_requirements")
    if status == "pending_user_design_confirmation":
        blockers.append("user_design_confirmation")
    elif status == "revision_requested":
        blockers.append("visual_revision_requested")
    elif status in {"blocked_by_machine_requirements", "blocked_by_design_decision"}:
        blockers.append(status)
    for item in items:
        if status == "revision_requested" and item["id"] == "user_design_confirmation":
            continue
        if item["status"] == "failed" and item["id"] not in blockers:
            blockers.append(item["id"])
    return blockers


def promotion_checklist(bundle: Path, quality: dict, ready: bool, status: str, decision: dict, decision_path: Path) -> dict:
    rules = DEFAULT_STYLE_RULES
    items = [
        checklist_item(
            "machine_quality_gate",
            "Machine quality gate passed",
            "passed" if quality.get("summary", {}).get("passed") is True and ready else "failed",
            "quality_gate.json and confirmation_evidence.json",
            "" if ready else "Resolve failed machine requirements before visual promotion.",
        ),
        file_check(bundle, "design_confirmation_board.png", "design_confirmation_board", "Human design-confirmation board exists"),
        file_check(bundle, "design_zoom_inspection_sheet.png", "zoom_inspection_sheet", "Human zoom-inspection sheet exists"),
        file_check(bundle, "visual_acceptance_revision_matrix.md", "acceptance_matrix", "Human acceptance/revision matrix exists"),
        file_check(bundle, "semantic_layer_matrix.md", "semantic_layer_matrix", "PPT/SVG semantic layer matrix exists"),
        file_check(bundle, "narrative_storyboard.md", "narrative_storyboard", "Narrative storyboard exists"),
        file_check(bundle, "design_review_gate.md", "design_review_gate", "Human visual design-review gate exists"),
        checklist_item(
            "style_contract_rules",
            "Executable style contract rules are present",
            "passed" if rules.get("composition_layout") == "filled-horizontal-parallel-bands" and rules.get("raster_policy") == "movable-texture-subassets-only" else "failed",
            "style_contract_rules",
        ),
        checklist_item(
            "quality_thresholds",
            "Promotion quality thresholds are present",
            "passed",
            "quality_thresholds",
        ),
        user_confirmation_check(status, decision, decision_path),
    ]
    blockers = promotion_blockers(status, ready, items)
    return {
        "ready_for_contract_update": status == "accepted_style_seed" and not blockers and all(item["status"] == "passed" for item in items),
        "blockers": blockers,
        "items": items,
        "post_acceptance_actions": [
            {
                "id": "run_post_acceptance_finalizer",
                "label": "Run finalize_graphical_abstract_after_acceptance.py to refresh non-visual evidence without editing accepted visual-decision artifacts.",
            },
            {
                "id": "refresh_readiness_audit",
                "label": "Rerun readiness with the accepted design decision.",
            },
            {
                "id": "refresh_goal_completion_audit",
                "label": "Rerun the objective-level goal completion audit.",
            },
            {
                "id": "refresh_artifact_hash_manifest",
                "label": "Refresh the artifact hash manifest after the accepted style seed and goal audit are written.",
            },
            {
                "id": "refresh_confirmation_packet",
                "label": "Refresh the confirmation packet so the handoff reflects the accepted or revised state.",
            },
            {
                "id": "refresh_design_decision_sheet",
                "label": "Refresh the design decision sheet so the concise accept/revise entrypoint reflects the accepted or revised state.",
            },
            {
                "id": "refresh_review_index",
                "label": "Refresh review_index.html so the single visual handoff hub reflects the accepted or revised state.",
            },
            {
                "id": "refresh_semantic_layer_matrix",
                "label": "Refresh semantic_layer_matrix.md/json so PPT/SVG per-role editability evidence matches the accepted or revised state.",
            },
            {
                "id": "refresh_narrative_storyboard",
                "label": "Refresh narrative_storyboard.md/json so the left-to-right evidence-to-prediction story remains mapped to editable PPT/SVG layers.",
            },
            {
                "id": "refresh_design_review_gate",
                "label": "Refresh design_review_gate.md/json so human visual judgement criteria match the accepted or revised state.",
            },
            {
                "id": "refresh_objective_completion_matrix",
                "label": "Refresh objective_completion_matrix.md/json so accepted, post-finalizer, and contract-application states are reflected before any completion evidence claim.",
            },
            {
                "id": "refresh_completion_evidence_audit",
                "label": "Refresh completion_evidence_audit.md/json after the finalizer and again after guarded contract application; it is the final proof before any completion claim.",
            },
            {
                "id": "refresh_review_index_audit",
                "label": "Refresh review_index_audit.json so the review-index machine check matches the accepted or revised state.",
            },
            {
                "id": "refresh_post_acceptance_runbook",
                "label": "Refresh post_acceptance_finalization_runbook.md so the accepted-state handoff includes finalizer plus guarded contract application.",
            },
            {
                "id": "apply_style_contract_after_acceptance",
                "label": "Run apply_graphical_abstract_style_contract.py after acceptance/finalization to write the accepted style seed into managed skill-contract blocks.",
            },
        ],
    }


def build_seed(bundle: Path, design_decision_path: Path | None = None) -> dict:
    quality = read_json(bundle / "quality_gate.json")
    manifest = read_json(bundle / "layer_manifest.json")
    prompt = read_json(bundle / "prompt_plan.json")
    confirmation = read_json(bundle / "confirmation_evidence.json")
    decision_path = design_decision_path or bundle / "design_decision.json"
    decision = read_json(decision_path)
    ready = machine_ready(confirmation, quality)
    status, promotable, blocking_reason = promotion_status(ready, decision, decision_path)
    checklist = promotion_checklist(bundle, quality, ready, status, decision, decision_path)

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "status": status,
        "machine_ready_for_human_review": ready,
        "promotable_to_contract": promotable,
        "style_contract_rules": style_contract_rules(manifest),
        "required_audits": required_audits(prompt),
        "quality_thresholds": {
            "min_segment_coverage": 0.65,
            "min_rightward_ratio": 0.75,
            "min_narrative_arrow_count": 7,
            "min_metal_anchor_area_fraction": 0.12,
            "max_ppt_text_overlap_count": 0,
            "raster_policy": "texture-subassets-only",
        },
        "observed_metrics": observed_metrics(quality),
        "prompt_understanding": {
            "summary": prompt.get("summary", {}),
            "composition_contract": prompt.get("composition_contract", {}),
        },
        "design_decision": decision,
        "promotion_gate": {
            "required_design_decision": "accept_current_visual_direction",
            "decision_record_path": str(decision_path.resolve()),
            "blocking_reason": blocking_reason,
        },
        "promotion_checklist": checklist,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--design-decision", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    seed = build_seed(args.bundle, args.design_decision)
    out = args.out or args.bundle / "style_seed_candidate.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(seed, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out}")
    return 0 if seed["machine_ready_for_human_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
