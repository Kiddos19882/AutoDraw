"""Fresh-process recovery from the repository alone, without chat history."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from icm_query import impact
from icm_ledger import historical_tasks, SERIES
from icm_inventory import classify

CASES = [
    ('Продолжай проект', 'docs/TASKS.md', ['ENGINE-001', 'визуальную оценку']),
    ('На каком этапе остановились?', 'docs/PROJECT_STATUS.md', ['GEO1', 'V5-T4', 'V5-T3', 'PARTIAL']),
    ('Продолжай оптимизацию V5', 'S5/vertices/CONTEXT.md', ['T2', 'открытость', 'бюджета']),
    ('Как был получен Strong?', 'experiments/CONTEXT.md', ['A27', 'c32b405f', '29111']),
    ('Какие варианты пользователь одобрил?', 'experiments/CONTEXT.md', ['R2/T10', 'DEC-067', 'Симуляция']),
    ('Почему отклонили определённый алгоритм?', 'REJECTED.md', ['V4-T2', 'leakage', '5/5']),
    ('Как изменить исполнитель мыши?', 'executor/CONTEXT.md', ['mouse_executor.py', 'калибровка', 'test_execution_hardening']),
    ('Как рассчитывается CHALK?', 'live/CONTEXT.md', ['post.pointCount', 'pre.pointCount', 'UNKNOWN']),
    ('Какие тесты запустить после изменения DrawingPlan?', 'geometry_models/CONTEXT.md',
     ['test_drawing_plan.py', 'validate_bounds', 'Stage6']),
    ('Как устроена подготовка изображения?', 'preparation/CONTEXT.md', ['brush_planner.py', 'Stage6']),
    ('Как работает Game Monitor?', 'game_monitor/CONTEXT.md', ['RunRecorder', 'WebSocket', 'session/run']),
    ('Что произойдёт при изменении палитры?', 'data/CONTEXT.md', ['128', 'color32', 'SHA']),
    ('Как собрать приложение Windows?', 'build/CONTEXT.md', ['build_windows.bat', 'smoke_test_portable.py']),
    ('Какие исследования уже проводились?', 'experiments/CONTEXT.md', ['V5-T3', 'V4-T2', 'A39']),
    ('Какие ограничения нельзя нарушать?', 'ENGINEERING_INVARIANTS.md', ['INV-012', 'INV-002']),
]


class Recovery(unittest.TestCase):
    def test_repository_only(self):
        for n, (question, suffix, facts) in enumerate(CASES, 1):
            with self.subTest(scenario=n):
                raw = subprocess.check_output(
                    [sys.executable, '-X', 'utf8', str(ROOT/'tools/check_icm.py'), '--context', question],
                    cwd=ROOT.parent)
                result = json.loads(raw)
                sources = result['sources']
                selected = [s for path, s in sources.items() if path.endswith(suffix)]
                self.assertEqual(1, len(selected), suffix)
                for fact in facts:
                    self.assertIn(fact, selected[0])
                self.assertFalse(any('HISTORY_' in p for p in sources))
                self.assertIn('E4', sources['AutoDraw_Stage20/docs/PROJECT_STATUS.md'])
                print('ICM recovery', n, suffix, result['documents'], result['characters'])

    def test_review_preserves_unresolved(self):
        rows = historical_tasks(ROOT/'docs')
        self.assertEqual(387, len({r['id'] for r in rows}))
        self.assertEqual('REVIEW_RUNTIME', rows[0]['status'])
        self.assertEqual('BLOCKED', rows[378]['status'])

    def test_no_rgb_metric_as_experiment(self):
        self.assertIsNone(SERIES.search('A18.219417/B20.0309'))
        self.assertEqual('A15.1', SERIES.search('A15.1 R2').group())
        self.assertEqual('V5-T4', SERIES.search('V5-T4 / T4.1').group())

    def test_impact_cycle(self):
        data = dict(objects={'x.py': dict(consumers=['t.py']),
                             't.py': dict(consumers=['x.py'], dependencies=[('x.py', 'import')])},
                    workflows={}, symbols={})
        self.assertEqual(['t.py'], list(impact(data, 'x.py')['via']))

    def test_unmapped_module(self):
        self.assertEqual('unmapped', classify('AutoDraw_Stage20/new_package/start.py')[0])
