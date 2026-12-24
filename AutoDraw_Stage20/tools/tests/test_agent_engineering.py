import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_engineering as backend
from icm_query import context


class Engineering(unittest.TestCase):
    def test_routes(self):
        for role, aliases in [('ALGORITHM_ENGINEER', ('Algorithm Engineer', 'OpenEvolve', 'инженер алгоритмов')),
                              ('CODE_REVIEWER', ('Code Reviewer', 'PR-Agent', 'ревью кода'))]:
            for alias in (*aliases, role):
                with self.subTest(alias=alias):
                    sources = context(Path(__file__).resolve().parents[2], alias)['sources']
                    prefix = 'AutoDraw_Stage20/docs/icm/agents/'
                    self.assertIn(prefix + 'CONTEXT.md', sources)
                    self.assertIn(prefix + role + '.md', sources)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.source = root / 'input file'
        self.source.write_text('example')
        self.out = root / 'new'
        self.review = ['review', '--diff', str(self.source), '--output', str(self.out)]
        self.evolve = ['evolve', '--seed', str(self.source), '--evaluator', str(self.source),
                       '--config', str(self.source), '--output', str(self.out), '--iterations', '2']
        runner = patch.object(backend.subprocess, 'run')
        self.run_backend = runner.start()
        self.addCleanup(runner.stop)

    def test_preview(self):
        for args, module in [(self.review, 'pr_agent.cli'), (self.evolve, 'openevolve.cli')]:
            with patch('sys.stdout', new_callable=io.StringIO) as stream:
                backend.main(args)
                cmd = json.loads(stream.getvalue())
                self.assertEqual(cmd[1:4], ['-I', '-m', module])
                self.assertIn(str(self.source.resolve()), cmd)
        self.run_backend.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_exact_execute_required(self):
        with patch("sys.stderr", new_callable=io.StringIO):
            for args in (self.review, self.evolve):
                with self.assertRaises(SystemExit):
                    backend.main(args + ["--ex"])
        self.run_backend.assert_not_called()

    def test_bad_output_parent(self):
        with patch('sys.stderr', new_callable=io.StringIO), patch('sys.stdout', new_callable=io.StringIO) as stream:
            for args in (self.review, self.evolve):
                for parent in (self.source, self.out):
                    for flags in ([], ['--execute']):
                        argv = args.copy()
                        argv[argv.index('--output') + 1] = str(parent / 'result')
                        with self.subTest(argv=argv, flags=flags), self.assertRaises(SystemExit):
                            backend.main(argv + flags)
        self.assertEqual(stream.getvalue(), '')
        self.run_backend.assert_not_called()

    def test_invalid_inputs(self):
        with patch('sys.stderr', new_callable=io.StringIO):
            for args in (self.evolve[:-1] + ['0'], self.review[:-1] + [str(self.source)],
                         self.review[:-1] + [str(backend.REPO / 'unexpected')]):
                with self.assertRaises(SystemExit):
                    backend.main(args)
            self.source.unlink()
            with self.assertRaises(SystemExit):
                backend.main(self.review + ['--execute'])
        self.run_backend.assert_not_called()

    @patch('sys.stdout', new_callable=io.StringIO)
    def test_review(self, stream):
        self.run_backend.side_effect = lambda *a, **kw: self.out.write_text('{"review":{}}')
        backend.main(self.review + ['--execute'])
        cmd = self.run_backend.call_args.args[0]
        self.assertEqual(cmd[4:], ['--diff-file', str(self.source.resolve()), '--json-output',
                                   str(self.out.resolve()), 'review'])

    @patch('sys.stdout', new_callable=io.StringIO)
    def test_missing_evolution_results(self, stream):
        with patch('sys.stderr', new_callable=io.StringIO), self.assertRaises(SystemExit):
            backend.main(self.evolve + ['--execute'])
        self.run_backend.assert_called_once()
