import unittest
from run_s5_geo import reconstruct, split


class JoinTests(unittest.TestCase):
    def test_lines_and_protected_turns_after_rounding(self):
        straight = [(x, 0) for x in range(21)]
        corner = straight + [(20, y) for y in range(1, 21)]
        for mode in 'ABCD':
            with self.subTest(mode=mode):
                self.assertEqual(reconstruct(list(split(straight)), mode), [(0, 0), (20, 0)])
                self.assertEqual(reconstruct(list(split(corner)), mode),
                                 [(0, 0), (20, 0), (20, 20)])
