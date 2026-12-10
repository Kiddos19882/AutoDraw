import unittest
import numpy as np
from PIL import Image
from enhance import enhance, ALL_PRESETS
from illumination import EXTRA_PRESETS, guided_filter, shades_gains, gray_edge_gains


class IlluminationTests(unittest.TestCase):
    def test_all_modes(self):
        rng = np.random.default_rng(25)
        src = Image.fromarray(rng.integers(18, 150, (61, 97, 3), dtype=np.uint8))
        for mode in EXTRA_PRESETS:
            with self.subTest(mode=mode):
                self.assertIn(mode, ALL_PRESETS)
                out = enhance(src, mode)
                self.assertEqual(out.mode, 'RGB')
                self.assertEqual(out.size, src.size)
                np.testing.assert_array_equal(np.asarray(enhance(src, mode, 0)), np.asarray(src))

    def test_tiny_and_extremes(self):
        for mode in EXTRA_PRESETS:
            for value in (0, 255):
                with self.subTest(mode=mode, value=value):
                    src = Image.new('RGB', (3,1), (value,)*3)
                    np.testing.assert_array_equal(np.asarray(enhance(src,mode)), np.asarray(src))
            src = Image.new('RGB', (1,1), (45,60,55))
            self.assertEqual(enhance(src,mode).size, (1,1))

    def test_neutrality(self):
        g = np.tile(np.linspace(.05,.7,64,dtype=np.float32),(48,1))
        rgb = np.repeat(g[...,None],3,axis=2)
        for estimator in (shades_gains,gray_edge_gains):
            np.testing.assert_allclose(estimator(rgb), np.ones(3), atol=1e-5)

    def test_color_cast(self):
        g = np.tile(np.linspace(.1,.5,80,dtype=np.float32),(48,1))
        rgb = g[...,None]*np.array([1.,.8,.6],dtype=np.float32)
        for estimator in (shades_gains,gray_edge_gains):
            gains = estimator(rgb)
            self.assertLess(gains[0], gains[2])

    def test_guided_constant(self):
        guide = np.linspace(0,1,45,dtype=np.float32).reshape(5,9)
        source = np.full_like(guide,.37)
        np.testing.assert_allclose(guided_filter(guide,source,3),source,atol=1e-5)

    def test_dark_lift(self):
        src = Image.new('RGB',(64,48),(45,45,45))
        for mode in ('lime','guided_filter','interior','exposure_fusion'):
            self.assertGreater(np.asarray(enhance(src,mode)).mean(),45)


if __name__ == '__main__':
    unittest.main()
