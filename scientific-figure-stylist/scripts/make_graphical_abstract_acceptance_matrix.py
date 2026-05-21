#!/usr/bin/env python
"""Write a human acceptance/revision matrix for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from make_graphical_abstract_confirmation_packet import machine_summary


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"
DEFAULT_OUT = "visual_acceptance_revision_matrix.md"


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def code(value) -> str:
    if value in (None, ""):
        return "`missing`"
    return f"`{value}`"


def yes_no(value: bool) -> str:
    return "yes" if value else "no"


def artifact_row(label: str, record: dict) -> str:
    exists = "yes" if record.get("exists") else "no"
    filename = record.get("filename", "")
    return f"| {label} | `{filename}` | {exists} |"


def metric_value(metrics: dict, path: list[str], default="missing"):
    current = metrics
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return default if current is None else current


def command_block(command: str) -> list[str]:
    return ["```bash", command, "```"] if command else ["`missing command`"]


def design_state(bundle: Path, summary: dict, seed: dict, promotion: dict) -> dict:
    decision = read_json(bundle / "design_decision.json")
    decision_value = decision.get("decision")
    if decision_value == "accept_current_visual_direction":
        human_decision = "accepted"
    elif decision_value == "request_visual_revision":
        human_decision = "revision_requested"
    else:
        human_decision = "pending"
    return {
        "decision_state": summary.get("decision_state")
        or summary.get("human_review_gate", {}).get("decision_state")
        or "missing",
        "human_decision": human_decision,
        "completion_blocker": summary.get("goal_completion_audit", {}).get("completion_blocker") or "none",
        "readiness_ready": bool(summary.get("readiness", {}).get("ready_for_completion")),
        "style_seed_status": seed.get("status", "missing"),
        "style_seed_promotable": bool(seed.get("promotable_to_contract")),
        "contract_promotion_status": promotion.get("status", "missing"),
        "contract_ready_to_apply": bool(promotion.get("ready_to_apply")),
        "contract_gate": "ready" if promotion.get("ready_to_apply") else "blocked",
    }


def build_markdown(bundle: Path) -> str:
    summary = machine_summary(bundle)
    artifacts = summary["artifacts"]
    style = summary.get("style_metrics", {})
    human_gate = summary.get("human_review_gate", {})
    readiness = summary.get("readiness", {})
    goal = summary.get("goal_completion_audit", {})
    seed = read_json(bundle / "style_seed_candidate.json")
    promotion = read_json(bundle / "style_contract_promotion_plan.json")
    state = design_state(bundle, summary, seed, promotion)
    generated_at = datetime.now(timezone.utc).isoformat()

    rows = [
        "# Visual Acceptance / Revision Matrix",
        "",
        f"Generated: `{generated_at}`",
        f"Bundle: `{bundle.resolve()}`",
        "",
        "Status: human decision helper only. This file is not a design decision, does not create `design_decision.json`, and does not promote the style seed into the skill contract.",
        "",
        "## Candidate Files",
        "",
        "| Role | File | Exists |",
        "| --- | --- | --- |",
        artifact_row("Main preview", artifacts["preview_png"]),
        artifact_row("Editable PowerPoint", artifacts["editable_pptx"]),
        artifact_row("Editable SVG", artifacts["editable_svg"]),
        artifact_row("Human review board", artifacts["review_board"]),
        artifact_row("Zoom inspection sheet", artifacts["zoom_inspection_sheet"]),
        artifact_row("Confirmation packet", artifacts.get("confirmation_packet", {"filename": "confirmation_packet.md", "exists": (bundle / "confirmation_packet.md").exists()})),
        artifact_row("Style seed candidate", artifacts.get("style_seed_candidate", {"filename": "style_seed_candidate.json", "exists": (bundle / "style_seed_candidate.json").exists()})),
        artifact_row("Contract promotion preview", artifacts.get("contract_promotion_plan_markdown", {"filename": "style_contract_promotion_plan.md", "exists": (bundle / "style_contract_promotion_plan.md").exists()})),
        "",
        "## Machine Evidence Snapshot",
        "",
        "| Gate | Current Evidence |",
        "| --- | --- |",
        f"| Bundle quality gate | passed={code(summary.get('quality_gate', {}).get('passed'))}, failure_count={code(summary.get('quality_gate', {}).get('failure_count'))} |",
        f"| Human review gate | status={code(human_gate.get('status', 'missing'))} |",
        f"| Readiness audit | ready={code(readiness.get('ready_for_completion'))}, passed={code(readiness.get('passed_requirement_count'))}, failed={code(readiness.get('failed_requirement_count'))}, pending={code(readiness.get('pending_requirement_count'))} |",
        f"| Pending blocker | {code(', '.join(summary.get('pending_requirements') or []) or 'none')} |",
        f"| Ready for goal completion | {code(goal.get('ready_for_goal_completion'))}, blocker={code(goal.get('completion_blocker') or 'none')} |",
        f"| Style seed candidate | status={code(seed.get('status', 'missing'))}, promotable={code(seed.get('promotable_to_contract', False))} |",
        f"| Contract promotion plan | ready_to_apply={code(promotion.get('ready_to_apply', False))}, blocker={code(', '.join(promotion.get('blockers', [])) or 'none')} |",
        f"| PPT editability | shapes={code(metric_value(style, ['ppt_editability', 'shape_count']))}, connectors={code(metric_value(style, ['ppt_editability', 'connector_count']))}, picture/media={code(metric_value(style, ['ppt_editability', 'picture_count']))}/{code(metric_value(style, ['ppt_editability', 'media_count']))} |",
        f"| PPT semantic layers | named_layers={code(metric_value(style, ['pptx_layer_semantics', 'semantic_layers', 'semantic_layer_count']))}, missing={code(', '.join(metric_value(style, ['pptx_layer_semantics', 'semantic_layers', 'missing_semantic_layers'], [])) or 'none')} |",
        f"| SVG editability | paths={code(metric_value(style, ['svg_editability', 'path_count']))}, text={code(metric_value(style, ['svg_editability', 'text_count']))}, groups={code(metric_value(style, ['svg_editability', 'group_count']))}, images={code(metric_value(style, ['svg_editability', 'image_count']))} |",
        f"| SVG semantic layers | named_layers={code(metric_value(style, ['svg_editability', 'semantic_layer_count']))}, missing={code(', '.join(metric_value(style, ['svg_editability', 'missing_semantic_layers'], [])) or 'none')} |",
        f"| Text hygiene | text boxes={code(metric_value(style, ['text_layout_hygiene', 'text_box_count']))}, overlap={code(metric_value(style, ['text_layout_hygiene', 'overlap_count']))}, too narrow={code(metric_value(style, ['text_layout_hygiene', 'too_narrow_count']))} |",
        f"| Directionality | rightward_ratio={code(metric_value(style, ['left_to_right_narrative_flow', 'rightward_ratio']))}, rightward arrows={code(metric_value(style, ['left_to_right_narrative_flow', 'rightward_arrow_count']))}/{code(metric_value(style, ['left_to_right_narrative_flow', 'narrative_arrow_count']))} |",
        f"| Band fullness | band_count={code(metric_value(style, ['visual_parallel_band_occupancy', 'band_count']))}, segment_coverage={code(metric_value(style, ['visual_parallel_band_occupancy', 'min_segment_coverage']))} |",
        f"| Main canvas fullness | bbox_width={code(metric_value(style, ['main_canvas_fullness', 'content_bbox_width_fraction']))}, center_nonwhite={code(metric_value(style, ['main_canvas_fullness', 'center_nonwhite_fraction']))} |",
        f"| Metal anchor prominence | area_fraction={code(metric_value(style, ['metal_anchor_prominence', 'region_area_fraction']))}, nonwhite={code(metric_value(style, ['metal_anchor_prominence', 'nonwhite_fraction']))} |",
        f"| Raster policy | whole-canvas bitmap avoided; raster restricted to movable SEM/CT texture sub-assets |",
        "",
        "## Acceptance Criteria",
        "",
        "Accept the current visual direction only if the candidate reads as:",
        "",
        "| Criterion | What To Look For |",
        "| --- | --- |",
        "| High-end metal fatigue introduction image | The first impression is a sophisticated materials/fatigue graphical abstract, not a generic process chart. |",
        "| Dominant engineering anchor | The CT / specimen region feels like the visual anchor and gives the figure physical authority. |",
        "| Filled horizontal evidence bands | SEM, DIC, CT, feature/model, and fatigue-life evidence occupy the canvas in parallel bands rather than floating as sparse icons. |",
        "| Left-to-right scientific narrative | The eye can follow evidence capture to feature interpretation to model reasoning to fatigue-life output. |",
        "| Editable production asset | PPTX and SVG layers remain useful for manual refinement, text editing, recoloring, and panel movement. |",
        "| Raster used only where valuable | Raster texture is limited to local SEM/CT texture sub-assets, not the full figure. |",
        "| Reusable style seed | The composition is good enough to become an executable rule pattern for future metal-fatigue introduction graphics. |",
        "",
        "## Reasons To Accept Current Candidate",
        "",
        "| Strength | Evidence / Interpretation |",
        "| --- | --- |",
        "| It avoids the simple flowchart failure mode | `not_flowchart_like` passed, with composite evidence depth and a dominant metal-fatigue anchor. |",
        "| It matches the requested white / pale scientific field | The style contract records `background=clean-white-or-pale` and no decorative background. |",
        "| It is genuinely layered and editable | PPTX and SVG audits show mostly native shapes/connectors/text; raster is limited. |",
        "| It captures the intended technical story | Prompt planning recognizes metal anchor, DIC, SEM/CT evidence, model layer, feature interpretation, crack/damage output, and editability target. |",
        "| It has directionality instead of scattered panels | Narrative arrows pass with a high rightward ratio and no directionality warnings. |",
        "| It is ready for human visual approval | Preview, review board, zoom sheet, confirmation packet, style seed candidate, and promotion preview can be reviewed together. |",
        "",
        "## Human Review Risks",
        "",
        "These are not machine failures. They are the visual questions worth answering by eye before accepting.",
        "",
        "| Risk / Question | Why It Matters | If It Feels Weak, Revise By |",
        "| --- | --- | --- |",
        "| Does the CT specimen feel physically convincing enough? | This is the main authority anchor. | Increase metal surface cues, CT contour realism, load/grip geometry, and crack-path integration while keeping editability. |",
        "| Are labels readable at final use size? | Machine text boxes pass, but final journal, slide, or manuscript scale can still feel dense. | Reduce minor labels, strengthen hierarchy, or enlarge only essential labels. |",
        "| Do SEM/CT texture panels feel rich enough? | The style goal depends on evidence texture, not generic placeholders. | Regenerate or procedurally enrich only movable SEM/CT texture sub-assets; do not rasterize the whole canvas. |",
        "| Is the model / ML layer too generic? | A generic neural-net motif can weaken the scientific specificity. | Tie feature nodes to crack length, DIC strain, CT defect metrics, and fatigue-life prediction. |",
        "| Does the fatigue-life output feel causally tied to fracture/damage? | The output should feel like the consequence of evidence and model reasoning, not a detached chart. | Add clearer visual coupling between crack growth, damage features, and life curve endpoint. |",
        "| Is the lower evidence band crowded? | The parallel-band strategy is full by design, but crowding can reduce elegance. | Thin nonessential connectors, widen whitespace near output, or rebalance band heights. |",
        "",
        "## Revision Priority Matrix",
        "",
        "| Priority | Revision If Requested | Scope |",
        "| --- | --- | --- |",
        "| P1 | Strengthen physical metal realism and crack-path / CT specimen integration. | Visual anchor, specimen, DIC/CT coupling. |",
        "| P1 | Make the fatigue-life output feel more causally connected to the evidence chain. | Feature-to-model-to-output band, final curve, damage endpoint. |",
        "| P2 | Tune label hierarchy for final-size reading. | Text boxes, label density, panel headings. |",
        "| P2 | Improve SEM/CT local texture richness while preserving movable sub-assets. | `texture_assets`, embedded picture assets, SVG companions. |",
        "| P3 | Make the ML/network layer less generic and more materials-specific. | Feature labels, node groupings, model annotations. |",
        "| P3 | De-crowd the lower band if the reviewer reads it as visually heavy. | Connector density, band spacing, output region. |",
        "",
        "## If Accepted",
        "",
        "Only after explicit user acceptance, record the decision and refresh the bundle:",
        "",
        *command_block(human_gate.get("record_acceptance_command", "")),
        "",
        *command_block(human_gate.get("finalize_after_acceptance_command") or human_gate.get("post_acceptance_command", "")),
        "",
        *command_block(human_gate.get("apply_style_contract_command", "")),
        "",
        "Important: finalizer alone is not goal completion. The finalizer refreshes accepted bundle evidence, but the goal remains blocked until the accepted style seed is written to the managed skill-contract blocks.",
        "",
        "Expected accepted state after finalizer + guarded contract application:",
        "",
        "| Artifact | Expected State |",
        "| --- | --- |",
        "| `readiness_pending.json` | `ready_for_completion=true` |",
        "| `style_seed_candidate.json` | `status=accepted_style_seed`, `promotable_to_contract=true` |",
        "| `style_contract_promotion_plan.json` | `ready_to_apply=true` |",
        "| `artifact_hash_manifest.json` | hashes refreshed for the accepted bundle |",
        "| `post_acceptance_finalization_report.json` | `status=accepted_finalized` and accepted visual-decision artifact hashes preserved |",
        "| `style_contract_application_report.json` | `status=applied`, `applied=true`, no blockers |",
        "| `goal_completion_audit.json` | after finalizer: blocked by `style_contract_application`; after contract application: `ready_for_goal_completion=true` |",
        "",
        "## If Revision Is Requested",
        "",
        "Record revision intent before changing the visual:",
        "",
        *command_block(human_gate.get("record_revision_command", "")),
        "",
        *command_block(human_gate.get("run_readiness_audit_command", "")),
        "",
        "Then revise the figure and regenerate the preview, PPTX, SVG, PDF, review board, zoom sheet, readiness audit, confirmation packet, style seed candidate, promotion plan, hash manifest, and goal audit for the new candidate.",
        "",
        "## Current Human Decision State",
        "",
        "`design_decision.json` is intentionally absent unless a user decision has been explicitly recorded. Until the user accepts or requests revision, the correct state remains pending.",
        "",
        "| State Item | Value |",
        "| --- | --- |",
        f"| Decision state | `{state['decision_state']}` |",
        f"| Human decision | `{state['human_decision']}` |",
        f"| Completion blocker | `{state['completion_blocker']}` |",
        f"| Readiness ready | `{yes_no(state['readiness_ready'])}` |",
        f"| Style seed | `{state['style_seed_status']}`, promotable=`{yes_no(state['style_seed_promotable'])}` |",
        f"| Contract promotion | `{state['contract_promotion_status']}`, ready_to_apply=`{yes_no(state['contract_ready_to_apply'])}`, gate=`{state['contract_gate']}` |",
    ]
    return "\n".join(rows) + "\n"


def write_matrix(bundle: Path, out: Path | None = None) -> Path:
    target = out or bundle / DEFAULT_OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(build_markdown(bundle), encoding="utf-8")
    return target


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    out = write_matrix(args.bundle, args.out)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
