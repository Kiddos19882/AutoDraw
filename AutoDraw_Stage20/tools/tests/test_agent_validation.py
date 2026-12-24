import sys
import unittest
from pathlib import Path

import test_agent_review as fixtures

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_review import prepare, read, write
from agent_validation import record, scientific, visual


class Reports(unittest.TestCase):
    def setUp(self):
        self.p = fixtures.Pairs()
        self.p.setUp()
        self.addCleanup(self.p.doCleanups)
        self.root = self.p.out
        prepare(self.p.pairs, self.root)
        self.key = read(self.root / 'key.json')['scenes']
        self.token, = self.key
        self.vote = dict(status='PASS', choice='A', contours='edge', fill='gap',
                         confidence='low', details='loss', limitations='scale')
        self.finding = dict(run='2', github_sha='2'*40, alternative='budget', check='repeat',
                            chalk='UNKNOWN', claims=[dict(claim='errors', source='native',
                            level='E3', status='PARTIAL', method='count', limitations='sample')])
        self.v, self.s = self.root / 'v.json', self.root / 's.json'
        write(self.v, {self.token: self.vote})
        write(self.s, {'example': self.finding})

    def test_history_and_discrepancy(self):
        first = record(self.root, self.v, self.s)
        second = record(self.root, self.v, self.s)
        self.assertNotEqual(first, second)
        result = read(first / 'summary.json')['scenes']['example']
        self.assertEqual(self.key[self.token]['A'], result['choice'])
        self.assertEqual({'original': 3, 'rescored': 4}, result['baseline_differences']['errors'])

    def test_corrupt_not_tie(self):
        self.v.write_text('{"key":1,"key":2}')
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            record(self.root, self.v, self.s)
        attempt, = (self.root / 'attempts').iterdir()
        self.assertTrue((attempt / 'invalid.json').exists())
        self.assertFalse((attempt / 'summary.json').exists())

    def test_false_tie(self):
        visual(dict(status='BLOCKED', choice=None, reason='missing'))
        visual(dict(self.vote, choice='tie'))
        for status in ('FAIL', 'UNKNOWN', 'BLOCKED'):
            with self.assertRaises(ValueError):
                visual(dict(status=status, choice='tie', reason='error'))

    def test_invalid_claims(self):
        for patch in [dict(run='3'), dict(github_sha='0'*40), dict(chalk=5990),
                      dict(claims=[]), dict(claims=self.finding['claims'] * 2),
                      dict(claims=[dict(self.finding['claims'][0], level='E5')])]:
            with self.assertRaises(ValueError):
                scientific(dict(self.finding, **patch), self.key[self.token]['candidate'])

    def test_changed_png(self):
        (self.root / 'blind' / self.token / 'A.png').write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError, 'PNG changed'):
            record(self.root, self.v, self.s)

    def test_swapped_key(self):
        scene = self.key[self.token]
        scene['A'] = 'baseline' if scene['A'] == 'candidate' else 'candidate'
        (self.root / 'key.json').unlink()
        write(self.root / 'key.json', dict(version=1, scenes=self.key))
        with self.assertRaisesRegex(ValueError, 'label mismatch'):
            record(self.root, self.v, self.s)

    def test_wrong_batch(self):
        self.v.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'visual scenes'):
            record(self.root, self.v, self.s)
