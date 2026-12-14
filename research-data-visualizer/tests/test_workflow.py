#!/usr/bin/env python3
"""End-to-end verification tests (CSV + dynamic SQLite) for research-data-visualizer (v1.2.0)."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import json
import pathlib
import shutil
import sqlite3
import subprocess
import tempfile
import unittest

SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = SKILL_ROOT / "scripts" / "viz_engine.py"
DEMO_DIR = SKILL_ROOT / "examples" / "minimal-demo"
sys.path.insert(0, str(SKILL_ROOT / "benchmarks"))
from run_ablation import _baseline_spec  # noqa: E402


class TestResearchDataVisualizer(unittest.TestCase):
    def _cli(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(ENGINE)] + args, capture_output=True, text=True, check=False)

    def test_e2e_csv_and_sqlite_build_and_verify_cli(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            td = pathlib.Path(d)
            in_dir = td / "input"
            work = td / "work"
            out = td / "output"
            shutil.copytree(DEMO_DIR, in_dir)
            (in_dir / "corrupt_empty.csv").write_text("", encoding="utf-8")

            # Dynamically build a temporary SQLite database (zero binary files stored in static package)
            db_p = in_dir / "iris_bezdek_demo.sqlite"
            con = sqlite3.connect(str(db_p))
            con.execute("CREATE TABLE iris_bezdek (species TEXT, sepal_len REAL, petal_len REAL)")
            con.executemany(
                "INSERT INTO iris_bezdek VALUES (?, ?, ?)",
                [("setosa", 5.1, 1.4), ("setosa", 4.9, 1.4), ("versicolor", 6.4, 4.5), ("versicolor", 6.9, 4.9), ("virginica", 6.3, 6.0), ("virginica", 7.1, 5.9)],
            )
            con.commit()
            con.close()

            r_init = self._cli(["init", "--case", str(in_dir / "sample-case.json"), "--input", str(in_dir), "--work", str(work), "--output", str(out)])
            self.assertEqual(r_init.returncode, 0, r_init.stdout + r_init.stderr)

            spec = _baseline_spec()
            spec["charts"].append({
                "chart_id": "fig03",
                "basename": "fig03_iris_sqlite_box",
                "source_rel": "iris_bezdek_demo.sqlite",
                "table_name": "iris_bezdek",
                "chart_type": "box",
                "x_col": "species",
                "y_col": "petal_len",
                "group_col": "species",
                "title": "Petal Length by Species (SQLite Iris Demo)",
                "x_label": "Species",
                "y_label": "Petal Length (cm)",
                "units_note": "cm",
                "reported_n": 6,
                "error_bar_definition": "iqr",
                "truncated_baseline": False,
                "colorblind_safe_palette": True,
                "selection_rationale": "Boxplot shows distribution quantiles across species.",
                "rejected_alternatives": "Line chart rejected for nominal categories.",
                "figure_caption": "Fig. 3. Petal length (cm) distributions from SQLite table iris_bezdek (n=6).",
            })
            spec["exceptions"].append({"source_rel": "corrupt_empty.csv", "issue": "empty_file", "impact": "Quarantined."})

            ans_p = work / "answer.md"
            ans_p.write_text("Rendered CSV and SQLite charts; no claim that Lin approved these new cases is made.\n", encoding="utf-8")
            sp = work / "viz-spec.json"
            sp.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")

            r_bld = self._cli([
                "build", "--spec", str(sp), "--answer-file", str(ans_p),
                "--case", str(in_dir / "sample-case.json"), "--input", str(in_dir),
                "--index", str(work / "material-index.json"), "--work", str(work), "--output", str(out), "--strict",
            ])
            self.assertEqual(r_bld.returncode, 0, r_bld.stdout + r_bld.stderr)
            recheck=subprocess.run([sys.executable,"-B",str(out/"plot_repro.py"),str(in_dir),str(out/"new")],capture_output=True,text=True)
            self.assertEqual(recheck.returncode,0,recheck.stdout+recheck.stderr)

            val = json.loads((out / "validation.json").read_text(encoding="utf-8"))
            self.assertEqual(val["status"], "PASS")
            self.assertEqual(val["charts_rendered"], 3)
            self.assertTrue((out / "fig03_iris_sqlite_box.svg").is_file())

            r_ver = subprocess.run(
                [sys.executable, str(out / "verify_data_viz.py"), "--output-dir", str(out), "--input-dir", str(in_dir)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_ver.returncode, 0, r_ver.stdout + r_ver.stderr)
            self.assertIn("errors=0", r_ver.stdout)


if __name__ == "__main__":
    unittest.main()
