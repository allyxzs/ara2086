import json, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from biodiversity_notebook.core import DEMO, analyze, chart_svg, shannon
from biodiversity_notebook.web import PAGE
ROOT = os.path.join(os.path.dirname(__file__), "..")

class TestNotebook(unittest.TestCase):
    def test_demo(self):
        d = analyze(DEMO)
        self.assertEqual((d["count"], d["records"], d["detections"], d["richness"]), (4, 8, 60, 8))
        self.assertEqual(d["alerts"], 1)
        self.assertEqual(d["edna_samples"], 48)
        self.assertAlmostEqual(d["edna_success_pct"], 77.1, places=1)
    def test_priority_order(self):
        d = analyze(DEMO)
        self.assertEqual(d["sites"][0]["name"], "Edge Clearing")
        self.assertTrue(all(d["sites"][i]["priority"] >= d["sites"][i+1]["priority"] for i in range(3)))
    def test_shannon(self):
        self.assertEqual(shannon([10]), 0.0)
        self.assertAlmostEqual(shannon([5, 5]), 0.693, places=3)
        self.assertEqual(shannon([]), 0.0)
    def test_errors(self):
        with self.assertRaises(ValueError): analyze([])
        bad = [dict(DEMO[0], sensor="satellite")]
        with self.assertRaises(ValueError): analyze(bad)
        bad2 = [dict(DEMO[0], edna_positive=99)]
        with self.assertRaises(ValueError): analyze(bad2)
        bad3 = [dict(DEMO[0], battery=101)]
        with self.assertRaises(ValueError): analyze(bad3)
    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(), chart_svg())
        self.assertIn("Edge Clearing", chart_svg())
    def test_trilingual_page(self):
        for needle in ['"en":', '"pt":', '"es":', "localStorage", "ara2086-lang",
                       'data-lang="en"', 'data-lang="pt"', 'data-lang="es"']:
            self.assertIn(needle, PAGE)
        for key in ["title", "subtitle", "hero", "indicators", "cards", "analyze", "limits"]:
            self.assertEqual(len(re.findall(r'"' + key + r'":', PAGE)), 3, key)
    def test_readmes(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ["README.pt-BR.md", "README.es.md", "assets/demo.gif"]:
                self.assertIn(link, txt, f)
    def test_example_file(self):
        with open(os.path.join(ROOT, "exemplo/registros.json"), encoding="utf-8") as fh:
            self.assertEqual(analyze(json.load(fh)["records"])["detections"], 60)
    def test_items_shape(self):
        d = analyze(DEMO)
        self.assertEqual(len(d["items"]), 4)
        self.assertTrue(all(0 <= i["score"] <= 100 for i in d["items"]))

if __name__ == "__main__":
    unittest.main()
