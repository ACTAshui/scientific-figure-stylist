# Domain Visual Recipes

Use these recipes to choose the right visual construction approach.

## Cell and Biology Mechanisms

- Use a simplified cellular landmark only when location matters: membrane, nucleus, organelle, tissue boundary, or extracellular space.
- Use a small number of object classes: receptor, ligand, signal relay, gene/program, vesicle/output.
- Show direction of information or material movement with arrows.
- Highlight the new finding; keep known background pale.
- Use open assets such as BioIcons or NIH BioArt only when their license is recorded and the icon clarifies the science.

## Molecular and Cell-Scale Crowding

- For mesoscale molecular scenes, consider CellPAINT-style principles: molecular brushes, grouping, locking, and simplified assemblies.
- Use structures from PDB or user data to create original views; do not screenshot database preview images.
- Use cartoon/surface/stick representation deliberately: cartoon for fold, surface for shape, sticks for chemical contacts.

## Materials, Metals, and Crystal Structures

- Use ball-and-stick or polyhedral views when atomic arrangement is the claim.
- Use pymatgen/ASE for CIF/POSCAR parsing and structure manipulation when real structures are required.
- Mark defects with outlines or vacancies; do not encode every atom with a unique color.
- Use arrows for migration, strain, phase change, or reaction pathways.
- Keep unit cell or surface layer boundaries faint unless they are the focus.
- Label vacancies, interfaces, and migration paths from nearby whitespace with leader lines; repeated atoms should remain the texture, not the label background.
- Add mesoscale context when the atomic view alone feels sparse: grain boundaries, precipitates, slip bands, oxide/corrosion layers, crack tips, phase fronts, and surface roughness.
- For generated material samples, keep the raster source, prompt manifest, vectorized SVG, and final figure together. The final SVG should contain editable paths, not an embedded `<image>`.
- Use multiscale layouts for metals: sample/loading geometry -> grain-scale localization -> atomistic defect mechanism.
- For CT specimens and DIC observation, combine the macroscopic specimen geometry with speckle texture, strain-contour bands near the notch/crack tip, and fracture-surface or CT-slice insets. Use DIC fields as evidence, not decoration.
- For cinematic introductions, let crack-tip lines, strain bands, and microstructural feature streams converge into the model; place curves and equations as sparse overlays around the flow.

## Fluids and Fields

- Use streamlines for direction, contours for scalar magnitude, and glyphs sparingly.
- Use PyVista/VTK for real 3D meshes, volumes, streamlines, slices, and isosurfaces.
- For 2D explanatory diagrams, Matplotlib `streamplot` plus contour shading is often enough.
- Always label boundary conditions or geometry when they determine interpretation.
- Keep streamlines readable by reducing density before reducing contrast.
- Use anomaly-only or clipped contour fills when the point is a local wake, shear band, jet, or recirculation region.

## Explanation Flow and Process Figures

- Use four to six major steps at most for a single figure.
- Use arrows only for causal or temporal action.
- Use color to group step families, not to decorate every box.
- Use short labels and make repeated shapes visually consistent.
- Replace meta-instructions with scientific annotations such as confidence, uncertainty, dose, time, or scale axes.
