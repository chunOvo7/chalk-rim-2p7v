import unittest, sys, csv, json, tempfile, math, subprocess
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import viz_engine as m


class Stress(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name)

    def chart(self, kind, data, **kwargs):
        return m._render_chart(dict(chart_type=kind, basename="trial", **kwargs), data, self.p)

    def test_unusable_series(self):
        r = self.chart("line", [dict(t=0, y=1)], x_col="t", y_col="y", group_col="site")
        self.assertFalse(r["exported"])

    def test_singleton_soft_degrade(self):
        r = self.chart(
            "bar_with_error",
            [dict(g="n", v=3), dict(g="s", v=-1), dict(g="s", v=3)],
            x_col="g",
            y_col="v",
            error_bar_definition="sd",
        )
        self.assertTrue(r["exported"], r)
        self.assertEqual(r["plotted_points"], 3)
        self.assertTrue(any("n=1" in w for w in r.get("warnings", [])), r)
        n_rec = [pd for pd in r["plot_data"] if pd["group"] == "n"][0]
        self.assertIsNone(n_rec["error"])
        self.assertEqual(n_rec.get("error_suppressed"), "n=1_singleton")

    def test_time_replicates_soft_degrade_and_explicit(self):
        rows = [dict(t=t, y=y) for t, y in [(0, 1), (0, 3), (1, 4), (1, 6), (2, None)]]
        r_auto = self.chart("line", rows, x_col="t", y_col="y")
        self.assertTrue(r_auto["exported"], r_auto)
        self.assertEqual(r_auto["plotted_points"], 2)
        self.assertEqual(r_auto.get("effective_replicates"), "mean")
        self.assertEqual(r_auto.get("effective_error_bar_definition"), "ci95")
        self.assertTrue(any("Repeated x" in w for w in r_auto.get("warnings", [])), r_auto)
        self.assertEqual([v["y"] for v in r_auto["plot_data"]], [2, 5, None])

        r_exp = self.chart("line", rows, x_col="t", y_col="y", replicates="mean")
        self.assertEqual(r_exp["plotted_points"], 2)
        self.assertFalse(r_exp.get("warnings"))
        self.assertEqual([v["y"] for v in r_exp["plot_data"]], [2, 5, None])

    def test_constant_and_singleton_violin_scatter_heatmap(self):
        # Violin with 1 singleton + 1 constant + 1 normal group must not crash KDE
        rows_v = [dict(g="one", y=5.0), dict(g="const", y=2.0), dict(g="const", y=2.0), dict(g="ok", y=1.0), dict(g="ok", y=3.0), dict(g="ok", y=4.0)]
        rv = self.chart("violin", rows_v, x_col="g", y_col="y", show_points=True, error_bar_definition="iqr")
        self.assertTrue(rv["exported"], rv)
        self.assertEqual(rv["plotted_points"], 6)
        self.assertTrue(rv.get("warnings"))

        # Constant scatter must not crash OLS
        rows_s = [dict(x=1.0, y=2.0) for _ in range(5)]
        rs = self.chart("scatter", rows_s, x_col="x", y_col="y", show_trendline=True)
        self.assertTrue(rs["exported"], rs)
        self.assertEqual(rs["plotted_points"], 5)
        self.assertTrue(rs.get("warnings"))

        # Constant heatmap must render NA cells cleanly instead of crashing
        rows_h = [dict(a=1.0, b=2.0) for _ in range(4)]
        rh = self.chart("heatmap_corr", rows_h, columns=["a", "b"])
        self.assertTrue(rh["exported"], rh)
        self.assertTrue(rh.get("warnings"))

    def test_pairwise_n(self):
        rows = [dict(id=i, y=i * 2, x=i if i != 4 else None) for i in range(5)]
        r = self.chart("heatmap_corr", rows, columns=["x", "y"])
        self.assertEqual(r["pair_counts"], [[4, 4], [4, 5]])
        text = (self.p / "trial.svg").read_text(encoding="utf-8")
        self.assertIn("n=4", text)
        self.assertNotIn(">id<", text)

    def test_t_interval(self):
        r = self.chart("bar_with_error", [dict(g="n", y=a) for a in [1, 2, 3]], x_col="g", y_col="y", error_bar_definition="ci95")
        self.assertAlmostEqual(r["plot_data"][0]["error"], 2.4841377117, 7)


if __name__ == "__main__":
    unittest.main()
