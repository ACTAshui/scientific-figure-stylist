# Cinematic Scientific Graphical Abstracts

Use this reference when a user wants a visually rich introductory image, cover-style schematic, or presentation opener rather than a conventional multi-panel figure.

The default deliverable should still be editable. Do not let "cinematic" become a single flattened image unless the user explicitly asks for a bitmap-only concept render.

## Composition Pattern

- Use a continuous left-to-right scientific story instead of separate boxes.
- Start with a recognizable engineering or biological object, then transition into hidden mechanisms, model inference, and predicted outcome.
- Prefer a clean white or very pale field. Use local glow, contour bands, and material highlights for energy; avoid decorative full-page backgrounds unless the user explicitly asks.
- Keep the scientific flow directional with arrows, tapered streamlines, light trails, or bundled curves.
- Build the final as layered objects: engineering structure, observation textures, feature streams, model layer, equations, curves, and output state.
- Use raster/imagegen imagery only for hard-to-edit abstract textures such as SEM roughness, fracture surface, or micro-CT density. Keep each raster texture as a separate movable layer, never as the entire canvas.
- If the result feels sparse, switch from a single flow channel to a composite grammar: one dominant anchor panel, 3-8 local evidence/readout mini-panels, direct labels, scale bars, and at least one quantitative trace. See `top-journal-composite-patterns.md`.

## Metal Fatigue Storyline

Recommended sequence:

1. Engineering structure: aircraft lug, bolted rail joint, welded connector, CT specimen, notch, or fastener hole.
2. Damage observation: crack-tip region, DIC strain field, SEM-like fracture surface, micro-CT slice, grain/slip features.
3. Experiment traces: cyclic load waveform, crack-length evolution, DIC strain time trace, or Paris-law mini plot.
4. Feature transport: tapered gradient lines from stress concentrators and crack tips toward the model.
5. Model reasoning: neural network, latent feature space, feature matrix, SHAP-like bars, uncertainty cloud, or physics-informed model block.
6. Output: fracture path, fatigue life curve, probability band, warning threshold, or remaining useful life.

## Visual Motifs

- Metallic surfaces: brushed steel, anisotropic highlights, bolt holes, fillets, and stress concentration glow.
- DIC fields: speckle pattern plus rainbow/thermal strain contours, overlaid around a notch or crack.
- SEM/CT insets: grayscale rough fracture texture, striations, pores, voids, or tomographic slices.
- Lines: vary thickness and opacity to show importance; lines should converge into model nodes with clear direction.
- Equations: use sparse formula fragments such as `Delta K`, `da/dN`, `Nf`, `sigma_a`, and `epsilon_xx`; treat exact formula typesetting as vector text, not imagegen text.
- Curves: include S-N curve, crack growth curve, load-cycle waveform, and predicted uncertainty band.

## Prompting Rules

- Ask imagegen only for abstract or texture sub-assets when editability matters. Do not ask imagegen for the whole figure unless making a throwaway style reference.
- Explicitly forbid logos, watermarks, copied paper figures, fake journal labels, and paragraph text.
- Request generous negative space for later labels.
- Mention that the result is a visual reference for a later editable SVG redraw when editability matters.
- After generation, inspect for text collisions, ambiguous arrows, and fake unreadable labels before accepting.

## Editability Contract

- PPTX: use native PowerPoint shapes, text boxes, connectors, and editable chart/curve linework for the scientific structure.
- SVG: preserve groups with semantic ids where possible; texture layers may be `<image>` only if they are separate named assets and recorded in the layer manifest.
- Layer manifest: record each layer's role, whether it is editable or movable, and whether it is raster or vector.
- Reject outputs that are just process boxes, generic circles, a single decorative image, or a flattened image with uneditable labels.
- Reject outputs with fewer than three distinct evidence/readout types. A serious metal-fatigue figure should include at least local DIC/crack evidence, one micro/SEM/CT evidence layer, one experiment trace, one feature/model layer, and one predictive output.
