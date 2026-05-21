#!/usr/bin/env python
"""Audit the local HTML review index for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import html.parser
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image


REQUIRED_IMAGES = [
    "ct_dic_fatigue_graphical_abstract.png",
    "design_confirmation_board.png",
    "design_zoom_inspection_sheet.png",
    "design_decision_sheet.png",
]

REQUIRED_LINKS = [
    "ct_dic_fatigue_graphical_abstract.pptx",
    "ct_dic_fatigue_graphical_abstract.svg",
    "ct_dic_fatigue_graphical_abstract.pdf",
    "design_decision_sheet.png",
    "design_decision_sheet.md",
    "design_review_gate.md",
    "design_review_gate.json",
    "visual_self_critique.md",
    "visual_self_critique.json",
    "ppt_self_correction_report.md",
    "ppt_self_correction_report.json",
    "objective_completion_matrix.md",
    "objective_completion_matrix.json",
    "preacceptance_safety_audit.md",
    "preacceptance_safety_audit.json",
    "confirmation_handoff_audit.md",
    "confirmation_handoff_audit.json",
    "completion_evidence_audit.md",
    "completion_evidence_audit.json",
    "post_acceptance_dry_run_audit.md",
    "post_acceptance_dry_run_audit.json",
    "visual_acceptance_revision_matrix.md",
    "semantic_layer_matrix.md",
    "semantic_layer_matrix.json",
    "narrative_storyboard.md",
    "narrative_storyboard.json",
    "confirmation_packet.md",
    "style_seed_candidate.json",
    "style_contract_promotion_plan.md",
    "goal_completion_audit.json",
    "artifact_hash_manifest.json",
    "post_acceptance_finalization_runbook.md",
    "style_contract_application_report.json",
]

REQUIRED_EXISTING_LINKS = [
    "ct_dic_fatigue_graphical_abstract.pptx",
    "ct_dic_fatigue_graphical_abstract.svg",
    "ct_dic_fatigue_graphical_abstract.pdf",
    "design_decision_sheet.png",
    "design_review_gate.md",
    "design_review_gate.json",
    "visual_self_critique.md",
    "visual_self_critique.json",
    "ppt_self_correction_report.md",
    "ppt_self_correction_report.json",
    "objective_completion_matrix.md",
    "objective_completion_matrix.json",
    "preacceptance_safety_audit.md",
    "preacceptance_safety_audit.json",
    "confirmation_handoff_audit.md",
    "confirmation_handoff_audit.json",
    "completion_evidence_audit.md",
    "completion_evidence_audit.json",
    "visual_acceptance_revision_matrix.md",
    "semantic_layer_matrix.md",
    "semantic_layer_matrix.json",
    "narrative_storyboard.md",
    "narrative_storyboard.json",
]

REQUIRED_COMMAND_TOKENS = [
    "record_graphical_abstract_design_decision.py",
    "accept_current_visual_direction",
    "request_visual_revision",
    "finalize_graphical_abstract_after_acceptance.py",
    "apply_graphical_abstract_style_contract.py",
]

REQUIRED_LOCALIZED_PROMPTS_HTML = [
    "\u4e2d\u6587\u8bbe\u8ba1\u786e\u8ba4",
    "\u63a5\u53d7\u5f53\u524d\u89c6\u89c9\u65b9\u5411",
    "\u9700\u8981\u4fee\u6539\uff1a&lt;\u8bf4\u660e\u5177\u4f53\u89c6\u89c9\u95ee\u9898&gt;",
    "\u4e0d\u4f1a\u81ea\u52a8\u521b\u5efa design_decision.json",
]

REQUIRED_LOCALIZED_PROMPTS_TEXT = [
    "\u4e2d\u6587\u8bbe\u8ba1\u786e\u8ba4",
    "\u63a5\u53d7\u5f53\u524d\u89c6\u89c9\u65b9\u5411",
    "\u9700\u8981\u4fee\u6539\uff1a<\u8bf4\u660e\u5177\u4f53\u89c6\u89c9\u95ee\u9898>",
    "\u4e0d\u4f1a\u81ea\u52a8\u521b\u5efa design_decision.json",
]

REQUIRED_LOCALIZED_COMMAND_SNIPPETS_HTML = [
    "--decision &quot;\u63a5\u53d7\u5f53\u524d\u89c6\u89c9\u65b9\u5411&quot;",
    "--decision &quot;\u9700\u8981\u4fee\u6539\uff1a&lt;\u8bf4\u660e\u5177\u4f53\u89c6\u89c9\u95ee\u9898&gt;&quot;",
]

REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS = [
    "Nature / PPT Self-Correction Review",
    "Nature-guided drawing direction",
    "nature-portfolio-playbook",
    "broad-reader-claim-supported-by-evidence-chain",
    "PPT layout self-correction",
    "self-correct-editable-ppt-structure-do-not-copy-nature-layout",
]

PREACCEPTANCE_STATUS_SNIPPETS = [
    "Design decision sheet status",
    'data-status-badge="READY"',
    'data-status-badge="WAIT"',
    'data-status-badge="PENDING"',
    'data-status-badge="BLOCKED"',
    "ready for human decision",
    "user_design_confirmation",
    "ready=false",
]

ACCEPTED_STATUS_SNIPPETS = [
    "Design decision sheet status",
    'data-status-badge="READY"',
    "accepted_style_seed",
    "ready=true",
]

REVISION_STATUS_SNIPPETS = [
    "Design decision sheet status",
    'data-status-badge="READY"',
    'data-status-badge="WAIT"',
    'data-status-badge="PENDING"',
    'data-status-badge="BLOCKED"',
    "revision_requested",
    "request_visual_revision",
    "ready=false",
]


class ReviewIndexParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.images: list[str] = []
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value or "" for key, value in attrs}
        if tag.lower() == "img" and values.get("src"):
            self.images.append(values["src"])
        if tag.lower() == "a" and values.get("href"):
            self.links.append(values["href"])


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def design_decision_state(bundle: Path) -> str:
    decision = read_json(bundle / "design_decision.json")
    if not decision:
        return "preacceptance"
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return "revision_requested"
    return "accepted"


def canonical_decision_state(bundle: Path) -> str:
    return {
        "preacceptance": "pending_user_design_confirmation",
        "accepted": "accepted_current_visual_direction",
        "revision_requested": "visual_revision_requested",
    }[design_decision_state(bundle)]


def resolve_bundle_path(bundle: Path, href: str) -> Path:
    candidate = Path(href)
    if candidate.is_absolute():
        return candidate
    return bundle / href


def image_nonwhite_fraction(path: Path) -> float:
    image = Image.open(path).convert("RGB")
    image.thumbnail((512, 512))
    pixels = list(image.getdata())
    if not pixels:
        return 0.0
    nonwhite = sum(1 for r, g, b in pixels if min(r, g, b) < 245)
    return round(nonwhite / len(pixels), 4)


def image_detail(bundle: Path, src: str) -> dict:
    path = resolve_bundle_path(bundle, src)
    detail = {
        "src": src,
        "path": str(path.resolve()),
        "exists": path.exists(),
        "loaded": False,
        "width": 0,
        "height": 0,
        "nonwhite_fraction": 0.0,
        "error": "",
    }
    if not path.exists():
        detail["error"] = "missing image"
        return detail
    try:
        with Image.open(path) as image:
            detail["width"], detail["height"] = image.size
        detail["nonwhite_fraction"] = image_nonwhite_fraction(path)
        detail["loaded"] = True
    except Exception as exc:  # pragma: no cover - defensive report field
        detail["error"] = str(exc)
    return detail


def check_result(passed: bool, evidence: object, failure: str = "") -> dict:
    return {
        "passed": bool(passed),
        "evidence": evidence,
        "failure": "" if passed else failure,
    }


def audit_review_index(bundle: Path, index_path: Path | None = None) -> dict:
    target = index_path or bundle / "review_index.html"
    text = read_text(target)
    parser = ReviewIndexParser()
    if text:
        parser.feed(text)

    image_details = [image_detail(bundle, src) for src in parser.images]
    missing_required_existing_links = [
        href for href in REQUIRED_EXISTING_LINKS if not resolve_bundle_path(bundle, href).exists()
    ]
    image_srcs = set(parser.images)
    link_hrefs = set(parser.links)
    decision_state = design_decision_state(bundle)
    canonical_state = canonical_decision_state(bundle)
    decision_exists = decision_state != "preacceptance"

    missing_required_images = [src for src in REQUIRED_IMAGES if src not in image_srcs]
    unloaded_images = [item["src"] for item in image_details if not item["loaded"]]
    low_content_images = [
        item["src"]
        for item in image_details
        if item["loaded"] and item["nonwhite_fraction"] <= 0.05
    ]
    missing_required_links = [href for href in REQUIRED_LINKS if href not in link_hrefs]
    missing_commands = [token for token in REQUIRED_COMMAND_TOKENS if token not in text]
    missing_localized_prompts = [prompt for prompt in REQUIRED_LOCALIZED_PROMPTS_HTML if prompt not in text]
    missing_localized_commands = [
        snippet for snippet in REQUIRED_LOCALIZED_COMMAND_SNIPPETS_HTML if snippet not in text
    ]
    missing_nature_ppt_handoff = [
        snippet for snippet in REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS if snippet not in text
    ]
    if decision_state == "accepted":
        required_status_snippets = ACCEPTED_STATUS_SNIPPETS
    elif decision_state == "revision_requested":
        required_status_snippets = REVISION_STATUS_SNIPPETS
    else:
        required_status_snippets = PREACCEPTANCE_STATUS_SNIPPETS
    if decision_state == "accepted" and "style_contract_application" in text:
        required_status_snippets = [*required_status_snippets, "style_contract_application"]
    elif decision_state == "accepted":
        required_status_snippets = [*required_status_snippets, "none"]
    missing_status_snippets = [snippet for snippet in required_status_snippets if snippet not in text]
    if decision_state == "accepted":
        gate_state_visible = "accepted_completion_ready" in text
    elif decision_state == "revision_requested":
        gate_state_visible = "revision_requested" in text
    else:
        gate_state_visible = "user_design_confirmation" in text and "pending_user_design_confirmation" in text
    decision_state_ok = (
        "design_decision.json is intentionally absent" not in text
        if decision_exists
        else "design_decision.json is intentionally absent" in text
    )
    canonical_state_snippets = [
        "Decision state",
        canonical_state,
        f'data-decision-state="{canonical_state}"',
    ]
    missing_canonical_state_snippets = [
        snippet for snippet in canonical_state_snippets if snippet not in text
    ]

    checks = {
        "html_exists": check_result(target.exists(), str(target.resolve()), "review_index.html is missing"),
        "canonical_decision_state_visible": check_result(
            not missing_canonical_state_snippets,
            canonical_state_snippets,
            f"Missing canonical decision-state snippets: {', '.join(missing_canonical_state_snippets)}",
        )
        | {
            "expected_state": canonical_state,
            "required_snippets": canonical_state_snippets,
            "missing_snippets": missing_canonical_state_snippets,
        },
        "pending_gate_visible": check_result(
            gate_state_visible,
            {
                "accepted": "accepted_completion_ready",
                "revision_requested": "revision_requested",
                "preacceptance": "user_design_confirmation",
            }[decision_state],
            "Review gate state is not visible.",
        ),
        "design_decision_absent": check_result(
            decision_state_ok,
            str((bundle / "design_decision.json").resolve()),
            "Review index design-decision state is stale or inconsistent.",
        ),
        "required_visual_images_present": check_result(
            not missing_required_images,
            REQUIRED_IMAGES,
            f"Missing required image tags: {', '.join(missing_required_images)}",
        ),
        "visual_images_loadable": check_result(
            not unloaded_images and not low_content_images and len(image_details) >= len(REQUIRED_IMAGES),
            image_details,
            f"Unloaded images: {', '.join(unloaded_images) or 'none'}; low-content images: {', '.join(low_content_images) or 'none'}",
        ),
        "required_links_present": check_result(
            not missing_required_links,
            REQUIRED_LINKS,
            f"Missing required links: {', '.join(missing_required_links)}",
        )
        | {"required_links": REQUIRED_LINKS},
        "linked_files_exist": check_result(
            not missing_required_existing_links,
            REQUIRED_EXISTING_LINKS,
            f"Missing required linked files: {', '.join(missing_required_existing_links)}",
        ),
        "decision_commands_present": check_result(
            not missing_commands,
            REQUIRED_COMMAND_TOKENS,
            f"Missing command tokens: {', '.join(missing_commands)}",
        ),
        "localized_decision_prompts_present": check_result(
            not missing_localized_prompts,
            REQUIRED_LOCALIZED_PROMPTS_HTML,
            f"Missing localized decision prompts: {', '.join(missing_localized_prompts)}",
        )
        | {
            "required_prompts": REQUIRED_LOCALIZED_PROMPTS_HTML,
            "missing_prompts": missing_localized_prompts,
        },
        "localized_decision_commands_present": check_result(
            not missing_localized_commands,
            REQUIRED_LOCALIZED_COMMAND_SNIPPETS_HTML,
            f"Missing localized decision command snippets: {', '.join(missing_localized_commands)}",
        )
        | {
            "required_snippets": REQUIRED_LOCALIZED_COMMAND_SNIPPETS_HTML,
            "missing_snippets": missing_localized_commands,
        },
        "nature_ppt_handoff_visible": check_result(
            not missing_nature_ppt_handoff,
            REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS,
            f"Missing Nature/PPT handoff snippets: {', '.join(missing_nature_ppt_handoff)}",
        )
        | {
            "required_snippets": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS,
            "missing_snippets": missing_nature_ppt_handoff,
        },
        "design_decision_sheet_status_visible": check_result(
            not missing_status_snippets,
            required_status_snippets,
            f"Missing design-decision sheet status snippets: {', '.join(missing_status_snippets)}",
        )
        | {
            "required_snippets": required_status_snippets,
            "missing_snippets": missing_status_snippets,
        },
    }
    failed = [name for name, result in checks.items() if not result["passed"]]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "review_index_path": str(target.resolve()),
        "summary": {
            "passed": not failed,
            "failed_check_count": len(failed),
            "failed_checks": failed,
            "image_count": len(parser.images),
            "loaded_image_count": sum(1 for item in image_details if item["loaded"]),
            "link_count": len(parser.links),
            "missing_link_count": len(missing_required_existing_links),
            "decision_state": canonical_state,
        },
        "checks": checks,
        "image_details": image_details,
        "links": parser.links,
    }


def write_review_index_audit(bundle: Path, out: Path | None = None) -> Path:
    target = out or bundle / "review_index_audit.json"
    report = audit_review_index(bundle)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return target


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    out = write_review_index_audit(args.bundle, args.out)
    report = json.loads(out.read_text(encoding="utf-8"))
    print(f"Wrote {out}")
    if not report["summary"]["passed"]:
        print("failed_checks: " + ", ".join(report["summary"]["failed_checks"]))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
