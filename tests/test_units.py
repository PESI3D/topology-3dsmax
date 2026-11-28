"""Topology units without 3ds Max: the display unit from the Units Setup.
    python -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Contents" / "python"))

from pesi3d_max.plugins.topology import terrain as T  # noqa: E402


def unit(display, metric="#meters", us="#dec_in", custom=("FL", 660.0, "#feet"),
         system="#inches", scale=1.0):
    return T.unit_from_settings(display, metric, us, *custom, system, scale)


class DisplayUnitTest(unittest.TestCase):
    def test_metric(self):
        self.assertEqual(unit("#metric", metric="#centimeters"), (0.01, "cm"))
        self.assertEqual(unit("#metric", metric="#millimeters"), (0.001, "mm"))
        self.assertEqual(unit("#metric", metric="#meters"), (1.0, "m"))
        self.assertEqual(unit("#metric", metric="#kilometers"), (1000.0, "km"))

    def test_us(self):
        self.assertEqual(unit("#us", us="#dec_in"), (0.0254, "in"))
        self.assertEqual(unit("#us", us="#frac_in"), (0.0254, "in"))
        for t in ("#dec_ft", "#frac_ft", "#ft_frac_in", "#ft_dec_in"):
            self.assertEqual(unit("#us", us=t), (0.3048, "ft"), t)

    def test_custom(self):
        mpu, label = unit("#custom")
        self.assertAlmostEqual(mpu, 660 * 0.3048)
        self.assertEqual(label, "FL")

    def test_generic_is_system_unit(self):
        self.assertEqual(unit("#generic", system="#inches"), (0.0254, "in"))
        self.assertEqual(unit("#generic", system="#centimeters"), (0.01, "cm"))
        mpu, label = unit("#generic", system="#inches", scale=2.0)
        self.assertAlmostEqual(mpu, 0.0508)
        self.assertEqual(label, "units")

    def test_unknown_falls_back_to_metres(self):
        self.assertEqual(unit("#metric", metric="#parsecs"), (1.0, "m"))


class FormatTest(unittest.TestCase):
    def test_fmt_metres(self):
        self.assertEqual(T.fmt_metres(78.0, (1.0, "m"), 1), "78.0 m")
        self.assertEqual(T.fmt_metres(78.0, (0.3048, "ft"), 1), "255.9 ft")
        self.assertEqual(T.fmt_metres(1.5, (0.0254, "in")), "59.1 in")
        self.assertEqual(T.fmt_metres(1.5, (0.01, "cm")), "150 cm")
        self.assertEqual(T.fmt_metres(1.5, (0.001, "mm")), "1,500 mm")
        self.assertEqual(T.fmt_metres(1500, (1000.0, "km")), "1.5000 km")

    def test_decimals(self):
        self.assertEqual(T.unit_decimals(2, 1.0), 2)
        self.assertEqual(T.unit_decimals(2, 0.3048), 2)
        self.assertEqual(T.unit_decimals(2, 0.0254), 1)
        self.assertEqual(T.unit_decimals(2, 0.001), 0)


if __name__ == "__main__":
    unittest.main()
