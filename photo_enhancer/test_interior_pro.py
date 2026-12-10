import unittest
import cv2
import numpy as np
from PIL import Image
from enhance import enhance, ALL_PRESETS
from interior_pro import PROFILES


class InteriorProTests(unittest.TestCase):
    def test_profiles(self):
        cv2.setNumThreads(2)
        rng = np.random.default_rng(21)
        samples = [np.zeros((1,1,3),np.uint8),
                   np.full((3,2,3),255,np.uint8),
                   rng.integers(0,256,(31,41,3),dtype=np.uint8),
                   np.full((16,16,3),45,np.uint8)]
        for preset in PROFILES:
            self.assertIn(preset, ALL_PRESETS)
            for a in samples:
                with self.subTest(preset=preset, shape=a.shape):
                    im = Image.fromarray(a)
                    out = enhance(im,preset)
                    self.assertEqual(out.size, im.size)
                    np.testing.assert_array_equal(np.asarray(enhance(im,preset,0)),a)
                    if a.min()==a.max() and a.min() in (0,255):
                        np.testing.assert_array_equal(np.asarray(out),a)
                    if a.min()==a.max()==45:
                        self.assertGreater(np.asarray(out).mean(),45)


if __name__ == '__main__':
    unittest.main()
