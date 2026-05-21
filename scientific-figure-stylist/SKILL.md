---
name: scientific-figure-stylist
description: Use when creating, auditing, redesigning, or learning style patterns for publication-quality scientific figures, journal-style plots, multi-panel figures, graphical abstracts, figure typography, open-access figure analysis, or Nature/Science/Cell-like figure workflows.
---

# Scientific Figure Stylist

## Overview

Create reproducible, publication-style scientific figures and audit existing figures for journal readability, typography, layout, color, and export quality. Learn from licensed open-access examples by extracting style features, not by copying protected artwork.

## Non-Negotiable Guardrails

- Use only user-provided images, locally available manuscript figures, or public open-access figures whose license permits reuse or text/data mining.
- Do not bulk scrape publisher pages outside approved APIs. For PMC content, use PMC OAI/FTP/OA services or Europe PMC APIs and keep license metadata.
- Treat raster text size estimates as approximate unless the source is vector PDF/SVG with real font metadata.
- Generate new figures from the user's data and scientific claim. Do not clone a published figure's unique arrangement, iconography, or artwork.
- Keep outputs reproducible: data, script, figure, and audit report should be saved together.

## Workflow

1. Identify the figure task:
   - Create a data plot, graphical abstract, or multi-panel figure.
   - Create a cinematic introduction image or cover-style graphical abstract.
   - Create a mechanism schematic, structure model, flow/field visual, or explanatory process diagram.
   - Audit an existing PNG/JPG/TIFF/PDF/SVG.
   - Learn style features from open-access examples.
2. Define the target context:
   - Journal or venue, if known.
   - Final width: single column, double column, graphical abstract, slide, or poster.
   - Data type: chart, microscopy, gel/blot, cell schematic, molecular structure, crystal/material lattice, flow field, network, spatial map, omics heatmap, survival curve, or mixed panel.
3. Work vector-first for charts and diagrams:
   - Prefer PDF/SVG for plots and assembled panels.
   - Export PNG/TIFF only for review, raster image panels, or venue-specific requirements.
4. Audit at final size:
   - Resize mentally or physically to the intended print width.
   - Check font size, line weight, legend density, panel balance, color accessibility, and whitespace.
5. Save a reproducible bundle:
   - `code/`, `data/`, `outputs/`, and a short source note.

## Creating Figures

Use Matplotlib/Seaborn for quantitative plots unless the project already uses another plotting stack. Prefer the object-oriented Matplotlib API so layout, axes, legends, and exports are explicit.

Baseline choices:

- Figure widths: 89-90 mm single column, 170-183 mm double column, or target journal value.
- Text: sans-serif, consistent, readable at final size; avoid many font sizes.
- Panel labels: bold, consistent position, outside or top-left of each panel.
- Color: colorblind-aware categorical palettes; avoid red/green-only encodings and rainbow heatmaps unless scientifically justified.
- Layout: one main claim per figure; use direct labels where they reduce legend searching.
- Export: save PDF/SVG plus review PNG. Embed fonts when possible.

When available, consider:

- `SciencePlots` for simple Matplotlib journal styles.
- `cnsplots` for Cell/Nature/Science-inspired life-science defaults after checking its output.
- `plotstyle` or a local equivalent for journal presets and figure validation.
- `pylustrator` only when interactive post-layout is useful and the resulting edits remain code-reproducible.

See `references/github-plotting-notes.md` before installing new plotting packages.

## Creating Schematics and Structure Models

Use `references/schematic-visual-language.md` for conceptual figures before drawing. A strong schematic should show a phenomenon or action, not a decorated list.

Choose the workflow by domain:

- **Cell and biology mechanisms**: simplify to landmarks, actors, action arrows, and one focal claim. Use BioIcons or NIH BioArt only when the asset license is recorded.
- **Molecular/cell-scale scenes**: use PDB/user structure data to create original views; use CellPAINT-like grouping and simplified assemblies for mesoscale scenes.
- **Materials and crystal structures**: use ball-and-stick, lattice, vacancy, surface, or pathway views. Use pymatgen/ASE when real CIF/POSCAR data matters.
- **Fluids and fields**: use streamlines, contours, slices, or isosurfaces. Use Matplotlib for 2D explanatory fields and PyVista/VTK for real 3D meshes.
- **Explanation flow diagrams**: limit to four to six steps, use consistent shapes, and reserve arrows for causal or temporal action.
- **Cinematic graphical abstracts**: use `references/cinematic-graphical-abstracts.md` when the figure should feel like an introduction image: realistic engineering object, micro/SEM/DIC evidence, directional feature streams, model reasoning layer, and output damage or prediction curves. Keep the final figure layered/editable; use imagegen or raster textures only as movable sub-assets, not as the whole canvas.
- **Top-journal composite figures**: when a result feels too simple, read `references/top-journal-composite-patterns.md` and require a dominant anchor plus multiple evidence/readout mini-panels. A metal-fatigue intro figure should include local mechanism, evidence stack, experiment traces, feature layer, model layer, and prediction output rather than a four-step flowchart.
- **User metal-fatigue style contract**: for editable metal-fatigue introduction graphics, read `references/user-style-contract-metal-fatigue.md`. The output must use a clean white/pale field, keep PPT/SVG layers editable, use raster/imagegen only as movable texture sub-assets, organize the main content into filled horizontal parallel evidence bands, and pass `user_style_alignment`, `parallel_band_fullness`, `visual_parallel_band_occupancy` including segment coverage, `main_canvas_fullness`, `left_to_right_narrative_flow`, `pptx_layer_semantics` with named PPTX semantic layers, and `svg_editability` with named SVG semantic layers in the graphical abstract gate.
- **Nature-guided drawing direction**: when the user says the drawing direction can reference `nature-skill`, use the local `nature-portfolio-playbook` as editorial guidance only: make the visual claim readable to a broad audience, support it with a linked evidence chain, and keep AI/image-integrity boundaries explicit. Do not copy a Nature layout or protected figure design. For PPT, apply independent layout judgement and record `ppt_layout_self_correction` / `self-correct-editable-ppt-structure-do-not-copy-nature-layout` in the generated review evidence.

### Metal-Fatigue Visual Grammar

For the user's preferred metal-fatigue introduction style, start from a finished scientific visual narrative rather than a process diagram. The first visual read should be a dominant engineered metal specimen or component, with dense horizontal evidence bands carrying DIC fields, SEM/CT microstructure, crack or damage readouts, experiment traces, feature reasoning, model reasoning, and fatigue-life or damage prediction. The story direction is specimen and evidence -> feature/mechanism interpretation -> model reasoning -> prediction or damage output.

Advanced technology linkage override: if the user says the visual direction does not need to stay metal-specific, keep the editable evidence-chain structure but let the main anchor become a high-tech system, sensor hub, digital-twin core, data fabric, or abstract research device. Prioritize a high-tech directed-link aesthetic: tonal gradients, luminous but restrained link paths, visible connection nodes, clear arrowheads, and left-to-right data/evidence routes. Do not force a metal specimen when the user's success criterion is advanced connection, technology, or intelligent-network visual language.

Use this rejection test before asking for review: if the composition could be described as four boxes with arrows, a generic ML pipeline, decorative icons on a sparse canvas, or a full-slide AI bitmap, it is not skill-quality. Increase scientific density with editable bands, local mechanism evidence, trace/curve readouts, and named PPT/SVG semantic layers instead.

Every deliverable must remain production-editable. PPTX should expose selectable `ppt-layer-*` objects for the scientific roles, SVG should expose `svg-layer-*` groups with editable text/vector paths, and raster/imagegen material is allowed only as movable texture sub-assets with vector companions. A raster can enrich the SEM/CT surface; it cannot become the figure.

In Windows environments, generated `.pptx` output should be directly openable and editable in native PowerPoint. The generator should prioritize `python-pptx`; if unavailable, it should try local dependency install and fall back to COM-driven PPT generation while preserving semantic layer names for immediate manual refinement.

Semantic layer names are metadata, not visible scaffolding. Do not draw large visible layer boxes, placeholder outlines, or layer labels on top of the scientific composition just to satisfy editability. If a PPT looks like disconnected lines, white cards, or selectable scaffolds instead of a coherent figure, regenerate it with the PPT-first V2 workflow.

Metal-fatigue composition brief:

- Dominant metal anchor: start with a specimen, coupon, cracked component, fracture surface, or loading fixture that connects directly to the evidence corridor.
- Horizontal evidence bands: fill the canvas with parallel editable bands for DIC fields, SEM/CT micro evidence, experiment traces, feature streams, model reasoning, and prediction.
- Mechanism and feature reasoning: show the local damage mechanism and the extracted features as scientific evidence, not as decorative arrows.
- Prediction output: end with fatigue-life curves, damage maps, crack-growth output, uncertainty, or a risk/readout panel that visibly follows from the evidence.
- PPT/SVG layer contract: every role above needs selectable `ppt-layer-*` objects and matching `svg-layer-*` groups; texture rasters remain movable sub-assets.
- Do not draw a four-box workflow: revise the composition if it reads as four boxes, a generic ML pipeline, or sparse icon islands.

Metal-fatigue prompt skeleton:

- Claim title: one broad-reader sentence naming the fatigue problem and the promised prediction or mechanism insight.
- Material anchor: specify the metal specimen/component, loading context, crack/fracture cue, and how it visually connects to measurements.
- Evidence bands: list the horizontal bands in order: DIC or macro field, SEM/CT micro evidence, experiment traces, feature/mechanism reasoning, model reasoning, and prediction output.
- Model reasoning: name the feature streams, equations, importance bars, latent/model layer, or other reasoning devices that connect evidence to the output.
- Editable delivery: require PPTX plus SVG with named `ppt-layer-*` and `svg-layer-*` scientific roles; allow raster only as movable SEM/CT/fracture texture sub-assets.
- Negative constraints: no four-box workflow, no generic ML pipeline, no sparse icon islands, no full-canvas bitmap, no raster-only SVG, and no unnamed PPT/SVG groups.

Metal-fatigue accept/revise rubric:

- Accept only if the candidate becomes a reusable style seed: the dominant metal anchor is clear, the horizontal evidence bands are visually filled, the evidence-to-model-to-prediction story reads left to right, and PPT/SVG semantic layers are selectable by scientific role.
- Accept only if the figure is richer than a workflow diagram at first glance: micro evidence, field evidence, traces, features, model reasoning, and prediction output all contribute visible content.
- Request revision if the figure reads as boxes and arrows, a generic ML pipeline, sparse icon islands, a full-canvas bitmap, or a figure whose PPT/SVG cannot be edited by layer role.
- Request revision if the metal fatigue science is generic: missing crack/fracture cue, weak DIC/SEM/CT evidence, no local mechanism, no model reasoning, or no fatigue-life/damage output.
- Any revision notes must name the visual failure, such as weak metal anchor, underfilled bands, broken left-to-right causality, missing prediction, crowded text, or non-editable layers.

Metal-fatigue layer role map:

- `engineering-structure`: specimen/component, loading fixture, crack/fracture cue, and main material anchor.
- `parallel-evidence-bands`: editable horizontal corridors that hold the scientific evidence instead of decorative containers.
- `dic-field`: macro strain/displacement/DIC field, measurement markers, and field-to-specimen callouts.
- `multiscale-evidence-stack`: SEM/CT/microstructure/fracture-surface evidence and its vector/raster texture companions.
- `experiment-traces`: S-N curves, load cycles, crack-growth traces, sensor curves, or fatigue-test readouts.
- `feature-streams`: extracted descriptors, feature arrows, importance bars, formulas, or mechanism-to-model inputs.
- `model-reasoning`: learned/physics model layer, latent space, decision logic, uncertainty, or interpretable model bridge.
- `prediction-output`: fatigue-life prediction, damage map, crack path, risk score, or final output curve.

For each role, create matching `ppt-layer-<role>` PowerPoint objects and `svg-layer-<role>` SVG groups. Missing role names are a layer-contract failure even when the image looks visually complete.

Metal-fatigue revision target map:

- weak metal anchor -> enlarge or replace the specimen/component, add loading/crack/fracture cues, and reconnect DIC/SEM/CT evidence to the anchor.
- underfilled bands -> add evidence content inside each horizontal corridor: field maps, microstructure, traces, feature streams, model reasoning, and prediction readouts across the width.
- broken causality -> redraw the visual path so evidence, mechanism/features, model reasoning, and output flow left to right with visible connectors and no reversed arrows.
- weak technology linkage -> replace vague connectors with high-tech directed links: thicker semantic arrows, visible link nodes, tonal-gradient buses, and unambiguous left-to-right arrowheads.
- missing prediction -> add a terminal fatigue-life curve, damage map, crack-growth path, uncertainty band, or risk/readout panel.
- non-editable layers -> regenerate the candidate with named `ppt-layer-*` objects and `svg-layer-*` groups for every role in the layer role map; do not patch this with a flat raster export.
- flowchart-like composition -> regenerate the candidate around the metal anchor and evidence bands instead of adding more boxes or decorative arrows.

Metal-fatigue human review order:

1. Open review_index.html first so the preview, review board, zoom sheet, decision sheet, PPTX/SVG/PDF links, and audit reports are in one place.
2. Inspect the candidate preview for immediate non-flowchart impression: dominant metal anchor, filled horizontal bands, and a clear evidence-to-prediction story.
3. Check the zoom inspection sheet for local quality: metal anchor, SEM/CT texture, model layer, fatigue-life output, and lower evidence band should remain readable.
4. Read the semantic layer matrix and narrative storyboard to confirm every scientific role has editable PPT/SVG layers and the story is not merely decorative.
5. Use the accept/revise rubric and revision target map to decide whether the candidate can become a reusable style seed or needs targeted regeneration.
6. Reply with the localized decision phrase only after review: `接受当前视觉方向` or `需要修改：<说明具体视觉问题>`.

Metal-fatigue executable workflow summary:

1. Plan with the prompt skeleton and reject generic prompts before drawing.
2. Generate the layered bundle with PPTX, SVG, PDF, PNG, layer manifest, and texture sub-assets.
3. Run the quality gate, directionality audit, PPT/SVG editability checks, and quick validator.
4. Prepare the human review handoff with review index, review board, zoom sheet, semantic layer matrix, narrative storyboard, and design decision sheet.
5. Record accept/revise only after explicit user wording; do not create `design_decision.json` from machine evidence or a continuation prompt.
6. Finalize and apply the style contract only after acceptance, then refresh goal/objective/completion evidence before claiming completion.

Metal-fatigue scope-control rule:

- Skill-authoring mode: when the user asks to write, refine, or protect the skill/style contract itself, keep the work in `SKILL.md`, reference docs, skill-local validator tokens, focused tests, and continuity notes.
- Workflow-generation mode: when the user asks for a new visual candidate, a targeted revision, acceptance finalization, or refreshed stale evidence, then run the generator, review artifacts, audits, finalizer, or guarded style-contract applier as required.
- Do not expand audit plumbing when the task is only skill writing; add or change audit scripts only when a named acceptance boundary, editability invariant, or user-facing decision surface is not already protected.
- Escalate to bundle generation only when the user asks for a new candidate, requests a visual revision, explicitly accepts the current direction, or current verifier evidence is missing/stale.
- A continuation prompt keeps the active goal alive but is not a design decision, not a revision request, and not a reason to create `design_decision.json`.

Metal-fatigue user handoff response pattern:

- Lead with review_index.html as the single review surface when a candidate bundle already exists and machine gates pass.
- Summarize machine status in one sentence: validator status, missing `design_decision.json`, missing post-acceptance finalization, and the current `user_design_confirmation` blocker.
- Ask for exactly one of the two decision replies: `接受当前视觉方向` or `需要修改：<说明具体视觉问题>`.
- Do not keep polishing after machine gates pass unless the user names a visual defect, asks for a new candidate, or asks for more skill-authoring work.
- If the user asks why work is continuing, answer with the current blocker and the exact next decision instead of adding new artifacts.

For richer original materials illustrations, use the material asset pipeline. It writes imagegen prompts, uses the bundled imagegen CLI when available, falls back to deterministic original metal textures when not available, converts PNG assets to editable SVG paths, and embeds the vector group into metal panels:

```bash
python scripts/material_imagegen_assets.py --outdir material_assets --provider auto --count 2
python scripts/make_schematic_demo.py --outdir schematic_demo_outputs --enhanced-materials
```

Use `--asset-provider procedural` for fully offline reproducible demos, or `--asset-provider imagegen-cli` when `OPENAI_API_KEY` is set and live image generation is desired.

For editable metal-fatigue introduction figures that need to open cleanly in PowerPoint and remain directly editable, prefer the PPT-first V2 workflow:

```bash
python scripts/make_editable_fatigue_life_ppt_v2.py --outdir fatigue_life_output_v2
```

For the older full audit bundle, use:

```bash
python scripts/make_layered_fatigue_graphical_abstract.py --topic ct-dic --outdir fatigue_intro_outputs --asset-provider auto --audit-bundle
```

This creates a PPTX-first layered figure, an SVG/PDF/PNG preview bundle, texture sub-assets, vectorized texture companions when available, a layer manifest, a directionality audit, `quality_gate.json`, `pptx_editability_audit.json`, `design_confirmation_board.png`, `design_zoom_inspection_sheet.png`, `design_decision_sheet.png`, `visual_acceptance_revision_matrix.md`, `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `design_review_gate.md/json`, `visual_self_critique.md/json`, `ppt_self_correction_report.md/json`, `objective_completion_matrix.md/json`, `preacceptance_safety_audit.md/json`, `confirmation_handoff_audit.md/json`, `completion_evidence_audit.md/json`, `post_acceptance_dry_run_audit.md/json`, `readiness_pending.json`, `confirmation_packet.md/json`, `review_index.html`, and `review_index_audit.json`. `--asset-provider auto` may use imagegen only for separate movable SEM/CT texture sub-assets; it never generates the whole figure as a bitmap.

Before drawing from a long creative prompt, translate it into an auditable figure plan:

```bash
python scripts/plan_graphical_abstract_from_prompt.py --prompt-file prompt.txt --out fatigue_intro_outputs/prompt_plan.json
```

Use this plan as a comprehension check. It should recognize the metal engineering anchor, DIC/SEM/CT evidence, crack or damage output, ML/model reasoning, formulas/curves/features, left-to-right horizontal-band composition, PPT/SVG editability, and imagegen scope. For left-to-right prompts, `required_audits` must include `left_to_right_narrative_flow`; if the plan is not `ready_for_layered_generator`, revise the prompt or add missing scientific layers before drawing.

To keep prompt intent traceable in the generated bundle, pass the same prompt to the generator:

```bash
python scripts/make_layered_fatigue_graphical_abstract.py --topic ct-dic --outdir fatigue_intro_outputs --asset-provider auto --prompt-file prompt.txt --audit-bundle
```

This writes `prompt_plan.json`, records `prompt_understanding` in `layer_manifest.json`, and makes the quality gate check the prompt plan. If the prompt is too generic or missing core scientific layers, the generator stops before drawing and leaves `prompt_plan.json` for diagnosis.

If the bundle was generated without `--audit-bundle`, run the anti-flowchart graphical abstract gate:

```bash
python scripts/audit_graphical_abstract_bundle.py fatigue_intro_outputs --out fatigue_intro_outputs/quality_gate.json
```

This gate checks composite evidence depth, required semantic layers, filled horizontal evidence-band fullness, visual occupancy inside those bands, segment coverage across each horizontal strip, main canvas fullness/center workspace occupancy, dominant metal-anchor prominence, PPT native shape/connecter density, PPT text layout hygiene, PPTX named semantic layers (`ppt-layer-*`), SVG vector/text/named-layer editability (`svg-layer-*`), texture SVG companion availability, limited raster media, PPTX/SVG layer semantics/text labels/panel letters, PPTX/SVG panel-letter uniqueness, visual-audit score, and directionality. Treat a failed gate as evidence that the figure is still too simple or insufficiently editable for the skill.
The `user_style_alignment`, `parallel_band_fullness`, `visual_parallel_band_occupancy` with `min_segment_coverage >= 0.65`, `main_canvas_fullness`, `left_to_right_narrative_flow`, `metal_anchor_prominence`, `text_layout_hygiene`, `texture_vector_companions`, `pptx_layer_semantics`, and `svg_editability` checks in the same report are mandatory for metal-fatigue figures intended to match the user's preferred style.

Generate a human design-confirmation board from the same bundle:

```bash
python scripts/make_graphical_abstract_review_board.py fatigue_intro_outputs --out fatigue_intro_outputs/design_confirmation_board.png
```

Use this board for visual approval because it places the candidate preview, rendered evidence-band crops, prompt-understanding evidence when available, PPT editability counts, SVG editability counts, and raster-policy evidence in one review image.

Generate a zoom inspection sheet when the visual decision depends on local detail quality:

```bash
python scripts/make_graphical_abstract_zoom_inspection_sheet.py fatigue_intro_outputs --out fatigue_intro_outputs/design_zoom_inspection_sheet.png
```

Use this sheet as the close-read companion to the design board because it crops the metal anchor, SEM texture, micro-CT slice, model layer, fatigue-life output, and lower evidence band into one human-review image. The readiness audit and confirmation packet expect it for metal-fatigue style-seed candidates.

Generate a human acceptance/revision matrix before asking for the design decision:

```bash
python scripts/make_graphical_abstract_acceptance_matrix.py fatigue_intro_outputs --out fatigue_intro_outputs/visual_acceptance_revision_matrix.md
```

Use this matrix as the text companion to the design board and zoom sheet. It summarizes machine evidence, acceptance criteria, human-review risks, revision priorities, accept/revise commands, the canonical `Decision state`, and the current pending gate. It must not create `design_decision.json` or promote the style seed. Its accepted-state sequence must show that the finalizer alone is not goal completion; the guarded style-contract applier must run afterward.

Generate a PPT/SVG semantic layer matrix when the decision depends on editable scientific roles:

```bash
python scripts/make_graphical_abstract_layer_matrix.py fatigue_intro_outputs --out-md fatigue_intro_outputs/semantic_layer_matrix.md --out-json fatigue_intro_outputs/semantic_layer_matrix.json
```

This writes `semantic_layer_matrix.md` and `semantic_layer_matrix.json` without creating `design_decision.json`. Use it as the per-role editability companion to the acceptance matrix: every required scientific role must have both a `ppt-layer-*` PowerPoint layer and a `svg-layer-*` SVG layer, so the user can check layered editability without reading the raw quality gate.

Generate a narrative storyboard when the visual decision depends on advanced left-to-right scientific storytelling:

```bash
python scripts/make_graphical_abstract_narrative_storyboard.py fatigue_intro_outputs --out-md fatigue_intro_outputs/narrative_storyboard.md --out-json fatigue_intro_outputs/narrative_storyboard.json
```

This writes `narrative_storyboard.md` and `narrative_storyboard.json` without creating `design_decision.json`. Use it as the high-level story companion to the semantic layer matrix: it maps material anchor, field evidence, multiscale evidence, experiment traces, feature reasoning, model reasoning, and prediction output to the exact PPT/SVG semantic layers and human review questions.

Generate a structured human visual design-review gate before asking for accept/revise:

```bash
python scripts/make_graphical_abstract_design_review_gate.py fatigue_intro_outputs --out-md fatigue_intro_outputs/design_review_gate.md --out-json fatigue_intro_outputs/design_review_gate.json
```

This writes `design_review_gate.md` and `design_review_gate.json` without creating `design_decision.json`. Use it as the human visual judgement checklist that maps each acceptance criterion to the exact review artifacts and machine evidence: advanced visual narrative, anti-flowchart composition, parallel evidence-band fullness, metal-anchor prominence, left-to-right causality, PPT/SVG semantic-layer editability, texture sub-asset policy, text hygiene, and candidate identity traceability. It should report `machine_gate_passed=true` and `pending_user_gate=["user_design_confirmation"]` before acceptance.
For Nature-referenced metal-fatigue candidates, the gate must also include `Nature-guided drawing direction` with `nature-portfolio-playbook` / `broad-reader-claim-supported-by-evidence-chain` evidence, plus `ppt_layout_self_correction` evidence proving the PPT was self-corrected as editable structure rather than copied from Nature.

Generate a visual self-critique before asking for accept/revise:

```bash
python scripts/make_graphical_abstract_visual_self_critique.py fatigue_intro_outputs --out-md fatigue_intro_outputs/visual_self_critique.md --out-json fatigue_intro_outputs/visual_self_critique.json
```

This writes `visual_self_critique.md` and `visual_self_critique.json` without creating `design_decision.json`. Use it as the self-correction companion to the design review gate: it summarizes broad-claim readability, visual density, Nature-guided evidence chain, PPT self-correction, editable layer integrity, text legibility risk, and the human decision boundary. It should report `review_recommendation=ready_for_user_confirmation`, `hard_failure_count=0`, and `pending_user_gate=["user_design_confirmation"]` before user acceptance.

Generate a PPT self-correction report before asking for accept/revise:

```bash
python scripts/make_graphical_abstract_ppt_self_correction_report.py fatigue_intro_outputs --out-md fatigue_intro_outputs/ppt_self_correction_report.md --out-json fatigue_intro_outputs/ppt_self_correction_report.json
```

This writes `ppt_self_correction_report.md` and `ppt_self_correction_report.json` without creating `design_decision.json`. Use it as the PowerPoint-specific companion to the visual self-critique: it proves the Nature reference was not copied as a layout, records applied PPT corrections, checks native PPT structure, `ppt-layer-*` semantic-layer selectability, editable text hygiene, and movable raster sub-asset scope, and leaves the final PPT visual judgement at `user_design_confirmation`.

Generate an Objective completion matrix before asking for accept/revise:

```bash
python scripts/make_graphical_abstract_objective_completion_matrix.py fatigue_intro_outputs --out-md fatigue_intro_outputs/objective_completion_matrix.md --out-json fatigue_intro_outputs/objective_completion_matrix.json
```

This writes `objective_completion_matrix.md` and `objective_completion_matrix.json` without creating `design_decision.json`. Use it to map the active user objective to concrete evidence: staged executable style rules, Nature-guided drawing direction, advanced visual narrative, metal-fatigue workflow, anti-flowchart composition, PPT self-corrected layout, PPT/SVG layered editability, updated skill docs/scripts, example generation, visual review handoff, directionality audit, quick validation guard, preacceptance boundary preservation (`preacceptance_boundary_preserved`), confirmation handoff synchronization (`confirmation_handoff_synchronized`), post-acceptance closure dry-run evidence (`post_acceptance_closure_dry_run`), user design confirmation, and post-acceptance finalization plus guarded contract application. It should report `decision_state=pending_user_design_confirmation`, `machine_side_requirements_passed=true`, `failed_requirement_count=0`, `completion_blocker=user_design_confirmation`, and pending requirements `user_design_confirmation` plus `post_acceptance_finalization_and_contract_application` before explicit acceptance. After a recorded acceptance, `decision_state=accepted_current_visual_direction`; after a revision request, `decision_state=visual_revision_requested`. It is an Objective completion matrix, not a design decision.

Generate a Completion evidence audit before making any completion claim:

```bash
python scripts/make_graphical_abstract_completion_evidence_audit.py fatigue_intro_outputs --out-md fatigue_intro_outputs/completion_evidence_audit.md --out-json fatigue_intro_outputs/completion_evidence_audit.json
```

This writes `completion_evidence_audit.md` and `completion_evidence_audit.json` without creating `design_decision.json` or `post_acceptance_finalization_report.json`. Use it as the final pre-claim evidence audit: it rechecks current proof files and current-state reports behind the Objective completion matrix, classifies each objective slice as `proved`, `blocked`, or `failed`, and forbids a completion claim while `user_design_confirmation` or post-acceptance finalization plus guarded contract application are still pending. Before explicit acceptance it should report `decision_state=pending_user_design_confirmation`, `goal_achieved=false`, `completion_claim_allowed=false`, `completion_blocker=user_design_confirmation`, `proved_requirement_count=15`, `blocked_requirement_count=2`, `failed_requirement_count=0`, and `not_a_design_decision=true`; accepted/revision states should mirror the Objective completion matrix.

Generate a Post-acceptance dry-run audit while waiting for explicit visual acceptance:

```bash
python scripts/make_graphical_abstract_post_acceptance_dry_run_audit.py fatigue_intro_outputs --out-md fatigue_intro_outputs/post_acceptance_dry_run_audit.md --out-json fatigue_intro_outputs/post_acceptance_dry_run_audit.json
```

This writes `post_acceptance_dry_run_audit.md` and `post_acceptance_dry_run_audit.json` without creating `design_decision.json` or `post_acceptance_finalization_report.json` in the original bundle. It copies the bundle to a temporary workspace, records a temporary acceptance there, runs the post-acceptance finalizer, applies the style contract only to temporary target files, and verifies temporary `goal_completion_audit.json`, `objective_completion_matrix.json`, and `completion_evidence_audit.json` reach `completion_claim_allowed=true`. Treat it as a non-mutating closure proof, not a design decision.

Generate a Pre-acceptance safety audit before asking for accept/revise:

```bash
python scripts/make_graphical_abstract_preacceptance_safety_audit.py fatigue_intro_outputs --out-md fatigue_intro_outputs/preacceptance_safety_audit.md --out-json fatigue_intro_outputs/preacceptance_safety_audit.json
```

This writes `preacceptance_safety_audit.md` and `preacceptance_safety_audit.json` without creating `design_decision.json` or `post_acceptance_finalization_report.json`. Use it to prove the pre-acceptance boundary is intact: the visual self-critique, PPT self-correction report, Objective completion matrix, design review gate, readiness audit, goal audit, and blocked style-contract application report all remain before explicit user acceptance. It should report `policy=preserve-user-confirmation-boundary-before-style-contract-application`, `pending_user_gate=["user_design_confirmation"]`, `completion_blocker=user_design_confirmation`, `decision_record_exists=false`, `post_acceptance_finalization_report_exists=false`, and `not_a_design_decision=true`.

Generate a Confirmation handoff audit before asking for accept/revise:

```bash
python scripts/make_graphical_abstract_confirmation_handoff_audit.py fatigue_intro_outputs --out-md fatigue_intro_outputs/confirmation_handoff_audit.md --out-json fatigue_intro_outputs/confirmation_handoff_audit.json
```

This writes `confirmation_handoff_audit.md` and `confirmation_handoff_audit.json` without creating `design_decision.json` or `post_acceptance_finalization_report.json`. Use it to prove the visual confirmation handoff is synchronized before explicit user acceptance: confirmation packet, decision sheet, review index, acceptance matrix, visual assets, localized Chinese decision aliases, accept/revise commands, companion reports, and the `decision_state_synchronized` check all point to the same pending `user_design_confirmation` gate. It should report `mode=preacceptance-confirmation-handoff-audit`, `pending_user_gate=["user_design_confirmation"]`, `decision_record_exists=false`, `post_acceptance_finalization_report_exists=false`, and `not_a_design_decision=true`.

Generate a local HTML review index when the user needs a single openable entrypoint for visual confirmation:

```bash
python scripts/make_graphical_abstract_review_index.py fatigue_intro_outputs --out fatigue_intro_outputs/review_index.html
```

This writes `review_index.html` without creating `design_decision.json`. Use it as the visual handoff hub: it embeds the candidate preview, design board, zoom sheet, and `design_decision_sheet.png`; links the PPTX/SVG/PDF, `design_decision_sheet.md`, `design_decision_sheet.png`, `visual_acceptance_revision_matrix.md`, `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `visual_self_critique.md/json`, `ppt_self_correction_report.md/json`, `objective_completion_matrix.md/json`, `preacceptance_safety_audit.md/json`, `confirmation_handoff_audit.md/json`, `completion_evidence_audit.md/json`, `confirmation_packet.md`, style seed, promotion plan, goal audit, artifact manifest, runbook, and style-contract application report; surfaces the current `user_design_confirmation` gate; exposes the canonical `Decision state` visibly and as `data-decision-state` (`pending_user_design_confirmation`, `accepted_current_visual_direction`, or `visual_revision_requested`); shows accept/revise/finalize/apply commands; and includes the localized Chinese design-confirmation section defined in the metal-fatigue style contract. It is an index for human review, not a decision record or core hash artifact.

Audit the review index when you need machine evidence that the handoff hub is internally usable:

```bash
python scripts/audit_graphical_abstract_review_index.py fatigue_intro_outputs --out fatigue_intro_outputs/review_index_audit.json
```

This writes `review_index_audit.json`. It checks that the review index exists, shows the pending `user_design_confirmation` gate before acceptance, exposes the canonical `decision_state` through the `canonical_decision_state_visible` check and summary field, keeps `design_decision.json` absent before explicit user action, includes the required visual image tags, loads the four key visual images including `design_decision_sheet.png` with non-empty rendered content, declares the required decision-artifact links, verifies core linked files such as PPTX/SVG/PDF, the acceptance matrix, semantic layer matrix, and design review gate exist, and lists the accept/revise/finalize/apply command tokens.

Capture a browser-rendered review-index snapshot when you need proof that the HTML handoff opens correctly in a real viewport:

```bash
python scripts/make_graphical_abstract_review_index_browser_snapshot.py fatigue_intro_outputs --out-png fatigue_intro_outputs/review_index_browser_snapshot.png --out-json fatigue_intro_outputs/review_index_browser_audit.json
```

This writes `review_index_browser_snapshot.png` and `review_index_browser_audit.json` without creating `design_decision.json`. It uses Chromium through Playwright to open `review_index.html`, wait for the four visual review images to load, capture a full-page screenshot, and verify the title, pending `user_design_confirmation` gate, absent-decision notice, required visual images, required links, nonblank screenshot content, browser-rendered design-decision status, visible canonical `decision_state`, and browser decision-state consistency. The status proof should confirm the `Design decision sheet status` section, visible `data-status-badge` values, the pending-state `READY/WAIT/PENDING/BLOCKED` badge sequence, `summary.decision_state=pending_user_design_confirmation`, `summary.decision_state_visible=true`, `pending_gate_visible=true`, and `decision_absence_visible=true`. After acceptance, any refreshed browser audit must instead show `summary.decision_state=accepted_current_visual_direction`, `accepted_gate_visible=true`, and `decision_presence_visible=true`, so stale pre-acceptance browser evidence cannot survive. After a recorded revision request, refreshed browser evidence must show `summary.decision_state=visual_revision_requested`, `revision_gate_visible=true`, and `decision_presence_visible=true`, and goal/objective/completion evidence must use `visual_revision_requested` as the blocker until a revised candidate is generated. Treat it as an extra visual-review artifact, not a hard completion gate, because some environments may lack browser automation.

Run the skill-local validator before handing off a pending metal-fatigue candidate:

```bash
python scripts/quick_validate.py --skill-path . --bundle fatigue_intro_outputs
```

This skill-local validator checks the skill frontmatter, OpenAI metadata, required workflow scripts, Nature-guided drawing direction, PPT self-correction contract, the PPT self-correction report, the confirmation packet `decision_state`, the Objective completion matrix, the Pre-acceptance safety audit, the Confirmation handoff audit including `decision_state_synchronized`, the Completion evidence audit, the Post-acceptance dry-run audit, the Design decision sheet image, user-facing design decision sheet / acceptance matrix `decision_state` text, review-index `data-decision-state` and `canonical_decision_state_visible` evidence, browser canonical decision-state evidence, explicit `decision_state` summaries, and the pending `user_design_confirmation` guard state. It should report `Skill is valid!` while `decision_state=pending_user_design_confirmation`, `design_decision.json`, and `post_acceptance_finalization_report.json` remain absent before explicit user acceptance.

For the final human approval step, write a compact confirmation packet:

```bash
python scripts/make_graphical_abstract_confirmation_packet.py fatigue_intro_outputs
```

This writes `confirmation_packet.md` and `confirmation_evidence.json` in the bundle. Use it as the handoff artifact for visual/design acceptance: it embeds the preview, design board, and zoom inspection sheet, links the PPTX/SVG, review index, review-index audit, acceptance/revision matrix, semantic layer matrix, narrative storyboard, design review gate, visual self-critique, PPT self-correction report, Objective completion matrix, Pre-acceptance safety audit, Confirmation handoff audit, Completion evidence audit, Post-acceptance dry-run audit, `design_decision_sheet.md`, `design_decision_sheet.png`, and `post_acceptance_finalization_runbook.md`, summarizes quality/readiness evidence, and records a structured `human_review_gate` with acceptance criteria, review-artifact regeneration commands, accept/revise commands, localized Chinese decision prompts, the post-acceptance runbook command, and the finalizer-plus-contract-applier closure sequence. It should expose the same canonical `decision_state` at top level and inside `human_review_gate`: `pending_user_design_confirmation`, `accepted_current_visual_direction`, or `visual_revision_requested`. It should still show `user_design_confirmation` as pending until the user explicitly accepts the visual direction. The localized Chinese design-confirmation section is a user reply aid only; it must state that it will not automatically create `design_decision.json`.

Generate a compact design-decision sheet from the same evidence before asking for the user's final visual decision:

```bash
python scripts/make_graphical_abstract_design_decision_sheet.py fatigue_intro_outputs
```

This writes `design_decision_sheet.md` without creating `design_decision.json`. Use it as the concise accept/revise entrypoint: it embeds the candidate preview, design board, and zoom sheet; points to the acceptance matrix, semantic layer matrix, design review gate, visual self-critique, and Pre-acceptance safety audit; shows the current machine status, canonical `decision_state`, and goal-audit counts; gives the accept/revision commands; includes a review evidence checklist for band coverage, canvas fullness, metal-anchor prominence, narrative flow, PPT/SVG semantic layers, texture companions, text hygiene, and the user-confirmation boundary; lists the non-self-referential artifact manifest hashes; and includes localized Chinese accept/revise prompts for Chinese review handoff. It must keep `design_decision.json` absent until the user explicitly accepts or requests revision.

Render a compact visual design-decision sheet from the same evidence:

```bash
python scripts/make_graphical_abstract_design_decision_sheet_image.py fatigue_intro_outputs
```

This writes `design_decision_sheet.png` without creating `design_decision.json`. Use it as the one-page visual accept/revise companion: it combines the candidate preview, design board, zoom sheet, machine status, Chinese confirmation replies, and evidence checklist into a single image that the review index and handoff audits can load as a first-class visual confirmation artifact.

Generate the explicit post-acceptance runbook when handing off the accepted/revision path:

```bash
python scripts/make_graphical_abstract_post_acceptance_runbook.py fatigue_intro_outputs
```

This writes `post_acceptance_finalization_runbook.md`. It must keep `design_decision.json` absent before user action, show `style_contract_application_report.json` as safely blocked before acceptance, and document the accepted-state sequence: record the decision, run the finalizer, refresh `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `objective_completion_matrix.md/json`, `completion_evidence_audit.md/json`, `review_index.html`, `review_index_audit.json`, and the accepted-state browser audit refresh for `review_index_browser_audit.json` when browser evidence already exists, run `apply_graphical_abstract_style_contract.py`, then rerun/inspect `goal_completion_audit.json` and `completion_evidence_audit.json`. The runbook must state that finalizer alone is not goal completion.

To stage the candidate as executable style rules without pretending it is already accepted, write a style seed candidate:

```bash
python scripts/make_graphical_abstract_style_seed_candidate.py fatigue_intro_outputs
```

This writes `style_seed_candidate.json` with style contract rules, mandatory audits, quality thresholds, observed metrics, prompt understanding, promotion status, and a `promotion_checklist`. Before user acceptance it must stay `pending_user_design_confirmation`, `promotable_to_contract=false`, and `promotion_checklist.blockers=["user_design_confirmation"]`; after an accepted `design_decision.json`, rerun it so the seed becomes promotable and the checklist becomes ready for contract update. The checklist should include the zoom inspection sheet, acceptance/revision matrix, semantic layer matrix, and design review gate as passed review artifacts and list post-acceptance refresh actions for readiness, goal audit, artifact hash manifest, semantic layer matrix, design gate, Objective completion matrix, Completion evidence audit, confirmation packet, design decision sheet, review index, review-index audit, post-acceptance runbook, and guarded style-contract application.

Write a non-applying contract promotion plan from the same bundle:

```bash
python scripts/make_graphical_abstract_contract_promotion_plan.py fatigue_intro_outputs
```

This writes `style_contract_promotion_plan.json` and `style_contract_promotion_plan.md`. Use it to preview the exact accepted-style-seed rules, thresholds, required audits, candidate hashes, target files, and blockers before editing `references/user-style-contract-metal-fatigue.md` or `SKILL.md`. Before acceptance it must report `ready_to_apply=false` with `user_design_confirmation` as the blocker and `candidate_identity_check.status=pending_design_decision`. After acceptance it may report `ready_to_apply=true` only when the style seed is promotable and the current candidate files still match the `design_decision.json` `candidate_identity` hashes; if an accepted artifact changed, it must add `candidate_identity_mismatch` and remain non-applying.

After acceptance and post-acceptance finalization, apply the accepted style seed to managed skill-contract blocks:

```bash
python scripts/apply_graphical_abstract_style_contract.py fatigue_intro_outputs
```

This writes `style_contract_application_report.json`. Before acceptance it must refuse to edit `SKILL.md` or `references/user-style-contract-metal-fatigue.md` and report `blocked_plan_not_ready` with `user_design_confirmation` as the blocker. After acceptance, matching candidate hashes, a ready promotion plan, and accepted finalization, it replaces only the marked accepted-style-seed blocks in the style contract reference and workflow entrypoint, then refreshes `goal_completion_audit.json`, `objective_completion_matrix.md/json`, and `completion_evidence_audit.md/json` so the user-approved visual style becomes executable skill guidance only when the final completion evidence allows it.

Bind the human decision to the exact candidate files by writing a hash manifest:

```bash
python scripts/make_graphical_abstract_artifact_manifest.py fatigue_intro_outputs
```

This writes `artifact_hash_manifest.json` with SHA-256 hashes for the core candidate artifacts, including PNG/PPTX/SVG/PDF, review board, zoom inspection sheet, design decision sheet image, acceptance/revision matrix, prompt plan, layer manifest, quality gate, auxiliary audits, readiness, and style seed. The review index, confirmation packet/evidence, and goal-completion audit are intentionally excluded from the core hash table because they are handoff/verification wrappers around the decision-bound artifacts.

When the user makes the design decision, record it as bundle evidence before closing:

```bash
python scripts/record_graphical_abstract_design_decision.py fatigue_intro_outputs --decision accept_current_visual_direction --reviewer user --notes "Accepted as the reusable metal-fatigue introduction style."
```

Use `--decision request_visual_revision` with notes when the user rejects the candidate; readiness must fail rather than complete in that case.
The recorder also accepts localized Chinese decision aliases from the handoff artifacts; it normalizes them to the canonical persisted decision values above before writing `design_decision.json`, and inline localized revision notes are preserved when no explicit `--notes` value is supplied. The confirmation packet, design-decision sheet, and review index should show localized executable decision commands alongside the canonical commands so the Chinese handoff is actionable without changing the persisted decision schema. The recorder must reject unreplaced localized revision placeholders, so the bracketed localized revision template cannot accidentally become a real revision record without concrete notes.
The accepted decision records `candidate_identity` SHA-256 hashes for the visual-decision artifacts, including PNG/PPTX/SVG/PDF, review board, zoom sheet, design decision sheet image, acceptance/revision matrix, prompt plan, layer manifest, quality gate, PPTX audit, directionality audit, and schematic audit. If any recorded artifact changes after acceptance, the readiness audit, goal-completion audit, and contract promotion plan must reject the stale `design_decision.json` rather than carrying approval forward to a different candidate.

After an accepted decision, run the post-acceptance finalizer instead of manually refreshing artifacts one by one:

```bash
python scripts/finalize_graphical_abstract_after_acceptance.py fatigue_intro_outputs --design-decision fatigue_intro_outputs/design_decision.json
```

The finalizer must not record acceptance by itself. It only runs after `design_decision.json` is already accepted, verifies that the accepted candidate hashes still match, refreshes non-visual evidence (`readiness_pending.json`, `style_seed_candidate.json`, `goal_completion_audit.json`, `artifact_hash_manifest.json`, `style_contract_promotion_plan.json/md`, `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `design_review_gate.md/json`, `confirmation_packet.md/json`, `design_decision_sheet.md`, `review_index.html`, `review_index_audit.json`, existing `review_index_browser_audit.json` via accepted-state browser audit refresh, and `post_acceptance_finalization_runbook.md`), writes `post_acceptance_finalization_report.json`, then refreshes `objective_completion_matrix.md/json` and `completion_evidence_audit.md/json` against that accepted-finalized state. It must not regenerate or edit decision-bound visual artifacts such as the preview, PPTX, SVG, review board, zoom sheet, design decision sheet image, or acceptance/revision matrix after acceptance. Run `apply_graphical_abstract_style_contract.py` after this finalizer when the accepted style seed should be written into the skill contract; until that guarded application report is `applied`, the goal and completion-evidence audits should remain blocked by `style_contract_application` / `post_acceptance_finalization_and_contract_application`.

Before treating a metal-fatigue graphical abstract as complete, run the readiness audit:

```bash
python scripts/audit_graphical_abstract_readiness.py fatigue_intro_outputs --out fatigue_intro_outputs/readiness_pending.json
```

The readiness report must stay pending until the user explicitly accepts the visual direction. It must require `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `design_review_gate.md/json`, `confirmation_handoff_audit.md/json`, `semantic_layer_matrix.json.summary.passed=true`, `narrative_storyboard.json.summary.passed=true`, `design_review_gate.json.summary.machine_gate_passed=true`, `confirmation_handoff_audit.json.summary.passed=true`, and readiness visual_review_handoff_sources when `review_index_audit.json` or `review_index_browser_audit.json` exists. That readiness row must directly recheck review-index pass state, design-decision status visibility, browser-rendered status visibility, and browser decision-state consistency when browser evidence is present; keep machine-ready confirmation checks in the goal/completion audits to avoid self-referential readiness loops. A pending bundle should fail readiness if the handoff audit is missing or failed, even when the only human gate is still `user_design_confirmation`. After recording acceptance, rerun it so `design_decision.json` proves `user_design_confirmation`; `--user-confirmed` remains available only as an explicit manual override.

For a final objective-level closure check, run:

```bash
python scripts/audit_graphical_abstract_goal_completion.py fatigue_intro_outputs --out fatigue_intro_outputs/goal_completion_audit.json
```

This combines artifact presence, quality gate, complex prompt understanding, acceptance/revision matrix, semantic layer matrix, narrative storyboard, design review gate, readiness, confirmation evidence, goal-level visual_review_handoff, user design confirmation, style-seed promotion state, the non-applying contract promotion plan, guarded style-contract application, and the artifact hash manifest. The goal-level visual_review_handoff should directly recheck `confirmation_evidence.json`, `review_index_audit.json`, and `review_index_browser_audit.json` when browser evidence exists, including design-decision status visibility and browser decision-state consistency. It should fail with only `user_design_confirmation` pending before acceptance, fail with `visual_revision_requested` after a recorded revision request, and pass only after `semantic_layer_matrix.json.summary.passed=true`, `narrative_storyboard.json.summary.passed=true`, `design_review_gate.json.summary.machine_gate_passed=true`, the accepted `design_decision.json`, matching candidate-identity hashes, refreshed readiness report, promotable style seed, ready `promotion_checklist`, `style_contract_promotion_plan.json` with `ready_to_apply=true`, `style_contract_application_report.json` with `status=applied`, and `artifact_hash_manifest.json` with complete SHA-256 coverage are present.

When diagnosing PPTX editability specifically, run:

```bash
python scripts/audit_pptx_editability.py fatigue_intro_outputs/ct_dic_fatigue_graphical_abstract.pptx --out fatigue_intro_outputs/pptx_editability_audit.json
```

Run demo generation:

```bash
python scripts/make_schematic_demo.py --outdir schematic_demo_outputs
```

Run schematic audit:

```bash
python scripts/audit_schematic_figure.py schematic_demo_outputs/demo_cell_mechanism.png --out schematic_demo_outputs/cell_audit.json
```

Run directionality audit when schematics use arrows, leader lines, force arrows, flow arrows, or process diagrams:

```bash
python scripts/audit_directionality.py schematic_demo_outputs/schematic_directionality_manifest.json --out schematic_demo_outputs/directionality_audit.json
```

Resolve any warnings before treating a schematic as final. Important arrows should have an explicit semantic role such as `process`, `transport`, `callout`, `force`, `flow_field`, or `scale_transition`.

## Learning From Open Examples

Use this only for style feature extraction and inspiration:

1. Prefer user-supplied PDFs/figures or PMC/Europe PMC open-access records.
2. Record `source`, `article_id`, `doi`, `license`, `figure_id`, and retrieval URL for each analyzed image.
3. Extract features such as dimensions, foreground occupancy, approximate text size, color palette, connected components, panel label candidates, and edge density.
4. Aggregate features into a `style-profile.json`.
5. Translate the profile into plotting defaults and a checklist, not a copied figure.

Run:

```bash
python scripts/collect_oa_figures.py --query "OPEN_ACCESS:Y HAS_FT:Y cancer genomics" --limit 20 --out oa_sample
python scripts/analyze_figure_features.py oa_sample/images --out oa_sample/features.json
```

The collector defaults to metadata-only unless `--download` is provided. When PMC OA package URLs are unavailable during the 2026 distribution transition, the collector falls back to PMC Cloud Service HTTPS objects when a PMCID is available.

## Auditing Existing Figures

Run:

```bash
python scripts/analyze_figure_features.py path/to/figure.png --out audit/features.json --journal nature
```

Then inspect:

- Text estimates: flag likely unreadable labels.
- Foreground occupancy: flag overcrowding or excessive whitespace.
- Palette: flag too many saturated colors or red/green-only contrast.
- Dimensions and DPI: flag figures that will be undersized at final width.
- Edge density: flag likely clutter in dense plots or schematics.

## References

Read these only when needed:

- `references/journal-guidelines.md`: compact journal-facing typography, size, export, and accessibility notes.
- `references/github-plotting-notes.md`: inspected plotting libraries and when to use them.
- `references/schematic-visual-language.md`: hierarchy, flow, labels, color, and visual editing rules for explanatory figures.
- `references/domain-visual-recipes.md`: recipes for biology, molecular, material, fluid, and process schematics.
- `references/cinematic-graphical-abstracts.md`: imagegen-oriented composition patterns for visually rich introduction and cover-style scientific figures.
- `references/top-journal-composite-patterns.md`: open-access corpus-derived composite figure grammar for avoiding simplistic schematics.
- `references/user-style-contract-metal-fatigue.md`: user-specific editable metal-fatigue style contract and rejection rules.
- `references/open-asset-sources.md`: BioIcons, NIH BioArt, draw.io, PDB, and scientific data source guidance.
- `references/figure-feature-schema.md`: JSON schema for extracted features.
- `references/style-profile-example.json`: example aggregate profile.

## Common Mistakes

- Copying a published layout too closely instead of extracting general style principles.
- Scaling a plot after export, which changes apparent font and line size.
- Using a bitmap export for line art when PDF/SVG would remain editable.
- Adding figure titles inside the graphic when the manuscript caption should carry the title.
- Hiding categories in legends when direct labels would make the figure faster to read.
- Using OCR text-size estimates as if they were exact typographic measurements.

<!-- BEGIN ACCEPTED METAL FATIGUE WORKFLOW ENTRY -->
### Accepted Metal-Fatigue Style Seed

This section is a managed workflow entrypoint placeholder for accepted style-seed deployment.
Before acceptance it should describe the pending contract state; after explicit user acceptance and post-acceptance closure, it is overwritten with the active seed and thresholds by `apply_graphical_abstract_style_contract.py`.
Do not edit this section manually unless intentionally updating a fixed historical example.
<!-- END ACCEPTED METAL FATIGUE WORKFLOW ENTRY -->
