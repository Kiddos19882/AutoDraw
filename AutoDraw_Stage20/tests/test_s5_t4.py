import unittest

import numpy as np
from PIL import Image
from run_s5_t4 import common_prefixes, ink, v5


def strokes(*counts):
    return [{"points": list(range(n))} for n in counts]


class T4Contracts(unittest.TestCase):
    def test_equal_whole_strokes(self):
        a, b = common_prefixes(strokes(2, 2, 2, 2), strokes(3, 3, 3))
        self.assertEqual((v5.vertices(a), v5.vertices(b)), (6, 6))
        self.assertEqual(common_prefixes(strokes(2, 2), strokes(3)), ([], []))
        with self.assertRaises(ValueError):
            common_prefixes(strokes(3), strokes(3))

    def test_target_colors_include_unpaintable_swatch(self):
        rgb = np.full((12, 12, 3), 255, np.uint8)
        rgb[2:5, 2:5] = [246, 179, 129]
        rgb[5:8, 2:5] = [243, 155, 119]
        target = Image.fromarray(rgb.copy())
        rgb[5:8, 2:5] = [246, 179, 129]
        frame = Image.fromarray(rgb)
        metrics = v5.measure(frame, target, {"source_colors": [[246, 179, 129]]})
        self.assertEqual(metrics["wrong_color_foreground_pixels"], 9)
        self.assertEqual(metrics["foreground_correct"], 0.5)
        self.assertEqual(ink(frame, target).sum(), 18)
