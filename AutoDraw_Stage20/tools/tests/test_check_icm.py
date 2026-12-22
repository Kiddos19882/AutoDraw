import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_icm import CONTROL, reachable, state_errors


class Recovery(unittest.TestCase):
    def setUp(self):
        self.pages = {key: 'Фокус — ENGINE-001 / S5 / V5-T3\n' for key in CONTROL}
        self.pages['PROJECT_STATUS'] += '[T3](TEST_RESULTS.md#v5-t3)'
        self.pages['TASKS'] += '- [ ] **ENGINE-001** — review'
        self.registry = '| V5-T3 | [T3](../../TEST_RESULTS.md#v5-t3) |'
        self.results = '## V5-T3\nENGINE-001 S5'

    def check(self):
        return state_errors(self.pages, self.registry, self.results)

    def test_recovery(self):
        self.assertEqual([], self.check())

    def test_old_roadmap(self):
        self.pages['ROADMAP'] = self.pages['ROADMAP'].replace('S5', 'S4')
        self.assertTrue(self.check())

    def test_closed(self):
        self.pages['TASKS'] += '\n- [x] stale'
        self.assertTrue(self.check())

    def test_stale_registry(self):
        self.registry = self.registry.replace('V5-T3', 'V4-T2')
        self.assertTrue(self.check())

    def test_duplicate_id(self):
        self.registry += '\n' + self.registry
        self.assertTrue(self.check())

    def test_new_result(self):
        self.results = '## V6\n' + self.results
        self.assertTrue(self.check())

    def test_cycle_and_orphan(self):
        graph = {'entry': ['S5'], 'S5': ['entry'], 'old': []}
        self.assertEqual({'entry', 'S5'}, reachable(graph, 'entry'))
