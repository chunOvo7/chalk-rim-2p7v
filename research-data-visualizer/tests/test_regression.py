import sys, json, unittest, tempfile
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import viz_engine as m

class Regression(unittest.TestCase):
    def test_series(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            r=m._render_chart(dict(chart_type="line",x_col="x",y_col="y",group_col="a",basename="chart"),
               [dict(x=i,y=i-3,a=g) for i in range(4) for g in ("delta-A","delta-B")],p)
            self.assertEqual(r['plotted_points'],8)
            svg=(p/"chart.svg").read_text()
            self.assertIn("delta-A",svg)
            self.assertIn("delta-B",svg)
