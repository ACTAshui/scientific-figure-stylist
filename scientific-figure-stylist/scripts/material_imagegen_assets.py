#!/usr/bin/env python
"""Generate or ingest original metal-material image assets and vectorize them.

The default `auto` provider uses the bundled imagegen CLI when OPENAI_API_KEY is
available. Otherwise it falls back to deterministic procedural metal samples so
the figure workflow remains reproducible and copyright-safe.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


PROMPT_SPECS = [
    {
        "slug": "metal_polycrystal_01",
        "prompt": (
            "Original scientific-educational illustration of a polycrystalline metal "
            "microstructure: irregular grains, subtle grain boundaries, sparse "
            "precipitates, a few diagonal slip bands, clean white margin, no text, "
            "no labels, no watermark, vector-friendly flat colors."
        ),
    },
    {
        "slug": "metal_defect_lattice_02",
        "prompt": (
            "Original scientific-educational illustration of a metal lattice defect "
            "region: ordered atomic rows, a vacancy, one interstitial atom, faint "
            "migration path, restrained gold and steel palette, no text, no labels, "
            "no watermark, vector-friendly flat colors."
        ),
    },
    {
        "slug": "metal_corrosion_interface_03",
        "prompt": (
            "Original scientific-educational illustration of a metal corrosion pit "
            "cross-section with oxide layer and exposed grain boundary, minimal "
            "flat colors, no text, no labels, no watermark, vector-friendly."
        ),
    },
    {
        "slug": "metal_dislocation_pileup_04",
        "prompt": (
            "Original scientific-educational illustration of dislocation pile-up at "
            "a metal grain boundary, clean diagrammatic linework, pale background, "
            "no text, no labels, no watermark, vector-friendly flat colors."
        ),
    },
]


def write_prompt_manifest(outdir: Path, count: int) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "material_imagegen_prompts.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for spec in PROMPT_SPECS[:count]:
            job = {
                "prompt": spec["prompt"],
                "use_case": "scientific-educational",
                "style": "clean publication-style material science illustration",
                "composition": "isolated sample patch with generous margin",
                "constraints": "original image; no copied journal artwork; no text; no labels; no watermark",
                "size": "1024x1024",
                "quality": "medium",
                "out": f"{spec['slug']}.png",
            }
            handle.write(json.dumps(job, ensure_ascii=False) + "\n")
    return path


def default_imagegen_cli() -> Path | None:
    explicit = os.environ.get("IMAGE_GEN")
    if explicit:
        path = Path(explicit)
        return path if path.exists() else None
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    path = codex_home / "skills" / ".system" / "imagegen" / "scripts" / "image_gen.py"
    return path if path.exists() else None


def procedural_polycrystal(path: Path, seed: int, variant: int) -> None:
    rng = np.random.default_rng(seed)
    width, height = 640, 400
    point_count = 28 if variant == 0 else 22
    px = rng.uniform(0, width, point_count)
    py = rng.uniform(0, height, point_count)
    yy, xx = np.indices((height, width))
    distances = (xx[:, :, None] - px) ** 2 + (yy[:, :, None] - py) ** 2
    labels = np.argmin(distances, axis=2)

    base = np.array([205, 183, 136], dtype=np.int16) if variant == 0 else np.array([165, 176, 183], dtype=np.int16)
    jitter = rng.integers(-30, 31, size=(point_count, 3), dtype=np.int16)
    palette = np.clip(base + jitter, 90, 235).astype(np.uint8)
    rgb = palette[labels]

    boundary = np.zeros((height, width), dtype=bool)
    boundary[:, 1:] |= labels[:, 1:] != labels[:, :-1]
    boundary[1:, :] |= labels[1:, :] != labels[:-1, :]
    rgb[boundary] = np.array([87, 80, 68] if variant == 0 else [65, 76, 83], dtype=np.uint8)

    image = Image.fromarray(rgb, "RGB")
    draw = ImageDraw.Draw(image, "RGBA")
    for _ in range(9):
        y = int(rng.uniform(35, height - 35))
        x0 = int(rng.uniform(-80, 90))
        x1 = width + int(rng.uniform(-70, 80))
        color = (72, 103, 138, 130) if variant == 0 else (210, 133, 67, 130)
        draw.line([(x0, y), (x1, y + int(rng.uniform(-65, 65)))], fill=color, width=int(rng.integers(2, 5)))
    for _ in range(42):
        x = int(rng.uniform(20, width - 20))
        y = int(rng.uniform(20, height - 20))
        r = int(rng.integers(3, 8))
        fill = (238, 238, 224, 190) if variant == 0 else (226, 190, 102, 190)
        outline = (98, 91, 72, 180)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=outline, width=1)
    draw.rectangle([0, 0, width - 1, height - 1], outline=(245, 245, 245), width=12)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, dpi=(300, 300))


def run_imagegen_cli(cli: Path, manifest: Path, outdir: Path) -> tuple[bool, str]:
    raw_dir = outdir / "raw_imagegen"
    raw_dir.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        str(cli),
        "generate-batch",
        "--input",
        str(manifest),
        "--out-dir",
        str(raw_dir),
        "--concurrency",
        "2",
        "--force",
    ]
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if result.returncode != 0:
        return False, (result.stderr or result.stdout).strip()
    for spec in PROMPT_SPECS:
        source = raw_dir / f"{spec['slug']}.png"
        target = outdir / source.name
        if source.exists() and not target.exists():
            target.write_bytes(source.read_bytes())
    return True, result.stdout.strip()


def path_data(contour: np.ndarray) -> str:
    points = contour.reshape(-1, 2)
    if len(points) < 3:
        return ""
    first = points[0]
    pieces = [f"M {int(first[0])} {int(first[1])}"]
    pieces.extend(f"L {int(x)} {int(y)}" for x, y in points[1:])
    pieces.append("Z")
    return " ".join(pieces)


def rgb_to_hex(color: np.ndarray | tuple[int, int, int]) -> str:
    r, g, b = [int(v) for v in color]
    return f"#{r:02x}{g:02x}{b:02x}"


def vectorize_png_to_svg(png_path: Path, svg_path: Path, max_colors: int = 10) -> dict:
    image = Image.open(png_path).convert("RGB")
    if max(image.size) > 520:
        scale = 520 / max(image.size)
        image = image.resize((int(image.width * scale), int(image.height * scale)), Image.Resampling.LANCZOS)
    rgb = np.asarray(image)
    quantized = ((rgb // 32) * 32 + 16).astype(np.uint8)
    flat = quantized.reshape(-1, 3)
    colors, counts = np.unique(flat, axis=0, return_counts=True)
    order = np.argsort(counts)[::-1]

    paths: list[str] = []
    for idx in order[:max_colors]:
        color = colors[idx]
        if np.all(color > 232):
            continue
        mask = np.all(quantized == color, axis=2).astype(np.uint8) * 255
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        fill = rgb_to_hex(color)
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 16:
                continue
            epsilon = max(0.8, 0.004 * cv2.arcLength(contour, True))
            approx = cv2.approxPolyDP(contour, epsilon, True)
            data = path_data(approx)
            if data:
                paths.append(f'<path d="{data}" fill="{fill}" stroke="none"/>')

    width, height = image.size
    svg = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<g id="material-vectorized-paths">',
        *paths,
        "</g>",
        "</svg>",
    ]
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text("\n".join(svg) + "\n", encoding="utf-8")
    return {"path_count": len(paths), "width": width, "height": height}


def svg_viewbox(svg_text: str) -> tuple[float, float, float, float]:
    match = re.search(r'viewBox="([^"]+)"', svg_text)
    if match:
        values = [float(value) for value in re.split(r"[\s,]+", match.group(1).strip())]
        if len(values) == 4:
            return values[0], values[1], values[2], values[3]
    width = float(re.search(r'width="([\d.]+)', svg_text).group(1))  # type: ignore[union-attr]
    height = float(re.search(r'height="([\d.]+)', svg_text).group(1))  # type: ignore[union-attr]
    return 0.0, 0.0, width, height


def extract_vector_group(asset_svg: Path) -> str:
    text = asset_svg.read_text(encoding="utf-8")
    match = re.search(r'<g id="material-vectorized-paths"[^>]*>(.*?)</g>', text, re.S)
    if not match:
        raise ValueError(f"No material-vectorized-paths group in {asset_svg}")
    return match.group(1).strip()


def insert_svg_asset(
    target_svg: Path,
    asset_svg: Path,
    insert_id: str = "editable-imagegen-material-sample",
    x_frac: float = 0.61,
    y_frac: float = 0.55,
    width_frac: float = 0.24,
) -> None:
    target_text = target_svg.read_text(encoding="utf-8")
    asset_text = asset_svg.read_text(encoding="utf-8")
    _, _, target_w, target_h = svg_viewbox(target_text)
    _, _, asset_w, _asset_h = svg_viewbox(asset_text)
    inner = extract_vector_group(asset_svg)
    scale = (target_w * width_frac) / max(asset_w, 1.0)
    tx = target_w * x_frac
    ty = target_h * y_frac
    target_text = re.sub(
        rf'\n?<g id="{re.escape(insert_id)}".*?</g>\n?',
        "\n",
        target_text,
        flags=re.S,
    )
    group = (
        f'\n<g id="{insert_id}" transform="translate({tx:.2f} {ty:.2f}) scale({scale:.5f})">'
        f"\n<title>Editable vectorized original material sample</title>\n{inner}\n</g>\n"
    )
    target_svg.write_text(target_text.replace("</svg>", group + "</svg>"), encoding="utf-8")


def generate_material_assets(
    outdir: Path,
    provider: str = "auto",
    count: int = 2,
    imagegen_cli: Path | None = None,
) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    count = max(1, min(count, len(PROMPT_SPECS)))
    manifest = write_prompt_manifest(outdir, count)
    provider_used = "procedural"
    notes: list[str] = []

    if provider in {"auto", "imagegen-cli"}:
        cli = imagegen_cli or default_imagegen_cli()
        if cli and os.environ.get("OPENAI_API_KEY"):
            ok, message = run_imagegen_cli(cli, manifest, outdir)
            if ok:
                provider_used = "imagegen-cli"
                notes.append(message)
            elif provider == "imagegen-cli":
                raise RuntimeError(message)
            else:
                notes.append(f"imagegen-cli failed; used procedural fallback: {message}")
        elif provider == "imagegen-cli":
            raise RuntimeError("imagegen-cli provider requires OPENAI_API_KEY and a valid imagegen CLI path")
        else:
            notes.append("OPENAI_API_KEY or imagegen CLI unavailable; used procedural fallback")

    assets = []
    for index, spec in enumerate(PROMPT_SPECS[:count]):
        png_path = outdir / f"{spec['slug']}.png"
        if not png_path.exists():
            procedural_polycrystal(png_path, seed=2718 + index * 31, variant=index % 2)
        svg_path = outdir / f"{spec['slug']}.svg"
        vector_info = vectorize_png_to_svg(png_path, svg_path)
        assets.append({"slug": spec["slug"], "png": str(png_path), "svg": str(svg_path), **vector_info})

    status = {
        "provider_requested": provider,
        "provider_used": provider_used,
        "manifest": str(manifest),
        "assets": assets,
        "notes": notes,
    }
    (outdir / "material_asset_status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
    return status


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, default=Path("imagegen_material_assets"))
    parser.add_argument("--provider", choices=["auto", "procedural", "imagegen-cli"], default="auto")
    parser.add_argument("--count", type=int, default=2)
    parser.add_argument("--imagegen-cli", type=Path)
    args = parser.parse_args()

    status = generate_material_assets(
        args.outdir,
        provider=args.provider,
        count=args.count,
        imagegen_cli=args.imagegen_cli,
    )
    print(f"Wrote material assets to {args.outdir} using {status['provider_used']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
