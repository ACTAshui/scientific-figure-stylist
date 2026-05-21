# Open Asset Sources

Use open assets as building blocks, not as a substitute for scientific design.

## BioIcons

Site: https://bioicons.com/

BioIcons hosts science SVG illustrations and lists open licenses including CC0, CC BY-SA, and MIT. Record the icon name, URL, author if present, and license before using an icon in a figure.

Best for:
- cell biology and immunology icons
- lab apparatus
- receptors, viruses, organelles, tissues
- editable SVG workflows in Inkscape, Illustrator, or draw.io

## NIH BioArt Source

Site: https://bioart.niaid.nih.gov/

NIH BioArt Source provides public science and biomedical art visuals. Prefer direct downloads and preserve source records.

Best for:
- cells and organelles
- viruses and bacteria
- anatomy and immune processes
- presentation and explanatory illustrations

## draw.io with BioIcons

draw.io can use BioIcons shape libraries for biology and chemistry diagrams. Use this for editable flowcharts and mechanism diagrams when direct SVG/PDF editing is useful.

## PDB and Structure Data

Use PDB coordinate files or user-provided structure files to create original molecular views in PyMOL, ChimeraX, py3Dmol, NGLView, or Blender. Do not copy database preview renderings.

## Materials and Flow Data

Use user-provided CIF/POSCAR/VTK/CSV fields, Materials Project data with appropriate API terms, or synthetic demonstration data. Record source and license.

## Original Imagegen Material Assets

When a materials panel needs richer visual texture than simple geometry can provide, generate original material sample patches and keep them auditable.

Workflow:
- Write a prompt manifest with the intended material class, visual role, and no-copy/no-text constraints.
- Use the bundled imagegen CLI only when `OPENAI_API_KEY` is set and the user wants live image generation.
- Otherwise use deterministic procedural samples for reproducible demos.
- Vectorize the generated PNG into SVG paths before inserting into a figure.
- Keep the final SVG editable by embedding paths/groups, not a raster `<image>` element.

Good targets:
- polycrystalline metal grain maps
- dislocation pile-ups
- precipitate fields
- corrosion pits and oxide layers
- fracture or crack-tip process zones

## PMC Open Access Article Files

Use PMC/Europe PMC for small, license-recorded style studies. Keep the manifest with DOI, PMCID, license, source URL, and downloaded file paths.

Notes:
- Since the 2026 PMC distribution change, the old OA FTP package URLs can be absent or transitional.
- Prefer the PMC Cloud Service on AWS via HTTPS when files are needed: `https://pmc-oa-opendata.s3.amazonaws.com/`.
- Article files are organized by versioned PMCID prefixes such as `PMC10009402.1/`.
- Download only the minimum figures needed for feature extraction and respect the article license.
