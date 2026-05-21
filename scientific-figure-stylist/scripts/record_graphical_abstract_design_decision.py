#!/usr/bin/env python
"""Record the human design decision for a graphical-abstract bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


DECISIONS = {
    "accept_current_visual_direction": True,
    "request_visual_revision": False,
}

ZH_ACCEPT_REPLY = "\u63a5\u53d7\u5f53\u524d\u89c6\u89c9\u65b9\u5411"
ZH_REVISION_REPLY = "\u9700\u8981\u4fee\u6539"
ZH_REVISION_PLACEHOLDER = "\u8bf4\u660e\u5177\u4f53\u89c6\u89c9\u95ee\u9898"
ZH_REVISION_PREFIXES = (
    f"{ZH_REVISION_REPLY}\uff1a",
    f"{ZH_REVISION_REPLY}:",
)

DECISION_BOUND_ARTIFACTS = {
    "preview_png": "ct_dic_fatigue_graphical_abstract.png",
    "editable_pptx": "ct_dic_fatigue_graphical_abstract.pptx",
    "editable_svg": "ct_dic_fatigue_graphical_abstract.svg",
    "preview_pdf": "ct_dic_fatigue_graphical_abstract.pdf",
    "design_confirmation_board": "design_confirmation_board.png",
    "zoom_inspection_sheet": "design_zoom_inspection_sheet.png",
    "design_decision_sheet_image": "design_decision_sheet.png",
    "acceptance_matrix": "visual_acceptance_revision_matrix.md",
    "prompt_plan": "prompt_plan.json",
    "layer_manifest": "layer_manifest.json",
    "quality_gate": "quality_gate.json",
    "pptx_editability": "pptx_editability_audit.json",
    "directionality_audit": "directionality_audit.json",
    "schematic_audit": "schematic_audit.json",
}


def normalize_decision_input(decision_input: str, notes: str) -> tuple[str, str]:
    """Map localized human replies to the canonical persisted decision."""
    decision = decision_input.strip()
    if decision in DECISIONS:
        return decision, notes
    if decision == ZH_ACCEPT_REPLY:
        return "accept_current_visual_direction", notes
    if decision == ZH_REVISION_REPLY:
        return "request_visual_revision", notes
    for prefix in ZH_REVISION_PREFIXES:
        if decision.startswith(prefix):
            inline_notes = decision[len(prefix) :].strip()
            placeholder_variants = {
                ZH_REVISION_PLACEHOLDER,
                f"<{ZH_REVISION_PLACEHOLDER}>",
            }
            if not notes.strip() and inline_notes in placeholder_variants:
                raise ValueError(
                    f"Replace <{ZH_REVISION_PLACEHOLDER}> with concrete revision notes before recording."
                )
            normalized_notes = notes if notes.strip() else inline_notes
            return "request_visual_revision", normalized_notes
    valid = ", ".join(sorted(DECISIONS) + [ZH_ACCEPT_REPLY, f"{ZH_REVISION_REPLY}:<notes>"])
    raise ValueError(f"Unknown decision input {decision_input!r}; expected one of: {valid}")


def existing_artifact(bundle: Path, filename: str) -> str:
    path = bundle / filename
    return str(path.resolve()) if path.exists() else ""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact_record(bundle: Path, filename: str) -> dict:
    path = bundle / filename
    if not path.exists():
        return {
            "filename": filename,
            "path": str(path.resolve()),
            "exists": False,
            "size_bytes": 0,
            "sha256": "",
        }
    return {
        "filename": filename,
        "path": str(path.resolve()),
        "exists": True,
        "size_bytes": path.stat().st_size,
        "sha256": sha256_file(path),
    }


def build_candidate_identity(bundle: Path) -> dict:
    artifacts = {key: artifact_record(bundle, filename) for key, filename in DECISION_BOUND_ARTIFACTS.items()}
    missing = [key for key, record in artifacts.items() if not record["exists"]]
    return {
        "hash_algorithm": "sha256",
        "scope": "Visual-decision artifacts that must not change after explicit human acceptance.",
        "artifacts": artifacts,
        "missing_artifacts": missing,
        "summary": {
            "artifact_count": len(artifacts),
            "hashed_artifact_count": len(artifacts) - len(missing),
            "missing_artifact_count": len(missing),
        },
    }


def ensure_decision_sheet_image(bundle: Path) -> None:
    image_path = bundle / "design_decision_sheet.png"
    if image_path.exists():
        return
    from make_graphical_abstract_design_decision_sheet_image import build_sheet_image

    build_sheet_image(bundle, image_path)


def build_decision_record(bundle: Path, decision: str, reviewer: str, notes: str) -> dict:
    if decision not in DECISIONS:
        raise ValueError(f"Decision must be canonical before recording: {decision!r}")
    ensure_decision_sheet_image(bundle)
    accepted = DECISIONS[decision]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "decision": decision,
        "accepted": accepted,
        "reviewer": reviewer,
        "notes": notes,
        "source": "external_human_review",
        "candidate_identity": build_candidate_identity(bundle),
        "candidate_preview": existing_artifact(bundle, "ct_dic_fatigue_graphical_abstract.png"),
        "design_confirmation_board": existing_artifact(bundle, "design_confirmation_board.png"),
        "design_zoom_inspection_sheet": existing_artifact(bundle, "design_zoom_inspection_sheet.png"),
        "design_decision_sheet_image": existing_artifact(bundle, "design_decision_sheet.png"),
        "visual_acceptance_revision_matrix": existing_artifact(bundle, "visual_acceptance_revision_matrix.md"),
        "confirmation_packet": existing_artifact(bundle, "confirmation_packet.md"),
        "quality_gate": existing_artifact(bundle, "quality_gate.json"),
        "readiness": existing_artifact(bundle, "readiness_pending.json"),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--decision", required=True)
    parser.add_argument("--reviewer", default="user")
    parser.add_argument("--notes", default="")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    if not args.bundle.exists():
        parser.error(f"Bundle does not exist: {args.bundle}")

    try:
        decision, notes = normalize_decision_input(args.decision, args.notes)
    except ValueError as exc:
        parser.error(str(exc))

    record = build_decision_record(args.bundle, decision, args.reviewer, notes)
    out = args.out or args.bundle / "design_decision.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
