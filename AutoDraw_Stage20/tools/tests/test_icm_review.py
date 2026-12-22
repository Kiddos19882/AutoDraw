import ast
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from icm_review import adapter, data_role, role, shared_target, scope_guide, correlate
from icm_inventory import classify


class Review(unittest.TestCase):
    def test_storage_scope(self):
        self.assertEqual('ARCHIVED', data_role('data/runtime/current_brush_behavior_test.json')[0])
        self.assertEqual('UNKNOWN', data_role('data/new/session.json')[0])
        self.assertEqual('UNKNOWN', data_role('data/renderer_result/program.exe')[0])
        self.assertEqual('EXPERIMENTAL', data_role('data/test_monitor/create.bat')[0])
        self.assertEqual('LEGACY', classify('AutoDraw_Stage20/data/a,b,c -test/fps.js')[1])

    def test_reexports_require_equality_and_unique_provider(self):
        src = "from root import A\n__all__ = ['A']"
        one = adapter(ast.parse(src))
        self.assertIsNone(adapter(ast.parse(src+'\nA = 2')))
        self.assertIsNone(adapter(ast.parse(src+'\nrun()')))
        pair = dict(x=one, y=one)
        self.assertEqual('a', shared_target(pair, pair, {'root': {'a'}}))
        self.assertIsNone(shared_target(pair, pair, {'root': {'a', 'b'}}))
        pair['y'] = adapter(ast.parse(src.replace('root', 'other')))
        self.assertIsNone(shared_target(pair, pair, {'root': {'a'}}))

    def test_discovery_is_not_usage(self):
        self.assertEqual('unresolved', role('test_fake.py', ast.parse('pass'), None))
        self.assertEqual('standalone entry point',
                         role('x.py', ast.parse("if __name__ == '__main__': main()"), None))

    def test_scope_boundary(self):
        self.assertNotEqual(scope_guide(280), scope_guide(281))
        with self.assertRaises(ValueError):
            scope_guide(388)

    def test_evidence_is_not_closure(self):
        records = [dict(locator='D#L2', runs=['123456789'], sha=[], source='D', title='A21 FAIL')]
        rows = [dict(scope=scope_guide(1), text=text, section='', status='REVIEW_RUNTIME')
                for text in ['CI123456789', 'A21', 'unspecified']]
        correlate(rows, records)
        self.assertEqual(['DIRECT_REFERENCE', 'TOPIC_ONLY', 'NO_MATCH'], [x['correlation'] for x in rows])
        self.assertTrue(all(x['status'] == 'REVIEW_RUNTIME' for x in rows))

    def test_administrative_reference_cannot_fill_experiment_gap(self):
        from icm_ledger import missing_series
        note = dict(source='WORK_LOG.md', tags=['A25'], mentions=['A25'])
        run = dict(source='TEST_RESULTS.md', tags=['A24'], mentions=[])
        gaps = missing_series([note, run])
        self.assertIn(25, gaps)
        self.assertNotIn(24, gaps)
