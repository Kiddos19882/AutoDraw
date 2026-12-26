import math
import unittest
from geo_arcs import fit, _within, _arc


class ArcGeometry(unittest.TestCase):
    def test_line(self):
        for mode in 'AB':
            self.assertEqual(fit([(i, 1) for i in range(30)], mode), [(0, 1), (29, 1)])

    def test_nondegenerate(self):
        for mode in 'AB':
            self.assertEqual(fit([(1, 0)]*3, mode), [])
            self.assertEqual(fit([(1, 0), (2, 3), (1, 0)], mode), [])
        with self.assertRaises(ValueError):
            fit([], 'E')

    def test_arc_sagitta(self):
        for sign in (-1, 1):
            pts = _arc(50, 50j, 0, sign)
            self.assertGreater(len(pts), 2)
            for a, b in zip(pts, pts[1:]):
                self.assertLessEqual(50-abs((a+b)/2), .75)

    def test_curves(self):
        for mode in 'AB':
            for sign in (-1, 1):
                p = [(round(25*math.cos(i/25)), sign*round(25*math.sin(i/25)))
                     for i in range(60)]
                q = fit(p, mode)
                self.assertEqual([q[0], q[-1]], [p[0], p[-1]])
                self.assertTrue(2 < len(q) < len(p))
                self.assertTrue(_within([complex(*r) for r in p],
                                        [complex(*r) for r in q], 2.0))

    def test_symmetry_of_error_check(self):
        a, b = [0, 10], [0, 5+3j, 10]
        self.assertFalse(_within(a, b, 2.0))
        self.assertFalse(_within(b, a, 2.0))
