import sys, unittest, tempfile, sqlite3, math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import viz_engine as e

class Integrity(unittest.TestCase):
    def test_no_wrong_table(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            c=sqlite3.connect(p/"s.db")
            for k in ["raw","clean"]:
                c.execute("CREATE TABLE "+k+" (v INT)")
                c.execute("INSERT INTO "+k+" VALUES(?)",(1 if k=="raw" else 2,))
            c.commit()
            c.close()
            for name in ["cleen",""]:
                cols,rows,err=e._load_table_rows(p,"s.db",name)
                self.assertTrue(err)
                self.assertFalse(rows)
            self.assertEqual(e._load_table_rows(p,"s.db","clean")[1],[{"v":2}])

    def test_no_field_loss(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for sample in ["x,x\n1,2\n","x, x \n1,2\n","x,y\n1,2,3\n","x,y\n1\n",'x,y\n1,"2\n']:
                (p/"s.csv").write_bytes(sample.encode())
                cols,rows,err=e._load_table_rows(p,"s.csv")
                self.assertTrue(err,sample)
                self.assertFalse(rows)
            (p/"s.csv").write_bytes(b'x,y\n"1,2",\n')
            self.assertEqual(e._load_table_rows(p,"s.csv")[1],[{"x":"1,2","y":""}])

    def test_long_category_layout(self):
        with tempfile.TemporaryDirectory() as d:
            rows=[dict(group="Biological sample group "+str(j),v=str(j+1)) for j in range(8)]
            meta=e._render_chart(dict(chart_type="bar_with_error",x_col="group",y_col="v"),rows,Path(d))
            self.assertEqual(meta["plotted_points"],8,meta)
            self.assertTrue(meta["tick_layout"]["wrapped"] or meta["tick_layout"]["angle"]>0)
            self.assertGreater(meta["tick_layout"]["clearance_px"],0)
            self.assertEqual(meta["tick_layout"]["checked"],8)
