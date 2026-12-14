# Research Data Visualizer

Version 3.1.0 turns CSV, TSV and SQLite data into reproducible scientific figures. The skill includes starter chart specifications, accessible color checks and figure-level data summaries.

- [Usage and examples](research-data-visualizer/README.md)
- [Skill instructions](research-data-visualizer/SKILL.md)
- [License](research-data-visualizer/LICENSE.txt)

## Verification

The engine can run without SciPy. Install SciPy to reproduce the full precision expected by the confidence interval test.

From the repository root with Python, Matplotlib, Pillow and SciPy installed, run

```sh
cd research-data-visualizer
python -B -m unittest discover -s tests -v
python -B benchmarks/run_ablation.py
```
