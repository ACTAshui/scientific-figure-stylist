#!/usr/bin/env python
"""Write a non-applying contract-promotion plan for a graphical-abstract style seed."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from audit_graphical_abstract_readiness import check_decision_candidate_identity


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
CONTRACT_REFERENCE = SKILL_ROOT / "references" / "user-style-contract-metal-fatigue.md"
SKILL_MD = SKILL_ROOT / "SKILL.md"


IDENTITY_KEYS = [
    "preview_png",
    "editable_pptx",
    "editable_svg",
    "zoom_inspection_sheet",
    "design_decision_sheet_image",
    "acceptance_matrix",
    "quality_gate",
    "style_seed_candidate",
]


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def candidate_identity(manifest: dict) -> dict:
    artifacts = manifest.get("artifacts", {})
    identity = {}
    for key in IDENTITY_KEYS:
        record = artifacts.get(key, {})
        identity[key] = {
            "filename": record.get("filename", ""),
            "exists": bool(record.get("exists")),
            "sha256": record.get("sha256", ""),
        }
    return identity


def promotion_targets() -> list[dict]:
    return [
        {
            "path": CONTRACT_REFERENCE.resolve().as_posix(),
            "role": "primary_style_contract",
            "planned_change": "Add or update accepted-style-seed evidence, thresholds, and rejection gates after explicit user acceptance.",
        },
        {
            "path": SKILL_MD.resolve().as_posix(),
            "role": "workflow_entrypoint",
            "planned_change": "Keep the workflow instructions pointing to the accepted contract, audits, review artifacts, and promotion gates.",
        },
    ]


def patch_preview(seed: dict, identity: dict) -> str:
    rules = seed.get("style_contract_rules", {})
    thresholds = seed.get("quality_thresholds", {})
    audits = seed.get("required_audits", [])
    observed = seed.get("observed_metrics", {})
    ltr = observed.get("left_to_right_narrative_flow", {})
    bands = observed.get("visual_parallel_band_occupancy", {})
    anchor = observed.get("metal_anchor_prominence", {})
    preview_hash = identity.get("preview_png", {}).get("sha256", "")
    pptx_hash = identity.get("editable_pptx", {}).get("sha256", "")
    svg_hash = identity.get("editable_svg", {}).get("sha256", "")
    zoom_hash = identity.get("zoom_inspection_sheet", {}).get("sha256", "")
    sheet_hash = identity.get("design_decision_sheet_image", {}).get("sha256", "")
    matrix_hash = identity.get("acceptance_matrix", {}).get("sha256", "")
    return "\n".join(
        [
            "Accepted Style Seed: metal-fatigue graphical abstract",
            f"- composition_layout: {rules.get('composition_layout', '')}",
            f"- editability_target: {rules.get('editability_target', '')} (PPT/SVG layered editable)",
            f"- raster_policy: {rules.get('raster_policy', '')}",
            f"- imagegen_scope: {rules.get('imagegen_scope', '')}",
            f"- material_focus: {rules.get('material_focus', '')}",
            f"- required_audits: {', '.join(audits)}",
            f"- min_rightward_ratio: {thresholds.get('min_rightward_ratio')}",
            f"- min_segment_coverage: {thresholds.get('min_segment_coverage')}",
            f"- observed left_to_right_narrative_flow: {ltr.get('rightward_arrow_count')}/{ltr.get('narrative_arrow_count')} rightward, ratio {ltr.get('rightward_ratio')}, span {ltr.get('x_span')}",
            f"- observed band coverage: {bands.get('min_segment_coverage')}",
            f"- observed metal anchor area: {anchor.get('region_area_fraction')}",
            f"- candidate hashes: preview {preview_hash[:16]}, pptx {pptx_hash[:16]}, svg {svg_hash[:16]}, zoom {zoom_hash[:16]}, decision sheet {sheet_hash[:16]}, matrix {matrix_hash[:16]}",
        ]
    )


def build_plan(bundle: Path) -> dict:
    seed = read_json(bundle / "style_seed_candidate.json")
    manifest = read_json(bundle / "artifact_hash_manifest.json")
    goal = read_json(bundle / "goal_completion_audit.json")
    decision = read_json(bundle / "design_decision.json")
    identity = candidate_identity(manifest)
    checklist = seed.get("promotion_checklist", {})
    blockers = list(checklist.get("blockers", []))
    status = seed.get("status", "missing_style_seed_candidate")
    if not seed and "missing_style_seed_candidate" not in blockers:
        blockers.append("missing_style_seed_candidate")
    identity_failure = ""
    identity_evidence = "pending accepted design_decision.json"
    identity_status = "pending_design_decision"
    if status == "accepted_style_seed":
        identity_evidence = str((bundle / "design_decision.json").resolve())
        identity_failure = check_decision_candidate_identity(bundle, decision)
        identity_status = "failed" if identity_failure else "passed"
        if identity_failure and "candidate_identity_mismatch" not in blockers:
            blockers.append("candidate_identity_mismatch")
    ready = (
        status == "accepted_style_seed"
        and seed.get("promotable_to_contract") is True
        and checklist.get("ready_for_contract_update") is True
        and not identity_failure
        and not blockers
    )
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "status": status,
        "ready_to_apply": ready,
        "blockers": blockers,
        "apply_policy": "Do not apply this plan until the user explicitly accepts the visual direction and design_decision.json records accept_current_visual_direction.",
        "promotion_targets": promotion_targets(),
        "candidate_identity": identity,
        "candidate_identity_check": {
            "status": identity_status,
            "passed": identity_status == "passed",
            "evidence": identity_evidence,
            "failure": identity_failure,
        },
        "contract_rules": seed.get("style_contract_rules", {}),
        "required_audits": seed.get("required_audits", []),
        "quality_thresholds": seed.get("quality_thresholds", {}),
        "observed_metrics": seed.get("observed_metrics", {}),
        "promotion_checklist": checklist,
        "goal_completion": {
            "ready_for_goal_completion": goal.get("ready_for_goal_completion"),
            "completion_blocker": goal.get("completion_blocker"),
            "summary": goal.get("summary", {}),
        },
        "contract_patch_preview": patch_preview(seed, identity),
    }


def write_markdown(plan: dict, out: Path) -> None:
    state = "Ready To Apply" if plan["ready_to_apply"] else "Not Ready To Apply"
    blockers = ", ".join(plan["blockers"]) if plan["blockers"] else "none"
    identity_check = plan.get("candidate_identity_check", {})
    identity_state = identity_check.get("status") or ("passed" if identity_check.get("passed") else "failed")
    identity_failure = identity_check.get("failure") or "none"
    lines = [
        "# Metal-Fatigue Style Contract Promotion Plan",
        "",
        f"Generated: {plan['generated_at']}",
        f"Bundle: `{plan['bundle']}`",
        f"Status: `{plan['status']}`",
        f"Decision: **{state}**",
        f"Blockers: `{blockers}`",
        f"Candidate Identity Check: `{identity_state}`",
        f"Candidate Identity Failure: `{identity_failure}`",
        "",
        "## Promotion Targets",
        "",
    ]
    for target in plan["promotion_targets"]:
        lines.append(f"- `{target['path']}`: {target['planned_change']}")
    lines.extend(
        [
            "",
            "## Accepted Style Seed Preview",
            "",
            "```text",
            plan["contract_patch_preview"],
            "```",
            "",
            "## Checklist",
            "",
        ]
    )
    for item in plan.get("promotion_checklist", {}).get("items", []):
        lines.append(f"- `{item.get('id')}`: `{item.get('status')}` - {item.get('label')}")
    lines.extend(
        [
            "",
            "## Post-Acceptance Actions",
            "",
        ]
    )
    for item in plan.get("promotion_checklist", {}).get("post_acceptance_actions", []):
        lines.append(f"- `{item.get('id')}`: {item.get('label')}")
    lines.extend(
        [
            "",
            "This plan is intentionally non-applying. Use it to review the exact style seed evidence before editing the skill contract.",
            "",
        ]
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--out-md", type=Path)
    args = parser.parse_args()

    plan = build_plan(args.bundle)
    out_json = args.out_json or args.bundle / "style_contract_promotion_plan.json"
    out_md = args.out_md or args.bundle / "style_contract_promotion_plan.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(plan, out_md)
    print(f"Wrote {out_json}")
    print(f"Wrote {out_md}")
    return 0 if plan["status"] != "missing_style_seed_candidate" else 1


if __name__ == "__main__":
    raise SystemExit(main())
