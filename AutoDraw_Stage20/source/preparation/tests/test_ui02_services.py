"""UI-02 contracts without Tk windows, physical input, Firefox or a real server."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from brush_calibration import CalibrationService, BrushCalibrationError
from firefox_monitor_session import FirefoxMonitorError
from monitor_session import BridgeSession, connected_monitor_session, telemetry_ready


class Services(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.session = BridgeSession(self.root)
        self.screen = (1920, 1080)
        self.changed = Mock()
        self.cal = CalibrationService(self.root / 'brush.json', lambda: self.screen,
                                      on_screen_change=self.changed)
        self.data = {
            'session_id': 'test',
            'bridge_configuration': {'inputTelemetry': {'requested': True, 'enabled': True}},
            'bridge_diagnostics': {'last_monitor_status': {
                'version': '0.2.4', 'inputTelemetryEnabled': True,
            }},
        }

    def test_one_process_and_fixed_mode(self):
        batch = self.root / 'app/source/game_monitor/start_game_monitor_bridge.bat'
        batch.parent.mkdir(parents=True)
        batch.touch()
        with patch('monitor_session.monitor_directory', return_value=batch.parent), \
                patch('platform.system', return_value='Windows'), patch('subprocess.Popen') as spawn:
            spawn.return_value.poll.return_value = None
            self.assertTrue(self.session.start('https://example.org/', telemetry=True))
            self.assertFalse(self.session.start('https://example.org', telemetry=True))
            with self.assertRaises(ValueError):
                self.session.start('https://example.org', telemetry=False)
            with self.assertRaises(ValueError):
                self.session.start('https://other.example.org', telemetry=True)
            spawn.assert_called_once()
            self.assertEqual(spawn.call_args.args[0][-1], 'true')
            self.assertTrue(Path(spawn.call_args.kwargs['cwd']).samefile(self.root))
            self.assertTrue(self.session.running)
            self.assertFalse(self.session.bridge_snippet_path.exists())

    def test_packaged_monitor_and_workdir(self):
        folder = self.root / 'game_monitor'
        folder.mkdir()
        (folder / 'start_game_monitor_bridge.bat').touch()
        (folder / 'game_monitor.js').write_text('monitor', encoding='utf-8')
        with patch('sys.frozen', True, create=True), patch('sys.executable', str(self.root / 'app.exe')), \
                patch('platform.system', return_value='Windows'), patch('subprocess.Popen') as spawn:
            self.session.start('https://example.org', telemetry=False)
            self.assertEqual(spawn.call_args.args[0][-1], 'false')
            self.assertTrue(Path(spawn.call_args.kwargs['cwd']).samefile(self.root))
            self.assertEqual(self.session.read_monitor(), 'monitor')

    def test_stale_or_unfinished_snippet(self):
        path = self.root / 'snippet.js'
        self.session.bridge_snippet_path = path
        self.session.bridge_process = Mock()
        self.session.bridge_process.poll.return_value = None
        path.write_text('new WebSocket(__AUTODRAW_BRIDGE_TOKEN__)', encoding='utf-8')
        with self.assertRaises(FirefoxMonitorError):
            self.session.read_snippet()
        path.write_text('new WebSocket("test")', encoding='utf-8')
        self.assertEqual(self.session.read_snippet(), 'new WebSocket("test")')
        self.session.bridge_process.poll.return_value = 0
        with self.assertRaises(FileNotFoundError):
            self.session.read_snippet()

    def test_connection_requires_unambiguous_live_board_and_matching_session(self):
        folder = self.root / 'test'
        folder.mkdir()
        (folder / 'session.json').write_text(json.dumps(self.data), encoding='utf-8')
        with patch('brush_radius_feedback.read_active_bridge_geometry') as read:
            for value in (None, {'board_detected': True, 'session_id': 'test', 'board_ambiguous': True}):
                read.return_value = value
                with self.assertRaises(ValueError):
                    connected_monitor_session(self.root)
            read.return_value = {'board_detected': True, 'session_id': 'test'}
            self.assertEqual(connected_monitor_session(self.root), 'test')
            self.data['session_id'] = 'other'
            (folder / 'session.json').write_text(json.dumps(self.data), encoding='utf-8')
            with self.assertRaises(ValueError):
                connected_monitor_session(self.root)

    def test_telemetry_needs_both_sides_and_version(self):
        self.assertTrue(telemetry_ready(self.data))
        for fields in (self.data['bridge_configuration']['inputTelemetry'],
                       self.data['bridge_diagnostics']['last_monitor_status']):
            for key in fields:
                saved = fields[key]
                fields[key] = False
                self.assertFalse(telemetry_ready(self.data))
                fields[key] = saved
        self.assertFalse(telemetry_ready({'bridge_configuration': None}))

    def configure(self):
        p = self.cal.profile
        p['brush_control_mode'] = 'slider'
        for key, x in [('clear_board', 20), ('brush_slider_value_1', 30), ('brush_slider_value_30', 100)]:
            p['points'][key] = dict(x=x, y=50)
            p['status']['points'][key] = 'set'
        for key in ['board_area', 'paint_meter_area']:
            p['regions'][key] = dict(x=10, y=15, width=460, height=240)
            p['status']['regions'][key] = 'verified'
        self.cal.dirty = True

    def test_shared_draft_and_detached_capture(self):
        self.configure()
        self.assertIsNone(self.cal.get_experiment_capture_config())
        self.assertIsNone(self.cal.get_series_clear_config())
        self.assertEqual(self.cal.get_brush_control()['mode'], 'unsaved')
        self.cal.save()
        self.assertEqual(self.cal.get_brush_control()['start'], [100, 50])
        self.assertEqual(self.cal.get_brush_control()['end'], [30, 50])
        self.assertEqual(self.cal.get_series_clear_config()['regions'], {})
        capture = self.cal.get_experiment_capture_config()
        capture['regions']['board_area']['x'] = 42
        self.assertEqual(self.cal.get_board_area()['x'], 10)

    def test_resolution_change_blocks_stale_coordinates(self):
        self.configure()
        self.cal.save()
        self.screen = (1280, 720)
        self.assertIsNone(self.cal.get_board_area())
        self.assertTrue(self.cal.dirty)
        self.cal.save()
        self.assertIsNone(self.cal.get_board_area())
        self.assertIsNone(self.cal.get_series_clear_config())
        self.assertNotIn('start', self.cal.get_brush_control())
        self.changed.assert_called_once_with()

    def test_failed_load_preserves_profile(self):
        self.configure()
        self.cal.save()
        path = self.cal.profile_path
        bad = self.root / 'other.json'
        bad.write_text('{}', encoding='utf-8')
        with self.assertRaises(BrushCalibrationError):
            self.cal.load(bad)
        self.assertEqual(self.cal.profile_path, path)
        self.assertEqual(self.cal.get_canvas_size(), (460, 240))
        self.assertFalse(self.cal.load(path))

    def test_invalid_scale_blocks_access_until_corrected(self):
        self.configure()
        self.cal.save()
        form = dict(self.cal.profile['environment'], brush_control_mode='slider', windows_scale_percent=501)
        with self.assertRaises(BrushCalibrationError):
            self.cal.save(form=form)
        self.assertIsNone(self.cal.profile['environment']['windows_scale_percent'])
        self.assertIsNone(self.cal.get_board_area())
        self.assertIsNone(self.cal.get_canvas_size())
        self.assertIsNone(self.cal.get_experiment_capture_config())
        self.assertIsNone(self.cal.get_series_clear_config())
        self.assertFalse(self.cal.is_ready()[0])
        self.assertEqual(self.cal.get_brush_control()['mode'], 'unsaved')
        form['windows_scale_percent'] = 125
        self.cal.save(form=form)
        self.assertEqual(self.cal.get_canvas_size(), (460, 240))
        self.cal.profile['environment']['windows_scale_percent'] = 501
        self.assertEqual(self.cal.is_ready(), (False, ['invalid_profile']))
        self.assertIsNone(self.cal.get_board_area())
        self.assertEqual(self.cal.get_brush_control()['mode'], 'unsaved')
