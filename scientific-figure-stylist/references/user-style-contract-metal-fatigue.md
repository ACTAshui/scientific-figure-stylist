# User Style Contract For Metal-Fatigue Graphical Abstracts

Use this reference whenever a metal-fatigue introduction figure is intended for PPT editing, thesis slides, manuscript introduction art, or explanatory diagrams.

## Required Contract

Record these fields in `layer_manifest.json` under `user_style_contract`:

- `background`: `clean-white-or-pale`
- `editability_target`: `pptx-svg-layered-editable`
- `raster_policy`: `movable-texture-subassets-only`
- `imagegen_scope`: `texture-subassets-only`
- `ppt_open_edit`: `direct-native-edit`
- `visual_strategy`: `composite-evidence-not-flowchart`
- `composition_layout`: `filled-horizontal-parallel-bands`
- `band_segment_coverage`: `distributed-across-width`
- `material_focus`: `metal-fatigue-first`
- `ppt_native_structure`: `true`
- `avoid_decorative_background`: `true`
- `avoid_whole_canvas_bitmap`: `true`
- `avoid_top_bottom_scatter`: `true`

Record these fields in `layer_manifest.json` under `style_basis` when the user references `nature-skill` or Nature as the drawing direction:

- `nature_reference`: `nature-portfolio-playbook`
- `nature_visual_direction`: `broad-reader-claim-supported-by-evidence-chain`
- `nature_usage_policy`: reference editorial direction and evidence framing only; do not copy protected figure layouts

Record this PowerPoint-specific block in `layer_manifest.json` under `ppt_self_correction`:

- `mode`: `manual-layout-judgment`
- `policy`: `self-correct-editable-ppt-structure-do-not-copy-nature-layout`
- `applied_corrections`: include claim-title shortening, feature/importance spacing, model/prediction alignment, and named PPT texture layers when applicable

## Visual Narrative Grammar

Use this contract to force the figure toward an advanced research-introduction image, not a flowchart:

- Start with one dominant engineered metal anchor: specimen, coupon, cracked component, fracture surface, or loading fixture. It should be the first object a reader sees and must connect visually to the DIC/SEM/CT evidence.
- Build dense horizontal parallel evidence bands across the main canvas. A strong candidate has bands for macro specimen/DIC evidence, SEM or CT micro evidence, experiment traces, feature/mechanism reasoning, model reasoning, and fatigue-life or damage prediction.
- Preserve the causal story left to right: metal specimen and observations -> extracted features or local mechanism -> model reasoning -> predicted life, crack path, damage map, or risk output.
- Make scientific richness come from real evidence roles: field maps, crack fronts, microstructure texture, formulas, feature streams, curves, importance bars, latent/model layer, and prediction readouts. Do not create richness with a decorative background, generic network glow, or unrelated particles.
- Treat PPT/SVG editability as part of the scientific content. Required roles must be selectable as named `ppt-layer-*` PowerPoint objects and named `svg-layer-*` SVG groups; raster textures may sit inside those roles only as movable sub-assets with vector companions.
- Keep semantic layer names in object metadata and manifests. Do not make visible `ppt-layer-*` scaffolding boxes, placeholder cards, or layer labels part of the composition.
- Keep all user-facing review artifacts pending until the user explicitly accepts or requests revision. `design_decision.json` and post-acceptance finalization reports are forbidden during candidate generation.

Advanced technology linkage override: when the user says the figure does not need to remain metal-specific, preserve the editable evidence-chain contract but allow the anchor to become a high-tech system, digital-twin hub, data fabric, sensor network, or abstract research device. The visual priority becomes a high-tech directed-link aesthetic: tonal gradients, visible link nodes, clear arrowheads, luminous but restrained evidence buses, and unambiguous left-to-right data/evidence routes. Do not force a metal specimen if the requested style is advanced connection, technology, or intelligent-network visual language.

Reject the candidate before user review if it is mostly:

- four boxes and arrows;
- a generic ML pipeline with a specimen icon at one end;
- sparse white space with small floating evidence fragments;
- a full-canvas AI bitmap or raster-only SVG;
- top/bottom scattered decorations outside the main evidence corridor;
- unnamed PPT/SVG groups that cannot be edited by scientific role.

Metal-fatigue composition brief:

- Dominant metal anchor: specimen, coupon, cracked component, fracture surface, or loading fixture as the largest material object.
- Horizontal evidence bands: DIC fields, SEM/CT evidence, experiment traces, feature streams, model reasoning, and prediction arranged across parallel editable corridors.
- Mechanism and feature reasoning: connect local damage mechanism, measured signals, extracted features, and model logic in the main visual path.
- Prediction output: fatigue-life curve, crack-growth map, damage-risk output, uncertainty band, or equivalent terminal readout.
- PPT/SVG layer contract: the anchor, bands, evidence textures, feature streams, model reasoning, and prediction must each be editable through named `ppt-layer-*` and `svg-layer-*` structures.
- Do not draw a four-box workflow; regenerate or revise if the figure is mainly boxes, arrows, and generic labels.

Metal-fatigue prompt skeleton:

- Claim title: concise statement of the fatigue-life, crack-growth, or damage-prediction claim.
- Material anchor: metal system, specimen geometry, loading cue, crack/fracture cue, and primary macro field.
- Evidence bands: ordered horizontal bands for DIC or macro response, SEM/CT microstructure, experiment traces, mechanism/features, model reasoning, and prediction output.
- Model reasoning: explicit feature streams, learned/physical model layer, formulas or importance readouts, and the visual bridge into prediction.
- Editable delivery: PPTX and SVG must expose named `ppt-layer-*` and `svg-layer-*` roles; raster/imagegen assets are limited to movable texture sub-assets with vector companions.
- Negative constraints: reject four-box workflows, generic ML pipelines, sparse icon islands, full-canvas bitmaps, raster-only SVG, and unnamed PPT/SVG groups.

Metal-fatigue accept/revise rubric:

- Accept only if the candidate becomes a reusable style seed: dominant metal anchor, filled horizontal evidence bands, left-to-right causality, visible mechanism/features/model reasoning, terminal prediction output, and editable PPT/SVG semantic layers are all present.
- Accept only if the candidate looks like advanced research-introduction art rather than a workflow diagram at thumbnail scale and remains readable in the zoom inspection sheet.
- Request revision if the composition is mostly boxes/arrows, a generic ML pipeline, scattered icons, a full-canvas bitmap, raster-only SVG, or unnamed/nonselectable PPT/SVG groups.
- Request revision if the metal fatigue story is weak: missing crack/fracture cue, missing DIC/SEM/CT evidence, underfilled bands, unclear local mechanism, absent model reasoning, absent fatigue-life/damage prediction, or crowded labels.
- Revision notes must name the visual failure so regeneration can target the exact defect before another acceptance attempt.

Metal-fatigue layer role map:

- `engineering-structure`: dominant metal specimen/component, loading fixture, crack/fracture cue, and anchor callouts.
- `parallel-evidence-bands`: filled horizontal evidence corridors and their separators.
- `dic-field`: DIC, strain, displacement, or macro field evidence tied to the metal anchor.
- `multiscale-evidence-stack`: SEM/CT/microstructure/fracture texture evidence plus vector companions.
- `experiment-traces`: fatigue-test curves, load cycles, crack-growth traces, sensor traces, or S-N readouts.
- `feature-streams`: feature extraction, importance bars, formulas, mechanism descriptors, and model inputs.
- `model-reasoning`: learned/physical model block, latent representation, interpretable reasoning, and uncertainty bridge.
- `prediction-output`: fatigue-life estimate, damage map, crack-growth prediction, risk/readout panel, or terminal curve.

Every role above must have matching `ppt-layer-<role>` objects and `svg-layer-<role>` groups. A visually attractive figure still fails this contract if PowerPoint or SVG users cannot select the scientific roles directly.

Metal-fatigue revision target map:

- weak metal anchor -> enlarge the specimen/component, add crack/fracture or loading cues, and visually connect DIC/SEM/CT evidence back to the anchor.
- underfilled bands -> add real scientific content inside the horizontal corridors instead of blank separators or decorative strips.
- broken causality -> restore the left-to-right chain from observations to mechanism/features to model reasoning to prediction.
- weak technology linkage -> replace vague connectors with high-tech directed links: thicker semantic arrows, visible link nodes, tonal-gradient buses, and unambiguous left-to-right arrowheads.
- missing prediction -> add fatigue-life, damage, crack-growth, uncertainty, or risk output as the terminal readout.
- non-editable layers -> regenerate the candidate with named `ppt-layer-*` and `svg-layer-*` role structures; a flat raster repair is not acceptable.
- visible semantic scaffolds -> regenerate with the PPT-first V2 workflow so semantic names remain selectable metadata while the slide reads as one coherent scientific figure.
- flowchart-like composition -> regenerate the candidate around evidence density and a dominant metal anchor, not more boxes and arrows.

Metal-fatigue human review order:

1. Open review_index.html first and use it as the single handoff surface.
2. Inspect the candidate preview for dominant metal anchor, filled horizontal bands, left-to-right evidence flow, and non-flowchart richness.
3. Check the zoom inspection sheet for local detail quality in the metal anchor, SEM/CT texture, model layer, fatigue-life output, and lower evidence band.
4. Read the semantic layer matrix and narrative storyboard before accepting so PPT/SVG editability and visual narrative are both checked.
5. Use the accept/revise rubric and revision target map to decide whether the candidate becomes a reusable style seed or needs targeted regeneration.
6. Reply with the localized decision phrase: `接受当前视觉方向` or `需要修改：<说明具体视觉问题>`.

Metal-fatigue executable workflow summary:

1. Plan with the prompt skeleton and reject prompts that cannot support the metal anchor, evidence bands, model reasoning, and prediction output.
2. Generate the layered bundle with editable PPTX/SVG, review PNG/PDF, layer manifest, and movable texture sub-assets.
3. Run the quality gate, directionality audit, PPT/SVG editability checks, and skill-local validator.
4. Prepare the human review handoff with `review_index.html`, review board, zoom sheet, semantic layer matrix, narrative storyboard, and design decision sheet.
5. Record accept/revise only after explicit user wording; continuation text is not acceptance.
6. Finalize and apply the style contract only after acceptance, then refresh goal, Objective, and Completion evidence before claiming closure.

Metal-fatigue scope-control rule:

- Skill-authoring mode: when the task is to write, refine, or protect this skill/style contract, keep changes limited to `SKILL.md`, this reference, skill-local validator tokens, focused tests, and continuity notes.
- Workflow-generation mode: when the task is to produce a new candidate, revise the visual direction, record explicit acceptance, or refresh stale proof, use the generator, review bundle, audits, finalizer, and guarded contract applier as needed.
- Do not expand audit plumbing when the task is only skill writing; add audit code only when a named acceptance boundary, editability invariant, or decision surface is not already enforced.
- Escalate to bundle generation only when the user asks for a new candidate, requests a visual revision, explicitly accepts the current visual direction, or current verifier evidence is missing/stale.
- A continuation prompt is not a human design decision and must not create `design_decision.json` or a post-acceptance finalization report.

Metal-fatigue user handoff response pattern:

- Lead with review_index.html as the single review surface once the existing bundle and machine gates are current.
- Summarize machine status in one sentence: skill-local validator result, absent `design_decision.json`, absent post-acceptance finalization, and the `user_design_confirmation` blocker.
- Ask for exactly one of the two decision replies: `接受当前视觉方向` or `需要修改：<说明具体视觉问题>`.
- Do not keep polishing after machine gates pass unless the user names a visual defect, asks for a new candidate, or asks for more skill-authoring work.
- If the user asks why work is continuing, state the blocker and exact decision request instead of adding new artifacts.

## Practical Rules

- Do not use a fancy full-page background to create richness.
- Do not use imagegen for the whole figure when the user needs editable PPT/SVG output.
- When the drawing direction references Nature, translate `nature-portfolio-playbook` into broad-reader claim clarity and an evidence-chain visual story. This is a style-direction source, not permission to copy a Nature graphical layout.
- PPT is not a Nature-template export. Correct its editable geometry yourself: titles, feature panels, labels, semantic layer names, and model/prediction alignment should be checked as PowerPoint objects.
- If imagegen is used, use it only for separate SEM, CT, fracture-surface, or abstract material texture sub-assets.
- Each SEM/CT raster texture sub-asset should have a vectorized SVG companion. The bundle gate must pass `texture_vector_companions`, so missing or too-sparse companion SVGs are rejected.
- Prefer native PowerPoint shapes, connectors, editable text, and editable mini chart linework for the scientific structure.
- On Windows, if dependency installation is constrained, the deliverable `.pptx` should still be generated through COM fallback with semantic `ppt-layer-*` naming so users can open and edit it directly in PowerPoint.
- For a direct editable PPT handoff, run `python scripts/make_editable_fatigue_life_ppt_v2.py --outdir fatigue_life_output_v2`; use the older full audit generator only when the review/audit bundle is required.
- SVG output must contain substantial vector paths and editable text; a raster-only SVG export is not skill-quality.
- Use a filled horizontal evidence corridor: at least four parallel bands spanning most of the canvas width, with SEM/CT/DIC/feature-prediction information embedded inside the bands.
- Preserve a readable left-to-right evidence story from metal specimen and DIC/SEM/CT observations into feature interpretation, ML reasoning, and final fatigue-life/crack-damage prediction. The bundle gate must pass `left_to_right_narrative_flow`, so reversed, missing, or visually disconnected feature/prediction arrows are rejected.
- Keep the engineering metal specimen as a dominant visual anchor, not a small decorative icon. The manifest should record `dominant_metal_anchor`, and the bundle gate must pass `metal_anchor_prominence` on the rendered PNG.
- The PNG preview must show actual visual content inside each band; the gate rejects manifest-only bands with low nonwhite fraction or edge density.
- The horizontal bands must be filled across their width, not only at the left/right edges or above/below the main corridor. The visual gate divides each band into 10 segments and requires `min_segment_coverage >= 0.65`.
- The main canvas must feel occupied without decorative background tricks: the rendered preview should pass `main_canvas_fullness`, including broad content bounds, a non-empty center workspace, and most content located in the middle working region rather than only the top/bottom margins.
- Native PPT text should not be treated as an afterthought. The bundle gate must pass `text_layout_hygiene`, which rejects obvious text-box crowding such as long labels squeezed into too-narrow boxes or severe text overlap.
- Panel letters must be unique and complete in both PPTX and SVG outputs. The PPTX editability audit and the bundle `svg_editability` check should each report exactly one each of `a`, `b`, `c`, `d`, `e`, and `f`; duplicate panel letters are rejected because they undermine journal-style figure polish and layered editability.
- PPTX outputs must expose named semantic layer objects with `ppt-layer-*` shape names for the editable production layers: engineering structure, parallel evidence bands, DIC field, multiscale evidence stack, evidence textures, feature streams, experiment traces, feature interpretation, model reasoning, and prediction. Native shape counts are not enough if PowerPoint users cannot select and edit the figure by scientific role.
- SVG outputs must expose named semantic layer groups with `svg-layer-*` ids for the editable production layers: engineering structure, parallel evidence bands, DIC field, multiscale evidence stack, evidence textures, feature streams, experiment traces, feature interpretation, model reasoning, and prediction. A high path/text count is not enough if the SVG cannot be inspected and edited by scientific role.
- Make the figure feel advanced through multi-scale evidence, local mechanism, experiment traces, feature interpretation, model reasoning, and prediction output.
- Reject sparse process diagrams, top/bottom scattered icon islands, generic network decorations, and four-box workflows.

Run:

```bash
python scripts/plan_graphical_abstract_from_prompt.py --prompt-file prompt.txt --out fatigue_intro_outputs/prompt_plan.json
python scripts/make_layered_fatigue_graphical_abstract.py --topic ct-dic --outdir fatigue_intro_outputs --asset-provider auto --prompt-file prompt.txt --audit-bundle
```

Use `prompt_plan.json` to verify that a complex image prompt has been understood before drawing. It should identify metal anchor, DIC/SEM/CT evidence, crack damage, ML reasoning, formulas/curves/features, horizontal-band composition, editable PPT/SVG delivery, imagegen texture-subasset limits, and `left_to_right_narrative_flow` as a required audit for left-to-right prompts.
When `--prompt-file` is supplied, the generator embeds a `prompt_understanding` summary in `layer_manifest.json`; the quality gate, readiness audit, and design-confirmation board check the same plan and reject weak prompts before they can silently become generic flowcharts.

If auditing an existing bundle, run:

```bash
python scripts/audit_graphical_abstract_bundle.py fatigue_intro_outputs --out fatigue_intro_outputs/quality_gate.json
python scripts/make_graphical_abstract_review_board.py fatigue_intro_outputs --out fatigue_intro_outputs/design_confirmation_board.png
python scripts/make_graphical_abstract_zoom_inspection_sheet.py fatigue_intro_outputs --out fatigue_intro_outputs/design_zoom_inspection_sheet.png
python scripts/make_graphical_abstract_acceptance_matrix.py fatigue_intro_outputs --out fatigue_intro_outputs/visual_acceptance_revision_matrix.md
python scripts/make_graphical_abstract_layer_matrix.py fatigue_intro_outputs --out-md fatigue_intro_outputs/semantic_layer_matrix.md --out-json fatigue_intro_outputs/semantic_layer_matrix.json
python scripts/make_graphical_abstract_narrative_storyboard.py fatigue_intro_outputs --out-md fatigue_intro_outputs/narrative_storyboard.md --out-json fatigue_intro_outputs/narrative_storyboard.json
python scripts/make_graphical_abstract_visual_self_critique.py fatigue_intro_outputs --out-md fatigue_intro_outputs/visual_self_critique.md --out-json fatigue_intro_outputs/visual_self_critique.json
python scripts/make_graphical_abstract_ppt_self_correction_report.py fatigue_intro_outputs --out-md fatigue_intro_outputs/ppt_self_correction_report.md --out-json fatigue_intro_outputs/ppt_self_correction_report.json
python scripts/make_graphical_abstract_objective_completion_matrix.py fatigue_intro_outputs --out-md fatigue_intro_outputs/objective_completion_matrix.md --out-json fatigue_intro_outputs/objective_completion_matrix.json
python scripts/make_graphical_abstract_preacceptance_safety_audit.py fatigue_intro_outputs --out-md fatigue_intro_outputs/preacceptance_safety_audit.md --out-json fatigue_intro_outputs/preacceptance_safety_audit.json
python scripts/make_graphical_abstract_confirmation_handoff_audit.py fatigue_intro_outputs --out-md fatigue_intro_outputs/confirmation_handoff_audit.md --out-json fatigue_intro_outputs/confirmation_handoff_audit.json
python scripts/make_graphical_abstract_completion_evidence_audit.py fatigue_intro_outputs --out-md fatigue_intro_outputs/completion_evidence_audit.md --out-json fatigue_intro_outputs/completion_evidence_audit.json
python scripts/make_graphical_abstract_confirmation_packet.py fatigue_intro_outputs
python scripts/make_graphical_abstract_design_decision_sheet.py fatigue_intro_outputs
python scripts/make_graphical_abstract_review_index.py fatigue_intro_outputs --out fatigue_intro_outputs/review_index.html
python scripts/audit_graphical_abstract_review_index.py fatigue_intro_outputs --out fatigue_intro_outputs/review_index_audit.json
python scripts/make_graphical_abstract_post_acceptance_runbook.py fatigue_intro_outputs
python scripts/make_graphical_abstract_style_seed_candidate.py fatigue_intro_outputs
python scripts/make_graphical_abstract_contract_promotion_plan.py fatigue_intro_outputs
python scripts/audit_graphical_abstract_readiness.py fatigue_intro_outputs --out fatigue_intro_outputs/readiness_pending.json
python scripts/audit_graphical_abstract_goal_completion.py fatigue_intro_outputs --out fatigue_intro_outputs/goal_completion_audit.json
python scripts/make_graphical_abstract_artifact_manifest.py fatigue_intro_outputs
python scripts/apply_graphical_abstract_style_contract.py fatigue_intro_outputs
python scripts/quick_validate.py --skill-path . --bundle fatigue_intro_outputs
```

The `user_style_alignment`, `parallel_band_fullness`, `visual_parallel_band_occupancy` including segment coverage, `main_canvas_fullness`, `left_to_right_narrative_flow`, `metal_anchor_prominence`, `text_layout_hygiene`, `texture_vector_companions`, `pptx_layer_semantics`, and `svg_editability` checks must pass before the result is considered skill-quality.
Use `scripts/quick_validate.py` as the skill-local validator for pending handoffs. It should confirm `Skill is valid!`, the Nature-guided drawing direction, PPT self-correction policy, PPT self-correction report, confirmation packet `decision_state`, Objective completion matrix evidence, Pre-acceptance safety audit evidence, Confirmation handoff audit evidence including `decision_state_synchronized`, Completion evidence audit evidence, Post-acceptance dry-run audit evidence, Design decision sheet image evidence, user-facing design decision sheet / acceptance matrix `decision_state` text, review-index `data-decision-state` plus `canonical_decision_state_visible` evidence, browser canonical decision-state evidence, explicit `decision_state` summaries, `user_design_confirmation` as the only pending user gate, and the intentional absence of `design_decision.json` plus `post_acceptance_finalization_report.json` before explicit acceptance.
Use the design-confirmation board for the final visual approval step; it should show the candidate preview, band crops, PPT editability, PPT semantic-layer evidence, SVG editability, and raster-policy evidence together.
Use `design_zoom_inspection_sheet.png` as the close-read companion to the board; it should crop the metal anchor, SEM texture, micro-CT slice, model layer, fatigue-life output, and lower evidence band so the user can judge whether the candidate is strong enough to become a style seed.
Use `visual_acceptance_revision_matrix.md` as the text companion to the review board and zoom sheet. It should summarize acceptance criteria, machine evidence, human-review risks, revision priorities, accept/revise commands, the canonical `Decision state`, and the pending gate without writing `design_decision.json`. The accepted-state section must show that the finalizer alone is not goal completion and that `apply_graphical_abstract_style_contract.py` runs afterward.
Use `semantic_layer_matrix.md` and `semantic_layer_matrix.json` as the PPT/SVG per-role editability companion. They should be generated by `make_graphical_abstract_layer_matrix.py`, summarize each required scientific role, and require both `ppt-layer-*` and `svg-layer-*` names without writing `design_decision.json`.
Use `narrative_storyboard.md` and `narrative_storyboard.json` as the advanced visual-narrative companion. They should be generated by `make_graphical_abstract_narrative_storyboard.py`, map material anchor, field evidence, multiscale evidence, experiment traces, feature reasoning, model reasoning, and prediction output to editable PPT/SVG semantic layers, and keep `design_decision.json` absent before explicit user action.
Use `visual_self_critique.md` and `visual_self_critique.json` as the pre-acceptance self-correction companion. They should be generated by `make_graphical_abstract_visual_self_critique.py`, summarize broad-claim readability, visual density balance, Nature-guided evidence chain, PPT self-correction, editable layer integrity, text legibility risk, and the human decision boundary, report `review_recommendation=ready_for_user_confirmation` when machine evidence is ready, and keep `design_decision.json` absent.
Use `review_index.html` as the single openable visual handoff hub. It should be generated by `make_graphical_abstract_review_index.py`, embed the candidate preview, design board, zoom sheet, and `design_decision_sheet.png`; link the PPTX/SVG/PDF, `design_decision_sheet.md`, `design_decision_sheet.png`, `visual_acceptance_revision_matrix.md`, `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `visual_self_critique.md/json`, `ppt_self_correction_report.md/json`, `objective_completion_matrix.md/json`, `preacceptance_safety_audit.md/json`, `confirmation_handoff_audit.md/json`, `completion_evidence_audit.md/json`, `post_acceptance_dry_run_audit.md/json`, `confirmation_packet.md`, style seed, promotion plan, goal audit, artifact manifest, runbook, and style-contract application report; show the `user_design_confirmation` gate; expose the canonical `Decision state` visibly and as `data-decision-state` (`pending_user_design_confirmation`, `accepted_current_visual_direction`, or `visual_revision_requested`); list accept/revise/finalize/apply commands; include a `中文设计确认` section with exact reply prompts `接受当前视觉方向` and `需要修改：<说明具体视觉问题>`; and state that `design_decision.json` is intentionally absent before explicit acceptance or revision request.
Use `review_index_audit.json` as the machine check that the HTML handoff hub is internally usable. It should be generated by `audit_graphical_abstract_review_index.py`, confirm the four visual images including `design_decision_sheet.png` load with non-empty content, confirm the review index declares the required links and commands including the semantic layer matrix and design review gate, report `summary.decision_state`, pass `canonical_decision_state_visible`, and keep `design_decision.json` absent before explicit acceptance or revision request.
Use `review_index_browser_snapshot.png` and `review_index_browser_audit.json` as optional real-browser visual review evidence when Playwright/Chromium is available. Generate them with `make_graphical_abstract_review_index_browser_snapshot.py`; the audit should confirm the review index title, pending `user_design_confirmation` gate, absent-decision notice, four loaded visual review images, required links, nonblank screenshot content, browser-rendered design-decision status, visible canonical `decision_state`, and browser decision-state consistency. The status proof should verify the `Design decision sheet status` section, visible `data-status-badge` values, the pending-state `READY/WAIT/PENDING/BLOCKED` badge sequence, `summary.decision_state=pending_user_design_confirmation`, `summary.decision_state_visible=true`, `pending_gate_visible=true`, and `decision_absence_visible=true`; after acceptance, refreshed browser evidence must instead show `summary.decision_state=accepted_current_visual_direction`, `accepted_gate_visible=true`, and `decision_presence_visible=true`; after a revision request, refreshed browser evidence must show `summary.decision_state=visual_revision_requested`, `revision_gate_visible=true`, and `decision_presence_visible=true`. Keep this as a review handoff artifact, not a required completion gate for environments without browser automation.
Use `design_review_gate.md` and `design_review_gate.json` as the structured human visual judgement gate before accept/revise. Generate them with `make_graphical_abstract_design_review_gate.py`; they should map advanced visual narrative, Nature-guided drawing direction, anti-flowchart composition, parallel evidence-band fullness, metal-anchor prominence, left-to-right causality, `ppt_layout_self_correction`, PPT/SVG semantic-layer editability, texture sub-asset policy, text hygiene, and candidate identity traceability to the exact review artifacts and machine evidence. They must report `machine_gate_passed=true` before the bundle is considered machine-ready for human design confirmation, while keeping `pending_user_gate=["user_design_confirmation"]` until explicit acceptance.
Use `confirmation_packet.md` and `confirmation_evidence.json` as the final handoff pair for user review. The packet should link the PNG/PPTX/SVG, `review_index.html`, `review_index_audit.json`, acceptance/revision matrix, semantic layer matrix, narrative storyboard, design review gate, visual self-critique, PPT self-correction report, Objective completion matrix, Pre-acceptance safety audit, Confirmation handoff audit, Completion evidence audit, Post-acceptance dry-run audit, `design_decision_sheet.md`, `design_decision_sheet.png`, and `post_acceptance_finalization_runbook.md`; embed the design board and zoom inspection sheet; show machine readiness for human review; record a structured `human_review_gate` with acceptance criteria, localized decision prompts, review-artifact regeneration commands, accept/revise commands, a `design_decision.json` path, the post-acceptance runbook command, and the finalizer-plus-contract-applier closure sequence. It must expose canonical `decision_state` both at top level and inside `human_review_gate`: `pending_user_design_confirmation`, `accepted_current_visual_direction`, or `visual_revision_requested`. Its `中文设计确认` section must make clear that the prompts are user replies only and will not automatically create `design_decision.json`. Keep `user_design_confirmation` pending until explicit acceptance.
Use `design_decision_sheet.md` as the concise accept/revise entrypoint. It should be generated by `make_graphical_abstract_design_decision_sheet.py`, embed the candidate preview, design board, and zoom sheet; point to the acceptance matrix, semantic layer matrix, design review gate, visual self-critique, and Pre-acceptance safety audit; show machine status, canonical `Decision state`, goal-audit counts, style-seed/contract-promotion status, and accept/revise commands; include a review evidence checklist for band coverage, main-canvas fullness, metal-anchor prominence, narrative flow, PPT/SVG semantic layers, texture companions, text hygiene, and the user-confirmation boundary; include `中文设计确认` prompts `接受当前视觉方向` and `需要修改：<说明具体视觉问题>`; list the 16/16 non-self-referential artifact manifest hashes including `design_decision_sheet.png`; and state that `design_decision.json` is intentionally absent before explicit user acceptance or revision request.
Use `design_decision_sheet.png` as the one-page visual accept/revise companion. It should be generated by `make_graphical_abstract_design_decision_sheet_image.py`, combine the candidate preview, design board, zoom sheet, machine status, Chinese confirmation replies, and evidence checklist, load as a required visual image in `review_index.html`, and keep `design_decision.json` absent before explicit user acceptance or revision request.
Use `post_acceptance_finalization_runbook.md` as the explicit accepted/revision execution checklist. It should be generated by `make_graphical_abstract_post_acceptance_runbook.py`, keep `design_decision.json` absent before user action, show `style_contract_application_report.json` safely blocked before acceptance, and document the accepted sequence: record acceptance, run finalizer, refresh `semantic_layer_matrix.md/json`, `objective_completion_matrix.md/json`, `completion_evidence_audit.md/json`, `review_index.html`, `review_index_audit.json`, and `review_index_browser_audit.json` through accepted-state browser audit refresh when browser evidence already exists, run guarded contract applier, then verify `goal_completion_audit.json` plus `completion_evidence_audit.json`.
Use `style_seed_candidate.json` to stage the executable style rules that would be promoted after acceptance: style contract fields, mandatory audits, quality thresholds, observed metrics, prompt-understanding evidence, and a `promotion_checklist`. The checklist must include `design_zoom_inspection_sheet.png`, `visual_acceptance_revision_matrix.md`, `semantic_layer_matrix.md`, `narrative_storyboard.md`, and `design_review_gate.md` as passed close-read review artifacts, keep `user_design_confirmation` as the only blocker before acceptance, and list post-acceptance refresh actions for readiness, goal completion audit, artifact hash manifest, semantic layer matrix, narrative storyboard, design review gate, confirmation packet, design decision sheet, review index, review-index audit, post-acceptance runbook, and guarded style-contract application. It must remain `pending_user_design_confirmation` and `promotable_to_contract=false` until an accepted `design_decision.json` exists.
Use `style_contract_promotion_plan.json` and `style_contract_promotion_plan.md` to preview the accepted-style-seed contract update before editing this reference or `SKILL.md`. The plan must remain non-applying and report `ready_to_apply=false` until the style seed is accepted; before acceptance its `candidate_identity_check.status` should be `pending_design_decision`. After acceptance it should show the target files, required audits, thresholds, observed metrics, and candidate hashes needed for a deliberate contract update, and it may report `ready_to_apply=true` only when the current files still match the accepted `design_decision.json` hashes.
Use `apply_graphical_abstract_style_contract.py` only after explicit acceptance and post-acceptance finalization. It must refuse pending bundles without editing target files, write `style_contract_application_report.json`, replace only the managed accepted-style-seed blocks in this reference and `SKILL.md` when `style_contract_promotion_plan.json.ready_to_apply=true` and candidate identity still matches, then refresh `goal_completion_audit.json`, `objective_completion_matrix.md/json`, and `completion_evidence_audit.md/json` so a completion claim is tied to current proof.
After the user decides, record the outcome with `record_graphical_abstract_design_decision.py`. The script accepts both canonical English values and localized Chinese decision aliases from the handoff artifacts: `接受当前视觉方向` maps to `accept_current_visual_direction`, and `需要修改：<说明具体视觉问题>` maps to `request_visual_revision` with inline notes preserved when `--notes` is omitted. The confirmation packet, design-decision sheet, and review index must show localized executable decision commands next to the canonical commands, while the `design_decision.json` record must always use the canonical persisted decision value. The recorder must reject unreplaced localized revision placeholders, so the literal template `需要修改：<说明具体视觉问题>` cannot accidentally become a real revision record. Accepted decisions write `accepted=true` plus `candidate_identity` SHA-256 hashes for the exact visual-decision artifacts, including `design_decision_sheet.png`; revision requests write `accepted=false` and must keep completion blocked with the revision notes. The readiness audit, goal-completion audit, and contract promotion plan must reject an accepted `design_decision.json` if any recorded candidate artifact changed after the decision.
After an accepted decision, use `finalize_graphical_abstract_after_acceptance.py` for the post-acceptance refresh chain. It must verify the accepted `candidate_identity` hashes before writing anything, refresh only non-visual evidence files including `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `design_review_gate.md/json`, `design_decision_sheet.md`, `review_index.html`, `review_index_audit.json`, existing `review_index_browser_audit.json` through accepted-state browser audit refresh, and `post_acceptance_finalization_runbook.md`, write `post_acceptance_finalization_report.json`, refresh `objective_completion_matrix.md/json` plus `completion_evidence_audit.md/json` against that finalization report, and leave decision-bound artifacts such as preview/PPTX/SVG, design board, zoom sheet, `design_decision_sheet.png`, and acceptance/revision matrix unchanged. The finalizer alone should leave goal completion blocked by `style_contract_application` and completion evidence blocked by `post_acceptance_finalization_and_contract_application`; run `apply_graphical_abstract_style_contract.py` afterward to apply the accepted style seed.
The readiness audit should require `semantic_layer_matrix.md/json`, `narrative_storyboard.md/json`, `design_review_gate.md/json`, `confirmation_handoff_audit.md/json`, `semantic_layer_matrix.json.summary.passed=true`, `narrative_storyboard.json.summary.passed=true`, `design_review_gate.json.summary.machine_gate_passed=true`, and `confirmation_handoff_audit.json.summary.passed=true`, then report only `user_design_confirmation` as pending before the final user approval. Missing or failed handoff audits are machine-side failures, not acceptable substitutes for the pending user gate.
Use `readiness_pending.json` as the pre-confirmation machine-readiness gate. When `review_index_audit.json` or `review_index_browser_audit.json` exists, it should include readiness visual_review_handoff_sources that directly rechecks review-index pass state, design-decision status visibility, browser-rendered status visibility, and browser decision-state consistency when browser evidence is present. Machine-ready confirmation should remain in goal/completion audits so readiness does not depend on a confirmation packet that itself reads readiness.

Use `goal_completion_audit.json` as the final objective-level closure report. It should include a goal-level visual_review_handoff that directly rechecks `confirmation_evidence.json`, `review_index_audit.json`, and `review_index_browser_audit.json` when browser evidence exists, including design-decision status visibility and browser decision-state consistency. It should pass only after artifact checks, quality gate, complex prompt understanding, confirmation packet, `semantic_layer_matrix.json.summary.passed=true`, `narrative_storyboard.json.summary.passed=true`, `design_review_gate.json.summary.machine_gate_passed=true`, accepted design decision, matching candidate-identity hashes, refreshed readiness, promotable style seed, ready `promotion_checklist`, `style_contract_promotion_plan.json` with `ready_to_apply=true`, `style_contract_application_report.json` with `status=applied`, and complete SHA-256 coverage in `artifact_hash_manifest.json` all pass. If the recorded decision is `request_visual_revision`, Objective and Completion evidence should surface `visual_revision_requested` with the revision notes and require regeneration of a revised candidate before any completion claim.
Use `artifact_hash_manifest.json` to bind a human decision to the exact candidate files. It should hash core artifacts such as PNG/PPTX/SVG/PDF, review board, zoom inspection sheet, `design_decision_sheet.png`, acceptance/revision matrix, prompt plan, layer manifest, quality gate, auxiliary audits, readiness, and style seed. Do not hash `review_index.html`, the confirmation packet/evidence, or goal-completion audit in the core table because those files are handoff/verification wrappers around the decision-bound artifacts.
Use `ppt_self_correction_report.md` and `ppt_self_correction_report.json` as the PowerPoint-specific self-correction proof. They should be generated by `make_graphical_abstract_ppt_self_correction_report.py`, prove the Nature reference was used only as broad-reader/evidence-chain guidance, record the applied PPT corrections, check native PPT structure, `ppt-layer-*` semantic-layer selectability, editable text hygiene, and movable raster sub-asset scope, and keep `design_decision.json` absent before explicit user acceptance. The review index and confirmation packet should link `ppt_self_correction_report.md/json` next to the visual self-critique.
Use `objective_completion_matrix.md` and `objective_completion_matrix.json` as the Objective completion matrix for the active goal. They should be generated by `make_graphical_abstract_objective_completion_matrix.py`, map staged executable style rules, Nature-guided drawing direction, advanced visual narrative, metal-fatigue workflow, anti-flowchart composition, PPT self-corrected layout, PPT/SVG layered editability, skill docs/scripts, example generation, visual review, directionality audit, validation guard, preacceptance boundary preservation (`preacceptance_boundary_preserved`), confirmation handoff synchronization (`confirmation_handoff_synchronized`), post-acceptance closure dry-run evidence (`post_acceptance_closure_dry_run`), user design confirmation, and post-acceptance finalization plus contract application to concrete evidence. Before acceptance they should report `decision_state=pending_user_design_confirmation`, `machine_side_requirements_passed=true`, `failed_requirement_count=0`, pending `user_design_confirmation` plus `post_acceptance_finalization_and_contract_application`, and keep `design_decision.json` absent. After acceptance they should report `decision_state=accepted_current_visual_direction`; after a revision request they should report `decision_state=visual_revision_requested` and block on revised-candidate regeneration. This is not a design decision. The review index and confirmation packet should link `objective_completion_matrix.md/json` next to the visual self-critique and goal audit.
Use `preacceptance_safety_audit.md` and `preacceptance_safety_audit.json` as the Pre-acceptance safety audit. They should be generated by `make_graphical_abstract_preacceptance_safety_audit.py`, prove required pre-acceptance reports exist, prove forbidden acceptance artifacts remain absent, check gate consistency across readiness, goal, Objective, design-review, visual self-critique, and PPT self-correction reports, verify `style_contract_application_report.json.status=blocked_plan_not_ready`, and keep `design_decision.json` plus `post_acceptance_finalization_report.json` absent before explicit user acceptance. This is not a design decision; it preserves the `user_design_confirmation` boundary.
Use `confirmation_handoff_audit.md` and `confirmation_handoff_audit.json` as the Confirmation handoff audit. They should be generated by `make_graphical_abstract_confirmation_handoff_audit.py`, prove the confirmation packet, design decision sheet, review index, acceptance matrix, visual assets, localized Chinese decision aliases, accept/revise commands, companion reports, and `decision_state_synchronized` evidence are synchronized around the same pending `user_design_confirmation` gate, while keeping `design_decision.json` plus `post_acceptance_finalization_report.json` absent before explicit acceptance. This is not a design decision; it checks that the user-facing confirmation surface is coherent.
Use `completion_evidence_audit.md` and `completion_evidence_audit.json` as the Completion evidence audit before any completion claim. They should be generated by `make_graphical_abstract_completion_evidence_audit.py`, recheck current proof files and current-state reports behind the Objective completion matrix, classify every objective slice as proved, blocked, or failed, and refuse completion while `user_design_confirmation` or post-acceptance finalization plus guarded contract application are pending. Before acceptance it should report `decision_state=pending_user_design_confirmation`, `goal_achieved=false`, `completion_claim_allowed=false`, `completion_blocker=user_design_confirmation`, `proved_requirement_count=15`, `blocked_requirement_count=2`, `failed_requirement_count=0`, and `not_a_design_decision=true`. After accepted finalization but before contract application it should report `decision_state=accepted_current_visual_direction` and `completion_blocker=post_acceptance_finalization_and_contract_application`; after a revision request it should report `decision_state=visual_revision_requested`; after guarded contract application and a ready goal audit it may report `completion_claim_allowed=true`. This is not a design decision and must not create `design_decision.json`.

Use `post_acceptance_dry_run_audit.md` and `post_acceptance_dry_run_audit.json` as the Post-acceptance dry-run audit before user acceptance. They should be generated by `make_graphical_abstract_post_acceptance_dry_run_audit.py`, copy the bundle to a temporary workspace, record a temporary acceptance only in that copy, run the post-acceptance finalizer, apply the style contract only to temporary target files, and verify the temporary goal/objective/completion-evidence reports reach `completion_claim_allowed=true`. The original bundle must remain blocked by `user_design_confirmation` with no `design_decision.json` or `post_acceptance_finalization_report.json`. This is not a design decision and must not apply contract edits to the real skill files.
For native PowerPoint editability, either inspect `pptx_layer_semantics` in the bundle gate or run:

```bash
python scripts/audit_pptx_editability.py fatigue_intro_outputs/ct_dic_fatigue_graphical_abstract.pptx --out fatigue_intro_outputs/pptx_editability_audit.json
```

This rejects full-slide raster images and checks native shapes, connectors, panel letters, required scientific text labels, and `ppt-layer-*` semantic layer names. The `--audit-bundle` generation path writes this standalone report automatically.

<!-- BEGIN ACCEPTED METAL FATIGUE STYLE SEED -->
## Accepted Metal-Fatigue Style Seed

This managed section stores the currently accepted seed reference for this user contract.
It is intentionally minimal before user acceptance and is replaced by
`apply_graphical_abstract_style_contract.py` after the full acceptance and
post-acceptance finalization path is complete.
<!-- END ACCEPTED METAL FATIGUE STYLE SEED -->
