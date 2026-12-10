import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
from enhance import enhance, save_jpeg, load_rgb, PRESETS


class PhotoTests(unittest.TestCase):
    def test_presets(self):
        src = Image.new('RGB', (64, 48), (55, 49, 42))
        for preset in PRESETS:
            with self.subTest(preset=preset):
                out = enhance(src, preset)
                self.assertEqual(out.size, src.size)
                self.assertGreater(np.asarray(out).mean(), np.asarray(src).mean())

    def test_zero_strength(self):
        rng = np.random.default_rng(42)
        src = Image.fromarray(rng.integers(0, 256, (32, 64, 3), dtype=np.uint8))
        self.assertTrue(np.array_equal(np.asarray(src), np.asarray(enhance(src, strength=0))))

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'image.jpg'
            src = Image.new('RGB', (24, 32), 'gray')
            save_jpeg(src, path, 95)
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                save_jpeg(src, path, 95)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(load_rgb(path).size, src.size)

    def test_black_white(self):
        for val in (0, 255):
            src = Image.new('RGB', (32, 32), (val, val, val))
            self.assertTrue(np.array_equal(np.asarray(src), np.asarray(enhance(src))))


if __name__ == '__main__':
    unittest.main()
