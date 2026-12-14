#!/usr/bin/env python3
"""v2.0 tests for research-data-visualizer: SciPy-free t-critical CI95 fallback, boxplot show_points &
group_order, scatter OLS trendline, and non-blocking convergence."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SKILL_DIR = Path(__file__).resolve().parent.parent
ENGINE = SKILL_DIR / "scripts" / "viz_engine.py"
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import viz_engine as ve


class TestVizV2(unittest.TestCase):
    def test_t_crit_95_accuracy(self):
        self.assertAlmostEqual(ve._t_crit_95(5), 2.57058, places=3)
        self.assertAlmostEqual(ve._t_crit_95(100), 1.984, places=2)

    def test_box_show_points_and_scatter_trendline(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            inp, work, out = root / "in", root / "work", root / "out"
            inp.mkdir()
            rows = ["grp,x,y"]
            for i in range(1, 7):
                rows.append(f"B,{i},{2.0*i + 1.0}")
                rows.append(f"A,{i},{1.5*i + 0.5}")
            (inp / "data.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
            (inp / "case.json").write_text(json.dumps({"case_id": "VIZ_V2"}), encoding="utf-8")
            r1 = subprocess.run([sys.executable, "-B", str(ENGINE), "init", "--case", str(inp / "case.json"), "--input", str(inp), "--work", str(work), "--output", str(out)], capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            spec = {
                "case_id": "VIZ_V2",
                "cleaning_rules": ["Retained all 12 complete observations; no imputation."],
                "charts": [
                    {
                        "chart_id": "c1", "basename": "box_pts", "chart_type": "box",
                        "source_rel": "data.csv", "x_col": "grp", "y_col": "y", "reported_n": 12,
                        "group_order": ["A", "B"], "show_points": True, "error_bar_definition": "iqr",
                        "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "Group Distribution (n=12)", "x_label": "Group", "y_label": "Response (mV)",
                        "figure_caption": "Boxplot with individual observations (n=12).",
                    },
                    {
                        "chart_id": "c2", "basename": "scatter_ols", "chart_type": "scatter",
                        "source_rel": "data.csv", "x_col": "x", "y_col": "y", "group_col": "grp", "reported_n": 12,
                        "show_trendline": True, "error_bar_definition": "none",
                        "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "Linear Relationship (n=12)", "x_label": "Dose (mg)", "y_label": "Response (mV)",
                        "figure_caption": "Scatter with per-group OLS trendlines (n=12).",
                    },
                ],
            }
            sp = work / "spec.json"
            sp.write_text(json.dumps(spec, indent=2), encoding="utf-8")
            r2 = subprocess.run([sys.executable, "-B", str(ENGINE), "build", "--spec", str(sp), "--case", str(inp / "case.json"), "--input", str(inp), "--index", str(work / "material-index.json"), "--work", str(work), "--output", str(out), "--strict"], capture_output=True, text=True)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertTrue((out / "box_pts.svg").is_file())
            self.assertTrue((out / "scatter_ols.png").is_file())
            aud = json.loads((out / "data-provenance-audit.json").read_text(encoding="utf-8"))
            self.assertTrue(any("trendlines" in c.get("export_result", {}) for c in aud.get("chart_audits", [])))


if __name__ == "__main__":
    unittest.main()
