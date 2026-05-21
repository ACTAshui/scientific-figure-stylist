# Figure Feature Schema

`analyze_figure_features.py` emits a JSON object with this shape:

```json
{
  "generated_at": "2026-05-19T00:00:00Z",
  "input": "path-or-directory",
  "journal": "nature",
  "figures": [
    {
      "path": "figure.png",
      "width_px": 1800,
      "height_px": 1200,
      "dpi": [300, 300],
      "aspect_ratio": 1.5,
      "foreground_bbox_px": [30, 25, 1760, 1150],
      "foreground_occupancy": 0.23,
      "estimated_whitespace": 0.77,
      "text_like_component_count": 220,
      "estimated_text_height_px": 18,
      "estimated_text_size_method": "connected-component x-height converted to approximate point size",
      "estimated_text_size_pt": 4.32,
      "edge_density": 0.08,
      "top_colors_hex": ["#ffffff", "#2b6c9f", "#e69f00"],
      "warnings": ["Estimated text may be below 5 pt at recorded DPI"]
    }
  ],
  "summary": {
    "figure_count": 1,
    "median_foreground_occupancy": 0.23,
    "median_estimated_text_size_pt": 4.32,
    "common_colors_hex": ["#ffffff", "#2b6c9f", "#e69f00"]
  }
}
```

## Interpretation

- `foreground_occupancy`: approximate amount of non-background content. Very high values can signal clutter; very low values can signal wasted space.
- `estimated_text_size_pt`: approximate point size inferred from connected-component x-height and DPI metadata. For screenshots and web images, treat as a relative estimate.
- `text_like_component_count`: connected-component heuristic, not OCR.
- `top_colors_hex`: quantized dominant colors, useful for palette review.
- `warnings`: prompts for manual inspection, not final publication decisions.
