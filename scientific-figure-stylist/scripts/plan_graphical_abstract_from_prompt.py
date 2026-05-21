#!/usr/bin/env python
"""Turn a complex graphical-abstract prompt into an auditable figure plan."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROLE_KEYWORDS = {
    "engineering_anchor": [
        "metal",
        "金属",
        "aircraft",
        "机翼",
        "rail",
        "高铁",
        "ct specimen",
        "compact tension",
        "试件",
        "weld",
        "焊",
        "coupon",
    ],
    "dic_field": ["dic", "digital image correlation", "strain", "应变", "speckle", "散斑"],
    "sem_or_fractography": ["sem", "扫描电镜", "fracture", "断口", "striations", "条纹", "fracto"],
    "ct_or_tomography": ["ct", "micro-ct", "micro ct", "tomography", "断层", "层析"],
    "crack_damage": ["crack", "裂纹", "裂解", "fracture", "damage", "损伤", "断裂"],
    "model_reasoning": ["neural", "神经", "network", "机器学习", "machine learning", "ml", "gnn", "模型"],
    "math_features": ["formula", "公式", "equation", "delta k", "Δk", "epsilon", "ε", "curve", "曲线", "feature", "特征"],
}

STYLE_KEYWORDS = {
    "left_to_right": ["left to right", "从左到右", "横向", "horizontal"],
    "parallel_bands": ["parallel", "平行", "条带", "band", "evidence corridor"],
    "clean_background": ["clean", "white", "pale", "不要背景", "无背景", "简洁"],
    "editable": ["editable", "ppt", "svg", "可编辑", "可挪动", "分层"],
    "high_detail": ["精美", "复杂", "rich", "beautiful", "高级", "nature", "science", "cell"],
}

STYLE_KEYWORDS.update(
    {
        "nature_reference": ["nature", "nature-skill", "nature skill", "nature portfolio"],
        "ppt_self_correction": ["self-correct", "self corrected", "self-corrected", "ppt layout", "powerpoint layout"],
    }
)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def hits(text: str, keywords: list[str]) -> list[str]:
    found = []
    for keyword in keywords:
        if keyword.lower() in text:
            found.append(keyword)
    return found


def infer_roles(prompt: str) -> dict:
    text = normalize(prompt)
    return {role: hits(text, keywords) for role, keywords in ROLE_KEYWORDS.items()}


def infer_style(prompt: str) -> dict:
    text = normalize(prompt)
    return {role: hits(text, keywords) for role, keywords in STYLE_KEYWORDS.items()}


def role_present(role_hits: dict, role: str) -> bool:
    return bool(role_hits.get(role))


def style_present(style_hits: dict, style: str) -> bool:
    return bool(style_hits.get(style))


def evidence_layers(role_hits: dict) -> list[dict]:
    layers = []
    if role_present(role_hits, "engineering_anchor"):
        layers.append(
            {
                "name": "engineering_structure",
                "purpose": "recognizable metal component or CT specimen anchor",
                "editable_strategy": "native PPT/SVG metal silhouette, load arrows, notch/crack overlays",
            }
        )
    if role_present(role_hits, "dic_field"):
        layers.append(
            {
                "name": "dic_field",
                "purpose": "crack-tip strain and speckle evidence",
                "editable_strategy": "native contours, speckles, scale/strain legend, leader arrows",
            }
        )
    if role_present(role_hits, "sem_or_fractography"):
        layers.append(
            {
                "name": "sem_fractography_texture",
                "purpose": "fracture striations or SEM-like local evidence",
                "editable_strategy": "movable raster/imagegen sub-asset plus vector frame and labels",
            }
        )
    if role_present(role_hits, "ct_or_tomography"):
        layers.append(
            {
                "name": "ct_tomography_texture",
                "purpose": "internal crack or tomographic slice evidence",
                "editable_strategy": "movable raster/imagegen sub-asset plus editable scale bar/callouts",
            }
        )
    if role_present(role_hits, "model_reasoning"):
        layers.append(
            {
                "name": "model_reasoning",
                "purpose": "neural network, feature flow, or physics-informed ML reasoning",
                "editable_strategy": "native nodes, connectors, equations, and feature stream arrows",
            }
        )
    if role_present(role_hits, "math_features"):
        layers.append(
            {
                "name": "feature_math_readouts",
                "purpose": "formula strings, feature matrix, curves, uncertainty, or life prediction",
                "editable_strategy": "native text, mini charts, bars, heatmap cells, and curve segments",
            }
        )
    if role_present(role_hits, "crack_damage"):
        layers.append(
            {
                "name": "damage_output",
                "purpose": "fracture outcome, crack path, or damage state",
                "editable_strategy": "native crack polyline, output mini-panel, threshold/remaining-life marks",
            }
        )
    return layers


def imagegen_subasset_prompts(role_hits: dict) -> list[dict]:
    prompts = []
    if role_present(role_hits, "sem_or_fractography"):
        prompts.append(
            {
                "key": "sem_fracture_texture",
                "prompt": (
                    "Original SEM-like metal fatigue fracture texture sub-asset, grayscale striations, "
                    "subtle pits, no text, no labels, no watermark, rectangular crop, vector-friendly contrast."
                ),
                "policy": "movable texture sub-asset only; never use as whole canvas",
            }
        )
    if role_present(role_hits, "ct_or_tomography"):
        prompts.append(
            {
                "key": "micro_ct_crack_texture",
                "prompt": (
                    "Original micro-CT/tomography-style metal crack slice sub-asset, blue-gray density field, "
                    "one internal crack, sparse pores, no text, no labels, no watermark, rectangular crop."
                ),
                "policy": "movable texture sub-asset only; scale bar and labels remain editable vectors",
            }
        )
    return prompts


def composition_contract(prompt: str, role_hits: dict, style_hits: dict) -> dict:
    left_to_right = style_present(style_hits, "left_to_right") or role_present(role_hits, "model_reasoning")
    parallel_bands = style_present(style_hits, "parallel_bands") or role_present(role_hits, "dic_field")
    nature_reference = style_present(style_hits, "nature_reference")
    ppt_self_correction = style_present(style_hits, "ppt_self_correction") or style_present(style_hits, "editable")
    return {
        "background": "clean-white-or-pale",
        "direction": "left-to-right" if left_to_right else "claim-centered",
        "composition_layout": "filled-horizontal-parallel-bands" if parallel_bands else "dominant-anchor-with-evidence-stack",
        "band_segment_coverage": "distributed-across-width" if parallel_bands else "not-required",
        "editability_target": "pptx-svg-layered-editable",
        "raster_policy": "movable-texture-subassets-only",
        "imagegen_scope": "texture-subassets-only",
        "avoid_whole_canvas_bitmap": True,
        "avoid_top_bottom_scatter": True,
        "main_canvas_fullness": True,
        "journal_style_direction": (
            "nature-playbook-broad-claim-evidence-chain" if nature_reference else "top-journal-composite-evidence-chain"
        ),
        "broad_reader_claim": nature_reference,
        "evidence_chain_required": nature_reference or sum(1 for values in role_hits.values() if values) >= 5,
        "ppt_layout_policy": "self-corrected-editable-structure" if ppt_self_correction else "editable-structure-first",
    }


def required_audits(contract: dict) -> list[str]:
    audits = [
        "quality_gate.json",
        "pptx_editability_audit.json",
        "directionality_audit.json",
        "schematic_audit.json",
        "design_confirmation_board.png",
        "design_zoom_inspection_sheet.png",
        "readiness_pending.json",
    ]
    if contract["composition_layout"] == "filled-horizontal-parallel-bands":
        audits.extend(["parallel_band_fullness", "visual_parallel_band_occupancy", "main_canvas_fullness"])
    if contract["direction"] == "left-to-right":
        audits.append("left_to_right_narrative_flow")
    if contract.get("journal_style_direction") == "nature-playbook-broad-claim-evidence-chain":
        audits.append("nature_guided_visual_direction")
    if contract.get("ppt_layout_policy") == "self-corrected-editable-structure":
        audits.append("ppt_layout_self_correction")
    return audits


def warnings_for(prompt: str, role_hits: dict, style_hits: dict) -> list[str]:
    warnings = []
    if not role_present(role_hits, "engineering_anchor"):
        warnings.append("No recognizable metal engineering anchor detected")
    if not (role_present(role_hits, "sem_or_fractography") or role_present(role_hits, "ct_or_tomography")):
        warnings.append("No SEM/CT-style evidence texture detected")
    if not role_present(role_hits, "model_reasoning"):
        warnings.append("No ML/neural-network reasoning layer detected")
    if not style_present(style_hits, "editable"):
        warnings.append("Prompt does not explicitly request PPT/SVG editability; enforce it by skill contract")
    if "background" in normalize(prompt) and not style_present(style_hits, "clean_background"):
        warnings.append("Background request detected; keep background clean and non-decorative")
    return warnings


def plan_from_prompt(prompt: str) -> dict:
    role_hits = infer_roles(prompt)
    style_hits = infer_style(prompt)
    contract = composition_contract(prompt, role_hits, style_hits)
    layers = evidence_layers(role_hits)
    imagegen_prompts = imagegen_subasset_prompts(role_hits)
    warnings = warnings_for(prompt, role_hits, style_hits)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "prompt": prompt,
        "recognized_roles": role_hits,
        "recognized_style": style_hits,
        "composition_contract": contract,
        "evidence_layers": layers,
        "imagegen_subasset_prompts": imagegen_prompts,
        "required_audits": required_audits(contract),
        "summary": {
            "role_count": sum(1 for values in role_hits.values() if values),
            "style_signal_count": sum(1 for values in style_hits.values() if values),
            "layer_count": len(layers),
            "imagegen_subasset_count": len(imagegen_prompts),
            "warning_count": len(warnings),
            "warnings": warnings,
            "ready_for_layered_generator": len(layers) >= 6 and len(imagegen_prompts) >= 1,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", help="Complex figure prompt to analyze")
    parser.add_argument("--prompt-file", type=Path, help="Text file containing a complex figure prompt")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    if args.prompt_file:
        prompt = args.prompt_file.read_text(encoding="utf-8")
    elif args.prompt:
        prompt = args.prompt
    else:
        raise SystemExit("Provide --prompt or --prompt-file")

    report = plan_from_prompt(prompt)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    if report["summary"]["warnings"]:
        print("; ".join(report["summary"]["warnings"]))
    return 0 if report["summary"]["ready_for_layered_generator"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
