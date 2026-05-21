# Top-Journal Composite Figure Patterns

Use this reference when a schematic or graphical abstract feels too simple, boxy, or generic. The goal is to extract reusable structure from open-access examples, not to copy any published figure.

## Source Boundary

- Learn only from user-provided figures or open-access figures retrieved through approved services such as PMC OA, PMC Cloud/FTP/OAI/OA Web Service, or Europe PMC.
- Keep the manifest and license metadata with every learned corpus.
- Translate observations into visual grammar, not copied artwork, labels, panel order, or iconography.

## Observed Composite Grammar

From the local open-access learning corpus (`oa_learning_round2`, 62 figures), strong Nature/Science/Cell-style figures commonly use:

- One dominant anchor panel plus 3-8 supporting mini-panels.
- Local density rather than uniform flowchart spacing: inset images, scale bars, arrows, and short labels cluster around the key mechanism.
- For wide introduction graphics, a continuous horizontal evidence corridor often reads stronger than icons scattered above and below the main path; use parallel bands when the canvas otherwise feels sparse.
- A mix of representational evidence and quantitative readouts: microscopy or structure views paired with heatmaps, spectra, bar charts, scatter plots, uncertainty curves, or model diagrams.
- White or pale backgrounds; visual sophistication comes from alignment, panel hierarchy, and restrained accent colors.
- Compact panel letters and direct labels, not a large explanatory title inside the graphic.
- Small multiples when showing evolution, perturbations, or comparisons.

Numeric profile from the same corpus:

- Foreground occupancy: about 0.18-0.45 for the middle 50 percent.
- Edge density: about 0.07-0.11 for the middle 50 percent.
- Text-like components: about 315-782 for the middle 50 percent.
- Dominant colors: white, light gray, black, muted gray, with a few saturated accent colors.

## Translation To Metal-Fatigue Introduction Figures

Upgrade a simple metal-fatigue schematic by requiring these layers:

- Anchor: CT specimen, aircraft lug, rail joint, welded coupon, or other recognizable metal structure.
- Local mechanism: crack-tip DIC field, notch stress concentration, speckles, strain contour rings, and a visible crack path.
- Evidence stack: SEM striations, micro-CT slice, fracture surface, grain/slip-band inset, or tomographic slice stack. These may be separate movable raster/texture sub-assets.
- Experiment traces: cyclic load waveform, crack-length-vs-cycles curve, DIC strain time trace, or Paris-law mini plot.
- Feature layer: feature matrix, latent embedding, SHAP-like bars, or uncertainty feature cloud.
- Model layer: physics-informed ML, graph/network model, equations, and calibrated prediction.
- Output: fatigue life curve with uncertainty band, threshold line, fractured state, or remaining-useful-life marker.
- Composition: when the user asks for a fuller canvas, bind these layers into 4+ filled horizontal parallel bands rather than leaving isolated top and bottom motifs.

## Rejection Tests

Reject a candidate before adding it to the skill if:

- It can be summarized as four large boxes connected by arrows.
- It has fewer than three evidence/readout types.
- It uses a whole-canvas bitmap for labels, curves, arrows, or model elements that should be editable.
- It exports SVG as a raster-only wrapper instead of vector paths and editable text.
- It lacks scale bars or direct labels for microscopy/CT-style insets.
- It has no quantitative mini-plot or uncertainty/readout panel.
- It looks sparse after hiding the background.
- It distributes small motifs above and below the main path while the horizontal evidence region remains empty.
- It declares horizontal bands in metadata, but the rendered PNG bands have little visible content or edge structure.
- Its bands only have left/right islands or border decoration; each horizontal band should have distributed content across most of the strip.
- It looks busy only because the top and bottom margins contain motifs while the center workspace is visually empty.

For metal-fatigue graphical abstracts, enforce these checks with:

```bash
python scripts/audit_graphical_abstract_bundle.py fatigue_intro_outputs --out fatigue_intro_outputs/quality_gate.json
```

The gate should pass only when the bundle includes a layered editable PPTX, editable SVG vector/text structure, multiple evidence/readout types, semantic layers for experiment/model/prediction, visually occupied horizontal evidence bands, a clean visual audit, and clear directionality.
