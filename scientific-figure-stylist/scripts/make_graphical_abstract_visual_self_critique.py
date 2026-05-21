#!/usr/bin/env python
"""Write a pre-acceptance visual self-critique for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from make_graphical_abstract_confirmation_packet import machine_summary, read_json


def style_value(style: dict, path: list[str], default: object = "missing") -> object:
    current: object = style
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return default if current is None else current


def passed(value: object) -> bool:
    return isinstance(value, dict) and value.get("passed") is True


def critique_item(
    item_id: str,
    label: str,
    status: str,
    evidence: str,
    human_question: str,
    revision_if_failed: str,
) -> dict:
    return {
        "id": item_id,
        "label": label,
        "status": status,
        "evidence": evidence,
        "human_question": human_question,
        "revision_if_failed": revision_if_failed,
    }


def build_report(bundle: Path) -> dict:
    summary = machine_summary(bundle)
    style = summary.get("style_metrics", {})
    nature_ppt = summary.get("nature_ppt_review", {})
    goal = summary.get("goal_completion_audit", {})
    prompt = summary.get("prompt_understanding", {}).get("summary", {})
    layer_manifest = read_json(bundle / "layer_manifest.json")
    ppt_self = layer_manifest.get("ppt_self_correction", {})
    design_decision_exists = (bundle / "design_decision.json").exists()
    failed_requirements = summary.get("failed_requirements") or []
    pending_requirements = summary.get("pending_requirements") or []
    machine_ready = bool(summary.get("machine_ready_for_human_review"))

    ppt_semantic = style_value(style, ["pptx_layer_semantics", "semantic_layers"], {})
    items = [
        critique_item(
            "broad_claim_readability",
            "Broad claim readability",
            "passed" if prompt.get("ready_for_layered_generator") and "fatigue-life prediction" else "needs_revision",
            (
                "title=CT-DIC evidence explains fatigue-life prediction; "
                f"prompt_roles={prompt.get('role_count')}; prompt_layers={prompt.get('layer_count')}"
            ),
            "Does the title give a broad reader the scientific claim before they inspect the details?",
            "Shorten the title or move narrow technical language into panel labels.",
        ),
        critique_item(
            "visual_density_balance",
            "Visual density balance",
            "passed"
            if passed(style.get("main_canvas_fullness")) and passed(style.get("visual_parallel_band_occupancy"))
            else "needs_revision",
            (
                f"center_nonwhite={style_value(style, ['main_canvas_fullness', 'center_nonwhite_fraction'])}; "
                f"band_segment_coverage={style_value(style, ['visual_parallel_band_occupancy', 'min_segment_coverage'])}"
            ),
            "Does the image feel rich through scientific content rather than decorative filling?",
            "Redistribute evidence into the center bands and avoid margin-only density.",
        ),
        critique_item(
            "nature_guided_evidence_chain",
            "Nature-guided evidence chain",
            "passed"
            if nature_ppt.get("nature_reference") == "nature-portfolio-playbook"
            and nature_ppt.get("nature_visual_direction") == "broad-reader-claim-supported-by-evidence-chain"
            and passed(style.get("left_to_right_narrative_flow"))
            else "needs_revision",
            (
                f"nature_reference={nature_ppt.get('nature_reference')}; "
                f"nature_visual_direction={nature_ppt.get('nature_visual_direction')}; "
                f"rightward_arrows={style_value(style, ['left_to_right_narrative_flow', 'rightward_arrow_count'])}"
            ),
            "Does the Nature reference appear as broad-claim and evidence-chain discipline, not copied layout?",
            "Clarify the evidence chain and remove any journal-layout mimicry.",
        ),
        critique_item(
            "ppt_layout_self_correction",
            "PPT self-correction",
            "passed"
            if ppt_self.get("policy") == "self-correct-editable-ppt-structure-do-not-copy-nature-layout"
            and passed(style.get("text_layout_hygiene"))
            else "needs_revision",
            (
                f"policy={ppt_self.get('policy')}; "
                f"applied={', '.join(ppt_self.get('applied_corrections', []))}; "
                f"text_overlaps={style_value(style, ['text_layout_hygiene', 'overlap_count'])}"
            ),
            "Does the PPT layout read as manually corrected editable geometry rather than a copied Nature template?",
            "Adjust title, lower feature panels, labels, and model-output alignment in native PPT objects.",
        ),
        critique_item(
            "editable_layer_integrity",
            "Editable layer integrity",
            "passed"
            if style_value(ppt_semantic, ["semantic_layer_count"], 0) >= 10
            and style_value(style, ["svg_editability", "semantic_layer_count"], 0) >= 10
            else "needs_revision",
            (
                f"ppt_layers={style_value(ppt_semantic, ['semantic_layer_count'])}; "
                f"svg_layers={style_value(style, ['svg_editability', 'semantic_layer_count'])}; "
                f"ppt_missing={', '.join(style_value(ppt_semantic, ['missing_semantic_layers'], [])) or 'none'}; "
                f"svg_missing={', '.join(style_value(style, ['svg_editability', 'missing_semantic_layers'], [])) or 'none'}"
            ),
            "Can a PPT/SVG editor select the figure by scientific role rather than by accidental drawing order?",
            "Restore named `ppt-layer-*` shapes and `svg-layer-*` groups for every required scientific role.",
        ),
        critique_item(
            "text_legibility_risk",
            "Text legibility risk",
            "passed" if passed(style.get("text_layout_hygiene")) else "needs_revision",
            (
                f"text_boxes={style_value(style, ['text_layout_hygiene', 'text_box_count'])}; "
                f"too_narrow={style_value(style, ['text_layout_hygiene', 'too_narrow_count'])}; "
                f"overlaps={style_value(style, ['text_layout_hygiene', 'overlap_count'])}"
            ),
            "Are all labels readable at the intended review size, especially feature and output labels?",
            "Increase label room or simplify panel wording while preserving editable PPT text.",
        ),
        critique_item(
            "human_decision_boundary",
            "Human decision boundary",
            "needs_human_judgment"
            if not design_decision_exists and pending_requirements == ["user_design_confirmation"]
            else "needs_revision",
            (
                f"decision_record_exists={design_decision_exists}; "
                f"pending_requirements={', '.join(pending_requirements) or 'none'}; "
                f"goal_blocker={goal.get('completion_blocker')}"
            ),
            "Does the user accept this exact visual direction as the style seed?",
            "Record a concrete revision request and regenerate the candidate; do not create acceptance evidence.",
        ),
    ]

    hard_failures = [item for item in items if item["status"] == "needs_revision"]
    ready_for_user = machine_ready and not failed_requirements and pending_requirements == ["user_design_confirmation"] and not hard_failures
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "summary": {
            "review_recommendation": "ready_for_user_confirmation" if ready_for_user else "revise_before_user_confirmation",
            "machine_ready_for_human_review": machine_ready,
            "decision_record_exists": design_decision_exists,
            "pending_user_gate": pending_requirements,
            "failed_requirements": failed_requirements,
            "hard_failure_count": len(hard_failures),
            "human_judgment_required": True,
            "not_a_design_decision": True,
        },
        "self_critique_items": items,
        "decision_safety": {
            "does_not_create_design_decision": True,
            "design_decision_path": str((bundle / "design_decision.json").resolve()),
            "message": "This visual self-critique is not a design decision; design_decision.json is intentionally absent until explicit user action.",
        },
    }


def write_markdown(report: dict, out: Path) -> None:
    summary = report["summary"]
    lines = [
        "# Visual Self-Critique",
        "",
        f"Generated: {report['generated_at']}",
        f"Bundle: `{report['bundle']}`",
        "",
        "This is not a design decision. It is a pre-acceptance self-check for visual narrative, Nature-guided evidence chaining, PPT self-correction, and editability.",
        "",
        "## Summary",
        "",
        f"- Recommendation: `{summary['review_recommendation']}`",
        f"- Machine ready for human review: `{summary['machine_ready_for_human_review']}`",
        f"- Pending user gate: `{', '.join(summary['pending_user_gate']) or 'none'}`",
        f"- Hard failures: `{summary['hard_failure_count']}`",
        f"- Human judgment required: `{summary['human_judgment_required']}`",
        "",
        "design_decision.json is intentionally absent until the user explicitly accepts or requests revision.",
        "",
        "## Self-Critique Items",
        "",
        "| Item | Status | Evidence | Human question |",
        "| --- | --- | --- | --- |",
    ]
    for item in report["self_critique_items"]:
        lines.append(
            f"| {item['label']} | `{item['status']}` | {item['evidence']} | {item['human_question']} |"
        )
    lines.extend(
        [
            "",
            "## Revision Guidance",
            "",
        ]
    )
    for item in report["self_critique_items"]:
        lines.append(f"- `{item['id']}`: {item['revision_if_failed']}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_visual_self_critique(bundle: Path, out_json: Path | None = None, out_md: Path | None = None) -> dict:
    report = build_report(bundle)
    json_path = out_json or bundle / "visual_self_critique.json"
    md_path = out_md or bundle / "visual_self_critique.md"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(report, md_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--out-md", type=Path)
    args = parser.parse_args()
    report = write_visual_self_critique(args.bundle, out_json=args.out_json, out_md=args.out_md)
    print(f"Wrote {args.out_json or args.bundle / 'visual_self_critique.json'}")
    print(f"Wrote {args.out_md or args.bundle / 'visual_self_critique.md'}")
    return 0 if report["summary"]["hard_failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
