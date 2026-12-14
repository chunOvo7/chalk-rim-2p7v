#!/usr/bin/env python3
"""v3.1 tests for research-data-visualizer: smart multi-table init starter blueprint,
13-col WCAG heatmap + CSV parity, grouped bar_with_error, line with soft-degraded replicates,
violin with Holm significance brackets, scatter 95pct CI band, output_contract required_fields/files,
figure_data_summary.csv, 4-way accessibility-audit.json, balanced figure_composite.png, and verify_data_viz.py."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import csv
import json
import math
import sqlite3
from pathlib import Path
import subprocess
import tempfile
import unittest

SKILL_DIR = Path(__file__).resolve().parent.parent
ENGINE = SKILL_DIR / "scripts" / "viz_engine.py"
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import viz_engine as ve


class TestVizV3(unittest.TestCase):
    def test_v3_wine13_heatmap_grouped_bar_line_ribbon_violin_composite(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            inp, work, out = root / "in", root / "work", root / "out"
            inp.mkdir()
            cols = ["grp", "batch", "age"] + [f"f{i}" for i in range(1, 14)]
            lines = [",".join(cols)]
            for idx in range(36):
                g = ["A", "B", "C"][idx % 3]
                b = ["M1", "M2"][(idx // 3) % 2]
                age = [7, 28, 90][(idx // 6) % 3]
                base = (idx % 3) * 10.0 + age * 0.15 + (idx % 5) * 0.4
                feats = [f"{base + j * 0.5 + math.sin(idx + j):.4f}" for j in range(1, 14)]
                lines.append(",".join([g, b, str(age)] + feats))
            (inp / "wine13.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
            (inp / "case.json").write_text(json.dumps({"case_id": "VIZ_V3"}), encoding="utf-8")

            r1 = subprocess.run([sys.executable, "-B", str(ENGINE), "init", "--case", str(inp / "case.json"), "--input", str(inp), "--work", str(work), "--output", str(out)], capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            digest = (work / "corpus-digest.md").read_text(encoding="utf-8")
            self.assertIn("`f13`", digest)

            spec = {
                "case_id": "VIZ_V3",
                "cleaning_rules": ["Retained all 36 observations with zero imputation."],
                "charts": [
                    {
                        "chart_id": "fig1", "basename": "wine_corr13", "chart_type": "heatmap_corr",
                        "source_rel": "wine13.csv", "columns": [f"f{i}" for i in range(1, 14)], "reported_n": 36,
                        "error_bar_definition": "none", "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "13-Feature Correlation Matrix", "x_label": "Features", "y_label": "Features",
                        "figure_caption": "Pairwise Pearson correlation across all 13 numeric features (n=36).",
                    },
                    {
                        "chart_id": "fig2", "basename": "grouped_bar", "chart_type": "bar_with_error",
                        "source_rel": "wine13.csv", "x_col": "grp", "group_col": "batch", "y_col": "f1", "reported_n": 36,
                        "error_bar_definition": "ci95", "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "Grouped Response by Batch", "x_label": "Group", "y_label": "f1 (units)",
                        "figure_caption": "Mean +/- 95pct CI across groups and batches (n=36).",
                    },
                    {
                        "chart_id": "fig3", "basename": "age_ribbon", "chart_type": "line",
                        "source_rel": "wine13.csv", "x_col": "age", "y_col": "f1", "group_col": "grp", "replicates": "mean",
                        "reported_n": 36, "error_bar_definition": "ci95", "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "Age Trajectory with 95pct CI Ribbon", "x_label": "Age (days)", "y_label": "f1 (units)",
                        "figure_caption": "Mean +/- 95pct CI across curing age replicates (n=36).",
                    },
                    {
                        "chart_id": "fig4", "basename": "violin_holm", "chart_type": "violin",
                        "source_rel": "wine13.csv", "x_col": "grp", "y_col": "f1", "show_points": True,
                        "reported_n": 36, "error_bar_definition": "iqr", "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "Group Violin Distribution", "x_label": "Group", "y_label": "f1 (units)",
                        "figure_caption": "Violin plot with median/IQR, individual points, and Holm pairwise brackets (n=36).",
                    },
                ],
            }
            sp = work / "spec.json"
            sp.write_text(json.dumps(spec, indent=2), encoding="utf-8")
            r2 = subprocess.run(
                [sys.executable, "-B", str(ENGINE), "build", "--spec", str(sp), "--case", str(inp / "case.json"), "--input", str(inp), "--index", str(work / "material-index.json"), "--work", str(work), "--output", str(out), "--strict"],
                capture_output=True, text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertTrue((out / "wine_corr13.svg").is_file())
            self.assertTrue((out / "grouped_bar.png").is_file())
            self.assertTrue((out / "age_ribbon.png").is_file())
            self.assertTrue((out / "violin_holm.png").is_file())
            self.assertTrue((out / "figure_composite.png").is_file())
            self.assertTrue((out / "figure_data_summary.csv").is_file())
            self.assertTrue((out / "accessibility-audit.json").is_file())
            self.assertTrue((out / "accessibility_audit.png").is_file())

            # Heatmap pairs must be present in figure_data_summary.csv
            with (out / "figure_data_summary.csv").open("r", encoding="utf-8", newline="") as fh:
                csv_rows = list(csv.DictReader(fh))
            hm_rows = [r for r in csv_rows if r["chart_id"] == "fig1" and r["detail_kind"] == "heatmap_corr_pair"]
            self.assertEqual(len(hm_rows), 78)  # 13*12/2

            ver = subprocess.run([sys.executable, "-B", str(out / "verify_data_viz.py"), "--output-dir", str(out), "--input-dir", str(inp)], capture_output=True, text=True)
            self.assertEqual(ver.returncode, 0, ver.stdout + ver.stderr)
            repro = subprocess.run([sys.executable, "-B", str(out / "plot_repro.py"), str(inp), str(out / "repro")], capture_output=True, text=True)
            self.assertEqual(repro.returncode, 0, repro.stdout + repro.stderr)

    def test_v31_smart_starter_auto_build_and_contract_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            inp, work, out = root / "in", root / "work", root / "out"
            inp.mkdir()
            # Multi-dataset fixture mimicking UCI Concrete + Iris + Wine + SQLite + ID column
            c_rows = ["sample_id,Age_days,MixGroup,Cement_kg_m3,CompressiveStrength_MPa"]
            for i in range(1, 49):
                age = [7, 28, 90, 180][i % 4]
                grp = ["OPC", "Slag", "FlyAsh"][i % 3]
                cem = 250 + (i % 7) * 20
                y = 25.0 + 0.12 * age + (i % 3) * 4.5 + (i % 5) * 0.7
                c_rows.append(f"{i},{age},{grp},{cem},{y:.2f}")
            (inp / "concrete.csv").write_text("\n".join(c_rows) + "\n", encoding="utf-8")

            i_rows = ["id,Species,SepalLength_cm,PetalLength_cm,PetalWidth_cm"]
            for i in range(1, 31):
                sp = ["setosa", "versicolor", "virginica"][i % 3]
                off = (i % 3) * 2.0
                jit = ((i // 3) % 5) * 0.14
                i_rows.append(f"{i},{sp},{4.8+off*0.5+jit:.2f},{1.4+off+jit:.2f},{0.3+off*0.5+jit*0.4:.2f}")
            (inp / "iris.csv").write_text("\n".join(i_rows) + "\n", encoding="utf-8")

            w_cols = ["sample_id", "Cultivar"] + [f"Chem{k}" for k in range(1, 14)]
            w_rows = [",".join(w_cols)]
            con = sqlite3.connect(str(inp / "wine.sqlite"))
            con.execute("CREATE TABLE wine_tbl (" + ", ".join([f"{c} TEXT" if c == "Cultivar" else f"{c} REAL" for c in w_cols]) + ")")
            for i in range(1, 37):
                cult = f"C{(i % 3) + 1}"
                base = (i % 3) * 3.0 + (i % 7) * 0.5
                feats = [round(base + k * 0.4 + math.cos(i + k) * 0.6, 4) for k in range(1, 14)]
                w_rows.append(",".join([str(i), cult] + [str(v) for v in feats]))
                con.execute("INSERT INTO wine_tbl VALUES (" + ",".join(["?"] * len(w_cols)) + ")", [i, cult] + feats)
            con.commit()
            con.close()
            (inp / "wine.csv").write_text("\n".join(w_rows) + "\n", encoding="utf-8")

            case_obj = {
                "case_id": "VIZ_V31_AUTO",
                "output_contract": {
                    "required_files": ["result.json", "figures/", "figure_data_summary.csv", "accessibility_audit.json", "figure_composite.png"],
                    "required_fields": ["case_id", "status", "figures", "statistical_annotations", "accessibility", "uncertainty"],
                },
            }
            (inp / "case.json").write_text(json.dumps(case_obj, indent=2), encoding="utf-8")

            r1 = subprocess.run([sys.executable, "-B", str(ENGINE), "init", "--case", str(inp / "case.json"), "--input", str(inp), "--work", str(work), "--output", str(out)], capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)

            starter = json.loads((work / "viz-spec.starter.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(starter["charts"]), 3)
            self.assertLessEqual(len(starter["charts"]), 4)
            # Ensure ID columns are NEVER mapped into starter charts
            for ch in starter["charts"]:
                self.assertNotIn(ch.get("x_col"), ("id", "sample_id"))
                self.assertNotIn(ch.get("y_col"), ("id", "sample_id"))
                self.assertNotIn("sample_id", ch.get("columns", []))
            ctypes = {ch["chart_type"] for ch in starter["charts"]}
            self.assertIn("line", ctypes)
            self.assertIn("heatmap_corr", ctypes)

            # Starter spec MUST build cleanly with --strict and 0 warnings immediately!
            r2 = subprocess.run(
                [sys.executable, "-B", str(ENGINE), "build", "--spec", str(work / "viz-spec.starter.json"), "--case", str(inp / "case.json"), "--input", str(inp), "--index", str(work / "material-index.json"), "--work", str(work), "--output", str(out), "--strict"],
                capture_output=True, text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            res = json.loads((out / "result.json").read_text(encoding="utf-8"))
            for rf in case_obj["output_contract"]["required_fields"]:
                self.assertIn(rf, res, f"Missing required_field {rf}")
            self.assertNotIn("required_fields", res)
            self.assertTrue((out / "accessibility_audit.json").is_file())
            self.assertTrue((out / "figures").is_dir())
            self.assertGreater(len(list((out / "figures").glob("*.png"))), 0)
            ver = subprocess.run([sys.executable, "-B", str(out / "verify_data_viz.py"), "--output-dir", str(out), "--input-dir", str(inp)], capture_output=True, text=True)
            self.assertEqual(ver.returncode, 0, ver.stdout + ver.stderr)

    def test_wcag_cell_text_contrast(self) -> None:
        # Dark navy cell -> white text; bright yellow cell -> dark ink
        self.assertEqual(ve._best_cell_text_color((0.0, 0.13, 0.30, 1.0)), "#FFFFFF")
        self.assertEqual(ve._best_cell_text_color((0.99, 0.91, 0.22, 1.0)), "#0F172A")

    def test_v31_adversarial_numeric_sort_dates_negative_bars_strict_schema_dups(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            inp, work, out = root / "in", root / "work", root / "out"
            inp.mkdir()
            # 1. Numeric categories (3, 7, 14, 28, 90, 365) + negative values + ISO dates with gap
            rows = ["obs_date,Age_days,MixGroup,Delta_MPa"]
            dates = ["2025-01-01", "2025-01-08", "2025-01-15", "2025-01-22", "2025-01-29"]
            ages = [3, 7, 14, 28, 90, 365]
            for i in range(60):
                dt = dates[i % 5]
                age = ages[i % 6]
                grp = ["OPC", "Slag"][(i // 6) % 2]
                # Inject explicit missing y on 2025-01-15 for OPC to verify ribbon + line break
                val_s = "" if (dt == "2025-01-15" and grp == "OPC") else f"{-25.0 + ((i // 6) % 2) * 8.0 + (i % 5) * 0.9:.2f}"
                rows.append(f"{dt},{age},{grp},{val_s}")
            (inp / "adv.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")

            # Strict JSON Schema contract with additionalProperties=false
            case_obj = {
                "case_id": "VIZ_ADV_STRICT",
                "output_contract": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["case_id", "status", "summary", "figures", "uncertainty"],
                    "properties": {
                        "case_id": {"type": "string"},
                        "status": {"type": "string", "enum": ["answered", "partial"]},
                        "summary": {"type": "string", "minLength": 10},
                        "figures": {"type": "array"},
                        "uncertainty": {"type": "array"},
                    },
                },
            }
            (inp / "case.json").write_text(json.dumps(case_obj, indent=2), encoding="utf-8")

            r1 = subprocess.run([sys.executable, "-B", str(ENGINE), "init", "--case", str(inp / "case.json"), "--input", str(inp), "--work", str(work), "--output", str(out)], capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            prof = json.loads((work / "data-profile.json").read_text(encoding="utf-8"))
            dt_col = [c for c in prof["profiles"][0]["columns"] if c["column"] == "obs_date"][0]
            self.assertEqual(dt_col["kind"], "datetime")

            spec = {
                "case_id": "VIZ_ADV_STRICT",
                "cleaning_rules": [{"rule_id": "CL1", "target": "adv.csv", "action": "retain_missing_as_explicit_gaps"}],
                "charts": [
                    {
                        "chart_id": "c1", "basename": "same_name", "chart_type": "line",
                        "source_rel": "adv.csv", "x_col": "obs_date", "y_col": "Delta_MPa", "group_col": "MixGroup",
                        "replicates": "mean", "reported_n": 60, "error_bar_definition": "ci95",
                        "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "Date Series with Explicit Gap", "x_label": "Date", "y_label": "Delta (MPa)",
                        "figure_caption": "ISO date time series with explicit missing gap (n=60).",
                    },
                    {
                        "chart_id": "c2", "basename": "same_name", "chart_type": "bar_with_error",
                        "source_rel": "adv.csv", "x_col": "Age_days", "group_col": "MixGroup", "y_col": "Delta_MPa",
                        "reported_n": 60, "error_bar_definition": "ci95",
                        "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "Grouped Negative Delta by Numeric Age", "x_label": "Age (days)", "y_label": "Delta (MPa)",
                        "figure_caption": "Grouped negative bars ordered numerically across curing ages (n=60).",
                    },
                    {
                        "chart_id": "c3", "basename": "neg_oneway", "chart_type": "bar_with_error",
                        "source_rel": "adv.csv", "x_col": "MixGroup", "y_col": "Delta_MPa",
                        "reported_n": 60, "error_bar_definition": "ci95",
                        "truncated_baseline": False, "colorblind_safe_palette": True,
                        "title": "One-Way Negative Delta with Holm Bracket", "x_label": "Mix", "y_label": "Delta (MPa)",
                        "figure_caption": "All-negative zero-baseline bars with Holm bracket above y=0 (n=60).",
                    },
                ],
            }
            sp = work / "adv_spec.json"
            sp.write_text(json.dumps(spec, indent=2), encoding="utf-8")
            r2 = subprocess.run(
                [sys.executable, "-B", str(ENGINE), "build", "--spec", str(sp), "--case", str(inp / "case.json"), "--input", str(inp), "--index", str(work / "material-index.json"), "--work", str(work), "--output", str(out)],
                capture_output=True, text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)

            # Verify numeric sort order on c2 plot_data (3, 7, 14, 28, 90, 365)
            aud = json.loads((out / "data-provenance-audit.json").read_text(encoding="utf-8"))
            c2_pd = aud["chart_audits"][1]["export_result"]["plot_data"]
            opc_xs = [d["x"] for d in c2_pd if d["group"] == "OPC"]
            self.assertEqual(opc_xs, ["3", "7", "14", "28", "90", "365"])

            # Verify additionalProperties=false schema passed AND summary/figures populated
            val = json.loads((out / "validation.json").read_text(encoding="utf-8"))
            self.assertEqual(val["checks"]["harness_output_contract"], "PASS", val)
            res = json.loads((out / "result.json").read_text(encoding="utf-8"))
            self.assertEqual(set(res.keys()), {"case_id", "status", "summary", "figures", "uncertainty"})
            self.assertGreaterEqual(len(res["summary"]), 10)
            self.assertEqual(len(res["figures"]), 3)

            # Verify verify_data_viz.py & plot_repro.py BOTH pass even with additionalProperties=false & disambiguated basename!
            ver = subprocess.run([sys.executable, "-B", str(out / "verify_data_viz.py"), "--output-dir", str(out), "--input-dir", str(inp)], capture_output=True, text=True)
            self.assertEqual(ver.returncode, 0, ver.stdout + ver.stderr)
            rep = subprocess.run([sys.executable, "-B", str(out / "plot_repro.py"), str(inp), str(out / "repro")], capture_output=True, text=True)
            self.assertEqual(rep.returncode, 0, rep.stdout + rep.stderr)


if __name__ == "__main__":
    unittest.main()
