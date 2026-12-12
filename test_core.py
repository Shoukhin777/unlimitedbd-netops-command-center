# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(run(E)["counts"],dict(up=1,down=1,stale=1,unknown=1))
    def test_boundary(self):
        d=copy.deepcopy(E);d["services"][1]["at"]=70;self.assertEqual(run(d)["counts"]["up"],2)
    def test_future(self):
        d=copy.deepcopy(E);d["services"][0]["at"]=101;self.assertRaises(ValueError,run,d)
    def test_duplicate(self):
        self.assertRaises(ValueError,run,dict(E,services=E["services"]*2))
    def test_bad_unknown(self):
        d=copy.deepcopy(E);d["services"][-1]["healthy"]=True;self.assertRaises(ValueError,run,d)
    def test_escape(self):
        from core import render;d=copy.deepcopy(E);d["services"][0]["note"]="<script>bad</script>";self.assertIn("&lt;script&gt;bad",render(d));self.assertNotIn("<script>bad",render(d))
    def test_filter(self):
        from core import render;self.assertIn('data-state="stale"',render(E))
    def test_order(self):
        self.assertEqual(run(E),run(dict(E,services=E["services"][::-1])))
