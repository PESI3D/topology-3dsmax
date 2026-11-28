"""Terrain from Plan without 3ds Max: read the example site plan.
    python -m unittest discover -s tests

The PDF is Pesi's generated example (no client data) from the IngeTrazo
Topology repo; set PESI3D_PLAN_PDF to use another one.
"""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Contents" / "python"))

PDF = os.environ.get("PESI3D_PLAN_PDF", r"D:\PROJEKTE\INGETRAZO\ingetrazo-topology"
                     r"\examples\site_plan_spot_heights_1-200_A3.pdf")


@unittest.skipUnless(os.path.isfile(PDF), "example plan not found: " + PDF)
class PlanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pesi3d_max.plugins.topology import plan, survey_pdf
        cls.plan = plan
        cls.d = survey_pdf.read_pdf(PDF, 0)

    def test_read(self):
        d = self.d
        self.assertGreaterEqual(len(d["recs"]), 3)
        self.assertEqual(d["scale"], 200)
        self.assertGreater(sum(1 for r in d["recs"] if r["symbol"]), len(d["recs"]) // 2)

    def test_records_in_metres(self):
        recs = self.plan.survey_from_pdf(self.d["recs"], 200)
        used = [r for r in recs if r["use"]]
        self.assertGreaterEqual(len(used), 3)
        ex = max(r["e"] for r in used) - min(r["e"] for r in used)
        # an A3 sheet at 1:200 covers at most 84 x 59 m
        self.assertLess(ex, 90.0)
        self.assertGreater(ex, 5.0)
        pts, (e0, n0, h0) = self.plan.survey_to_local(recs)
        self.assertEqual(len(pts), len(used))
        self.assertAlmostEqual(min(p[2] for p in pts), 0.0)
        self.assertAlmostEqual(min(p[0] for p in pts), 0.0)

    def test_rescale(self):
        recs = self.plan.survey_from_pdf(self.d["recs"], 200)
        e = recs[0]["e"]
        self.plan.survey_rescale(recs, 100)
        self.assertAlmostEqual(recs[0]["e"], e / 2)


    def test_heights_in_feet(self):
        recs_m = self.plan.survey_from_pdf(self.d["recs"], 200)
        recs_ft = self.plan.survey_from_pdf(self.d["recs"], 200, 0.3048)
        for a, b in zip(recs_m, recs_ft):
            self.assertAlmostEqual(a["e"], b["e"])          # plan scale: metres
            self.assertAlmostEqual(a["h"] * 0.3048, b["h"])  # heights converted
            self.assertEqual(a["h_raw"], b["h_raw"])


class HeightUnitTest(unittest.TestCase):
    def test_names_numbers_and_junk(self):
        from pesi3d_max.plugins.topology.plan import HEIGHT_UNITS
        from pesi3d_max.plugins.topology.survey_pdf import length_unit_metres as f
        for code, _label, factor in HEIGHT_UNITS:
            if factor is not None:
                self.assertEqual(f(code), factor, code)
        self.assertEqual(f(" Feet "), 0.3048)
        self.assertAlmostEqual(f("US survey ft"), 1200 / 3937)
        self.assertAlmostEqual(f("us-ft"), 1200 / 3937)
        self.assertEqual(f('"'), 0.0254)
        self.assertEqual(f("32'") / 32, 0.3048)
        self.assertEqual(f("Yards"), 0.9144)
        self.assertAlmostEqual(f("10 cm"), 0.1)
        self.assertAlmostEqual(f("0,5 m"), 0.5)
        self.assertAlmostEqual(f("0.3048"), 0.3048)         # bare = metres
        for bad in ("", "xyz", "-1 m", "0", "m m", "Automatic"):
            self.assertIsNone(f(bad), bad)

    def test_imperial_scale_label(self):
        from pesi3d_max.plugins.topology.plan import _imperial_label
        self.assertEqual(_imperial_label(48), ' (1/4" = 1\'-0")')
        self.assertEqual(_imperial_label(240), ' (1" = 20\')')
        self.assertEqual(_imperial_label(200), "")


if __name__ == "__main__":
    unittest.main()
