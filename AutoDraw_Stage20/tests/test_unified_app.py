from __future__ import annotations

import json
import os
import tempfile
import tkinter as tk
from tkinter import ttk
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace
import threading

from PIL import Image, ImageDraw

import numpy as np
import pyautogui
import integrated_app
from stage8_optimizer import build_scanline_plan, save_plan
from models import DrawingPlan
from stage6_execute_plan import TargetArea
from paint_limit_test import build_paint_limit_test_plan
from color_scanline import save_color_scanline_plan
from palette_detection import create_palette_document
from palette_profiles import create_palette_profile
from chalk_fill_matrix import build_fill001_matrix
from chalk_fill_execution import prepare_fill001_single_task_plan


class UnifiedAppCoreTests(unittest.TestCase):
    def setUp(self):
        self._data_tempdir = tempfile.TemporaryDirectory(prefix="AutoDraw isolated UI data ")
        self._environment_patch = patch.dict(os.environ)
        self._environment_patch.start()
        self._test_data_paths = integrated_app.configure_environment(self._data_tempdir.name)
        self._data_paths_patch = patch.object(integrated_app, "DATA_PATHS", self._test_data_paths)
        self._data_paths_patch.start()

    def tearDown(self):
        self._data_paths_patch.stop()
        self._environment_patch.stop()
        self._data_tempdir.cleanup()

    def test_ui03_legacy_buttons_bind_independent_keys(self):
        from chalk_fill_ui import Fill001Tab
        tab = object.__new__(Fill001Tab)
        tab.start_a28_live = Mock()
        with patch("chalk_fill_ui.ttk.Button") as button:
            tab._build_frozen_buttons(Mock())
        tab.start_a28_live.assert_not_called()
        for call in button.call_args_list:
            call.kwargs["command"]()
        self.assertEqual([call.args[0] for call in tab.start_a28_live.call_args_list],
                         ["A32", "A34", "A36", "A38", "A41", "STRONG", "STRONG14000", "A27V4"])

    def test_ui03_preview_cannot_open_zip_or_claim_stage6(self):
        from chalk_fill_ui import Fill001Tab
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        executor = object.__new__(integrated_app.Stage6App)
        executor._start_isolated_stage6_worker = Mock()
        with patch("chalk_fill_ui.filedialog.askopenfilename") as dialog:
            for key in ("GEO1-E-HOME", "BOARD-CLOSED-01-CW", "unknown"):
                with self.subTest(key=key):
                    with self.assertRaises(ValueError):
                        tab.start_a28_live(key)
                    with self.assertRaises(ValueError):
                        executor.start_a28_single_run(
                            paths=[], profile={}, raw_brush_control={}, driver=None,
                            bridge_root=Path("unused"), session_id="test", output_dir=Path("unused"),
                            stop_event=threading.Event(), log=Mock(), experiment=key,
                        )
        dialog.assert_not_called()
        executor._start_isolated_stage6_worker.assert_not_called()

    def test_a28_automatically_reads_saved_tab3_profile(self):
        from palette_detection_ui import PaletteDetectionTab
        from palette_profiles import PaletteProfileError, save_palette_profile

        tab = object.__new__(PaletteDetectionTab)
        tab.store_dir = self._test_data_paths["palettes"]
        tab.profile_dir = tab.store_dir / "profiles"
        tab.profile_dir.mkdir(parents=True, exist_ok=True)
        tab.active_profile_path = None
        tab.active_path = None
        document = create_palette_document(
            [dict(name="Gray", hex="#EEEEEE", rgb=[238, 238, 238],
                  screen_x=20, screen_y=20, local_x=10, local_y=10,
                  source="confirmed")],
            screen_size=(120, 90), region=dict(x=10, y=10, width=40, height=30),
        )
        profile = create_palette_profile(document, "Saved")
        with self.assertRaises(PaletteProfileError):
            tab.get_saved_execution_profile()
        first = save_palette_profile(tab.profile_dir / "saved.json", profile)
        path, loaded = tab.get_saved_execution_profile()
        self.assertEqual(path, first)
        self.assertEqual(loaded, profile)
        second = save_palette_profile(tab.profile_dir / "other.json", profile)
        with self.assertRaises(PaletteProfileError):
            tab.get_saved_execution_profile()
        tab.active_profile_path = second
        self.assertEqual(tab.get_saved_execution_profile()[0], second)
        second.unlink()
        with self.assertRaises(PaletteProfileError):
            tab.get_saved_execution_profile()

    def test_a28_ui_uses_only_archive_dialog_and_tab3_profile(self):
        from chalk_fill_ui import Fill001Tab
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab._finish_a28_startup = Mock()
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="a31.zip") as dialog, \
             patch("engine001_a32_live.load_plan", return_value=([], b"", b"")), \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=False), \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live()
        dialog.assert_called_once()
        tab.get_a28_palette_profile.assert_called_once()
        gate.assert_called_once_with([], {"colors": [1]})
        error.assert_not_called()

    def test_a34_ui_uses_rdp2_archive_and_separate_startup_report(self):
        from chalk_fill_ui import Fill001Tab
        from engine001_a34_live import report_identity
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.output_dir = Path(self._data_tempdir.name)
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab.start_firefox_monitor = Mock()
        paths = [{"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}]}]
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="a33.zip") as dialog, \
             patch("engine001_a34_live.load_plan", return_value=(paths, b"rdp2", b"a31")) as load, \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=True), \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live("A34")
        self.assertIn("A34", dialog.call_args.kwargs["title"])
        load.assert_called_once_with("a33.zip")
        gate.assert_called_once_with(paths, {"colors": [1]})
        error.assert_not_called()
        tab.start_firefox_monitor.assert_called_once_with()
        pending_paths, out, _, _, experiment = tab._a28_pending
        self.assertIs(pending_paths, paths)
        self.assertEqual(experiment, "A34")
        self.assertEqual(out.parent.name, "engine001_s5_a34_native")
        self.assertEqual((out / "a33-rdp2-native-reference.png").read_bytes(), b"rdp2")
        self.assertEqual((out / "a31-native-control.png").read_bytes(), b"a31")
        tab._finish_a28_startup("test")
        report = json.loads((out / "report.json").read_text("utf-8"))
        self.assertEqual({k: report[k] for k in report_identity()}, report_identity())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["exact_CHALK"])
        self.assertIsNone(tab._a28_pending)

    def test_a36_ui_uses_rdp3_archive_and_separate_startup_report(self):
        from chalk_fill_ui import Fill001Tab
        from engine001_a36_live import report_identity
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.output_dir = Path(self._data_tempdir.name)
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab.start_firefox_monitor = Mock()
        paths = [{"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}]}]
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="a35.zip") as dialog, \
             patch("engine001_a36_live.load_plan", return_value=(paths, b"rdp3", b"rdp2")) as load, \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=True), \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live("A36")
        self.assertIn("A36", dialog.call_args.kwargs["title"])
        load.assert_called_once_with("a35.zip")
        gate.assert_called_once_with(paths, {"colors": [1]})
        error.assert_not_called()
        tab.start_firefox_monitor.assert_called_once_with()
        pending_paths, out, _, _, experiment = tab._a28_pending
        self.assertIs(pending_paths, paths)
        self.assertEqual(experiment, "A36")
        self.assertEqual(out.parent.name, "engine001_s5_a36_native")
        self.assertEqual((out / "a35-rdp3-native-reference.png").read_bytes(), b"rdp3")
        self.assertEqual((out / "rdp2-native-control.png").read_bytes(), b"rdp2")
        tab._finish_a28_startup("test")
        report = json.loads((out / "report.json").read_text("utf-8"))
        self.assertEqual({k: report[k] for k in report_identity()}, report_identity())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["exact_CHALK"])
        self.assertIsNone(tab._a28_pending)

    def test_a38_ui_uses_combined_endpoint_archive_and_separate_startup_report(self):
        from chalk_fill_ui import Fill001Tab
        from engine001_a38_live import report_identity
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.output_dir = Path(self._data_tempdir.name)
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab.start_firefox_monitor = Mock()
        paths = [{"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}]}]
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="a37.zip") as dialog, \
             patch("engine001_a38_live.load_plan", return_value=(paths, b"combined-endpoint", b"rdp3")) as load, \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=True), \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live("A38")
        self.assertIn("A38", dialog.call_args.kwargs["title"])
        load.assert_called_once_with("a37.zip")
        gate.assert_called_once_with(paths, {"colors": [1]})
        error.assert_not_called()
        tab.start_firefox_monitor.assert_called_once_with()
        pending_paths, out, _, _, experiment = tab._a28_pending
        self.assertIs(pending_paths, paths)
        self.assertEqual(experiment, "A38")
        self.assertEqual(out.parent.name, "engine001_s5_a38_native")
        self.assertEqual((out / "a37-combined-endpoint-native-reference.png").read_bytes(), b"combined-endpoint")
        self.assertEqual((out / "rdp3-native-control.png").read_bytes(), b"rdp3")
        tab._finish_a28_startup("test")
        report = json.loads((out / "report.json").read_text("utf-8"))
        self.assertEqual({k: report[k] for k in report_identity()}, report_identity())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["exact_CHALK"])
        self.assertIsNone(tab._a28_pending)

    def test_a41_ui_uses_local2_archive_and_separate_startup_report(self):
        from chalk_fill_ui import Fill001Tab
        from engine001_a41_live import report_identity
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.output_dir = Path(self._data_tempdir.name)
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab.start_firefox_monitor = Mock()
        paths = [{"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}]}]
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="a40.zip") as dialog, \
             patch("engine001_a41_live.load_plan", return_value=(paths, b"local2", b"a38")) as load, \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=True) as confirm, \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live("A41")
        self.assertIn("A41", dialog.call_args.kwargs["title"])
        load.assert_called_once_with("a40.zip")
        gate.assert_called_once_with(paths, {"colors": [1]})
        error.assert_not_called()
        self.assertIn("5990/6000", confirm.call_args.args[1])
        self.assertIn("резерв 10 CHALK", confirm.call_args.args[1])
        tab.start_firefox_monitor.assert_called_once_with()
        pending_paths, out, _, _, experiment = tab._a28_pending
        self.assertIs(pending_paths, paths)
        self.assertEqual(experiment, "A41")
        self.assertEqual(out.parent.name, "engine001_s5_a41_native")
        self.assertEqual((out / "a40-local2-native-reference.png").read_bytes(), b"local2")
        self.assertEqual((out / "a38-native-control.png").read_bytes(), b"a38")
        tab._finish_a28_startup("test")
        report = json.loads((out / "report.json").read_text("utf-8"))
        self.assertEqual({k: report[k] for k in report_identity()}, report_identity())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["exact_CHALK"])
        self.assertIsNone(tab._a28_pending)

    def test_strong_ui_uses_original_archive_and_separate_startup_report(self):
        from chalk_fill_ui import Fill001Tab
        from engine001_strong_live import report_identity
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.output_dir = Path(self._data_tempdir.name)
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab.start_firefox_monitor = Mock()
        paths = [{"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}]}]
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="strong.zip") as dialog, \
             patch("engine001_strong_live.load_plan", return_value=(paths, b"strong", b"a27")) as load, \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=True) as confirm, \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live("STRONG")
        self.assertIn("STRONG", dialog.call_args.kwargs["title"])
        load.assert_called_once_with("strong.zip")
        gate.assert_called_once_with(paths, {"colors": [1]})
        error.assert_not_called()
        self.assertIn("5990/6000", confirm.call_args.args[1])
        self.assertIn("резерв 10 CHALK", confirm.call_args.args[1])
        tab.start_firefox_monitor.assert_called_once_with()
        pending_paths, out, _, _, experiment = tab._a28_pending
        self.assertIs(pending_paths, paths)
        self.assertEqual(experiment, "STRONG")
        self.assertEqual(out.parent.name, "engine001_s5_strong_native")
        self.assertEqual((out / "strong-native-reference.png").read_bytes(), b"strong")
        self.assertEqual((out / "a27-native-control.png").read_bytes(), b"a27")
        tab._finish_a28_startup("test")
        report = json.loads((out / "report.json").read_text("utf-8"))
        self.assertEqual({k: report[k] for k in report_identity()}, report_identity())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["exact_CHALK"])
        self.assertIsNone(tab._a28_pending)

    def test_strong14000_ui_uses_optimization_archive_and_separate_startup_report(self):
        from chalk_fill_ui import Fill001Tab
        from engine001_strong14000_live import report_identity
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.output_dir = Path(self._data_tempdir.name)
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab.start_firefox_monitor = Mock()
        paths = [{"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}]}]
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="strong.zip") as dialog, \
             patch("engine001_strong14000_live.load_plan", return_value=(paths, b"strong", b"a27")) as load, \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=True) as confirm, \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live("STRONG14000")
        self.assertIn("STRONG14000", dialog.call_args.kwargs["title"])
        load.assert_called_once_with("strong.zip")
        gate.assert_called_once_with(paths, {"colors": [1]})
        error.assert_not_called()
        self.assertIn("5990/6000", confirm.call_args.args[1])
        self.assertIn("резерв 10 CHALK", confirm.call_args.args[1])
        tab.start_firefox_monitor.assert_called_once_with()
        pending_paths, out, _, _, experiment = tab._a28_pending
        self.assertIs(pending_paths, paths)
        self.assertEqual(experiment, "STRONG14000")
        self.assertEqual(out.parent.name, "engine001_s5_strong14000_native")
        self.assertEqual((out / "strong14000-model-reference.png").read_bytes(), b"strong")
        self.assertEqual((out / "strong-original-native-control.png").read_bytes(), b"a27")
        tab._finish_a28_startup("test")
        report = json.loads((out / "report.json").read_text("utf-8"))
        self.assertEqual({k: report[k] for k in report_identity()}, report_identity())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["exact_CHALK"])
        self.assertIsNone(tab._a28_pending)

    def test_a27v4_ui_uses_frozen_archive_and_separate_startup_report(self):
        from chalk_fill_ui import Fill001Tab
        from engine001_a27_v4_live import report_identity
        tab = object.__new__(Fill001Tab)
        tab._firefox_thread = None
        tab.root = Mock()
        tab.output_dir = Path(self._data_tempdir.name)
        tab.get_a28_palette_profile = Mock(return_value=(Path("saved.json"), {"colors": [1]}))
        tab.brush_tab = Mock()
        tab.on_a28_run = Mock()
        tab.start_firefox_monitor = Mock()
        paths = [{"points": [{"x": 1, "y": 1}, {"x": 2, "y": 2}]}]
        with patch("chalk_fill_ui.filedialog.askopenfilename", return_value="A27-V4-5990-live.zip") as dialog, \
             patch("engine001_a27_v4_live.load_plan", return_value=(paths, b"v4", b"a27")) as load, \
             patch("engine001_a285_native.palette_targets") as gate, \
             patch("chalk_fill_ui.messagebox.askyesno", return_value=True) as confirm, \
             patch("chalk_fill_ui.messagebox.showerror") as error:
            tab.start_a28_live("A27V4")
        self.assertIn("A27V4", dialog.call_args.kwargs["title"])
        load.assert_called_once_with("A27-V4-5990-live.zip")
        gate.assert_called_once_with(paths, {"colors": [1]})
        error.assert_not_called()
        self.assertIn("5990/6000", confirm.call_args.args[1])
        self.assertIn("резерв 10 CHALK", confirm.call_args.args[1])
        self.assertIn("137 коротких", confirm.call_args.args[1])
        self.assertIn("MODEL_ONLY", confirm.call_args.args[1])
        tab.start_firefox_monitor.assert_called_once_with()
        pending_paths, out, _, _, experiment = tab._a28_pending
        self.assertIs(pending_paths, paths)
        self.assertEqual(experiment, "A27V4")
        self.assertEqual(out.parent.name, "engine001_s5_a27v4_native")
        self.assertEqual((out / "v4-model-reference.png").read_bytes(), b"v4")
        self.assertEqual((out / "a27-native-control.png").read_bytes(), b"a27")
        tab._finish_a28_startup("test")
        report = json.loads((out / "report.json").read_text("utf-8"))
        self.assertEqual({k: report[k] for k in report_identity()}, report_identity())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["exact_CHALK"])
        self.assertIsNone(tab._a28_pending)

    def test_a28_reuses_tab2_normalized_slider_and_shared_owner(self):
        executor=object.__new__(integrated_app.Stage6App)
        executor.running=False
        # Actual shared Tab 9 -> Tab 2 path, including unequal Y coordinates.
        class Var:
            def __init__(self, value=None): self.value=value
            def set(self, value): self.value=value
            def get(self): return self.value
        for name, value in (
            ("brush_slider_x_min_var", ""), ("brush_slider_x_max_var", ""),
            ("brush_slider_y_var", ""), ("brush_slider_initial_value_var", "30"),
            ("brush_slider_confirmed_var", False), ("brush_slider_status_var", ""),
        ):
            setattr(executor,name,Var(value))
        screen=SimpleNamespace(width=1920,height=1080)
        control=dict(mode="slider", start=[1200,800], end=[1450,802],
                     screen_size=dict(width=1920,height=1080))
        with patch("stage6_execute_plan.pyautogui.size",return_value=screen):
            self.assertTrue(executor.apply_brush_control_profile(control))
            track=executor._read_brush_slider_calibration(check_area=False)
            self.assertEqual((track["x_at_max"],track["x_at_min"],track["y"]),(1200,1450,801))
            executor.root=Mock()
            stop=threading.Event()
            executor.stop_event=stop
            with patch.object(executor,"_start_isolated_stage6_worker",return_value=True) as owner, \
                 patch("engine001_a285_native.NativeLiveReplay") as replay:
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                owner.call_args.args[0]()
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                self.assertEqual(replay.call_args.kwargs["raw_brush_control"],control)
                from engine001_a32_live import report_identity, validate_paths
                self.assertEqual(replay.call_args.kwargs["plan_identity"],report_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],validate_paths)
                self.assertIs(replay.call_args.args[2],stop)
                replay.return_value.run.assert_called_once_with([])
                replay.reset_mock()
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,experiment="A34",
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                self.assertEqual(owner.call_args.kwargs["label"], "A34 Stage6")
                owner.call_args.args[0]()
                from engine001_a34_live import report_identity as a34_identity, validate_paths as a34_validate
                self.assertEqual(replay.call_args.kwargs["plan_identity"],a34_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],a34_validate)
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                replay.return_value.run.assert_called_once_with([])
                replay.reset_mock()
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,experiment="A36",
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                self.assertEqual(owner.call_args.kwargs["label"], "A36 Stage6")
                owner.call_args.args[0]()
                from engine001_a36_live import report_identity as a36_identity, validate_paths as a36_validate
                self.assertEqual(replay.call_args.kwargs["plan_identity"],a36_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],a36_validate)
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                replay.return_value.run.assert_called_once_with([])
                replay.reset_mock()
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,experiment="A38",
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                self.assertEqual(owner.call_args.kwargs["label"], "A38 Stage6")
                owner.call_args.args[0]()
                from engine001_a38_live import report_identity as a38_identity, validate_paths as a38_validate
                self.assertEqual(replay.call_args.kwargs["plan_identity"],a38_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],a38_validate)
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                replay.return_value.run.assert_called_once_with([])
                replay.reset_mock()
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,experiment="A41",
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                self.assertEqual(owner.call_args.kwargs["label"], "A41 Stage6")
                owner.call_args.args[0]()
                from engine001_a41_live import report_identity as a41_identity, validate_paths as a41_validate
                self.assertEqual(replay.call_args.kwargs["plan_identity"],a41_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],a41_validate)
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                replay.return_value.run.assert_called_once_with([])
                replay.reset_mock()
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,experiment="STRONG",
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                self.assertEqual(owner.call_args.kwargs["label"], "STRONG Stage6")
                owner.call_args.args[0]()
                from engine001_strong_live import report_identity as strong_identity, validate_paths as strong_validate
                self.assertEqual(replay.call_args.kwargs["plan_identity"],strong_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],strong_validate)
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                replay.return_value.run.assert_called_once_with([])
                replay.reset_mock()
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,experiment="STRONG14000",
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                self.assertEqual(owner.call_args.kwargs["label"], "STRONG14000 Stage6")
                owner.call_args.args[0]()
                from engine001_strong14000_live import report_identity as strong_identity, validate_paths as strong_validate
                self.assertEqual(replay.call_args.kwargs["plan_identity"],strong_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],strong_validate)
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                replay.return_value.run.assert_called_once_with([])
                replay.reset_mock()
                self.assertTrue(executor.start_a28_single_run(
                    paths=[],profile={},raw_brush_control=control,driver=None,
                    bridge_root=Path("unused"),session_id="test",output_dir=Path("unused"),
                    stop_event=stop,log=lambda _:None,experiment="A27V4",
                ))
                self.assertIs(owner.call_args.kwargs["stop_event"],stop)
                self.assertEqual(owner.call_args.kwargs["label"], "A27V4 Stage6")
                owner.call_args.args[0]()
                from engine001_a27_v4_live import report_identity as v4_identity, validate_paths as v4_validate
                self.assertEqual(replay.call_args.kwargs["plan_identity"],v4_identity())
                self.assertIs(replay.call_args.kwargs["plan_validator"],v4_validate)
                self.assertEqual(replay.call_args.kwargs["brush_control"],track)
                replay.return_value.run.assert_called_once_with([])
        executor.running=True
        with self.assertRaises(RuntimeError):
            executor.start_a28_single_run(paths=[],profile={},raw_brush_control=control,
                driver=None,bridge_root=Path("unused"),session_id="test",
                output_dir=Path("unused"),stop_event=stop,log=lambda _:None)

    def test_environment_routes_both_workflows_to_shared_data(self):
        old_values = {key: os.environ.get(key) for key in (
            "AUTODRAW_ROOT", "AUTODRAW_APP_DIR", "AUTODRAW_DATA_DIR",
            "AUTODRAW_PROFILE_STORE_PATH", "AUTODRAW_PALETTES_DIR", "AUTODRAW_TARGET_PROFILE_PATH",
            "AUTODRAW_EXECUTION_SETTINGS_PATH", "AUTODRAW_PROJECTS_DIR",
            "AUTODRAW_RESULTS_DIR", "AUTODRAW_LOGS_DIR", "AUTODRAW_PALETTE_CONVERSIONS_DIR", "AUTODRAW_COLOR_PLANS_DIR",
            "AUTODRAW_PAINT_LIMIT_TESTS_DIR", "AUTODRAW_BRUSH_CALIBRATION_PATH",
        )}
        try:
            with tempfile.TemporaryDirectory(prefix="AutoDraw unified данные ") as temp:
                root = Path(temp)
                paths = integrated_app.configure_environment(root)
                self.assertEqual(Path(os.environ["AUTODRAW_APP_DIR"]), root.resolve())
                self.assertEqual(Path(os.environ["AUTODRAW_DATA_DIR"]), paths["root"])
                self.assertEqual(Path(os.environ["AUTODRAW_PROFILE_STORE_PATH"]), paths["profiles"] / "profiles.json")
                self.assertEqual(Path(os.environ["AUTODRAW_PALETTES_DIR"]), paths["palettes"])
                self.assertTrue(paths["palettes"].is_dir())
                self.assertEqual(Path(os.environ["AUTODRAW_RESULTS_DIR"]), paths["results"])
                self.assertTrue(paths["runtime"].is_dir())
                self.assertTrue(paths["palette_conversions"].is_dir())
                self.assertEqual(Path(os.environ["AUTODRAW_PALETTE_CONVERSIONS_DIR"]), paths["palette_conversions"])
                self.assertEqual(Path(os.environ["AUTODRAW_COLOR_PLANS_DIR"]), paths["color_plans"])
                self.assertTrue(paths["color_plans"].is_dir())
                self.assertEqual(Path(os.environ["AUTODRAW_PAINT_LIMIT_TESTS_DIR"]), paths["paint_limit_tests"])
                self.assertTrue(paths["paint_limit_tests"].is_dir())
                self.assertEqual(Path(os.environ["AUTODRAW_BRUSH_CALIBRATION_PATH"]), paths["brush_calibration"])
                self.assertEqual(paths["brush_calibration"], paths["profiles"] / "brush_paint_calibration.json")
                self.assertTrue(paths["profiles"].is_dir())
        finally:
            for key, value in old_values.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

    def test_preparation_plan_is_written_and_loadable_by_stage6_model(self):
        with tempfile.TemporaryDirectory(prefix="AutoDraw unified plan ") as temp:
            mask = Image.new("L", (8, 5), 255)
            ImageDraw.Draw(mask).rectangle((1, 2, 6, 2), fill=0)
            plan = build_scanline_plan(mask, row_step_px=1)
            destination = Path(temp) / "runtime" / "current_plan.json"
            actual = integrated_app.write_validated_execution_plan(plan, destination, save_plan, DrawingPlan)
            loaded = DrawingPlan.load(actual)
            self.assertEqual((loaded.width, loaded.height), (8, 5))
            self.assertEqual(loaded.stroke_count, 1)
            self.assertTrue(actual.is_file())
            self.assertFalse(list(actual.parent.glob("*.tmp.json")))

    def test_invalid_plan_does_not_replace_previous_execution_plan(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "current_plan.json"
            destination.write_text("user-owned previous plan", encoding="utf-8")
            with self.assertRaises(ValueError):
                integrated_app.write_validated_execution_plan({"strokes": []}, destination, save_plan, DrawingPlan)
            self.assertEqual(destination.read_text(encoding="utf-8"), "user-owned previous plan")

    def test_out_of_bounds_plan_does_not_replace_previous_execution_plan(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "current_plan.json"
            destination.write_text("keep this", encoding="utf-8")
            invalid = {
                "schema_version": 1,
                "name": "invalid bounds",
                "canvas": {"width": 3, "height": 3},
                "strokes": [{"name": "bad", "points": [{"x": -1, "y": 0}, {"x": 1, "y": 0}], "closed": False}],
            }
            with self.assertRaises(ValueError):
                integrated_app.write_validated_execution_plan(invalid, destination, save_plan, DrawingPlan)
            self.assertEqual(destination.read_text(encoding="utf-8"), "keep this")


    def test_transfer_button_loads_current_plan_into_executor_tab(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            previous_runtime = app.data_paths["runtime"]
            try:
                with tempfile.TemporaryDirectory(prefix="AutoDraw handoff ") as temp:
                    app.data_paths["runtime"] = Path(temp) / "runtime"
                    mask = Image.new("L", (10, 5), 255)
                    ImageDraw.Draw(mask).line((1, 2, 8, 2), fill=0, width=1)
                    app.workbench.plan = build_scanline_plan(mask, row_step_px=1)
                    app.workbench.quality_result = object()
                    app._transfer_plan_to_executor()
                    self.assertIsNotNone(app.executor.source_plan)
                    self.assertEqual((app.executor.source_plan.width, app.executor.source_plan.height), (10, 5))
                    self.assertEqual(app.notebook.select(), str(app.execution_tab))
                    self.assertTrue(app.executor.plan_path.is_file())
            finally:
                app.data_paths["runtime"] = previous_runtime
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_stage6_rejects_untransformed_logical_brush_source_plan(self):
        with tempfile.TemporaryDirectory(prefix="AutoDraw logical brush source ") as temp:
            source_path = Path(temp) / "logical-brush-plan.json"
            source_path.write_text(json.dumps({
                "coordinate_system": "logical_board_pixels",
                "canvas": {"width": 460, "height": 240},
                "strokes": [{
                    "name": "logical line",
                    "points": [{"x": 20, "y": 20}, {"x": 420, "y": 20}],
                    "closed": False,
                }],
            }), encoding="utf-8")
            executor = object.__new__(integrated_app.Stage6App)
            executor.running = False
            with self.assertRaisesRegex(ValueError, "исходный логический план Brush Test"):
                executor.load_plan_from_path(source_path)

    def test_brush_test_plan_transfers_to_existing_executor(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            app.executor.area = TargetArea(x=100, y=80, width=646, height=338)
            from brush_behavior_test_ui import build_brush_test_drawing_plan
            plan = build_brush_test_drawing_plan(
                "Горизонтальные линии", (460, 240), coordinate_system="logical_board_pixels"
            )
            with tempfile.TemporaryDirectory(prefix="AutoDraw brush test ") as temp:
                app.data_paths["runtime"] = Path(temp) / "runtime"
                source_path = Path(temp) / "brush-source.json"
                source_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
                with patch.object(app.executor, "load_plan_from_path") as load_plan:
                    result = app._transfer_brush_test_plan(plan, source_path)
                    self.assertTrue(result)
                    load_plan.assert_called_once()
                    runtime_plan_path = Path(load_plan.call_args.args[0])
                    self.assertTrue(runtime_plan_path.is_file())
                    runtime_plan = json.loads(runtime_plan_path.read_text(encoding="utf-8"))
                    self.assertEqual(runtime_plan["coordinate_system"], "local_canvas_pixels")
                    self.assertEqual(runtime_plan["canvas"], {"width": 646, "height": 338})
                    self.assertAlmostEqual(runtime_plan["strokes"][0]["points"][0]["x"], 20 * 645 / 460)
                    self.assertAlmostEqual(runtime_plan["strokes"][0]["points"][0]["y"], 20 * 337 / 240)
                    source_plan = json.loads(source_path.read_text(encoding="utf-8"))
                    self.assertEqual(source_plan["coordinate_system"], "logical_board_pixels")
                    self.assertIn("screen_transform", source_plan["generation"])
                    self.assertEqual(app.notebook.select(), str(app.execution_tab))
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_fill001_plan_transfers_valid_json_context_to_stage6(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            app.executor.area = TargetArea(x=100, y=80, width=646, height=338)

            matrix = build_fill001_matrix("fill001-handoff-regression")
            task = next(
                item for item in matrix["tasks"]
                if item["shape_id"] == "rectangle"
                and item["requested_radius"] == 10
                and item["repeat_index"] == 1
            )
            plan, selected = prepare_fill001_single_task_plan(
                matrix,
                task["task_id"],
                operator_approved_single_task_preflight=True,
            )
            self.assertEqual(selected["task_id"], task["task_id"])
            self.assertFalse(matrix["execution_allowed"])

            with tempfile.TemporaryDirectory(prefix="AutoDraw FILL-001 handoff ") as temp:
                app.data_paths["runtime"] = Path(temp) / "runtime"
                source_path = Path(temp) / "fill001-source-plan.json"
                source_path.write_text(
                    json.dumps(plan, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )

                self.assertTrue(app._transfer_brush_test_plan(plan, source_path))

                runtime_path = app.executor.plan_path
                runtime_document = json.loads(runtime_path.read_text(encoding="utf-8"))
                context = runtime_document["autodraw_experiment"]
                self.assertEqual(context["phase_id"], "FILL001")
                self.assertEqual(context["task_id"], task["task_id"])
                self.assertEqual(context["requested_radius"], 10)
                self.assertEqual(context["expected_strokes"], task["expected_strokes"])
                self.assertEqual(
                    app.executor.source_plan.stroke_count,
                    task["expected_strokes"],
                )
                self.assertTrue(app.executor._fill001_execution_required)
                self.assertEqual(app.notebook.select(), str(app.execution_tab))
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_paint_limit_test_plan_transfers_into_color_executor(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            palette_doc = create_palette_document(
                [{"name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0], "screen_x": 110, "screen_y": 110,
                  "local_x": 10, "local_y": 10, "source": "manual"}],
                screen_size=(1920, 1080), region={"x": 100, "y": 100, "width": 40, "height": 40},
            )
            profile = create_palette_profile(palette_doc, "Paint-test profile")
            profile["colors"][0]["status"] = "confirmed"
            plan = build_paint_limit_test_plan(
                profile, canvas_width=512, canvas_height=288, color_hex="#FF0000", scenario_id="few_long",
                experiment_id="PAIR01",
            )
            with tempfile.TemporaryDirectory(prefix="AutoDraw paint limit ") as temp:
                app.data_paths["paint_limit_tests"] = Path(temp) / "tests"
                source_path = save_color_scanline_plan(Path(temp) / "source-test-plan.json", plan)
                app.executor.area = TargetArea(x=30, y=40, width=512, height=288)
                with patch.object(app.executor, "load_color_palette_profile_document") as load_profile, \
                     patch.object(app.executor, "load_color_plan_from_path") as load_plan:
                    result = app._transfer_paint_limit_plan(plan, profile, source_path)
                    self.assertTrue(result)
                    load_profile.assert_called_once_with(profile)
                    load_plan.assert_called_once()
                    self.assertTrue(Path(load_plan.call_args.args[0]).is_file())
                    self.assertEqual(app.notebook.select(), str(app.execution_tab))
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_brush_executor_callback_routes_only_brush_test_plan(self):
        app = object.__new__(integrated_app.AutoDrawUnifiedApp)
        app.executor = type("ExecutorStub", (), {})()
        app.brush_behavior_tab = type("BrushTabStub", (), {})()
        app.executor.plan_path = Path("current_brush_behavior_test.json")
        received = []
        app.brush_behavior_tab.handle_executor_finished = lambda summary, path: received.append((summary, path)) or True

        summary = {"status": "completed"}
        report_path = Path("report.json")
        self.assertTrue(app._on_executor_finished(summary, report_path))
        self.assertEqual(received, [(summary, report_path)])

        app.executor.plan_path = Path("ordinary-plan.json")
        self.assertFalse(app._on_executor_finished(summary, report_path))
        self.assertEqual(len(received), 1)

    def test_workflow_executor_start_uses_standard_validation_path(self):
        executor = object.__new__(integrated_app.Stage6App)
        executor.running = False
        executor.execution_plan = object()
        executor.area = object()
        executor.plan_path = Path("brush-plan.json")

        def start_validated(*, confirmed=False, executor_config_override=None):
            self.assertTrue(confirmed)
            self.assertIsNone(executor_config_override)
            executor.running = True

        with patch.object(executor, "_start_execution", side_effect=start_validated) as start:
            self.assertTrue(executor.start_execution_from_workflow())
            start.assert_called_once_with(confirmed=True, executor_config_override=None)

    def test_workflow_executor_start_rejects_missing_plan_or_area(self):
        executor = object.__new__(integrated_app.Stage6App)
        executor.running = False
        executor.execution_plan = None
        executor.area = object()
        executor.plan_path = Path("brush-plan.json")
        with patch.object(executor, "_start_execution") as start:
            self.assertFalse(executor.start_execution_from_workflow())
            start.assert_not_called()

    def test_fill001_plan_cannot_start_through_regular_executor_button(self):
        root = None
        app = None
        try:
            try:
                root = tk.Tk()
            except tk.TclError as exc:
                self.skipTest(f"Tk desktop session unavailable: {exc}")
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            executor = app.executor
            executor.execution_plan = object()
            executor.area = object()
            executor.plan_path = Path("fill001-runtime.json")
            executor._fill001_execution_required = True
            with patch("stage6_execute_plan.messagebox.showwarning") as warning:
                executor._start_execution()
                executor._start_execution(
                    confirmed=True,
                    executor_config_override={
                        "point_step_px": 2.0,
                        "point_delay_ms": 10,
                        "line_extension_px": 2.0,
                    },
                )
            self.assertEqual(warning.call_count, 2)
            self.assertFalse(executor.running)
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_unified_window_has_preparation_and_execution_tabs(self):
        root = None
        app = None
        try:
            try:
                root = tk.Tk()
            except tk.TclError as exc:
                self.skipTest(f"Tk desktop session unavailable: {exc}")
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            labels = [app.notebook.tab(tab, "text") for tab in app.notebook.tabs()]
            self.assertEqual(labels, ["1. Подготовка изображения", "2. Исполнение рисунка", "3. Палитра браузера", "4. Преобразование в палитру", "5. Цветной scanline-план", "6. Тест лимита краски", "7. Тест кистей", "8. FILL-001", "9. Калибровка теста"])
            self.assertIsNotNone(app.workbench.on_select_canvas_area)
            self.assertIs(app.executor.area_change_callback.__self__, app)
            self.assertIs(app.executor.execution_finished_callback.__self__, app)
            self.assertEqual(app.executor.execution_finished_callback.__func__.__name__, "_on_executor_finished")
            self.assertEqual(app.executor.area_change_callback.__func__.__name__, "_synchronize_area_with_preparation")
            self.assertIsNotNone(app.workbench)
            self.assertIsNotNone(app.executor)
            self.assertIsNotNone(app.palette_detector)
            self.assertIsNotNone(app.palette_quantizer)
            self.assertIsNotNone(app.color_scanline_tab)
            self.assertIsNotNone(app.paint_limit_tab)
            self.assertIsNotNone(app.brush_behavior_tab)
            self.assertIsNotNone(app.fill001_tab)
            self.assertEqual(app.notebook.tab(app.fill001_tab_frame, "text"), "8. FILL-001")
            self.assertTrue((app.data_paths["paint_limit_tests"]).is_dir())
            self.assertTrue((app.data_paths["brush_tests"]).is_dir())
            self.assertEqual(app.notebook.tab(app.paint_limit_tab_frame, "text"), "6. Тест лимита краски")
            self.assertEqual(app.notebook.tab(app.brush_test_tab_frame, "text"), "7. Тест кистей")
            self.assertEqual(app.color_scanline_tab.row_step_var.get(), "1")
            self.assertEqual(tuple(app.color_scanline_tab.row_step_combo.cget("values")), ("1", "2", "3", "4", "5", "8", "10"))
            self.assertEqual(tuple(app.paint_limit_tab.scenario_combo.cget("values")), (
                "650 px — длинные", "200 px — средние", "50 px — короткие", "10 px — очень короткие"
            ))
            self.assertEqual(app.paint_limit_tab.total_length_var.get(), "26000")
            self.assertEqual(app.paint_limit_tab._get_scenario_id(), "length_650")
            self.assertIsNotNone(app.paint_limit_tab.scrollbar)
            self.assertIsNotNone(app.paint_limit_tab.scroll_canvas)
            self.assertEqual(app.paint_limit_tab.generate_button.winfo_manager(), "pack")
            self.assertTrue(hasattr(app.palette_quantizer, "profile_combo"))
            self.assertTrue(hasattr(app.palette_quantizer, "merge_rare_colors_var"))
            self.assertTrue(hasattr(app.palette_quantizer, "rare_color_max_delta_spinbox"))
            self.assertTrue((app.data_paths["palette_conversions"]).is_dir())
            self.assertTrue((app.data_paths["color_plans"]).is_dir())
            self.assertTrue(hasattr(app.palette_detector, "saved_profile_combo"))
            self.assertTrue(hasattr(app.palette_detector, "check_calibration"))
            self.assertTrue((app.data_paths["palettes"] / "profiles").is_dir())
            def collect_text(widget):
                values = []
                try:
                    text = widget.cget("text")
                    if text:
                        values.append(str(text))
                except tk.TclError:
                    pass
                for child in widget.winfo_children():
                    values.extend(collect_text(child))
                return values
            preparation_texts = collect_text(app.workbench.image_tab)
            self.assertIn("Выбрать область рисования…", preparation_texts)
            self.assertNotIn("Загрузить профиль холста…", preparation_texts)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_executor_area_syncs_preparation_canvas_dimensions(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            with patch.object(app.workbench, "_process_now") as process_now:
                app.workbench.source_image = Image.new("RGB", (16, 8), "white")
                app.palette_quantizer.result = object()
                app.palette_quantizer.source_image = Image.new("RGB", (512, 288), "white")
                app.color_scanline_tab.plan = {"plan_type": "old-plan"}
                app.color_scanline_tab.quantization_result = object()
                area = {"x": 120, "y": 75, "width": 512, "height": 288}
                app._synchronize_area_with_preparation(area, (1920, 1080))
                self.assertEqual(app.workbench.width_var.get(), "512")
                self.assertEqual(app.workbench.height_var.get(), "288")
                self.assertEqual(app.workbench.profile_canvas_width_var.get(), "512")
                self.assertEqual(app.workbench.profile_canvas_height_var.get(), "288")
                self.assertEqual(app.workbench.profile_area_x_var.get(), "120")
                self.assertEqual(app.workbench.profile_area_y_var.get(), "75")
                self.assertEqual(app.workbench.profile_area_width_var.get(), "512")
                self.assertEqual(app.workbench.profile_area_height_var.get(), "288")
                self.assertEqual(app.workbench.profile_screen_width_var.get(), "1920")
                self.assertEqual(app.workbench.profile_screen_height_var.get(), "1080")
                self.assertIn("512 × 288", app.workbench.target_area_info_var.get())
                self.assertEqual(app.palette_quantizer.expected_canvas_size, (512, 288))
                self.assertIsNone(app.palette_quantizer.result)
                self.assertIsNone(app.color_scanline_tab.plan)
                self.assertIsNone(app.color_scanline_tab.quantization_result)
                process_now.assert_called_once()
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_each_main_tab_has_vertical_scroll_support(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.geometry("1350x820+0+0")
            app = integrated_app.AutoDrawUnifiedApp(root)

            for scrollable in (
                app.preparation_scroll,
                app.palette_scroll,
                app.color_scanline_scroll,
            ):
                self.assertIsInstance(scrollable.canvas, tk.Canvas)
                self.assertIsInstance(scrollable.scrollbar, ttk.Scrollbar)
                self.assertEqual(str(scrollable.scrollbar.cget("orient")), "vertical")
                self.assertTrue(callable(scrollable._on_mousewheel))

            # Section 2 owns its scroll container inside Stage6App; do not add
            # a second, outer scroll container around it.
            self.assertFalse(hasattr(app, "execution_scroll"))
            self.assertIsInstance(app.executor.scroll_canvas, tk.Canvas)
            self.assertIsInstance(app.executor.scrollbar, ttk.Scrollbar)
            self.assertEqual(str(app.executor.scrollbar.cget("orient")), "vertical")

            # Sections 4 and 6 already had their own scrollable content areas.
            self.assertIsInstance(app.palette_quantizer.scroll_canvas, tk.Canvas)
            self.assertIsInstance(app.palette_quantizer.scrollbar, ttk.Scrollbar)
            self.assertIsInstance(app.paint_limit_tab.scroll_canvas, tk.Canvas)
            self.assertIsInstance(app.paint_limit_tab.scrollbar, ttk.Scrollbar)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_execution_tab_scroll_reaches_lower_controls(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.geometry("1350x820+0+0")
            app = integrated_app.AutoDrawUnifiedApp(root)
            app.notebook.select(app.execution_tab)
            root.update_idletasks()
            root.update()

            executor = app.executor
            self.assertIsInstance(executor.scroll_canvas, tk.Canvas)
            self.assertIsInstance(executor.scrollbar, ttk.Scrollbar)
            bounds = executor.scroll_canvas.bbox("all")
            self.assertIsNotNone(bounds)
            self.assertGreater(
                bounds[3],
                executor.scroll_canvas.winfo_height(),
                "Execution controls must extend below the visible viewport",
            )

            before = executor.scroll_canvas.yview()[0]
            # Use a real widget with the wheel binding, rather than calling the
            # handler directly, to catch accidental binding/scroll-container regressions.
            executor.preview.canvas.event_generate("<MouseWheel>", delta=-120)
            root.update_idletasks()
            root.update()
            self.assertGreater(executor.scroll_canvas.yview()[0], before)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_color_scanline_tab_scroll_reaches_lower_controls(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.geometry("1350x820+0+0")
            app = integrated_app.AutoDrawUnifiedApp(root)
            app.notebook.select(app.color_scanline_tab_frame)
            root.update_idletasks()
            root.update()

            scroll = app.color_scanline_scroll
            self.assertIsInstance(scroll.canvas, tk.Canvas)
            self.assertIsInstance(scroll.scrollbar, ttk.Scrollbar)
            bounds = scroll.canvas.bbox("all")
            self.assertIsNotNone(bounds)
            self.assertGreater(bounds[3], scroll.canvas.winfo_height())

            before = scroll.canvas.yview()[0]
            event = type("MouseWheelEvent", (), {})()
            event.widget = scroll.canvas
            event.delta = -120
            event.num = None
            self.assertEqual(scroll._on_mousewheel(event), "break")
            root.update_idletasks()
            self.assertGreater(scroll.canvas.yview()[0], before)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_quantization_tab_has_vertical_scroll_support(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.geometry("1350x820+0+0")
            app = integrated_app.AutoDrawUnifiedApp(root)
            app.notebook.select(app.quantization_tab)
            root.update_idletasks()
            root.update()
            tab = app.palette_quantizer
            self.assertIsInstance(tab.scroll_canvas, tk.Canvas)
            self.assertIsInstance(tab.scrollbar, ttk.Scrollbar)
            self.assertEqual(str(tab.scrollbar.cget("orient")), "vertical")
            self.assertTrue(hasattr(tab, "_on_mousewheel"))
            self.assertTrue(hasattr(tab, "_update_scroll_region"))
            bbox = tab.scroll_canvas.bbox("all")
            self.assertIsNotNone(bbox)
            self.assertGreater(bbox[3], tab.scroll_canvas.winfo_height())
            before = tab.scroll_canvas.yview()[0]
            event = type("MouseWheelEvent", (), {})()
            event.widget = tab.colors_table
            event.delta = -120
            tab._on_mousewheel(event)
            root.update_idletasks()
            self.assertGreater(tab.scroll_canvas.yview()[0], before)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_calibration_check_reuses_saved_region_without_opening_picker(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            tab = app.palette_detector
            tab.screen_size = (120, 90)
            tab.region = {"x": 10, "y": 20, "width": 60, "height": 30}
            tab.colors = [
                {"name": "Red", "hex": "#E84E43", "rgb": [232, 78, 67], "screen_x": 25, "screen_y": 35,
                 "local_x": 15, "local_y": 15, "source": "manual", "status": "confirmed"},
                {"name": "Green", "hex": "#37A85A", "rgb": [55, 168, 90], "screen_x": 50, "screen_y": 35,
                 "local_x": 40, "local_y": 15, "source": "manual", "status": "confirmed"},
            ]
            tab.profile_name_var.set("Calibration test")
            tab.browser_label_var.set("Test board")
            tab.dpi_scale_var.set("100")
            tab._calibration_profile_snapshot = tab._make_current_profile()
            tab._calibration_check_active = True

            screenshot = Image.new("RGB", (120, 90), "#FFFFFF")
            draw = ImageDraw.Draw(screenshot)
            draw.rectangle((15, 25, 34, 44), fill="#E84E43")
            draw.rectangle((40, 25, 59, 44), fill="#37A85A")
            with patch("pyautogui.screenshot", return_value=screenshot), \
                 patch("palette_detection_ui.ScreenRegionPicker") as picker, \
                 patch("palette_detection_ui.messagebox.showinfo") as showinfo:
                tab._capture_calibration_screenshot()

            picker.assert_not_called()
            showinfo.assert_called_once()
            self.assertIn("повторное выделение не потребовалось", tab.status_var.get())
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_palette_profile_can_be_saved_selected_loaded_and_deleted_from_ui(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            tab = app.palette_detector
            with tempfile.TemporaryDirectory(prefix="AutoDraw palette profiles ") as temp:
                tab.profile_dir = Path(temp) / "profiles"
                tab.profile_dir.mkdir(parents=True)
                tab.screen_size = (120, 90)
                tab.region = {"x": 10, "y": 10, "width": 40, "height": 30}
                tab.colors = [{
                    "name": "Orange",
                    "hex": "#C86432",
                    "rgb": [200, 100, 50],
                    "screen_x": 20,
                    "screen_y": 20,
                    "local_x": 10,
                    "local_y": 10,
                    "source": "manual",
                    "status": "confirmed",
                }]
                tab.profile_name_var.set("Test palette")
                tab.browser_label_var.set("Test board")
                tab.dpi_scale_var.set("100")
                profile_path = tab.profile_dir / "test-palette.autodraw-palette.json"
                with patch("palette_detection_ui.filedialog.asksaveasfilename", return_value=str(profile_path)):
                    tab.save_profile_dialog()
                self.assertTrue(profile_path.is_file())
                self.assertIn(profile_path.name, tuple(tab.saved_profile_combo["values"]))
                tab.saved_profile_var.set(profile_path.name)
                with patch("palette_detection_ui.messagebox.showwarning"):
                    tab.load_selected_profile()
                self.assertEqual(tab.active_profile["profile_name"], "Test palette")
                self.assertEqual(tab.colors[0]["status"], "confirmed")
                with patch("palette_detection_ui.messagebox.askyesno", return_value=True):
                    tab.delete_selected_profile()
                self.assertFalse(profile_path.exists())
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass


    def test_palette_quantization_tab_converts_image_using_active_profile(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            tab = app.palette_quantizer
            source = Image.new("RGB", (3, 1))
            source.putdata([(250, 8, 8), (5, 240, 5), (128, 128, 128)])
            tab._set_source_image(source, None, "unit test image")
            tab.palette_profile = {
                "profile_name": "Unit test",
                "profile_schema_version": 1,
                "colors": [
                    {"name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0], "id": "red"},
                    {"name": "Green", "hex": "#00FF00", "rgb": [0, 255, 0], "id": "green"},
                ],
            }
            tab.quantize()
            self.assertIsNotNone(tab.result)
            self.assertEqual(tab.result.image.size, (3, 1))
            self.assertEqual(tab.result.image.getpixel((0, 0)), (255, 0, 0))
            self.assertEqual(tab.result.image.getpixel((1, 0)), (0, 255, 0))
            self.assertEqual(tab.result.report["palette_profile"]["name"], "Unit test")
            self.assertFalse(tab.result.report["background_removal"]["enabled"])
            self.assertEqual(tab.result.report["background_removal"]["removed_pixel_count"], 0)
            self.assertTrue(tab.colors_table.get_children())
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_palette_quantization_can_remove_white_background_and_keep_transparent_index_map(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            tab = app.palette_quantizer
            source = Image.new("RGB", (5, 3), "white")
            source.putpixel((2, 1), (255, 0, 0))
            tab._set_source_image(source, None, "white background test")
            tab.palette_profile = {
                "profile_name": "Transparent test",
                "profile_schema_version": 1,
                "colors": [
                    {"name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0], "id": "red"},
                    {"name": "White", "hex": "#FFFFFF", "rgb": [255, 255, 255], "id": "white"},
                ],
            }
            # With the checkbox off, the existing behavior is preserved exactly:
            # white is still a regular opaque palette color.
            tab.quantize()
            self.assertIsNotNone(tab.result)
            self.assertEqual(tab.result.image.mode, "RGB")
            self.assertEqual(tab.result.image.getpixel((0, 0)), (255, 255, 255))
            self.assertFalse(tab.result.report["background_removal"]["enabled"])

            tab.remove_white_background_var.set(True)
            tab.background_tolerance_var.set(0)
            tab._toggle_background_tolerance()
            tab.quantize()
            self.assertIsNotNone(tab.result)
            self.assertEqual(tab.result.image.mode, "RGBA")
            self.assertEqual(tab.result.image.getpixel((0, 0)), (255, 255, 255, 0))
            self.assertEqual(tab.result.image.getpixel((2, 1)), (255, 0, 0, 255))
            self.assertEqual(int(tab.result.index_map[0, 0]), -1)
            self.assertEqual(int(tab.result.index_map[1, 2]), 0)
            self.assertTrue(tab.result.report["background_removal"]["enabled"])
            self.assertEqual(tab.result.report["background_removal"]["removed_pixel_count"], 14)
            self.assertEqual(tab.difference_preview.image.getpixel((0, 0)), (255, 0, 255))

            from color_scanline import build_color_scanline_plan
            plan = build_color_scanline_plan(
                tab.result.index_map,
                tab.palette_profile,
                source_report=tab.result.report,
            )
            self.assertEqual(plan["summary"]["visible_pixel_count"], 1)
            self.assertEqual(plan["summary"]["transparent_pixel_count"], 14)
            self.assertEqual(plan["summary"]["stroke_count"], 1)
            with tempfile.TemporaryDirectory(prefix="AutoDraw transparent export ") as temp:
                png_path = Path(temp) / "cutout.png"
                tab.result.image.save(png_path, format="PNG")
                with Image.open(png_path) as saved:
                    self.assertEqual(saved.size, (5, 3))
                    self.assertEqual(saved.convert("RGBA").getpixel((0, 0))[3], 0)
                    self.assertEqual(saved.convert("RGBA").getpixel((2, 1))[3], 255)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_palette_quantization_supports_global_white_removal_and_auto_30_percent_mode(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            tab = app.palette_quantizer
            tab.palette_profile = {
                "profile_name": "White removal modes",
                "profile_schema_version": 1,
                "colors": [
                    {"name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0], "id": "red"},
                    {"name": "White", "hex": "#FFFFFF", "rgb": [255, 255, 255], "id": "white"},
                    {"name": "Black", "hex": "#000000", "rgb": [0, 0, 0], "id": "black"},
                ],
            }
            tab.background_tolerance_var.set(0)
            # Global mode removes white even when it is an enclosed/isolated detail.
            source = Image.new("RGB", (10, 1), "black")
            for x in range(4):
                source.putpixel((x, 0), (255, 255, 255))
            tab._set_source_image(source, None, "global white test")
            tab._set_background_mode("all_white")
            tab.quantize()
            self.assertIsNotNone(tab.result)
            self.assertEqual(tab.result.report["background_removal"]["mode"], "remove_all_white_palette_pixels")
            self.assertEqual(tab.result.report["background_removal"]["removed_pixel_count"], 4)
            self.assertTrue(np.all(tab.result.index_map[0, :4] == -1))
            self.assertEqual(tab.result.image.getpixel((0, 0))[3], 0)

            # Exact 30% is not enough: the option is explicitly for MORE than 30%.
            source = Image.new("RGB", (10, 1), "black")
            for x in range(3):
                source.putpixel((x, 0), (255, 255, 255))
            tab._set_source_image(source, None, "threshold white test")
            tab._set_background_mode("auto_white_30")
            tab.quantize()
            self.assertIsNotNone(tab.result)
            report = tab.result.report["background_removal"]
            self.assertEqual(report["white_percentage_of_visible_pixels"], 30.0)
            self.assertEqual(report["removed_pixel_count"], 0)
            self.assertEqual(tab.result.image.mode, "RGB")
            self.assertEqual(tab.result.index_map[0, 0], 1)

            # Above 30%, all matching white palette pixels become transparent.
            source.putpixel((3, 0), (255, 255, 255))
            tab._set_source_image(source, None, "threshold white above 30 test")
            tab.quantize()
            self.assertEqual(tab.result.report["background_removal"]["white_percentage_of_visible_pixels"], 40.0)
            self.assertEqual(tab.result.report["background_removal"]["removed_pixel_count"], 4)
            self.assertTrue(np.all(tab.result.index_map[0, :4] == -1))
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_palette_quantization_can_use_prepared_image_from_workbench(self):
        from types import SimpleNamespace

        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            prepared = Image.new("RGB", (11, 7), "#3579B4")
            app.workbench.result = SimpleNamespace(prepared_color=prepared)
            app.palette_quantizer.use_prepared_image()
            self.assertIsNotNone(app.palette_quantizer.source_image)
            self.assertEqual(app.palette_quantizer.source_image.size, (11, 7))
            self.assertEqual(app.palette_quantizer.source_image.getpixel((0, 0)), (53, 121, 180))
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass



    def test_palette_quantization_loads_saved_stage17_profile_and_converts(self):
        from palette_detection import create_palette_document
        from palette_profiles import create_palette_profile, save_palette_profile

        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            tab = app.palette_quantizer
            with tempfile.TemporaryDirectory(prefix="AutoDraw stage18 saved palette ") as temp:
                tab.profile_dir = Path(temp) / "profiles"
                tab.profile_dir.mkdir(parents=True)
                raw_palette = create_palette_document(
                    [
                        {"name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0], "screen_x": 15, "screen_y": 15,
                         "local_x": 10, "local_y": 10, "source": "manual"},
                        {"name": "Green", "hex": "#00FF00", "rgb": [0, 255, 0], "screen_x": 25, "screen_y": 15,
                         "local_x": 20, "local_y": 10, "source": "manual"},
                    ],
                    screen_size=(120, 80),
                    region={"x": 5, "y": 5, "width": 40, "height": 30},
                )
                profile = create_palette_profile(raw_palette, "Saved test profile", dpi_scale_percent=100)
                saved_path = save_palette_profile(tab.profile_dir / "saved.autodraw-palette.json", profile)
                tab.refresh_profiles()
                tab.profile_choice_var.set(saved_path.name)
                self.assertTrue(tab.load_selected_profile())
                tab._set_source_image(Image.new("RGB", (2, 1), "#F90808"), None, "saved profile test")
                tab.quantize()
                self.assertIsNotNone(tab.result)
                self.assertEqual(tab.result.image.getpixel((0, 0)), (255, 0, 0))
                self.assertEqual(tab.result.report["palette_profile"]["name"], "Saved test profile")
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass


    def test_stage19_rejects_quantization_result_if_active_palette_changed(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            quantizer = app.palette_quantizer
            quantizer._set_source_image(Image.new("RGB", (2, 1), "#FF0000"), None, "stale palette test")
            quantizer.palette_profile = {
                "profile_name": "Original palette",
                "profile_schema_version": 1,
                "colors": [{"id": "red", "name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0]}],
            }
            quantizer.quantize()
            self.assertIsNotNone(quantizer.result)
            quantizer.palette_profile = {
                "profile_name": "Changed palette",
                "profile_schema_version": 1,
                "colors": [{"id": "blue", "name": "Blue", "hex": "#0000FF", "rgb": [0, 0, 255]}],
            }
            with patch("color_scanline_ui.messagebox.showwarning") as warning:
                app.color_scanline_tab.use_latest_quantization()
            warning.assert_called_once()
            self.assertIsNone(app.color_scanline_tab.quantization_result)
            self.assertIsNone(app.color_scanline_tab.plan)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass


    def test_stage19_builds_color_plan_from_stage18_quantization_without_sending_it_to_stage6(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            quantizer = app.palette_quantizer
            source = Image.new("RGB", (5, 2))
            source.putdata([
                (250, 10, 10), (250, 10, 10), (10, 245, 10), (10, 245, 10), (250, 10, 10),
                (10, 10, 245), (10, 10, 245), (10, 245, 10), (10, 245, 10), (10, 10, 245),
            ])
            quantizer._set_source_image(source, None, "stage 19 integration image")
            quantizer.palette_profile = {
                "profile_name": "Stage 19 test palette",
                "profile_schema_version": 1,
                "colors": [
                    {"id": "red", "name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0]},
                    {"id": "green", "name": "Green", "hex": "#00FF00", "rgb": [0, 255, 0]},
                    {"id": "blue", "name": "Blue", "hex": "#0000FF", "rgb": [0, 0, 255]},
                ],
            }
            quantizer.quantize()
            self.assertIsNotNone(quantizer.result)

            tab = app.color_scanline_tab
            tab.use_latest_quantization()
            self.assertIsNotNone(tab.quantization_result)
            tab.build_plan()
            self.assertIsNotNone(tab.plan)
            plan = tab.plan
            self.assertEqual(plan["plan_type"], "autodraw_color_scanline_plan")
            self.assertEqual(plan["canvas"], {"width": 5, "height": 2})
            self.assertEqual([s["points"][0]["y"] for s in plan["strokes"]], sorted(s["points"][0]["y"] for s in plan["strokes"]))
            self.assertIsNone(app.executor.source_plan, "Stage 19 color plan must not be loaded by the stage 6 one-color executor")
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass


    def test_color_plan_handoff_loads_stage19_plan_and_same_palette_profile_into_executor(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            previous_runtime = app.data_paths["runtime"]
            previous_area = app.executor.area
            try:
                with tempfile.TemporaryDirectory(prefix="AutoDraw color handoff ") as temp:
                    app.data_paths["runtime"] = Path(temp) / "runtime"
                    app.executor.area = None  # exercise handoff without touching persistent target-area settings

                    screen_width, screen_height = pyautogui.size()
                    palette_doc = create_palette_document(
                        [
                            {"name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0],
                             "screen_x": 15, "screen_y": 15, "local_x": 10, "local_y": 10, "source": "manual"},
                            {"name": "Green", "hex": "#00FF00", "rgb": [0, 255, 0],
                             "screen_x": 35, "screen_y": 15, "local_x": 30, "local_y": 10, "source": "manual"},
                        ],
                        screen_size=(screen_width, screen_height),
                        region={"x": 5, "y": 5, "width": 45, "height": 30},
                    )
                    profile = create_palette_profile(palette_doc, "Handoff palette", dpi_scale_percent=100)
                    for color in profile["colors"]:
                        color["status"] = "confirmed"

                    quantizer = app.palette_quantizer
                    source = Image.new("RGB", (4, 2))
                    source.putdata([
                        (255, 0, 0), (0, 255, 0), (0, 255, 0), (255, 0, 0),
                        (255, 0, 0), (0, 255, 0), (0, 255, 0), (255, 0, 0),
                    ])
                    quantizer._set_source_image(source, None, "handoff integration test")
                    quantizer.palette_profile = profile
                    quantizer.quantize()

                    tab = app.color_scanline_tab
                    tab.use_latest_quantization()
                    tab.build_plan()
                    expected_plan = tab.plan
                    expected_profile = tab.palette_profile
                    self.assertIsNotNone(expected_plan)

                    app._transfer_color_plan_to_executor()

                    self.assertEqual(app.executor.color_plan_data["plan_type"], "autodraw_color_scanline_plan")
                    self.assertEqual(app.executor.color_plan_data["strokes"], expected_plan["strokes"])
                    self.assertEqual(app.executor.color_palette_profile["profile_name"], "Handoff palette")
                    self.assertEqual(
                        [tuple(color["rgb"]) for color in app.executor.color_palette_profile["colors"]],
                        [tuple(color["rgb"]) for color in expected_profile["colors"]],
                    )
                    self.assertEqual(app.notebook.select(), str(app.execution_tab))
                    self.assertTrue(app.executor.plan_path.is_file())
                    self.assertEqual(app.executor.plan_path.parent, Path(temp).resolve() / "runtime")
                    self.assertIsNotNone(app.executor.source_plan)
                    self.assertEqual(
                        [stroke.metadata["palette_index"] for stroke in app.executor.source_plan.strokes],
                        [str(stroke["color"]["palette_index"]) for stroke in expected_plan["strokes"]],
                    )
            finally:
                app.data_paths["runtime"] = previous_runtime
                app.executor.area = previous_area
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass



    def test_geometry_plan_handoff_uses_geometry_serializer_and_loads_into_executor(self):
        from geometry_color_plan import build_geometry_color_plan

        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            previous_runtime = app.data_paths["runtime"]
            previous_area = app.executor.area
            try:
                with tempfile.TemporaryDirectory(prefix="AutoDraw geometry handoff ") as temp:
                    app.data_paths["runtime"] = Path(temp) / "runtime"
                    app.executor.area = None

                    screen_width, screen_height = pyautogui.size()
                    palette_doc = create_palette_document(
                        [
                            {"name": "Red", "hex": "#FF0000", "rgb": [255, 0, 0],
                             "screen_x": 15, "screen_y": 15, "local_x": 10, "local_y": 10, "source": "manual"},
                            {"name": "Green", "hex": "#00FF00", "rgb": [0, 255, 0],
                             "screen_x": 35, "screen_y": 15, "local_x": 30, "local_y": 10, "source": "manual"},
                        ],
                        screen_size=(screen_width, screen_height),
                        region={"x": 5, "y": 5, "width": 45, "height": 30},
                    )
                    profile = create_palette_profile(
                        palette_doc, "Geometry handoff palette", dpi_scale_percent=100
                    )
                    for color in profile["colors"]:
                        color["status"] = "confirmed"

                    geometry_plan = build_geometry_color_plan(
                        np.array([[0, 0, 1, 1], [0, 0, 1, 1]], dtype=np.int32),
                        profile,
                        mode="scanline",
                        source_name="geometry handoff integration test",
                    )
                    self.assertEqual(geometry_plan["plan_type"], "autodraw_geometry_color_plan")
                    tab = app.color_scanline_tab
                    tab.plan = geometry_plan
                    tab.palette_profile = profile

                    with patch("integrated_app.messagebox.showerror") as showerror:
                        app._transfer_color_plan_to_executor()

                    showerror.assert_not_called()
                    self.assertEqual(
                        app.executor.color_plan_data["plan_type"],
                        "autodraw_geometry_color_plan",
                    )
                    self.assertEqual(
                        app.executor.color_plan_data["strokes"],
                        geometry_plan["strokes"],
                    )
                    self.assertEqual(
                        app.executor.color_palette_profile["profile_name"],
                        "Geometry handoff palette",
                    )
                    self.assertIsNotNone(app.executor.source_plan)
                    self.assertTrue(app.executor.plan_path.is_file())
                    self.assertEqual(
                        app.executor.plan_path.name,
                        "current_geometry_color_plan_for_execution.json",
                    )
                    saved_document = json.loads(
                        app.executor.plan_path.read_text(encoding="utf-8")
                    )
                    self.assertEqual(
                        saved_document["plan_type"],
                        "autodraw_geometry_color_plan",
                    )
                    self.assertEqual(app.notebook.select(), str(app.execution_tab))
            finally:
                app.data_paths["runtime"] = previous_runtime
                app.executor.area = previous_area
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_paint_model_explanation_uses_its_own_wrapped_row(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            tab = app.color_scanline_tab
            self.assertIs(tab.paint_model_controls.master, tab.paint_model_frame)
            self.assertIs(tab.paint_model_explanation.master, tab.paint_model_frame)
            self.assertEqual(tab.paint_model_controls.winfo_manager(), "pack")
            self.assertEqual(tab.paint_model_explanation.winfo_manager(), "pack")
            self.assertEqual(int(tab.paint_model_explanation.cget("wraplength")), 1120)
            self.assertIn("25 650", tab.paint_model_explanation.cget("text"))
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass

    def test_color_plan_status_describes_existing_execution_not_future_stage(self):
        root = None
        app = None
        try:
            root = tk.Tk()
            root.withdraw()
            app = integrated_app.AutoDrawUnifiedApp(root)
            status = app.color_scanline_tab.status_var.get()
            self.assertIn("экспериментальная", status)
            self.assertNotIn("будет добавлено на этапе 20", status)
        except tk.TclError as exc:
            self.skipTest(f"Tk desktop session unavailable: {exc}")
        finally:
            if app is not None:
                app.workbench.cleanup()
            if root is not None:
                try:
                    root.destroy()
                except tk.TclError:
                    pass



    def test_workflow_executor_start_passes_ephemeral_config_override(self):
        executor = object.__new__(integrated_app.Stage6App)
        executor.running = False
        executor.execution_plan = object()
        executor.area = object()
        executor.plan_path = Path("brush-plan.json")
        override = {"point_step_px": 1.0, "point_delay_ms": 5}

        with patch.object(executor, "_start_execution") as start:
            self.assertFalse(executor.start_execution_from_workflow(override))
            start.assert_called_once_with(
                confirmed=True,
                executor_config_override=override,
            )


    def test_workflow_executor_config_override_is_validated_without_mutating_base_config(self):
        executor = object.__new__(integrated_app.Stage6App)
        from drawing.mouse_executor import ExecutorConfig

        with patch.object(executor, "_read_executor_config", return_value=ExecutorConfig()):
            resolved = executor._resolve_workflow_executor_config({
                "point_step_px": 1,
                "point_delay_ms": 5,
            })
        self.assertEqual(resolved.point_step_px, 1)
        self.assertEqual(resolved.point_delay_ms, 5)
        self.assertEqual(ExecutorConfig().point_step_px, 2)
        self.assertEqual(ExecutorConfig().point_delay_ms, 10)

    def test_workflow_executor_config_override_rejects_invalid_matrix_values(self):
        executor = object.__new__(integrated_app.Stage6App)
        from drawing.mouse_executor import ExecutorConfig

        with patch.object(executor, "_read_executor_config", return_value=ExecutorConfig()):
            with self.assertRaises(ValueError):
                executor._resolve_workflow_executor_config({
                    "point_step_px": 0.1,
                    "point_delay_ms": 5,
                })



    def test_brush_test_executor_starts_without_redundant_radius_confirmation(self):
        class Status:
            def set(self, value):
                self.value = value

        class Executor:
            running = False

            def __init__(self, plan_path):
                self.plan_path = plan_path
                self.started_with = None

            def start_execution_from_workflow(self, *, executor_config_override=None):
                self.started_with = executor_config_override
                return True

        app = object.__new__(integrated_app.AutoDrawUnifiedApp)
        app.status_var = Status()
        with tempfile.TemporaryDirectory(prefix="AutoDraw brush handoff ") as temp:
            plan_path = Path(temp) / "current_brush_behavior_test.json"
            plan_path.write_text(json.dumps({"generation": {}}), encoding="utf-8")
            app.executor = Executor(plan_path)

            with patch(
                "integrated_app.messagebox.askyesno",
                side_effect=AssertionError("Redundant visual radius confirmation must not appear"),
            ):
                app._start_brush_test_executor(10)

        self.assertIsNone(app.executor.started_with)
        self.assertIn("запущен", app.status_var.value)


    def test_brush_test_executor_applies_g3_task_specific_parameters(self):
        class Status:
            def set(self, value):
                self.value = value

        class Executor:
            running = False

            def __init__(self, plan_path):
                self.plan_path = plan_path
                self.started_with = None

            def start_execution_from_workflow(self, *, executor_config_override=None):
                self.started_with = executor_config_override
                return True

        from chalk_experiment_matrix import GEOMETRY_EXECUTOR_CONFIG

        parameters = dict(GEOMETRY_EXECUTOR_CONFIG)
        parameters.update({"point_step_px": 2, "point_delay_ms": 20})
        plan = {
            "generation": {
                "chalk_test_block": {
                    "block_id": "block-g3-test",
                    "task_id": "paint_consumption_long_lines-s2-d20-r1",
                    "phase_id": "G3",
                },
                "chalk_experiment_matrix": {
                    "phase_id": "G3",
                    "scenario_id": "paint_consumption_long_lines",
                    "requested_radius": 10,
                    "expected_strokes": 6,
                    "executor_parameters": parameters,
                },
            }
        }
        app = object.__new__(integrated_app.AutoDrawUnifiedApp)
        app.status_var = Status()
        with tempfile.TemporaryDirectory(prefix="AutoDraw G3 handoff ") as temp:
            plan_path = Path(temp) / "current_brush_behavior_test.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            app.executor = Executor(plan_path)
            with (
                patch("integrated_app.messagebox.showerror") as showerror,
                patch("integrated_app.messagebox.showwarning") as showwarning,
            ):
                app._start_brush_test_executor(10)

        showerror.assert_not_called()
        showwarning.assert_not_called()
        self.assertEqual(app.executor.started_with, parameters)
        self.assertEqual(app.executor.started_with["point_step_px"], 2)
        self.assertEqual(app.executor.started_with["point_delay_ms"], 20)


    def test_brush_test_executor_applies_paired_renderer_capture_profile(self):
        class Status:
            def set(self, value):
                self.value = value

        class Executor:
            running = False

            def __init__(self, plan_path):
                self.plan_path = plan_path
                self.started_with = None

            def start_execution_from_workflow(self, *, executor_config_override=None):
                self.started_with = executor_config_override
                return True

        from brush_behavior_test_ui import (
            PAIRED_RENDERER_DIAGONAL_TEST_CASE_ID,
            PAIRED_RENDERER_EXECUTOR_CONFIG,
            PAIRED_RENDERER_PATH_MODE,
            PAIRED_RENDERER_REQUESTED_RADIUS,
            PAIRED_RENDERER_TEST_CASE_ID,
            PAIRED_RENDERER_VERTICAL_TEST_CASE_ID,
        )

        parameters = dict(PAIRED_RENDERER_EXECUTOR_CONFIG)
        cases = [
            (PAIRED_RENDERER_TEST_CASE_ID, [[20, 120], [420, 120]]),
            (PAIRED_RENDERER_VERTICAL_TEST_CASE_ID, [[230, 20], [230, 220]]),
            (PAIRED_RENDERER_DIAGONAL_TEST_CASE_ID, [[20, 20], [440, 220]]),
        ]
        for scenario_id, points in cases:
            with self.subTest(scenario_id=scenario_id):
                plan = {
                    "generation": {
                        "test_case": scenario_id,
                        "paired_renderer_capture": {
                            "schema_version": 1,
                            "scenario_id": scenario_id,
                            "requested_radius": PAIRED_RENDERER_REQUESTED_RADIUS,
                            "expected_strokes": 1,
                            "renderer_path_mode": PAIRED_RENDERER_PATH_MODE,
                            "executor_parameters": parameters,
                        },
                    },
                    "strokes": [{
                        "points": [{"x": float(x), "y": float(y)} for x, y in points]
                    }],
                }
                app = object.__new__(integrated_app.AutoDrawUnifiedApp)
                app.root = None
                app.status_var = Status()
                with tempfile.TemporaryDirectory(prefix="AutoDraw paired renderer handoff ") as temp:
                    plan_path = Path(temp) / "current_brush_behavior_test.json"
                    plan_path.write_text(json.dumps(plan), encoding="utf-8")
                    app.executor = Executor(plan_path)
                    with (
                        patch("integrated_app.messagebox.showerror") as showerror,
                        patch("integrated_app.messagebox.showwarning") as showwarning,
                    ):
                        app._start_brush_test_executor(10)

                showerror.assert_not_called()
                showwarning.assert_not_called()
                self.assertEqual(app.executor.started_with, parameters)
                self.assertEqual(app.executor.started_with["point_step_px"], 2)
                self.assertEqual(app.executor.started_with["point_delay_ms"], 10)
                self.assertEqual(app.executor.started_with["line_extension_px"], 0)

    def test_brush_test_executor_rejects_paired_renderer_capture_with_wrong_radius(self):
        class Status:
            def set(self, value):
                self.value = value

        class Executor:
            running = False

            def __init__(self, plan_path):
                self.plan_path = plan_path
                self.started_with = None

            def start_execution_from_workflow(self, *, executor_config_override=None):
                self.started_with = executor_config_override
                return True

        from brush_behavior_test_ui import (
            PAIRED_RENDERER_EXECUTOR_CONFIG,
            PAIRED_RENDERER_PATH_MODE,
            PAIRED_RENDERER_TEST_CASE_ID,
        )

        plan = {
            "generation": {
                "test_case": PAIRED_RENDERER_TEST_CASE_ID,
                "paired_renderer_capture": {
                    "schema_version": 1,
                    "scenario_id": PAIRED_RENDERER_TEST_CASE_ID,
                    "requested_radius": 10,
                    "expected_strokes": 1,
                    "renderer_path_mode": PAIRED_RENDERER_PATH_MODE,
                    "executor_parameters": dict(PAIRED_RENDERER_EXECUTOR_CONFIG),
                },
            },
            "strokes": [{"points": [{"x": 20.0, "y": 120.0}, {"x": 420.0, "y": 120.0}]}],
        }
        app = object.__new__(integrated_app.AutoDrawUnifiedApp)
        app.root = None  # The test bypasses __init__; production instances always receive the Tk root.
        app.status_var = Status()
        with tempfile.TemporaryDirectory(prefix="AutoDraw paired renderer invalid radius ") as temp:
            plan_path = Path(temp) / "current_brush_behavior_test.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            app.executor = Executor(plan_path)
            with patch("integrated_app.messagebox.showerror") as showerror:
                app._start_brush_test_executor(14)

        showerror.assert_called_once()
        self.assertIsNone(app.executor.started_with)

    def test_brush_test_executor_applies_int006_v5_task_specific_parameters(self):
        class Status:
            def set(self, value):
                self.value = value

        class Executor:
            running = False

            def __init__(self, plan_path):
                self.plan_path = plan_path
                self.started_with = None

            def start_execution_from_workflow(self, *, executor_config_override=None):
                self.started_with = executor_config_override
                return True

        from chalk_experiment_matrix import GEOMETRY_EXECUTOR_CONFIG

        parameters = dict(GEOMETRY_EXECUTOR_CONFIG)
        parameters.update({"point_step_px": 4, "point_delay_ms": 5})
        plan = {
            "generation": {
                "chalk_test_block": {
                    "block_id": "block-v5-test",
                    "task_id": "int006_intersections_spacing_sweep-s4-d5-r1",
                    "phase_id": "V5",
                },
                "chalk_experiment_matrix": {
                    "phase_id": "V5",
                    "scenario_id": "int006_intersections_spacing_sweep",
                    "requested_radius": 10,
                    "expected_strokes": 16,
                    "executor_parameters": parameters,
                },
            }
        }
        app = object.__new__(integrated_app.AutoDrawUnifiedApp)
        app.root = None
        app.status_var = Status()
        with tempfile.TemporaryDirectory(prefix="AutoDraw V5 handoff ") as temp:
            plan_path = Path(temp) / "current_brush_behavior_test.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            app.executor = Executor(plan_path)
            with (
                patch("integrated_app.messagebox.showerror") as showerror,
                patch("integrated_app.messagebox.showwarning") as showwarning,
            ):
                app._start_brush_test_executor(10)

        showerror.assert_not_called()
        showwarning.assert_not_called()
        self.assertEqual(app.executor.started_with, parameters)
        self.assertEqual(app.executor.started_with["point_step_px"], 4)
        self.assertEqual(app.executor.started_with["point_delay_ms"], 5)


    def test_brush_test_executor_requires_matching_int006_prediction_id(self):
        class Status:
            def set(self, value):
                self.value = value

        class Executor:
            running = False

            def __init__(self, plan_path):
                self.plan_path = plan_path
                self.started_with = None

            def start_execution_from_workflow(self, *, executor_config_override=None):
                self.started_with = executor_config_override
                return True

        from chalk_experiment_matrix import GEOMETRY_EXECUTOR_CONFIG
        from chalk_int006_validation import MODEL_ID

        parameters = dict(GEOMETRY_EXECUTOR_CONFIG)
        parameters.update({"point_step_px": 4, "point_delay_ms": 5})
        matrix = {
            "phase_id": "INT006",
            "scenario_id": "int006_validation_d1_mixed_lines",
            "requested_radius": 10,
            "expected_strokes": 4,
            "executor_parameters": parameters,
            "prediction_id": f"{MODEL_ID}:int006_validation_d1_mixed_lines:P1",
        }
        plan = {
            "generation": {
                "chalk_test_block": {
                    "block_id": "int006-block",
                    "task_id": "int006-d1-s4-d5-r1",
                    "phase_id": "INT006",
                },
                "chalk_experiment_matrix": matrix,
            }
        }
        app = object.__new__(integrated_app.AutoDrawUnifiedApp)
        app.root = None
        app.status_var = Status()
        with tempfile.TemporaryDirectory(prefix="AutoDraw INT006 handoff ") as temp:
            plan_path = Path(temp) / "current_brush_behavior_test.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            app.executor = Executor(plan_path)
            with (
                patch("integrated_app.messagebox.showerror") as showerror,
                patch("integrated_app.messagebox.showwarning") as showwarning,
            ):
                app._start_brush_test_executor(10)
        showerror.assert_not_called()
        showwarning.assert_not_called()
        self.assertEqual(app.executor.started_with, parameters)

        matrix["prediction_id"] = "wrong-model-or-geometry"
        with tempfile.TemporaryDirectory(prefix="AutoDraw INT006 invalid handoff ") as temp:
            plan_path = Path(temp) / "current_brush_behavior_test.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            app.executor = Executor(plan_path)
            with patch("integrated_app.messagebox.showerror") as showerror:
                app._start_brush_test_executor(10)
        showerror.assert_called_once()
        self.assertIsNone(app.executor.started_with)


    def test_brush_test_executor_accepts_only_int006r_declared_radii_and_p1(self):
        class Status:
            def set(self, value):
                self.value = value

        class Executor:
            running = False

            def __init__(self, plan_path):
                self.plan_path = plan_path
                self.started_with = None

            def start_execution_from_workflow(self, *, executor_config_override=None):
                self.started_with = executor_config_override
                return True

        from chalk_experiment_matrix import (
            GEOMETRY_EXECUTOR_CONFIG,
            RADIUS_GEOMETRY_VALIDATION_PROFILE,
            RADIUS_GEOMETRY_VALIDATION_RADII,
        )

        app = object.__new__(integrated_app.AutoDrawUnifiedApp)
        app.root = None
        app.status_var = Status()

        def run_handoff(radius, requested_brush=None, profile=RADIUS_GEOMETRY_VALIDATION_PROFILE):
            parameters = dict(GEOMETRY_EXECUTOR_CONFIG)
            parameters.update({"point_step_px": profile[0], "point_delay_ms": profile[1]})
            plan = {
                "generation": {
                    "chalk_test_block": {
                        "block_id": "int006r-block",
                        "task_id": f"int006r-d{radius}-r1",
                        "phase_id": "INT006R",
                    },
                    "chalk_experiment_matrix": {
                        "phase_id": "INT006R",
                        "scenario_id": "int006r_validation_d1_mixed_lines",
                        "requested_radius": radius,
                        "expected_strokes": 4,
                        "executor_parameters": parameters,
                    },
                }
            }
            with tempfile.TemporaryDirectory(prefix="AutoDraw INT006R handoff ") as temp:
                plan_path = Path(temp) / "current_brush_behavior_test.json"
                plan_path.write_text(json.dumps(plan), encoding="utf-8")
                app.executor = Executor(plan_path)
                with (
                    patch("integrated_app.messagebox.showerror") as showerror,
                    patch("integrated_app.messagebox.showwarning") as showwarning,
                ):
                    app._start_brush_test_executor(radius if requested_brush is None else requested_brush)
            return app.executor.started_with, showerror, showwarning

        for radius in RADIUS_GEOMETRY_VALIDATION_RADII:
            with self.subTest(radius=radius):
                started_with, showerror, showwarning = run_handoff(radius)
                showerror.assert_not_called()
                showwarning.assert_not_called()
                self.assertEqual(started_with["point_step_px"], 4)
                self.assertEqual(started_with["point_delay_ms"], 5)

        started_with, showerror, _ = run_handoff(5)
        showerror.assert_called_once()
        self.assertIsNone(started_with)

        started_with, showerror, _ = run_handoff(1.0)
        showerror.assert_called_once()
        self.assertIsNone(started_with)

        started_with, showerror, _ = run_handoff(True)
        showerror.assert_called_once()
        self.assertIsNone(started_with)

        started_with, showerror, _ = run_handoff(1, requested_brush=10)
        showerror.assert_called_once()
        self.assertIsNone(started_with)

        started_with, showerror, _ = run_handoff(1, profile=(2, 10))
        showerror.assert_called_once()
        self.assertIsNone(started_with)


if __name__ == "__main__":
    unittest.main(verbosity=2)
