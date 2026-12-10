import unittest
import numpy as np
from PIL import Image
from enhance import enhance, ALL_PRESETS
from advanced import ADVANCED_PRESETS, clahe_lightness, retinex_lightness


class AdvancedTests(unittest.TestCase):
    def test_modes(self):
        rng = np.random.default_rng(42)
        src = Image.fromarray(rng.integers(15, 110, (61, 97, 3), dtype=np.uint8))
        for mode in ADVANCED_PRESETS:
            with self.subTest(mode=mode):
                out = enhance(src, mode)
                self.assertIn(mode, ALL_PRESETS)
                self.assertEqual(out.size, src.size)
                self.assertGreater(np.asarray(out).mean(), np.asarray(src).mean())
                self.assertTrue(np.array_equal(np.asarray(src), np.asarray(enhance(src, mode, 0))))

    def test_extremes_and_small_images(self):
        for f in (clahe_lightness, retinex_lightness):
            for val in (0., 1.):
                src = np.full((1, 3), val, dtype=np.float32)
                np.testing.assert_allclose(f(src), src, atol=1e-6)
            src = np.linspace(0, 1, 128, dtype=np.float32).reshape(8, 16)
            out = f(src)
            self.assertTrue(np.isfinite(out).all())
            self.assertTrue(((out >= 0) & (out <= 1)).all())


if __name__ == '__main__':
    unittest.main()
