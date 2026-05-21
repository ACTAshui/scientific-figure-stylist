#!/usr/bin/env python
"""Write SHA-256 hashes for core graphical-abstract bundle artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


FIGURE_NAME = "ct_dic_fatigue_graphical_abstract"


CORE_ARTIFACTS = {
    "preview_png": f"{FIGURE_NAME}.png",
    "editable_pptx": f"{FIGURE_NAME}.pptx",
    "editable_svg": f"{FIGURE_NAME}.svg",
    "preview_pdf": f"{FIGURE_NAME}.pdf",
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
    "readiness": "readiness_pending.json",
    "style_seed_candidate": "style_seed_candidate.json",
}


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


def build_manifest(bundle: Path) -> dict:
    artifacts = {key: artifact_record(bundle, filename) for key, filename in CORE_ARTIFACTS.items()}
    missing = [key for key, record in artifacts.items() if not record["exists"]]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle": str(bundle.resolve()),
        "hash_algorithm": "sha256",
        "scope": "Core candidate, visual handoff, and non-self-referential evidence artifacts only; confirmation packet/evidence and goal_completion_audit are intentionally excluded to avoid self-referential hashes.",
        "artifacts": artifacts,
        "missing_artifacts": missing,
        "summary": {
            "artifact_count": len(artifacts),
            "hashed_artifact_count": len(artifacts) - len(missing),
            "missing_artifact_count": len(missing),
            "core_artifacts_complete": not missing,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    manifest = build_manifest(args.bundle)
    out = args.out or args.bundle / "artifact_hash_manifest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out}")
    if manifest["missing_artifacts"]:
        print(f"missing_artifacts: {', '.join(manifest['missing_artifacts'])}")
    return 0 if manifest["summary"]["core_artifacts_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
