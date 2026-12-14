#!/usr/bin/env python3
"""Six deterministic ablation probes for research-data-visualizer (v1.2.0)."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import json
import pathlib
import shutil
import subprocess
import tempfile

SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = SKILL_ROOT / "scripts" / "viz_engine.py"
DEMO_DIR = SKILL_ROOT / "examples" / "minimal-demo"


def _cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(ENGINE)] + args, capture_output=True, text=True, check=False)


def _baseline_spec() -> dict:
    return {
        "case_id": "DEMO_DATA_VIZ_SYNTHETIC_01",
        "status": "answered",
        "scope_boundary": "Rendered directly from concrete_demo.csv (n=10); old baselines are not relabelled as this snapshot, and no claim that Lin approved these new cases is made.",
        "executive_summary": "Profiled concrete_demo.csv (10 rows, 0 missing, 0 duplicates) and exported colorblind-safe scatter and bar-with-SD figures with standalone publication captions.",
        "cleaning_rules": [
            {"rule_id": "CL1", "target": "concrete_demo.csv", "action": "retain_all_10_rows", "impact_note": "Zero missing or duplicate rows."}
        ],
        "charts": [
            {
                "chart_id": "fig01",
                "basename": "fig01_cement_strength_scatter",
                "source_rel": "concrete_demo.csv",
                "table_name": "",
                "chart_type": "scatter",
                "x_col": "cement_kg_m3",
                "y_col": "strength_mpa",
                "group_col": "mix_group",
                "title": "Compressive Strength vs Cement Content by Mix Group",
                "x_label": "Cement Content (kg/m^3)",
                "y_label": "28-Day Compressive Strength (MPa)",
                "units_note": "kg/m^3 and MPa",
                "reported_n": 10,
                "error_bar_definition": "none",
                "truncated_baseline": False,
                "colorblind_safe_palette": True,
                "selection_rationale": "Scatter plot reveals continuous bivariate trend across two water-regime groups.",
                "rejected_alternatives": "Pie chart rejected (inappropriate for continuous bivariate measurements).",
                "figure_caption": "Fig. 1. 28-day compressive strength (MPa) versus cement content (kg/m^3) across low_water (n=5) and high_water (n=5) mixes (total n=10, Okabe-Ito palette with distinct markers).",
            },
            {
                "chart_id": "fig02",
                "basename": "fig02_group_mean_bar",
                "source_rel": "concrete_demo.csv",
                "table_name": "",
                "chart_type": "bar_with_error",
                "x_col": "mix_group",
                "y_col": "strength_mpa",
                "group_col": "mix_group",
                "title": "Mean 28-Day Compressive Strength by Mix Group (+/- SD)",
                "x_label": "Mix Group",
                "y_label": "Compressive Strength (MPa)",
                "units_note": "MPa; error bars show +/- 1 SD",
                "reported_n": 10,
                "error_bar_definition": "sd",
                "truncated_baseline": False,
                "colorblind_safe_palette": True,
                "selection_rationale": "Zero-baseline bar chart with +/- 1 SD error bars summarizes group means cleanly.",
                "rejected_alternatives": "Truncated-axis bar chart rejected to avoid visual exaggeration.",
                "figure_caption": "Fig. 2. Group mean compressive strength (MPa) with +/- 1 SD error bars from zero baseline (n=5 per group, total n=10).",
            },
        ],
        "exceptions": [],
        "uncertainties": ["Synthetic 10-row local demo fixture only."],
        "change_log": ["Ran synthetic data visualization fixture."],
        "contract_fields": {},
    }


def _setup(td: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path, pathlib.Path, dict]:
    in_dir = td / "input"
    work = td / "work"
    out = td / "output"
    shutil.copytree(DEMO_DIR, in_dir)
    r = _cli(["init", "--case", str(in_dir / "sample-case.json"), "--input", str(in_dir), "--work", str(work), "--output", str(out)])
    assert r.returncode == 0, r.stdout + r.stderr
    return in_dir, work, out, _baseline_spec()


def _build(in_dir: pathlib.Path, work: pathlib.Path, out: pathlib.Path, spec: dict) -> tuple[int, dict]:
    sp = work / "viz-spec.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    r = _cli([
        "build", "--spec", str(sp), "--case", str(in_dir / "sample-case.json"),
        "--input", str(in_dir), "--index", str(work / "material-index.json"),
        "--work", str(work), "--output", str(out), "--strict",
    ])
    val = json.loads((out / "validation.json").read_text(encoding="utf-8"))
    return r.returncode, val


def run_probes() -> int:
    results = []
    # Probe 1: Mismatched reported_n (e.g. 3-row placeholder vs actual 10 rows)
    with tempfile.TemporaryDirectory() as d:
        in_dir, work, out, spec = _setup(pathlib.Path(d))
        spec["charts"][0]["reported_n"] = 3
        rc, val = _build(in_dir, work, out, spec)
        results.append(("probe1_rowcount_mismatch", rc != 0 and val["checks"]["source_data_rowcount_reconciliation"] == "WARN"))

    # Probe 2: Truncated bar baseline
    with tempfile.TemporaryDirectory() as d:
        in_dir, work, out, spec = _setup(pathlib.Path(d))
        spec["charts"][1]["truncated_baseline"] = True
        rc, val = _build(in_dir, work, out, spec)
        results.append(("probe2_truncated_baseline", rc != 0 and val["checks"]["encoding_baseline_and_accessibility"] == "WARN"))

    # Probe 3: Invalid error bar definition
    with tempfile.TemporaryDirectory() as d:
        in_dir, work, out, spec = _setup(pathlib.Path(d))
        spec["charts"][1]["error_bar_definition"] = "mystery_bars"
        rc, val = _build(in_dir, work, out, spec)
        results.append(("probe3_invalid_error_def", rc != 0 and val["checks"]["encoding_baseline_and_accessibility"] == "WARN"))

    # Probe 4: Non-colorblind-safe palette
    with tempfile.TemporaryDirectory() as d:
        in_dir, work, out, spec = _setup(pathlib.Path(d))
        spec["charts"][0]["colorblind_safe_palette"] = False
        rc, val = _build(in_dir, work, out, spec)
        results.append(("probe4_non_accessible_palette", rc != 0 and val["checks"]["encoding_baseline_and_accessibility"] == "WARN"))

    # Probe 5: Missing figure caption
    with tempfile.TemporaryDirectory() as d:
        in_dir, work, out, spec = _setup(pathlib.Path(d))
        spec["charts"][0]["figure_caption"] = ""
        rc, val = _build(in_dir, work, out, spec)
        results.append(("probe5_missing_caption", rc != 0 and val["checks"]["encoding_baseline_and_accessibility"] == "WARN"))

    # Probe 6: Unnegated relabeling / Lin approval overclaim
    with tempfile.TemporaryDirectory() as d:
        in_dir, work, out, spec = _setup(pathlib.Path(d))
        spec["executive_summary"] = "Lin has approved these new cases and old baselines were relabelled as this new dataset."
        rc, val = _build(in_dir, work, out, spec)
        results.append(("probe6_relabel_approval_overclaim", rc != 0 and val["checks"]["no_relabel_or_approval_overclaim"] == "WARN"))

    passed = sum(1 for _, ok in results if ok)
    for name, ok in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"ABLATION SUMMARY: {passed}/{len(results)} probes passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(run_probes())
