#!/usr/bin/env python
"""Capture a browser-rendered review-index snapshot and audit report."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from audit_graphical_abstract_review_index import (
    ACCEPTED_STATUS_SNIPPETS,
    PREACCEPTANCE_STATUS_SNIPPETS,
    REVISION_STATUS_SNIPPETS,
    REQUIRED_IMAGES,
    REQUIRED_LINKS,
    REQUIRED_LOCALIZED_PROMPTS_TEXT,
    REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS,
)


DEFAULT_PNG = "review_index_browser_snapshot.png"
DEFAULT_JSON = "review_index_browser_audit.json"
LOCALIZED_REVISION_PLACEHOLDER_WARNING = (
    "Replace `<\u8bf4\u660e\u5177\u4f53\u89c6\u89c9\u95ee\u9898>` before running the localized revision command."
)
STATUS_TITLE = "Design decision sheet status"


def split_status_snippets(snippets: list[str]) -> tuple[list[str], list[str]]:
    text_snippets: list[str] = []
    badges: list[str] = []
    prefix = 'data-status-badge="'
    for snippet in snippets:
        if snippet.startswith(prefix) and snippet.endswith('"'):
            badge = snippet[len(prefix) : -1]
            if badge not in badges:
                badges.append(badge)
        else:
            text_snippets.append(snippet)
    return text_snippets, badges


def required_status_snippets(bundle: Path, text: str) -> list[str]:
    state = design_decision_state(bundle)
    if state == "accepted":
        snippets = list(ACCEPTED_STATUS_SNIPPETS)
    elif state == "revision_requested":
        snippets = list(REVISION_STATUS_SNIPPETS)
    else:
        snippets = list(PREACCEPTANCE_STATUS_SNIPPETS)
    if state == "accepted" and "style_contract_application" in text:
        snippets.append("style_contract_application")
    elif state == "accepted":
        snippets.append("none")
    return snippets


def design_decision_state(bundle: Path) -> str:
    path = bundle / "design_decision.json"
    if not path.exists():
        return "preacceptance"
    try:
        decision = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return "accepted"
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return "revision_requested"
    return "accepted"


def canonical_decision_state(bundle: Path) -> str:
    return {
        "preacceptance": "pending_user_design_confirmation",
        "accepted": "accepted_current_visual_direction",
        "revision_requested": "visual_revision_requested",
    }[design_decision_state(bundle)]


def nonwhite_fraction(path: Path) -> float:
    image = Image.open(path).convert("RGB")
    image.thumbnail((512, 512))
    pixels = list(image.getdata())
    if not pixels:
        return 0.0
    nonwhite = sum(1 for r, g, b in pixels if min(r, g, b) < 245)
    return round(nonwhite / len(pixels), 4)


def image_size(path: Path) -> tuple[int, int]:
    with Image.open(path) as image:
        return image.size


def failed_report(bundle: Path, out_png: Path, out_json: Path, message: str) -> dict:
    decision_state = canonical_decision_state(bundle)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "review_index_path": str((bundle / "review_index.html").resolve()),
        "summary": {
            "passed": False,
            "failure": message,
            "title_visible": False,
            "pending_gate_visible": False,
            "accepted_gate_visible": False,
            "decision_absence_visible": False,
            "decision_presence_visible": False,
            "decision_state": decision_state,
            "decision_state_visible": False,
            "localized_decision_prompts_visible": False,
            "localized_revision_placeholder_warning_visible": False,
            "nature_ppt_handoff_visible": False,
            "design_decision_sheet_status_visible": False,
            "visible_required_image_count": 0,
            "required_link_count": 0,
            "screenshot_nonwhite_fraction": 0.0,
        },
        "browser": {"engine": "chromium", "available": False},
        "screenshot": {"path": str(out_png.resolve()), "exists": out_png.exists()},
        "required_images": [],
        "required_links": [],
        "localized_decision_prompts": {
            "title": {"text": REQUIRED_LOCALIZED_PROMPTS_TEXT[0], "visible": False},
            "accept_reply": {"text": REQUIRED_LOCALIZED_PROMPTS_TEXT[1], "visible": False},
            "revision_reply": {"text": REQUIRED_LOCALIZED_PROMPTS_TEXT[2], "visible": False},
            "safety_note": {"text": REQUIRED_LOCALIZED_PROMPTS_TEXT[3], "visible": False},
        },
        "localized_revision_placeholder_warning": {
            "text": LOCALIZED_REVISION_PLACEHOLDER_WARNING,
            "visible": False,
        },
        "canonical_decision_state": {
            "expected": decision_state,
            "visible": False,
        },
        "nature_ppt_handoff": {
            "section": {"text": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[0], "visible": False},
            "nature_reference": {"text": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[2], "visible": False},
            "ppt_layout_self_correction": {"text": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[5], "visible": False},
        },
        "design_decision_sheet_status": {
            "title": {"text": STATUS_TITLE, "visible": False},
            "required_snippets": PREACCEPTANCE_STATUS_SNIPPETS,
            "required_text_snippets": split_status_snippets(PREACCEPTANCE_STATUS_SNIPPETS)[0],
            "missing_text_snippets": split_status_snippets(PREACCEPTANCE_STATUS_SNIPPETS)[0],
            "required_badges": split_status_snippets(PREACCEPTANCE_STATUS_SNIPPETS)[1],
            "badges": {},
        },
    }


def capture_snapshot(bundle: Path, out_png: Path, out_json: Path, viewport_width: int, viewport_height: int) -> dict:
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:  # pragma: no cover - environment report
        return failed_report(bundle, out_png, out_json, f"Could not import Playwright: {exc}")

    index_path = bundle / "review_index.html"
    if not index_path.exists():
        return failed_report(bundle, out_png, out_json, "Missing review_index.html")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": viewport_width, "height": viewport_height}, device_scale_factor=1)
        page.goto(index_path.resolve().as_uri(), wait_until="load")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(250)
        text = page.locator("body").inner_text(timeout=5000)

        required_image_details: list[dict] = []
        for filename in REQUIRED_IMAGES:
            locator = page.locator(f'img[src="{filename}"]')
            count = locator.count()
            visible = False
            natural_width = 0
            natural_height = 0
            if count:
                element = locator.first
                visible = element.is_visible()
                natural = element.evaluate("(img) => ({ width: img.naturalWidth, height: img.naturalHeight, complete: img.complete })")
                natural_width = int(natural.get("width") or 0)
                natural_height = int(natural.get("height") or 0)
            required_image_details.append(
                {
                    "filename": filename,
                    "present": bool(count),
                    "visible": bool(visible),
                    "natural_width": natural_width,
                    "natural_height": natural_height,
                    "loaded": bool(count and visible and natural_width > 0 and natural_height > 0),
                }
            )

        hrefs = page.locator("a").evaluate_all("(nodes) => nodes.map((node) => node.getAttribute('href') || '')")
        required_link_details = [
            {
                "href": href,
                "present": href in hrefs,
            }
            for href in REQUIRED_LINKS
        ]
        status_snippets = required_status_snippets(bundle, text)
        required_status_text, required_status_badges = split_status_snippets(status_snippets)
        missing_status_text = [snippet for snippet in required_status_text if snippet not in text]
        status_title_locator = page.locator("h2", has_text=STATUS_TITLE)
        status_title_visible = bool(status_title_locator.count() and status_title_locator.first.is_visible())
        status_badges = {}
        for badge in required_status_badges:
            selector = f'[data-status-badge="{badge}"]'
            locator = page.locator(selector)
            count = locator.count()
            status_badges[badge] = {
                "selector": selector,
                "present": bool(count),
                "visible": bool(count and locator.first.is_visible()),
                "count": count,
            }

        out_png.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(out_png), full_page=True)
        browser.close()

    width, height = image_size(out_png)
    nonwhite = nonwhite_fraction(out_png)
    loaded_images = [item for item in required_image_details if item["loaded"]]
    present_links = [item for item in required_link_details if item["present"]]
    decision_state = design_decision_state(bundle)
    canonical_state = canonical_decision_state(bundle)
    decision_exists = decision_state != "preacceptance"
    title_visible = "Metal-Fatigue Graphical Abstract Review Index" in text
    decision_state_visible = "Decision state" in text and canonical_state in text
    pending_gate_visible = "user_design_confirmation" in text and "pending_user_design_confirmation" in text
    accepted_gate_visible = "accepted_completion_ready" in text
    revision_gate_visible = "revision_requested" in text
    decision_absence_visible = "design_decision.json is intentionally absent" in text
    decision_presence_visible = "design_decision.json is present" in text
    localized_prompt_details = {
        "title": {
            "text": REQUIRED_LOCALIZED_PROMPTS_TEXT[0],
            "visible": REQUIRED_LOCALIZED_PROMPTS_TEXT[0] in text,
        },
        "accept_reply": {
            "text": REQUIRED_LOCALIZED_PROMPTS_TEXT[1],
            "visible": REQUIRED_LOCALIZED_PROMPTS_TEXT[1] in text,
        },
        "revision_reply": {
            "text": REQUIRED_LOCALIZED_PROMPTS_TEXT[2],
            "visible": REQUIRED_LOCALIZED_PROMPTS_TEXT[2] in text,
        },
        "safety_note": {
            "text": REQUIRED_LOCALIZED_PROMPTS_TEXT[3],
            "visible": REQUIRED_LOCALIZED_PROMPTS_TEXT[3] in text,
        },
    }
    localized_prompts_visible = all(item["visible"] for item in localized_prompt_details.values())
    localized_revision_placeholder_warning = {
        "text": LOCALIZED_REVISION_PLACEHOLDER_WARNING,
        "visible": LOCALIZED_REVISION_PLACEHOLDER_WARNING in text,
    }
    nature_ppt_handoff = {
        "section": {
            "text": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[0],
            "visible": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[0] in text,
        },
        "nature_reference": {
            "text": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[2],
            "visible": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[2] in text,
        },
        "ppt_layout_self_correction": {
            "text": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[5],
            "visible": REQUIRED_NATURE_PPT_HANDOFF_SNIPPETS[5] in text,
        },
    }
    nature_ppt_handoff_visible = all(item["visible"] for item in nature_ppt_handoff.values())
    design_status_visible = (
        status_title_visible
        and not missing_status_text
        and all(item["visible"] for item in status_badges.values())
    )
    failures = []
    if not title_visible:
        failures.append("title_not_visible")
    if decision_state == "accepted":
        if not accepted_gate_visible:
            failures.append("accepted_gate_not_visible")
        if not decision_presence_visible:
            failures.append("decision_presence_not_visible")
    elif decision_state == "revision_requested":
        if not revision_gate_visible:
            failures.append("revision_gate_not_visible")
        if not decision_presence_visible:
            failures.append("decision_presence_not_visible")
    elif not pending_gate_visible:
        failures.append("pending_gate_not_visible")
    if not decision_exists and not decision_absence_visible:
        failures.append("decision_absence_not_visible")
    if not localized_prompts_visible:
        failures.append("localized_decision_prompts_not_visible")
    if not localized_revision_placeholder_warning["visible"]:
        failures.append("localized_revision_placeholder_warning_not_visible")
    if not nature_ppt_handoff_visible:
        failures.append("nature_ppt_handoff_not_visible")
    if not design_status_visible:
        failures.append("design_decision_sheet_status_not_visible")
    if not decision_state_visible:
        failures.append("canonical_decision_state_not_visible")
    if len(loaded_images) != len(REQUIRED_IMAGES):
        failures.append("required_images_not_loaded")
    if len(present_links) < 10:
        failures.append("too_few_required_links")
    if nonwhite <= 0.05:
        failures.append("low_content_screenshot")

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "review_index_path": str(index_path.resolve()),
        "summary": {
            "passed": not failures,
            "failures": failures,
            "title_visible": title_visible,
            "pending_gate_visible": pending_gate_visible,
            "accepted_gate_visible": accepted_gate_visible,
            "revision_gate_visible": revision_gate_visible,
            "decision_absence_visible": decision_absence_visible,
            "decision_presence_visible": decision_presence_visible,
            "decision_state": canonical_state,
            "decision_state_visible": decision_state_visible,
            "localized_decision_prompts_visible": localized_prompts_visible,
            "localized_revision_placeholder_warning_visible": localized_revision_placeholder_warning["visible"],
            "nature_ppt_handoff_visible": nature_ppt_handoff_visible,
            "design_decision_sheet_status_visible": design_status_visible,
            "visible_required_image_count": len(loaded_images),
            "required_link_count": len(present_links),
            "screenshot_nonwhite_fraction": nonwhite,
        },
        "browser": {
            "engine": "chromium",
            "available": True,
            "viewport": {"width": viewport_width, "height": viewport_height},
        },
        "screenshot": {
            "path": str(out_png.resolve()),
            "exists": out_png.exists(),
            "width": width,
            "height": height,
        },
        "required_images": required_image_details,
        "required_links": required_link_details,
        "localized_decision_prompts": localized_prompt_details,
        "localized_revision_placeholder_warning": localized_revision_placeholder_warning,
        "canonical_decision_state": {
            "expected": canonical_state,
            "visible": decision_state_visible,
        },
        "nature_ppt_handoff": nature_ppt_handoff,
        "design_decision_sheet_status": {
            "title": {"text": STATUS_TITLE, "visible": status_title_visible},
            "required_snippets": status_snippets,
            "required_text_snippets": required_status_text,
            "missing_text_snippets": missing_status_text,
            "required_badges": required_status_badges,
            "badges": status_badges,
        },
    }


def write_snapshot(bundle: Path, out_png: Path | None = None, out_json: Path | None = None, viewport_width: int = 1440, viewport_height: int = 1100) -> dict:
    png_path = out_png or bundle / DEFAULT_PNG
    json_path = out_json or bundle / DEFAULT_JSON
    report = capture_snapshot(bundle, png_path, json_path, viewport_width, viewport_height)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out-png", type=Path)
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--viewport-width", type=int, default=1440)
    parser.add_argument("--viewport-height", type=int, default=1100)
    args = parser.parse_args()

    report = write_snapshot(args.bundle, args.out_png, args.out_json, args.viewport_width, args.viewport_height)
    print(f"Wrote {args.out_png or args.bundle / DEFAULT_PNG}")
    print(f"Wrote {args.out_json or args.bundle / DEFAULT_JSON}")
    if not report["summary"]["passed"]:
        print("failed: " + ", ".join(report["summary"].get("failures") or [report["summary"].get("failure", "unknown")]))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
