# Research Data Visualizer (`research-data-visualizer`)

Python 3.9+ scientific data visualization engine (stdlib core with read-only SQLite + Matplotlib/Pillow publication export; SciPy optional via exact t-table & Cornish-Fisher fallback). Profiles CSV/TSV/SQLite tables, auto-generates 3-4 ready-to-run starter chart specs, enforces zero baselines and exact `N` provenance, softly degrades edge cases (`n=1`, repeated-`x`, constant columns) without crashing, and exports editable `.svg`, vector `.pdf`, 300-DPI `.png`, balanced `figure_composite.png`, 4-way grayscale/colorblind `accessibility_audit.png`, 1-to-1 `figure_data_summary.csv`, standalone captions, and `plot_repro.py`.

## Verification

```bash
python3 -B -m unittest discover -s tests -v
python3 -B benchmarks/run_ablation.py
```

## Key Capabilities (v3.1.0)
- Smart `init` role inference (ID-column exclusion, grouping/repeated-`x`/high-dim 13+ feature detection, strongest correlated pair discovery) generating 3-4 immediately runnable starter chart specs.
- Edge-case soft degradation: repeated `x` without `replicates` auto-aggregates via `mean +/- 95% CI` with warning; `n=1` singleton bars/violins and constant columns render cleanly with explicit warnings instead of raising uncaught exceptions.
- Publication visual polish: WCAG auto-contrast cell text & aligned colorbar on up to 18x18 `cividis` correlation heatmaps, adaptive-headroom Kruskal-Wallis + Holm significance brackets, smart corner placement for regression annotations/legends, balanced multi-panel `figure_composite.png`, and 4-way grayscale/deuteranopia/protanopia audit sheet.
- Full workflow parameters and CLI instructions are documented in [SKILL.md](./SKILL.md) and [references/domain-rules.md](./references/domain-rules.md).
