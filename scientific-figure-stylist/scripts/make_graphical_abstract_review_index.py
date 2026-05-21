#!/usr/bin/env python
"""Write a local HTML review index for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import html
import json
from datetime import datetime, timezone
from pathlib import Path

from make_graphical_abstract_confirmation_packet import machine_summary
from make_graphical_abstract_design_decision_sheet_image import build_status_pills


DEFAULT_OUT = "review_index.html"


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


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def rel_href(path: Path, base: Path) -> str:
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def file_record(bundle: Path, filename: str) -> dict:
    path = bundle / filename
    return {
        "filename": filename,
        "path": path,
        "href": rel_href(path, bundle),
        "exists": path.exists(),
        "size_bytes": path.stat().st_size if path.exists() else 0,
    }


def style_value(style: dict, path: list[str], default: object = "missing") -> object:
    current = style
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return default if current is None else current


def status_badge(value: bool | None) -> str:
    if value is True:
        return '<span class="badge pass">yes</span>'
    if value is False:
        return '<span class="badge hold">no</span>'
    return '<span class="badge muted">unknown</span>'


def artifact_link(label: str, record: dict, note: str = "") -> str:
    state = "available" if record["exists"] else "not generated yet"
    klass = "artifact" if record["exists"] else "artifact missing"
    size = f"{record['size_bytes']:,} bytes" if record["exists"] else "missing"
    return (
        f'<a class="{klass}" href="{esc(record["href"])}">'
        f"<strong>{esc(label)}</strong>"
        f"<span>{esc(record['filename'])}</span>"
        f"<small>{esc(state)} | {esc(size)}{(' | ' + esc(note)) if note else ''}</small>"
        "</a>"
    )


def evidence_rows(style: dict) -> list[str]:
    ppt_layers = style_value(style, ["pptx_layer_semantics", "semantic_layers"], {})
    rows = [
        (
            "Band segment coverage",
            style_value(style, ["visual_parallel_band_occupancy", "min_segment_coverage"]),
            "Evidence bands should look filled across the width.",
        ),
        (
            "Main canvas fullness",
            f"center_nonwhite={style_value(style, ['main_canvas_fullness', 'center_nonwhite_fraction'])}",
            "The working region should feel occupied, not margin-driven.",
        ),
        (
            "Metal anchor prominence",
            (
                f"area={style_value(style, ['metal_anchor_prominence', 'region_area_fraction'])}, "
                f"nonwhite={style_value(style, ['metal_anchor_prominence', 'nonwhite_fraction'])}"
            ),
            "The CT specimen or metal component should dominate the composition.",
        ),
        (
            "Narrative flow",
            (
                f"rightward={style_value(style, ['left_to_right_narrative_flow', 'rightward_arrow_count'])}/"
                f"{style_value(style, ['left_to_right_narrative_flow', 'narrative_arrow_count'])}, "
                f"span={style_value(style, ['left_to_right_narrative_flow', 'x_span'])}"
            ),
            "The visual path should move evidence to features to model to prediction.",
        ),
        (
            "PPT semantic layers",
            (
                f"named={style_value(ppt_layers, ['semantic_layer_count'])}, "
                f"missing={', '.join(style_value(ppt_layers, ['missing_semantic_layers'], [])) or 'none'}"
            ),
            "PowerPoint objects should be selectable by scientific role.",
        ),
        (
            "SVG semantic layers",
            (
                f"named={style_value(style, ['svg_editability', 'semantic_layer_count'])}, "
                f"missing={', '.join(style_value(style, ['svg_editability', 'missing_semantic_layers'], [])) or 'none'}"
            ),
            "SVG groups should be inspectable by scientific role.",
        ),
        (
            "Texture SVG companions",
            (
                f"companions={style_value(style, ['texture_vector_companions', 'companion_count'])}, "
                f"min_detail={style_value(style, ['texture_vector_companions', 'min_effective_path_count'])}"
            ),
            "SEM/CT textures should remain local movable sub-assets.",
        ),
        (
            "Text hygiene",
            (
                f"text_boxes={style_value(style, ['text_layout_hygiene', 'text_box_count'])}, "
                f"narrow={style_value(style, ['text_layout_hygiene', 'too_narrow_count'])}, "
                f"overlaps={style_value(style, ['text_layout_hygiene', 'overlap_count'])}"
            ),
            "Labels should remain readable at the intended review size.",
        ),
    ]
    return [
        f"<tr><th>{esc(label)}</th><td><code>{esc(value)}</code></td><td>{esc(check)}</td></tr>"
        for label, value, check in rows
    ]


def command_block(label: str, command: str) -> str:
    return (
        '<section class="command">'
        f"<h3>{esc(label)}</h3>"
        f"<pre><code>{esc(command)}</code></pre>"
        "</section>"
    )


def status_pill_html(pill: dict) -> str:
    badge = esc(pill.get("badge", "UNKNOWN"))
    label = esc(pill.get("label", "Status"))
    value = esc(pill.get("value", "missing"))
    return (
        '<div class="metric decision-status">'
        f'<span class="badge status-badge" data-status-badge="{badge}">{badge}</span>'
        f"<strong>{label}</strong>"
        f"<span><code>{value}</code></span>"
        "</div>"
    )


def canonical_decision_state(bundle: Path, summary: dict) -> str:
    state = summary.get("decision_state") or summary.get("human_review_gate", {}).get("decision_state")
    if isinstance(state, str) and state:
        return state
    decision = read_json(bundle / "design_decision.json")
    if not decision:
        return "pending_user_design_confirmation"
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return "visual_revision_requested"
    return "accepted_current_visual_direction"


def build_html(bundle: Path) -> str:
    summary = machine_summary(bundle)
    human_gate = summary.get("human_review_gate", {})
    decision_state = canonical_decision_state(bundle, summary)
    style = summary.get("style_metrics", {})
    nature_ppt = summary.get("nature_ppt_review", {})
    nature_criteria = nature_ppt.get("design_gate_criteria", {})
    readiness = summary.get("readiness", {})
    goal = summary.get("goal_completion_audit", {})
    seed = read_json(bundle / "style_seed_candidate.json")
    plan = read_json(bundle / "style_contract_promotion_plan.json")
    app_report = read_json(bundle / "style_contract_application_report.json")
    design_decision = bundle / "design_decision.json"
    decision_status_pills = build_status_pills(goal=goal, seed=seed, plan=plan)

    records = {
        "preview": file_record(bundle, "ct_dic_fatigue_graphical_abstract.png"),
        "pptx": file_record(bundle, "ct_dic_fatigue_graphical_abstract.pptx"),
        "svg": file_record(bundle, "ct_dic_fatigue_graphical_abstract.svg"),
        "pdf": file_record(bundle, "ct_dic_fatigue_graphical_abstract.pdf"),
        "board": file_record(bundle, "design_confirmation_board.png"),
        "zoom": file_record(bundle, "design_zoom_inspection_sheet.png"),
        "decision_sheet": file_record(bundle, "design_decision_sheet.md"),
        "decision_sheet_image": file_record(bundle, "design_decision_sheet.png"),
        "design_gate": file_record(bundle, "design_review_gate.md"),
        "design_gate_json": file_record(bundle, "design_review_gate.json"),
        "self_critique": file_record(bundle, "visual_self_critique.md"),
        "self_critique_json": file_record(bundle, "visual_self_critique.json"),
        "ppt_self_correction": file_record(bundle, "ppt_self_correction_report.md"),
        "ppt_self_correction_json": file_record(bundle, "ppt_self_correction_report.json"),
        "objective_matrix": file_record(bundle, "objective_completion_matrix.md"),
        "objective_matrix_json": file_record(bundle, "objective_completion_matrix.json"),
        "preacceptance_safety": file_record(bundle, "preacceptance_safety_audit.md"),
        "preacceptance_safety_json": file_record(bundle, "preacceptance_safety_audit.json"),
        "confirmation_handoff_audit": file_record(bundle, "confirmation_handoff_audit.md"),
        "confirmation_handoff_audit_json": file_record(bundle, "confirmation_handoff_audit.json"),
        "completion_evidence_audit": file_record(bundle, "completion_evidence_audit.md"),
        "completion_evidence_audit_json": file_record(bundle, "completion_evidence_audit.json"),
        "post_acceptance_dry_run_audit": file_record(bundle, "post_acceptance_dry_run_audit.md"),
        "post_acceptance_dry_run_audit_json": file_record(bundle, "post_acceptance_dry_run_audit.json"),
        "matrix": file_record(bundle, "visual_acceptance_revision_matrix.md"),
        "layer_matrix": file_record(bundle, "semantic_layer_matrix.md"),
        "layer_matrix_json": file_record(bundle, "semantic_layer_matrix.json"),
        "narrative_storyboard": file_record(bundle, "narrative_storyboard.md"),
        "narrative_storyboard_json": file_record(bundle, "narrative_storyboard.json"),
        "browser_snapshot": file_record(bundle, "review_index_browser_snapshot.png"),
        "browser_audit": file_record(bundle, "review_index_browser_audit.json"),
        "packet": file_record(bundle, "confirmation_packet.md"),
        "seed": file_record(bundle, "style_seed_candidate.json"),
        "promotion": file_record(bundle, "style_contract_promotion_plan.md"),
        "goal": file_record(bundle, "goal_completion_audit.json"),
        "manifest": file_record(bundle, "artifact_hash_manifest.json"),
        "runbook": file_record(bundle, "post_acceptance_finalization_runbook.md"),
        "application": file_record(bundle, "style_contract_application_report.json"),
    }

    pending = summary.get("pending_requirements") or []
    failed = summary.get("failed_requirements") or []
    html_parts = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Metal-Fatigue Graphical Abstract Review Index</title>",
        "<style>",
        """
        :root {
          color-scheme: light;
          --ink: #202124;
          --muted: #5f6b7a;
          --line: #d8dee8;
          --panel: #f7f9fb;
          --accent: #0072b2;
          --warn: #b35a00;
          --pass: #087f5b;
        }
        body {
          margin: 0;
          font-family: Arial, Helvetica, sans-serif;
          color: var(--ink);
          background: #ffffff;
        }
        header, main {
          max-width: 1180px;
          margin: 0 auto;
          padding: 28px;
        }
        header {
          border-bottom: 1px solid var(--line);
        }
        h1 {
          margin: 0 0 10px;
          font-size: 28px;
          line-height: 1.18;
          letter-spacing: 0;
        }
        h2 {
          margin: 34px 0 14px;
          font-size: 18px;
          letter-spacing: 0;
        }
        h3 {
          margin: 0 0 8px;
          font-size: 14px;
          letter-spacing: 0;
        }
        p, li, td, th, small {
          line-height: 1.45;
        }
        .status-grid, .artifact-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
          gap: 10px;
        }
        .metric, .artifact, .missing {
          border: 1px solid var(--line);
          border-radius: 6px;
          padding: 12px;
          background: var(--panel);
        }
        .metric span, .artifact span, .artifact small {
          display: block;
          margin-top: 5px;
        }
        .artifact {
          color: var(--ink);
          text-decoration: none;
        }
        .missing {
          opacity: 0.68;
        }
        .badge {
          display: inline-block;
          border-radius: 999px;
          padding: 2px 9px;
          font-size: 12px;
          font-weight: 700;
        }
        .pass {
          color: #ffffff;
          background: var(--pass);
        }
        .hold {
          color: #ffffff;
          background: var(--warn);
        }
        .muted {
          color: var(--muted);
          background: #eef2f5;
        }
        .visuals {
          display: grid;
          grid-template-columns: 1fr;
          gap: 18px;
        }
        figure {
          margin: 0;
          border: 1px solid var(--line);
          border-radius: 6px;
          padding: 10px;
          background: #ffffff;
        }
        figure img {
          display: block;
          width: 100%;
          height: auto;
        }
        figcaption {
          margin-top: 8px;
          color: var(--muted);
          font-size: 12px;
        }
        table {
          width: 100%;
          border-collapse: collapse;
          border: 1px solid var(--line);
        }
        th, td {
          border-bottom: 1px solid var(--line);
          padding: 10px;
          text-align: left;
          vertical-align: top;
        }
        th {
          width: 220px;
          background: var(--panel);
        }
        pre {
          overflow: auto;
          white-space: pre-wrap;
          border: 1px solid var(--line);
          border-radius: 6px;
          padding: 12px;
          background: #f5f7f9;
        }
        code {
          font-family: Consolas, "Liberation Mono", monospace;
          font-size: 12px;
        }
        .command {
          margin-bottom: 14px;
        }
        .lock {
          border-left: 4px solid var(--warn);
          padding: 12px 14px;
          background: #fff7ed;
        }
        """,
        "</style>",
        "</head>",
        f'<body data-decision-state="{esc(decision_state)}">',
        "<header>",
        "<h1>Metal-Fatigue Graphical Abstract Review Index</h1>",
        f"<p>Generated: {esc(datetime.now(timezone.utc).isoformat())}</p>",
        f"<p>Bundle: <code>{esc(bundle.resolve())}</code></p>",
        "</header>",
        "<main>",
        "<section>",
        "<h2>Current status</h2>",
        '<div class="status-grid">',
        f'<div class="metric"><strong>Machine ready for human review</strong><span>{status_badge(summary.get("machine_ready_for_human_review"))}</span></div>',
        f'<div class="metric"><strong>Ready for goal completion</strong><span>{status_badge(summary.get("ready_for_completion"))}</span></div>',
        f'<div class="metric"><strong>Human review gate</strong><span><code>{esc(human_gate.get("status", "missing"))}</code></span></div>',
        f'<div class="metric"><strong>Decision state</strong><span><code>{esc(decision_state)}</code></span></div>',
        f'<div class="metric"><strong>Pending requirements</strong><span><code>{esc(", ".join(pending) if pending else "none")}</code></span></div>',
        f'<div class="metric"><strong>Failed requirements</strong><span><code>{esc(", ".join(failed) if failed else "none")}</code></span></div>',
        f'<div class="metric"><strong>Goal blocker</strong><span><code>{esc(goal.get("completion_blocker") or "none")}</code></span></div>',
        f'<div class="metric"><strong>Style seed</strong><span><code>{esc(seed.get("status") or "missing")}</code></span></div>',
        f'<div class="metric"><strong>Contract promotion ready</strong><span><code>{esc(code_bool(plan.get("ready_to_apply")))}</code></span></div>',
        f'<div class="metric"><strong>Contract application</strong><span><code>{esc(app_report.get("status") or "missing")}</code></span></div>',
        "</div>",
        "</section>",
        "<section>",
        "<h2>Design decision sheet status</h2>",
        '<div class="status-grid" data-status-sequence="READY,WAIT,PENDING,BLOCKED">',
        *[status_pill_html(pill) for pill in decision_status_pills],
        "</div>",
        "</section>",
        "<section>",
        "<h2>Review sequence</h2>",
        "<ol>",
        "<li>Inspect the candidate preview for overall narrative and visual quality.</li>",
        "<li>Compare the design board and zoom sheet against the evidence checklist.</li>",
        "<li>Open the decision sheet image, decision sheet, and acceptance matrix for accept/revise criteria.</li>",
        "<li>Use the acceptance or revision command only after explicit human decision.</li>",
        "</ol>",
        '<div class="lock">design_decision.json is intentionally absent until explicit user acceptance or revision request.</div>'
        if not design_decision.exists()
        else '<div class="lock"><code>design_decision.json</code> is present; verify accepted hashes before any refresh.</div>',
        "</section>",
        "<section>",
        "<h2>Nature / PPT Self-Correction Review</h2>",
        "<table>",
        "<tbody>",
        (
            "<tr><th>Nature-guided drawing direction</th>"
            f"<td><code>{esc(nature_ppt.get('nature_reference', 'missing'))}</code></td>"
            f"<td><code>{esc(nature_ppt.get('nature_visual_direction', 'missing'))}</code></td></tr>"
        ),
        (
            "<tr><th>Nature use policy</th>"
            f"<td colspan=\"2\">{esc(nature_ppt.get('nature_usage_policy', 'missing'))}</td></tr>"
        ),
        (
            "<tr><th>Nature gate status</th>"
            f"<td colspan=\"2\"><code>{esc(nature_criteria.get('nature_guided_visual_direction', 'missing'))}</code></td></tr>"
        ),
        (
            "<tr><th>PPT layout self-correction</th>"
            f"<td><code>{esc(nature_ppt.get('ppt_layout_policy', 'missing'))}</code></td>"
            f"<td><code>{esc(nature_criteria.get('ppt_layout_self_correction', 'missing'))}</code></td></tr>"
        ),
        (
            "<tr><th>PPT applied corrections</th>"
            f"<td colspan=\"2\"><code>{esc(', '.join(nature_ppt.get('ppt_applied_corrections', [])) or 'none')}</code></td></tr>"
        ),
        "</tbody>",
        "</table>",
        "</section>",
        "<section>",
        "<h2>中文设计确认</h2>",
        "<p>如果接受当前候选图，请直接回复："
        f"<code>{esc(human_gate.get('localized_decision_prompts', {}).get('accept_reply_zh', '接受当前视觉方向'))}</code></p>",
        "<p>如果需要修改，请直接回复："
        f"<code>{esc(human_gate.get('localized_decision_prompts', {}).get('revision_reply_zh', '需要修改：<说明具体视觉问题>'))}</code></p>",
        "<p>这只是给用户的回复提示，不会自动创建 design_decision.json；只有记录脚本在明确决定后才会写入决定记录。</p>",
        "</section>",
        "<section>",
        "<h2>Visuals</h2>",
        '<div class="visuals">',
        f'<figure><img src="{esc(records["preview"]["href"])}" alt="candidate preview"><figcaption>Candidate preview</figcaption></figure>',
        f'<figure><img src="{esc(records["board"]["href"])}" alt="design confirmation board"><figcaption>Design confirmation board</figcaption></figure>',
        f'<figure><img src="{esc(records["zoom"]["href"])}" alt="zoom inspection sheet"><figcaption>Zoom inspection sheet</figcaption></figure>',
        f'<figure><img src="{esc(records["decision_sheet_image"]["href"])}" alt="design decision sheet image"><figcaption>Design decision sheet image</figcaption></figure>',
        "</div>",
        "</section>",
        "<section>",
        "<h2>Decision artifacts</h2>",
        '<div class="artifact-grid">',
        artifact_link("Preview PNG", records["preview"], "overall image"),
        artifact_link("Editable PPTX", records["pptx"], "native layered editability"),
        artifact_link("Editable SVG", records["svg"], "named SVG layers"),
        artifact_link("PDF preview", records["pdf"], "review export"),
        artifact_link("Design board", records["board"], "visual approval board"),
        artifact_link("Zoom sheet", records["zoom"], "local detail close-read"),
        artifact_link("Design decision sheet", records["decision_sheet"], "concise accept/revise entrypoint"),
        artifact_link("Design decision sheet image", records["decision_sheet_image"], "one-page visual accept/revise entrypoint"),
        artifact_link("Human visual design-review gate", records["design_gate"], "human judgment criteria mapped to evidence"),
        artifact_link("Human visual design-review gate JSON", records["design_gate_json"], "structured decision gate"),
        artifact_link("Visual self-critique", records["self_critique"], "pre-acceptance visual and PPT self-check"),
        artifact_link("Visual self-critique JSON", records["self_critique_json"], "structured self-critique evidence"),
        artifact_link("PPT self-correction report", records["ppt_self_correction"], "independent editable PPT layout judgment"),
        artifact_link("PPT self-correction report JSON", records["ppt_self_correction_json"], "structured PPT self-correction evidence"),
        artifact_link("Objective completion matrix", records["objective_matrix"], "active objective mapped to evidence"),
        artifact_link("Objective completion matrix JSON", records["objective_matrix_json"], "structured objective closure evidence"),
        artifact_link("Pre-acceptance safety audit", records["preacceptance_safety"], "checks the user-confirmation boundary"),
        artifact_link("Pre-acceptance safety audit JSON", records["preacceptance_safety_json"], "structured pre-acceptance boundary evidence"),
        artifact_link("Confirmation handoff audit", records["confirmation_handoff_audit"], "checks synchronized accept/revise handoff"),
        artifact_link("Confirmation handoff audit JSON", records["confirmation_handoff_audit_json"], "structured handoff consistency evidence"),
        artifact_link("Completion evidence audit", records["completion_evidence_audit"], "current-state evidence before any completion claim"),
        artifact_link("Completion evidence audit JSON", records["completion_evidence_audit_json"], "structured completion-claim guard"),
        artifact_link("Post-acceptance dry-run audit", records["post_acceptance_dry_run_audit"], "temporary-copy proof that accepted closure can finish"),
        artifact_link("Post-acceptance dry-run audit JSON", records["post_acceptance_dry_run_audit_json"], "structured non-mutating closure simulation"),
        artifact_link("Acceptance / revision matrix", records["matrix"], "text review companion"),
        artifact_link("PPT/SVG semantic layer matrix", records["layer_matrix"], "per-role editability check"),
        artifact_link("PPT/SVG semantic layer matrix JSON", records["layer_matrix_json"], "structured layer evidence"),
        artifact_link("Narrative storyboard", records["narrative_storyboard"], "left-to-right story mapped to editable layers"),
        artifact_link("Narrative storyboard JSON", records["narrative_storyboard_json"], "structured visual narrative evidence"),
        artifact_link("Browser-rendered review snapshot", records["browser_snapshot"], "real browser handoff screenshot"),
        artifact_link("Browser-rendered review audit", records["browser_audit"], "real browser handoff evidence"),
        artifact_link("Confirmation packet", records["packet"], "full handoff packet"),
        artifact_link("Style seed candidate", records["seed"], "rules staged for acceptance"),
        artifact_link("Contract promotion plan", records["promotion"], "post-acceptance contract preview"),
        artifact_link("Goal completion audit", records["goal"], "objective closure gate"),
        artifact_link("Artifact hash manifest", records["manifest"], "candidate identity evidence"),
        artifact_link("Post-acceptance runbook", records["runbook"], "accepted-state execution"),
        artifact_link("Style contract application report", records["application"], "guarded skill update"),
        "</div>",
        "</section>",
        "<section>",
        "<h2>Review evidence checklist</h2>",
        "<table>",
        "<thead><tr><th>Review item</th><th>Machine evidence</th><th>Human check</th></tr></thead>",
        "<tbody>",
        *evidence_rows(style),
        "</tbody>",
        "</table>",
        "</section>",
        "<section>",
        "<h2>Decision commands</h2>",
        command_block("Record acceptance", human_gate.get("record_acceptance_command", "")),
        command_block("Record revision request", human_gate.get("record_revision_command", "")),
        command_block("Record localized acceptance", human_gate.get("record_localized_acceptance_command", "")),
        command_block("Record localized revision request", human_gate.get("record_localized_revision_command", "")),
        "<p>Replace `&lt;说明具体视觉问题&gt;` before running the localized revision command.</p>",
        command_block("Finalize after acceptance", human_gate.get("finalize_after_acceptance_command", "")),
        command_block("Apply accepted style contract", human_gate.get("apply_style_contract_command", "")),
        "</section>",
        "</main>",
        "</body>",
        "</html>",
    ]
    return "\n".join(html_parts)


def write_review_index(bundle: Path, out: Path | None = None) -> Path:
    target = out or bundle / DEFAULT_OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(build_html(bundle), encoding="utf-8")
    return target


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    out = write_review_index(args.bundle, args.out)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
