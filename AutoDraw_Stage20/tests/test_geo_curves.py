import math
import unittest

from geo_curves import fit, _flatten, _distance


class GeometryCD(unittest.TestCase):
    def test_straight_and_invalid(self):
        for mode in 'CD':
            self.assertEqual(fit([(i, 2*i) for i in range(128)], mode),
                             [(0., 0.), (127., 254.)])
            self.assertEqual(fit([(1, 1)]*3, mode), [])
            self.assertEqual(fit([(1, 1), (1, 2), (1, 1)], mode), [])
        with self.assertRaises(ValueError):
            fit([], 'A')

    def test_bends_preserved(self):
        p = [(x, round(20*math.sin(x/12))) for x in range(100)]
        for mode in 'CD':
            result = fit(p, mode)
            self.assertEqual(result, fit(p, mode))
            self.assertEqual((result[0], result[-1]), (p[0], p[-1]))
            self.assertTrue(4 <= len(result) < len(p))
            self.assertGreater(max(y for x, y in result), 18)
            self.assertLess(min(y for x, y in result), -18)

    def test_right_angle(self):
        p = [(0, 0), (0, 5), (0, 10), (4, 10), (20, 10)]
        self.assertEqual(fit(p, 'D'), [(0, 0), (0, 10), (20, 10)])

    def test_adaptive_chords(self):
        knots = [0j]
        _flatten(0j, 20j, 20+20j, 20, knots)
        self.assertGreater(len(knots), 3)
        for i in range(101):
            t = i/100
            p = 3*(1-t)**2*t*20j + 3*(1-t)*t*t*(20+20j) + t**3*20
            self.assertLessEqual(min(_distance(p, a, b)
                                     for a,b in zip(knots, knots[1:])), 0.75)
