# GitHub Plotting Notes

Use controlled local reproducibility first. Do not install a new plotting package just because it promises "Nature style"; inspect whether it improves the requested figure.

## SciencePlots

Repository: https://github.com/garrettj403/SciencePlots

Best for Matplotlib projects that need quick scientific style sheets. It includes `science` and `nature` styles and color cycles. Recent versions require `import scienceplots` before `plt.style.use(...)`.

Use when:
- The user already uses Matplotlib.
- A light style layer is enough.
- LaTeX availability is known, or `no-latex` is acceptable.

Avoid relying on it alone for multi-panel assembly, image panels, or journal compliance checks.

## cnsplots

Repository: https://github.com/faridrashidi/cnsplots

Designed for publication-ready figures inspired by Cell, Nature, and Science. It wraps common statistical plots and includes journal-inspired palettes and SVG/PDF export helpers.

Use when:
- The task is life-science/statistical plotting.
- The output can be verified visually and numerically.
- Its dependency footprint is acceptable.

Treat as inspiration and validate results; journal names in palettes do not equal official compliance.

## plotstyle

Project: https://pypi.org/project/plotstyle/

Provides journal presets, CLI-style checks, and export snippets. Useful as a model for local validation scripts.

Use when:
- The task needs preset comparison or a pass/fail checklist.
- The project benefits from a command-line validation workflow.

## pylustrator

Docs: https://pylustrator.readthedocs.io/

Useful for interactive Matplotlib figure polishing while saving edits back as Python code.

Use when:
- Fine panel layout is hard to script directly.
- The result must remain reproducible.

Avoid when:
- A deterministic script can make the figure cleanly.
- Interactive edits would become undocumented.

## Preferred local pattern

1. Write a plain Matplotlib script with explicit figure size.
2. Add a compact local style function or style file.
3. Export PDF/SVG/PNG.
4. Run `analyze_figure_features.py` and inspect the generated report.
5. Iterate on labels, line widths, palette, and spacing.
