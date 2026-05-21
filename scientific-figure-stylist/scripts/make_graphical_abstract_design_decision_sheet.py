#!/usr/bin/env python
"""Write a concise, reproducible human design-decision sheet."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from make_graphical_abstract_confirmation_packet import machine_summary


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def code_bool(value: object) -> str:
    if value is True:
        return "true"
    if value is False:
        return "false"
    return "unknown"


def artifact_hash_rows(manifest: dict) -> list[str]:
    artifacts = manifest.get("artifacts", {})
    labels = {
        "preview_png": "PNG preview",
        "editable_pptx": "Editable PPTX",
        "editable_svg": "Editable SVG",
        "preview_pdf": "PDF preview",
        "design_confirmation_board": "Design confirmation board",
        "zoom_inspection_sheet": "Zoom inspection sheet",
        "design_decision_sheet_image": "Design decision sheet image",
        "acceptance_matrix": "Acceptance/revision matrix",
        "prompt_plan": "Prompt plan",
        "layer_manifest": "Layer manifest",
        "quality_gate": "Quality gate",
        "pptx_editability": "PPTX editability audit",
        "directionality_audit": "Directionality audit",
        "schematic_audit": "Schematic visual audit",
        "readiness": "Readiness audit",
        "style_seed_candidate": "Style seed candidate",
    }
    rows = ["| Artifact | SHA-256 prefix |", "| --- | --- |"]
    for key, label in labels.items():
        record = artifacts.get(key, {})
        digest = record.get("sha256") or ""
        rows.append(f"| {label} | `{digest[:16] if digest else 'missing'}` |")
    return rows


def style_value(style: dict, path: list[str], default="missing"):
    current = style
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return default if current is None else current


def review_evidence_rows(style: dict) -> list[str]:
    ppt_layers = style_value(style, ["pptx_layer_semantics", "semantic_layers"], {})
    rows = [
        "| Review item | Machine evidence | Human check |",
        "| --- | --- | --- |",
        (
            "| Band segment coverage | "
            f"`{style_value(style, ['visual_parallel_band_occupancy', 'min_segment_coverage'])}` | "
            "Evidence bands should look filled across the canvas, not like sparse edge islands. |"
        ),
        (
            "| Main canvas fullness | "
            f"center_nonwhite=`{style_value(style, ['main_canvas_fullness', 'center_nonwhite_fraction'])}` | "
            "The central workspace should feel occupied without decorative background tricks. |"
        ),
        (
            "| Metal anchor prominence | "
            f"area=`{style_value(style, ['metal_anchor_prominence', 'region_area_fraction'])}`, "
            f"nonwhite=`{style_value(style, ['metal_anchor_prominence', 'nonwhite_fraction'])}` | "
            "The CT specimen / metal component should read as the dominant physical anchor. |"
        ),
        (
            "| Narrative flow | "
            f"rightward=`{style_value(style, ['left_to_right_narrative_flow', 'rightward_arrow_count'])}`/"
            f"`{style_value(style, ['left_to_right_narrative_flow', 'narrative_arrow_count'])}`, "
            f"span=`{style_value(style, ['left_to_right_narrative_flow', 'x_span'])}` | "
            "The eye should move from evidence to feature interpretation to model and fatigue-life output. |"
        ),
        (
            "| PPT semantic layers | "
            f"named=`{style_value(ppt_layers, ['semantic_layer_count'])}`, "
            f"missing=`{', '.join(style_value(ppt_layers, ['missing_semantic_layers'], [])) or 'none'}` | "
            "PowerPoint objects should remain selectable by scientific role. |"
        ),
        (
            "| SVG semantic layers | "
            f"named=`{style_value(style, ['svg_editability', 'semantic_layer_count'])}`, "
            f"missing=`{', '.join(style_value(style, ['svg_editability', 'missing_semantic_layers'], [])) or 'none'}` | "
            "SVG groups should remain inspectable and editable by scientific role. |"
        ),
        (
            "| Texture SVG companions | "
            f"companions=`{style_value(style, ['texture_vector_companions', 'companion_count'])}`, "
            f"min_detail=`{style_value(style, ['texture_vector_companions', 'min_effective_path_count'])}` | "
            "SEM/CT raster textures should have vector companions and stay local, not full-canvas. |"
        ),
        (
            "| Text hygiene | "
            f"text_boxes=`{style_value(style, ['text_layout_hygiene', 'text_box_count'])}`, "
            f"narrow=`{style_value(style, ['text_layout_hygiene', 'too_narrow_count'])}`, "
            f"overlaps=`{style_value(style, ['text_layout_hygiene', 'overlap_count'])}` | "
            "Labels should remain readable at the intended review size. |"
        ),
    ]
    return rows


def write_markdown(bundle: Path, out: Path) -> None:
    summary = machine_summary(bundle)
    artifacts = summary["artifacts"]
    style = summary.get("style_metrics", {})
    human_gate = summary["human_review_gate"]
    nature_ppt = summary.get("nature_ppt_review", {})
    nature_criteria = nature_ppt.get("design_gate_criteria", {})
    manifest = read_json(bundle / "artifact_hash_manifest.json")
    seed = read_json(bundle / "style_seed_candidate.json")
    plan = read_json(bundle / "style_contract_promotion_plan.json")
    goal = read_json(bundle / "goal_completion_audit.json")
    goal_summary = goal.get("summary", {})
    manifest_summary = manifest.get("summary", {})
    decision_path = bundle / "design_decision.json"
    finalizer_command = human_gate.get("finalize_after_acceptance_command", "")
    apply_contract_command = human_gate.get("apply_style_contract_command", "")
    localized_acceptance_command = human_gate.get("record_localized_acceptance_command", "")
    localized_revision_command = human_gate.get("record_localized_revision_command", "")
    localized = human_gate.get("localized_decision_prompts", {})
    accepted_decision_present = decision_path.exists()

    lines = [
        "# Metal-Fatigue Graphical Abstract Design Decision Sheet",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        f"Bundle: `{bundle.resolve()}`",
        "",
        "## Candidate",
        "",
        f"![candidate preview]({Path(artifacts['preview_png']['path']).as_posix()})",
        "",
        f"![design confirmation board]({Path(artifacts['review_board']['path']).as_posix()})",
        "",
        f"![zoom inspection sheet]({Path(artifacts['zoom_inspection_sheet']['path']).as_posix()})",
        "",
        "Text review companion: `visual_acceptance_revision_matrix.md`",
        "Layer editability companion: `semantic_layer_matrix.md`",
        "Narrative storyboard companion: `narrative_storyboard.md`",
        "Human design gate companion: `design_review_gate.md`",
        "Visual self-critique companion: `visual_self_critique.md`",
        "Pre-acceptance safety companion: `preacceptance_safety_audit.md`",
        "Confirmation handoff companion: `confirmation_handoff_audit.md`",
        "",
        "## Machine Status",
        "",
        f"- Machine ready for human review: `{code_bool(summary['machine_ready_for_human_review'])}`",
        f"- Decision state: `{human_gate.get('decision_state', 'missing')}`",
        f"- Goal ready for completion: `{code_bool(goal.get('ready_for_goal_completion'))}`",
        f"- Completion blocker: `{goal.get('completion_blocker') or 'none'}`",
        (
            "- Goal audit: "
            f"`{goal_summary.get('passed_requirement_count', 0)} passed / "
            f"{goal_summary.get('failed_requirement_count', 0)} failed / "
            f"{goal_summary.get('pending_requirement_count', 0)} pending`"
        ),
        f"- Style seed status: `{seed.get('status') or 'missing'}`",
        f"- Style seed promotable to contract: `{code_bool(seed.get('promotable_to_contract'))}`",
        f"- Contract promotion ready to apply: `{code_bool(plan.get('ready_to_apply'))}`",
        f"- Decision record present: `{code_bool(accepted_decision_present)}`",
        "- Pre-acceptance safety audit: `preacceptance_safety_audit.md` / `preacceptance_safety_audit.json`",
        "- Confirmation handoff audit: `confirmation_handoff_audit.md` / `confirmation_handoff_audit.json`",
        "",
        "## Review Evidence Checklist",
        "",
        "Accept only if these machine checks match what you see in the preview, board, zoom sheet, acceptance matrix, semantic layer matrix, narrative storyboard, and visual self-critique.",
        "Use `design_review_gate.md` and `visual_self_critique.md` as the structured human visual judgement checklist before recording a decision.",
        "Use `preacceptance_safety_audit.md` to confirm machine reports have not crossed the user confirmation boundary.",
        "Use `confirmation_handoff_audit.md` to confirm accept/revise handoff artifacts are synchronized.",
        "",
        *review_evidence_rows(style),
        "",
        "## Nature / PPT Self-Correction Review",
        "",
        f"- Nature-guided drawing direction: `{nature_ppt.get('nature_reference', 'missing')}`",
        f"- Nature visual contract: `{nature_ppt.get('nature_visual_direction', 'missing')}`",
        f"- Nature use policy: {nature_ppt.get('nature_usage_policy', 'missing')}",
        f"- Nature gate status: `{nature_criteria.get('nature_guided_visual_direction', 'missing')}`",
        f"- PPT layout self-correction: `{nature_ppt.get('ppt_layout_policy', 'missing')}`",
        f"- PPT gate status: `{nature_criteria.get('ppt_layout_self_correction', 'missing')}`",
        f"- PPT applied corrections: `{', '.join(nature_ppt.get('ppt_applied_corrections', [])) or 'none'}`",
        "",
        "## 中文设计确认",
        "",
        f"- 如果接受当前候选图，请直接回复：`{localized.get('accept_reply_zh', '接受当前视觉方向')}`",
        f"- 如果需要修改，请直接回复：`{localized.get('revision_reply_zh', '需要修改：<说明具体视觉问题>')}`",
        "- 这只是给用户的回复提示，不会自动创建 `design_decision.json`；只有记录脚本在明确决定后才会写入决定记录。",
        "",
        "## Decision Options",
        "",
        "Accept current visual direction only after human visual review:",
        "",
        "```bash",
        human_gate["record_acceptance_command"],
        finalizer_command,
        apply_contract_command,
        "```",
        "",
        "Request visual revision:",
        "",
        "```bash",
        human_gate["record_revision_command"],
        "```",
        "",
        "Localized decision command aliases:",
        "",
        "```bash",
        localized_acceptance_command,
        localized_revision_command,
        "```",
        "",
        "Replace `<说明具体视觉问题>` before running the localized revision command.",
        "",
    ]

    if accepted_decision_present:
        lines.extend(
            [
                "`design_decision.json` is present. Re-run the post-acceptance finalizer only if the accepted candidate hashes still match.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "design_decision.json is intentionally absent until the user accepts or requests revision.",
                "",
            ]
        )

    lines.extend(
        [
            "## Candidate Identity",
            "",
            "Core artifact hash manifest: `artifact_hash_manifest.json`",
            (
                "- Manifest artifacts: "
                f"`{manifest_summary.get('hashed_artifact_count', 0)} / "
                f"{manifest_summary.get('artifact_count', 0)} hashed`, "
                f"missing=`{manifest_summary.get('missing_artifact_count', 0)}`"
            ),
            f"- Manifest scope: `{manifest.get('scope') or 'missing'}`",
            "- `confirmation_packet.md`, `confirmation_evidence.json`, and `goal_completion_audit.json` are not included in the manifest hash table to avoid self-referential hashes.",
            "",
            *artifact_hash_rows(manifest),
            "",
            "Accepted decisions also write `candidate_identity` hashes into `design_decision.json`; readiness, goal-completion, and contract-promotion checks reject that decision if any recorded visual-decision artifact changes afterward.",
            "",
            "## Acceptance Criteria",
            "",
            *[f"- {criterion}" for criterion in human_gate.get("acceptance_criteria", [])],
            "",
            "## Post-Acceptance Finalizer",
            "",
            "Run the finalizer after, and only after, an accepted `design_decision.json` exists:",
            "",
            "```bash",
            finalizer_command,
            "```",
            "",
            "Then apply the accepted style seed to the managed skill-contract blocks:",
            "",
            "```bash",
            apply_contract_command,
            "```",
            "",
        ]
    )

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    out = args.out or args.bundle / "design_decision_sheet.md"
    write_markdown(args.bundle, out)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
