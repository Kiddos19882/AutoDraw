from __future__ import annotations

import json
import os
import shutil
import sys
import tkinter as tk
import uuid
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any

APP_VERSION = "1.8.3"
IS_FROZEN = bool(getattr(sys, "frozen", False))
APP_ROOT = Path(sys.executable).resolve().parent if IS_FROZEN else Path(__file__).resolve().parent
DATA_ROOT = APP_ROOT / "data"


def configure_environment(root: str | Path, *, create_directories: bool = True) -> dict[str, Path]:
    """Point both formerly separate applications to one persistent data location."""
    root_path = Path(root).resolve()
    data = root_path / "data"
    paths = {
        "root": data,
        "profiles": data / "profiles",
        "palettes": data / "palettes",
        "projects": data / "projects",
        "results": data / "results",
        "logs": data / "logs",
        "runtime": data / "runtime",
        "palette_conversions": data / "results" / "palette_conversions",
        "color_plans": data / "results" / "color_scanline_plans",
        "paint_limit_tests": data / "results" / "paint_limit_tests",
        "brush_tests": data / "results" / "brush_behavior_tests",
        "brush_calibration": data / "profiles" / "brush_paint_calibration.json",
    }
    if create_directories:
        for name, path in paths.items():
            # brush_calibration is a JSON file, not a directory.
            if name != "brush_calibration":
                path.mkdir(parents=True, exist_ok=True)

    environment = {
        "AUTODRAW_ROOT": str(root_path),
        "AUTODRAW_APP_DIR": str(root_path),
        "AUTODRAW_DATA_DIR": str(data),
        "AUTODRAW_PROFILE_STORE_PATH": str(paths["profiles"] / "profiles.json"),
        "AUTODRAW_PALETTES_DIR": str(paths["palettes"]),
        "AUTODRAW_TARGET_PROFILE_PATH": str(paths["profiles"] / "target_profile.json"),
        "AUTODRAW_EXECUTION_SETTINGS_PATH": str(paths["profiles"] / "execution_settings.json"),
        "AUTODRAW_PROJECTS_DIR": str(paths["projects"]),
        "AUTODRAW_RESULTS_DIR": str(paths["results"]),
        "AUTODRAW_LOGS_DIR": str(paths["logs"]),
        "AUTODRAW_PALETTE_CONVERSIONS_DIR": str(paths["palette_conversions"]),
        "AUTODRAW_COLOR_PLANS_DIR": str(paths["color_plans"]),
        "AUTODRAW_PAINT_LIMIT_TESTS_DIR": str(paths["paint_limit_tests"]),
        "AUTODRAW_BRUSH_CALIBRATION_PATH": str(paths["brush_calibration"]),
    }
    os.environ.update(environment)
    return paths


def ensure_import_paths(root: str | Path) -> tuple[Path, Path]:
    """Expose preparation/executor modules while avoiding separate process launches."""
    root_path = Path(root).resolve()
    preparation = root_path / "source" / "preparation"
    executor = root_path / "source" / "executor"
    missing = [path for path in (preparation, executor) if not path.is_dir()]
    if missing and not IS_FROZEN:
        raise FileNotFoundError("Не найдены компоненты AutoDraw: " + ", ".join(map(str, missing)))
    for path in reversed((preparation, executor)):
        value = str(path)
        if path.is_dir() and value not in sys.path:
            sys.path.insert(0, value)
    return preparation, executor


def write_validated_execution_plan(plan: dict[str, Any], target: str | Path, save_plan_fn, drawing_plan_cls) -> Path:
    """Write a stage-6-compatible plan, validate it, then atomically publish it."""
    if not isinstance(plan, dict) or not plan.get("strokes"):
        raise ValueError("Нет готового DrawingPlan. Сначала постройте растровый план.")
    target_path = Path(target).resolve()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = target_path.with_name(f".{target_path.stem}.{uuid.uuid4().hex}.tmp.json")
    try:
        save_plan_fn(temporary_path, plan)
        loaded = drawing_plan_cls.load(temporary_path)
        loaded.validate_bounds()
        temporary_path.replace(target_path)
    except Exception:
        try:
            temporary_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return target_path


ensure_import_paths(APP_ROOT)
# Environment must be configured before importing either former application: both
# modules read profile/project/result paths during import.
DATA_PATHS = configure_environment(APP_ROOT, create_directories=False)

try:
    from stage13_workbench import AutoDrawWorkbench
    from stage8_optimizer import save_plan
    from models import DrawingPlan
    from stage6_execute_plan import AreaSelector, Stage6App, TargetArea
    from palette_detection_ui import PaletteDetectionTab
    from palette_quantization_ui import PaletteQuantizationTab
    from color_scanline_ui import ColorScanlineTab
    from color_scanline import save_color_scanline_plan
    from geometry_color_plan import save_geometry_color_plan
    from paint_limit_test_ui import PaintLimitTestTab
    from brush_behavior_test_ui import BrushBehaviorTestTab, PAIRED_RENDERER_TEST_CASE_IDS
    from chalk_fill_ui import Fill001Tab
    from brush_coordinate_transform import LOGICAL_BOARD_SIZE, transform_logical_brush_plan_to_screen
    from brush_calibration_ui import BrushCalibrationTab
    from monitor_session import BridgeSession
except ImportError as exc:  # pragma: no cover - exercised by packaging smoke test
    raise SystemExit(
        "Не удалось загрузить компоненты AutoDraw. Проверьте комплект поставки и зависимости.\n"
        f"Подробности: {exc}"
    ) from exc


class ScrollableTabContent:
    """Vertical scrolling container for a main notebook tab.

    The content frame keeps its natural requested height inside a Canvas, so
    lower controls remain reachable when a tab contains more widgets than the
    visible window. Widgets with their own vertical scrolling keep priority
    while they can still scroll; at their boundary the tab itself scrolls.
    """

    def __init__(self, parent: tk.Widget):
        self.host = ttk.Frame(parent)
        self.host.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self.host, highlightthickness=0, borderwidth=0)
        self.scrollbar = ttk.Scrollbar(
            self.host, orient="vertical", command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.content = ttk.Frame(self.canvas)
        self.window_id = self.canvas.create_window(
            (0, 0), window=self.content, anchor="nw"
        )
        self.content.bind("<Configure>", self._update_scroll_region, add="+")
        self.canvas.bind("<Configure>", self._resize_content, add="+")

    def _update_scroll_region(self, _event: tk.Event | None = None) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _resize_content(self, event: tk.Event) -> None:
        self.canvas.itemconfigure(self.window_id, width=max(1, event.width))
        self._update_scroll_region()

    @staticmethod
    def _wheel_units(event: tk.Event) -> int:
        number = getattr(event, "num", None)
        if number == 4:
            return -1
        if number == 5:
            return 1
        delta = int(-getattr(event, "delta", 0) / 120)
        if delta == 0:
            delta = -1 if getattr(event, "delta", 0) > 0 else 1
        return delta

    def _on_mousewheel(self, event: tk.Event) -> str:
        units = self._wheel_units(event)
        widget = getattr(event, "widget", None)

        # Preserve native wheel behavior for an overflowing Text, Treeview,
        # Listbox or other child widget with its own yview.
        if widget is not None and widget not in (self.canvas, self.content):
            yview = getattr(widget, "yview", None)
            scroll = getattr(widget, "yview_scroll", None)
            if callable(yview) and callable(scroll):
                try:
                    first, last = yview()
                    if (units < 0 and first > 0.0) or (units > 0 and last < 1.0):
                        scroll(units, "units")
                        return "break"
                except (tk.TclError, TypeError, ValueError):
                    pass

        self.canvas.yview_scroll(units, "units")
        return "break"

    def bind_mousewheel_events(self) -> None:
        """Bind wheel support after the tab's widgets have been constructed."""
        def bind_descendants(widget: tk.Widget) -> None:
            widget.bind("<MouseWheel>", self._on_mousewheel, add="+")
            widget.bind("<Button-4>", self._on_mousewheel, add="+")
            widget.bind("<Button-5>", self._on_mousewheel, add="+")
            for child in widget.winfo_children():
                bind_descendants(child)

        bind_descendants(self.canvas)


class AutoDrawUnifiedApp:
    """Single Tk window containing both preparation and execution interfaces."""

    def __init__(self, root: tk.Tk):
        self.root = root
        root.title(f"AutoDraw — подготовка и исполнение {APP_VERSION}")
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        window_width = min(1500, max(1180, screen_width - 48))
        window_height = min(960, max(760, screen_height - 64))
        position_x = max(0, (screen_width - window_width) // 2)
        position_y = max(0, (screen_height - window_height) // 2)
        root.geometry(f"{window_width}x{window_height}+{position_x}+{position_y}")
        root.minsize(1050, 720)
        try:
            ttk.Style(root).theme_use("vista")
        except tk.TclError:
            pass

        self.data_paths = DATA_PATHS
        outer = ttk.Frame(root, padding=10)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 8))
        title_block = ttk.Frame(header)
        title_block.pack(side="left", fill="x", expand=True)
        ttk.Label(title_block, text="AutoDraw", font=("Segoe UI", 19, "bold")).pack(anchor="w")
        ttk.Label(
            title_block,
            text="Подготовка → палитра → цветной план → тест лимита краски → исполнение",
        ).pack(anchor="w", pady=(2, 0))
        transfer_buttons = ttk.Frame(header)
        transfer_buttons.pack(side="right", padx=(12, 0))
        ttk.Button(
            transfer_buttons,
            text="Передать цветной план в исполнение →",
            command=self._transfer_color_plan_to_executor,
        ).pack(anchor="e", pady=(0, 3))
        ttk.Button(
            transfer_buttons,
            text="Передать одноцветный план в исполнение →",
            command=self._transfer_plan_to_executor,
        ).pack(anchor="e")

        self.notebook = ttk.Notebook(outer)
        self.notebook.pack(fill="both", expand=True)
        self.preparation_tab = ttk.Frame(self.notebook)
        self.execution_tab = ttk.Frame(self.notebook)
        self.palette_tab = ttk.Frame(self.notebook)
        self.quantization_tab = ttk.Frame(self.notebook)
        self.color_scanline_tab_frame = ttk.Frame(self.notebook)
        self.paint_limit_tab_frame = ttk.Frame(self.notebook)
        self.brush_test_tab_frame = ttk.Frame(self.notebook)
        self.fill001_tab_frame = ttk.Frame(self.notebook)
        self.brush_calibration_tab_frame = ttk.Frame(self.notebook)
        # The executor (tab 2), quantizer (tab 4), and paint-limit test (tab 6)
        # already own scrollable content areas. Wrap only tabs that need scrolling.
        self.preparation_scroll = ScrollableTabContent(self.preparation_tab)
        self.palette_scroll = ScrollableTabContent(self.palette_tab)
        self.color_scanline_scroll = ScrollableTabContent(self.color_scanline_tab_frame)
        self.notebook.add(self.preparation_tab, text="1. Подготовка изображения")
        self.notebook.add(self.execution_tab, text="2. Исполнение рисунка")
        self.notebook.add(self.palette_tab, text="3. Палитра браузера")
        self.notebook.add(self.quantization_tab, text="4. Преобразование в палитру")
        self.notebook.add(self.color_scanline_tab_frame, text="5. Цветной scanline-план")
        self.notebook.add(self.paint_limit_tab_frame, text="6. Тест лимита краски")
        self.notebook.add(self.brush_test_tab_frame, text="7. Тест кистей")
        self.notebook.add(self.fill001_tab_frame, text="8. FILL-001")
        self.notebook.add(self.brush_calibration_tab_frame, text="9. Калибровка теста")

        self.workbench = AutoDrawWorkbench(
            root,
            parent=self.preparation_scroll.content,
            embedded=True,
            on_select_canvas_area=self._select_target_area_for_preparation,
        )
        self.executor = Stage6App(root, parent=self.execution_tab, embedded=True)
        # A single selected browser area controls both the executor's screen
        # coordinates and the preparation canvas dimensions. No separate canvas
        # profile import is needed in the preparation tab.
        self.executor.area_change_callback = self._synchronize_area_with_preparation
        self.palette_detector = PaletteDetectionTab(root, self.palette_scroll.content, self.data_paths["palettes"])
        self.palette_quantizer = PaletteQuantizationTab(
            root,
            self.quantization_tab,
            self.data_paths["palettes"] / "profiles",
            self.data_paths["palette_conversions"],
            get_prepared_image=self._get_prepared_color_image,
        )
        self.color_scanline_tab = ColorScanlineTab(
            root,
            self.color_scanline_scroll.content,
            self.data_paths["color_plans"],
            get_quantized_data=self._get_quantized_data,
        )
        self.paint_limit_tab = PaintLimitTestTab(
            root,
            self.paint_limit_tab_frame,
            self.data_paths["paint_limit_tests"],
            self.data_paths["palettes"] / "profiles",
            get_canvas_size=self._get_execution_canvas_size,
            on_transfer_plan=self._transfer_paint_limit_plan,
        )
        self.brush_calibration_tab = BrushCalibrationTab(
            root,
            self.brush_calibration_tab_frame,
            self.data_paths["brush_calibration"],
            on_profile_saved=self._on_brush_calibration_saved,
        )
        self.calibration = self.brush_calibration_tab.service
        self._on_brush_calibration_saved(self.calibration.profile)

        self.bridge_session = BridgeSession(self.data_paths["brush_tests"])
        self.brush_behavior_tab = BrushBehaviorTestTab(
            root,
            self.brush_test_tab_frame,
            self.data_paths["brush_tests"],
            AreaSelector,
            bridge_session=self.bridge_session,
            get_canvas_size=self._get_brush_test_canvas_size,
            get_canvas_area=self._get_brush_test_canvas_area,
            get_brush_control=self._get_brush_test_brush_control,
            get_calibration_profile=self._get_brush_test_calibration_profile,
            get_series_clear_profile=self._get_brush_series_clear_profile,
            on_transfer_plan=self._transfer_brush_test_plan,
            on_brush_ready=self._start_brush_test_executor,
        )
        self.bridge_controls = self.brush_behavior_tab.bridge_controls
        self.fill001_tab = Fill001Tab(
            root,
            self.fill001_tab_frame,
            self.data_paths["brush_tests"],
            brush_tab=self.brush_behavior_tab,
            bridge_controls=self.bridge_controls,
            calibration=self.calibration,
            on_transfer_plan=self._transfer_brush_test_plan,
            on_start=self._start_fill001_executor,
            on_v5_run=self._start_fill001_v5_stage6,
            on_series_run=self._start_fill001_series_stage6,
            on_a28_run=self.executor.start_a28_single_run,
            get_a28_palette_profile=self.palette_detector.get_saved_execution_profile,
            on_v5_cancel=self.executor._stop_execution,
        )
        # Only experiment plans are routed through their own completion handler;
        # ordinary drawing keeps the executor's standard completion dialog.
        self.executor.execution_finished_callback = self._on_executor_finished

        for scrollable in (
            self.preparation_scroll,
            self.palette_scroll,
            self.color_scanline_scroll,
        ):
            scrollable.bind_mousewheel_events()

        footer = ttk.Frame(outer)
        footer.pack(fill="x", pady=(7, 0))
        self.status_var = tk.StringVar(value="Готово. Подготовьте изображение, постройте цветной план или исследуйте лимит краски.")
        ttk.Label(footer, textvariable=self.status_var, wraplength=950).pack(side="left", fill="x", expand=True)
        for label, folder in (
            ("Профили", "profiles"),
            ("Палитры", "palettes"),
            ("Проекты", "projects"),
            ("Результаты", "results"),
            ("Цветные планы", "color_plans"),
            ("Тест лимита краски", "paint_limit_tests"),
            ("Тест кистей", "brush_tests"),
            ("Журналы", "logs"),
        ):
            ttk.Button(footer, text=label, command=lambda name=folder: self._open_folder(name)).pack(side="right", padx=(5, 0))

        root.protocol("WM_DELETE_WINDOW", self._on_close)
        # Stage 6 may have loaded a target profile during its constructor. Sync
        # once all preparation tabs and their output views are ready.
        if self.executor.area is not None:
            self.executor._notify_area_change()

    def _select_target_area_for_preparation(self) -> None:
        """Open the exact same screen-area selector used by the executor."""
        if not hasattr(self, "executor"):
            return
        if self.executor.running:
            messagebox.showwarning(
                "Исполнение запущено",
                "Нельзя менять область рисования во время исполнения.",
                parent=self.root,
            )
            return
        self.executor._select_area()

    def _synchronize_area_with_preparation(
        self, area: dict[str, int], screen_size: tuple[int, int] | None = None
    ) -> None:
        """Update preparation dimensions whenever the executor area is captured/loaded."""
        self.workbench.set_target_area(area, screen_size)
        x, y, width, height = (int(area[key]) for key in ("x", "y", "width", "height"))
        if hasattr(self, "palette_quantizer"):
            self.palette_quantizer.set_target_canvas_size(width, height)
        if hasattr(self, "color_scanline_tab"):
            self.color_scanline_tab.invalidate_source(
                f"Область рисования изменилась на {width} × {height}. "
                "Повторно передайте подготовленное изображение на вкладку 4 и постройте цветной план заново."
            )
        if hasattr(self, "status_var"):
            self.status_var.set(
                f"Область синхронизирована: X={x}, Y={y}, размер изображения/холста {width} × {height} px."
            )

    def _get_quantized_data(self):
        tab = getattr(self, "palette_quantizer", None)
        result = getattr(tab, "result", None) if tab is not None else None
        profile = getattr(tab, "palette_profile", None) if tab is not None else None
        if result is None or profile is None:
            return None
        source_name = getattr(getattr(tab, "image_name_var", None), "get", lambda: "")()
        return {
            "result": result,
            "profile": profile,
            "report": getattr(result, "report", None),
            "source_name": source_name or "Результат этапа 18",
        }

    def _get_prepared_color_image(self):
        result = getattr(self.workbench, "result", None)
        image = getattr(result, "prepared_color", None) if result is not None else None
        return image.copy() if image is not None else None

    def _transfer_plan_to_executor(self) -> None:
        if self.executor.running:
            messagebox.showwarning(
                "Исполнение уже запущено",
                "Нельзя заменить план во время рисования.",
                parent=self.root,
            )
            return
        plan = self.workbench.plan
        if not isinstance(plan, dict) or not plan.get("strokes"):
            messagebox.showinfo(
                "Нет готового плана",
                "Сначала обработайте изображение и постройте растровый план на первой вкладке.",
                parent=self.root,
            )
            self.notebook.select(self.preparation_tab)
            return
        if self.workbench.quality_result is None:
            proceed = messagebox.askyesno(
                "Качество ещё не проверено",
                "План создан, но проверка качества на вкладке подготовки ещё не выполнялась.\n\n"
                "Передать план в исполнитель всё равно?",
                parent=self.root,
            )
            if not proceed:
                self.notebook.select(self.preparation_tab)
                return

        destination = self.data_paths["runtime"] / "current_plan_for_execution.json"
        try:
            path = write_validated_execution_plan(plan, destination, save_plan, DrawingPlan)
            self.executor.load_plan_from_path(path)
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError, RuntimeError) as exc:
            messagebox.showerror(
                "Не удалось передать план",
                f"План не был передан исполнителю. Исходный план не изменён.\n\n{exc}",
                parent=self.root,
            )
            self.status_var.set(f"Ошибка передачи плана: {exc}")
            return

        self.notebook.select(self.execution_tab)
        self.status_var.set(
            f"План передан исполнителю: {path.name}. Проверьте область доски и параметры перед запуском."
        )

    def _transfer_color_plan_to_executor(self) -> None:
        """Pass the current Stage 19 plan and its actual Stage 18/17 palette profile."""
        if self.executor.running:
            messagebox.showwarning(
                "Исполнение уже запущено",
                "Нельзя заменить план во время рисования.",
                parent=self.root,
            )
            return
        plan_tab = getattr(self, "color_scanline_tab", None)
        color_plan = getattr(plan_tab, "plan", None) if plan_tab is not None else None
        palette_profile = getattr(plan_tab, "palette_profile", None) if plan_tab is not None else None
        if not isinstance(color_plan, dict) or not color_plan.get("strokes"):
            messagebox.showinfo(
                "Нет цветного плана",
                "Сначала постройте цветной scanline-план на вкладке 5.",
                parent=self.root,
            )
            self.notebook.select(self.color_scanline_tab_frame)
            return
        if not isinstance(palette_profile, dict) or not palette_profile.get("colors"):
            messagebox.showwarning(
                "Нет профиля палитры",
                "Профиль палитры этапа 17, использованный для преобразования, не найден. "
                "Повторно загрузите профиль и выполните этапы 18 и 19.",
                parent=self.root,
            )
            self.notebook.select(self.quantization_tab)
            return

        try:
            plan_type = color_plan.get("plan_type")
            if plan_type == "autodraw_geometry_color_plan":
                # Geometry plans have their own schema and validator. Saving one with
                # the scanline serializer makes a direct Stage 5 -> executor transfer fail.
                destination = self.data_paths["runtime"] / "current_geometry_color_plan_for_execution.json"
                save_geometry_color_plan(destination, color_plan)
            elif plan_type == "autodraw_color_scanline_plan":
                destination = self.data_paths["runtime"] / "current_color_plan_for_execution.json"
                save_color_scanline_plan(destination, color_plan)
            else:
                raise ValueError(
                    "Раздел 5 передал неподдерживаемый тип цветного плана: "
                    f"{plan_type!r}."
                )

            # The profile is passed from the same Stage 19 source state that produced the plan,
            # not from a potentially different palette selected afterwards on another tab.
            self.executor.load_color_palette_profile_document(palette_profile)
            self.executor.load_color_plan_from_path(destination)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            messagebox.showerror(
                "Не удалось передать цветной план",
                f"Цветной план не был передан исполнителю. Исходные данные не изменены.\n\n{exc}",
                parent=self.root,
            )
            self.status_var.set(f"Ошибка передачи цветного плана: {exc}")
            return

        self.notebook.select(self.execution_tab)
        self.status_var.set(
            f"Цветной план передан исполнителю: {destination.name}. "
            "Проверьте точный размер холста, экранную область и профиль палитры до запуска."
        )


    def _calibration_source(self):
        return getattr(self, "calibration", None) or getattr(self, "brush_calibration_tab", None)

    def _get_brush_test_canvas_area(self) -> dict[str, int] | None:
        """Prefer the dedicated calibration profile for brush experiments."""
        calibration = self._calibration_source()
        profile = getattr(calibration, "profile", {}) if calibration is not None else {}
        region = profile.get("regions", {}).get("board_area") if isinstance(profile, dict) else None
        if region is not None:
            return calibration.get_board_area()
        return self._get_execution_canvas_area()

    def _get_brush_test_canvas_size(self) -> tuple[int, int] | None:
        """Return game-logical dimensions; the screen ROI is resolved separately at handoff."""
        if self._get_brush_test_canvas_area() is None:
            return None
        return LOGICAL_BOARD_SIZE

    def _on_brush_calibration_saved(self, _profile: dict[str, Any] | None = None) -> None:
        """Keep the execution tab and brush-test tab aligned with the shared profile."""
        calibration = self._calibration_source()
        if calibration is None:
            return
        control = calibration.get_brush_control()
        executor = getattr(self, "executor", None)
        if executor is not None:
            executor.apply_brush_control_profile(control)
        brush_test = getattr(self, "brush_behavior_tab", None)
        if brush_test is not None:
            brush_test._load_brush_control_into_fields()

    def _get_brush_test_calibration_profile(self) -> dict[str, Any] | None:
        """Return the saved, screen-compatible profile for ROI capture experiments."""
        calibration = self._calibration_source()
        return calibration.get_experiment_capture_config() if calibration is not None else None

    def _get_brush_series_clear_profile(self) -> dict[str, Any] | None:
        """Native BoardPane ROI FILL001 needs a validated Clear point, not a manual board box."""
        calibration = self._calibration_source()
        return calibration.get_series_clear_config() if calibration is not None else None

    def _get_brush_test_brush_control(self) -> dict[str, list[int]] | None:
        calibration = self._calibration_source()
        return calibration.get_brush_control() if calibration is not None else None

    def _get_execution_canvas_area(self) -> dict[str, int] | None:
        area = getattr(self.executor, "area", None)
        if area is None:
            return None
        try:
            return {
                "x": int(area.x),
                "y": int(area.y),
                "width": int(area.width),
                "height": int(area.height),
            }
        except (AttributeError, TypeError, ValueError):
            return None

    def _get_execution_canvas_size(self) -> tuple[int, int] | None:
        area = getattr(self.executor, "area", None)
        if area is None:
            return None
        try:
            return int(area.width), int(area.height)
        except (AttributeError, TypeError, ValueError):
            return None

    def _transfer_brush_test_plan(self, plan: dict[str, Any], source_path: Path) -> bool:
        """Validate a generated brush-test plan and load it into the existing executor."""
        if self.executor.running:
            messagebox.showwarning(
                "Исполнение уже запущено",
                "Нельзя заменить план во время рисования.",
                parent=self.root,
            )
            return False
        calibration = self._calibration_source()
        calibrated_region = None
        calibration_profile = getattr(calibration, "profile", {}) if calibration is not None else {}
        if isinstance(calibration_profile, dict):
            calibrated_region = calibration_profile.get("regions", {}).get("board_area")
        if calibrated_region is not None:
            area_data = calibration.get_board_area()
            if area_data is None:
                messagebox.showwarning(
                    "Область требует проверки",
                    "Область доски в профиле калибровки помечена как требующая проверки. "
                    "Повторно выделите и подтвердите область на вкладке 9.",
                    parent=self.root,
                )
                self.notebook.select(self.brush_calibration_tab_frame)
                return False
            try:
                calibrated_area = TargetArea.from_dict(area_data)
                self.executor._validate_area(calibrated_area)
                self.executor.area = calibrated_area
                self.executor._set_area_fields(calibrated_area)
                self.executor._save_profile()
                self.executor._refresh_execution_plan()
                self.executor._notify_area_change()
            except (ValueError, OSError, TypeError, KeyError) as exc:
                messagebox.showerror("Некорректная область доски", str(exc), parent=self.root)
                return False
        area = getattr(self.executor, "area", None)
        if area is None:
            messagebox.showwarning(
                "Не выбрана область рисования",
                "Задайте область доски на вкладке 8 «Калибровка теста» или выберите её на вкладке 2.",
                parent=self.root,
            )
            return False
        coordinate_system = plan.get("coordinate_system", "local_canvas_pixels")
        generation = plan.get("generation")
        fill_task = generation.get("chalk_fill001_task") if isinstance(generation, dict) else None
        if (isinstance(fill_task, dict)
                and fill_task.get("experiment_protocol") == "FILL001_SMOOTH_AB_V3"):
            # Stage 6 must never receive legacy ROI-projected coordinates for V3.
            # The plan remains LOGICAL until after brush confirmation, when
            # fresh authenticated passive DOM samples become available.
            from fill001_smooth_ab_v3 import COORDINATE_PREFLIGHT
            if (coordinate_system != "logical_board_pixels"
                    or fill_task.get("coordinate_preflight_protocol") != COORDINATE_PREFLIGHT
                    or not isinstance(generation, dict)):
                messagebox.showerror("V3 preflight", "V3 plan missing strict coordinate protocol.", parent=self.root)
                return False
            generation["screen_mapping_policy"] = COORDINATE_PREFLIGHT
            generation["screen_mapping_expected_roi"] = {
                "x": int(area.x), "y": int(area.y),
                "width": int(area.width), "height": int(area.height),
            }
            try:
                source_path.write_text(
                    json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
            except OSError as exc:
                messagebox.showerror("V3 preflight", str(exc), parent=self.root)
                return False
            self.status_var.set(
                "V3 logical plan staged only: Stage 6 has NOT received uncalibrated coordinates. "
                "Native BoardPane preflight will run immediately before game input."
            )
            return True
        execution_plan = plan
        if coordinate_system == "logical_board_pixels":
            try:
                execution_plan, transform = transform_logical_brush_plan_to_screen(
                    plan,
                    {"x": int(area.x), "y": int(area.y), "width": int(area.width), "height": int(area.height)},
                )
                generation = plan.setdefault("generation", {})
                if not isinstance(generation, dict):
                    raise ValueError("Поле generation должно быть объектом.")
                generation["screen_transform"] = transform
                source_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
            except (OSError, ValueError, TypeError, KeyError) as exc:
                messagebox.showerror("Ошибка преобразования координат", str(exc), parent=self.root)
                return False
        else:
            canvas = plan.get("canvas", {})
            if (int(canvas.get("width", -1)), int(canvas.get("height", -1))) != (area.width, area.height):
                messagebox.showwarning(
                    "Размер теста не совпадает с областью",
                    "Размер тестового плана не совпадает с текущим холстом. Пересоздайте план после выбора области.",
                    parent=self.root,
                )
                return False
        destination = self.data_paths["runtime"] / "current_brush_behavior_test.json"
        try:
            path = write_validated_execution_plan(execution_plan, destination, save_plan, DrawingPlan)
            fill_task = None
            generation = plan.get("generation")
            if isinstance(generation, dict):
                fill_task = generation.get("chalk_fill001_task")
            if isinstance(fill_task, dict):
                from chalk_fill_runtime_binding import attach_fill001_experiment_context

                # Hash the exact DrawingPlan serialization Stage 6 will load; remove
                # preparation-only generation metadata before attaching the context.
                persisted_document = DrawingPlan.load(path).to_dict()
                bound_document = attach_fill001_experiment_context(persisted_document, fill_task)
                temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
                temporary.write_text(
                    json.dumps(bound_document, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                temporary.replace(path)
            self.executor.load_plan_from_path(path)
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError, RuntimeError) as exc:
            messagebox.showerror(
                "Не удалось передать тест кисти",
                f"План не передан исполнителю. Исходный тестовый план сохранён отдельно.\n\n{exc}",
                parent=self.root,
            )
            return False
        self.notebook.select(self.execution_tab)
        self.status_var.set(
            f"Тестовый план загружен: {source_path.name}. Размер кисти будет установлен из профиля, "
            "если калибровка сохранена; проверьте выбранный радиус и область перед запуском."
        )
        return True

    def _start_brush_test_executor(self, requested_brush: int) -> None:
        """Start the shared executor after Game Monitor has verified the requested brush radius."""
        if self.executor.running:
            messagebox.showwarning(
                "Исполнение уже запущено",
                "Тест кисти не может запустить второй экземпляр исполнителя.",
                parent=self.root,
            )
            return
        plan_path = getattr(self.executor, "plan_path", None)
        if plan_path is None or Path(plan_path).name != "current_brush_behavior_test.json":
            messagebox.showerror(
                "Нет тестового плана",
                "Штатный исполнитель не содержит ожидаемый план теста кисти.",
                parent=self.root,
            )
            return
        # This callback is invoked only after Brush Test UI has received a fresh,
        # exact Game Monitor radius match. A second visual confirmation is redundant.
        try:
            executor_config_override = None
            try:
                plan_document = json.loads(Path(plan_path).read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                raise ValueError(f"Не удалось прочитать метаданные плана теста: {exc}") from exc
            generation = plan_document.get("generation", {})
            matrix = generation.get("chalk_experiment_matrix") if isinstance(generation, dict) else None
            matrix_phase = matrix.get("phase_id") if isinstance(matrix, dict) else None
            if isinstance(matrix, dict) and matrix_phase in {"G3", "V1", "V2", "V3", "V4", "V5", "INT006", "INT006R", "PRR", "ENGINE001"}:
                from chalk_experiment_matrix import (
                    GEOMETRY_EXECUTOR_CONFIG, EXPECTED_STROKES, PHASE_SCENARIOS,
                    V_SAMPLING_PROFILES, RADIUS_GEOMETRY_VALIDATION_RADII,
                    RADIUS_GEOMETRY_VALIDATION_PROFILE,
                )

                parameters = matrix.get("executor_parameters")
                required = {
                    "point_step_px", "line_extension_px", "point_delay_ms",
                    "after_mouse_up_ms", "before_mouse_down_ms",
                    "after_mouse_down_ms", "end_hold_ms", "countdown_seconds",
                }
                if not isinstance(parameters, dict) or set(parameters) != required:
                    raise ValueError(f"{matrix_phase}: отсутствует полный набор параметров исполнителя в metadata.")
                step, delay = parameters.get("point_step_px"), parameters.get("point_delay_ms")
                expected_parameters = dict(GEOMETRY_EXECUTOR_CONFIG)
                expected_parameters.update({"point_step_px": step, "point_delay_ms": delay})
                scenario_id = matrix.get("scenario_id")
                if matrix_phase == "G3":
                    expected_scenario = "paint_consumption_long_lines"
                    allowed_profiles = {(step, delay) for step in (1, 2, 4) for delay in (5, 10, 20)}
                elif matrix_phase == "INT006":
                    from chalk_int006_validation import MODEL_ID as INT006_MODEL_ID

                    expected_scenario = scenario_id if scenario_id in PHASE_SCENARIOS[matrix_phase] else None
                    allowed_profiles = set(V_SAMPLING_PROFILES)
                    profile_id = {
                        (2, 10): "P0",
                        (4, 5): "P1",
                        (4, 10): "P2",
                    }.get((step, delay))
                    expected_prediction_id = (
                        f"{INT006_MODEL_ID}:{scenario_id}:{profile_id}"
                        if expected_scenario and profile_id else None
                    )
                elif matrix_phase == "INT006R":
                    expected_scenario = scenario_id if scenario_id in PHASE_SCENARIOS[matrix_phase] else None
                    allowed_profiles = {RADIUS_GEOMETRY_VALIDATION_PROFILE}
                elif matrix_phase in {"PRR", "ENGINE001"}:
                    expected_scenario = scenario_id if scenario_id in PHASE_SCENARIOS[matrix_phase] else None
                    allowed_profiles = {(2, 10)}
                else:
                    expected_scenario = PHASE_SCENARIOS[matrix_phase][0]
                    allowed_profiles = set(V_SAMPLING_PROFILES)
                expected_strokes = EXPECTED_STROKES.get(expected_scenario) if expected_scenario else None
                block = generation.get("chalk_test_block") if isinstance(generation, dict) else None
                expected_radius = matrix.get("requested_radius")
                radius_valid = (
                    isinstance(expected_radius, int)
                    and not isinstance(expected_radius, bool)
                    and expected_radius in RADIUS_GEOMETRY_VALIDATION_RADII
                    and expected_radius == requested_brush
                    if matrix_phase == "INT006R" else expected_radius == 10
                )
                if (
                    scenario_id != expected_scenario
                    or not radius_valid
                    or matrix.get("expected_strokes") != expected_strokes
                    or not isinstance(block, dict)
                    or block.get("phase_id") != matrix_phase
                    or isinstance(step, bool) or type(step) is not int
                    or isinstance(delay, bool) or type(delay) is not int
                    or (step, delay) not in allowed_profiles
                    or parameters != expected_parameters
                    or (
                        matrix_phase == "INT006"
                        and matrix.get("prediction_id") != expected_prediction_id
                    )
                    or (
                        matrix_phase == "INT006R"
                        and "prediction_id" in matrix
                    )
                ):
                    raise ValueError(f"{matrix_phase}: параметры плана не соответствуют фиксированному протоколу матрицы.")
                executor_config_override = dict(parameters)

            scenario_id = generation.get("test_case") if isinstance(generation, dict) else None
            if scenario_id in PAIRED_RENDERER_TEST_CASE_IDS:
                from brush_behavior_test_ui import (
                    PAIRED_RENDERER_EXECUTOR_CONFIG,
                    PAIRED_RENDERER_PATH_MODE,
                    PAIRED_RENDERER_REQUESTED_RADIUS,
                )

                capture = generation.get("paired_renderer_capture")
                expected_parameters = dict(PAIRED_RENDERER_EXECUTOR_CONFIG)
                strokes = plan_document.get("strokes")
                if (
                    not isinstance(capture, dict)
                    or capture.get("schema_version") != 1
                    or capture.get("scenario_id") != scenario_id
                    or capture.get("requested_radius") != PAIRED_RENDERER_REQUESTED_RADIUS
                    or capture.get("expected_strokes") != 1
                    or capture.get("renderer_path_mode") != PAIRED_RENDERER_PATH_MODE
                    or capture.get("executor_parameters") != expected_parameters
                    or requested_brush != PAIRED_RENDERER_REQUESTED_RADIUS
                    or not isinstance(strokes, list)
                    or len(strokes) != 1
                ):
                    raise ValueError(
                        "Paired renderer capture: план должен содержать один штрих, "
                        "радиус 10, smooth renderer и фиксированный executor profile step=2/delay=10/extension=0."
                    )
                executor_config_override = expected_parameters

            started = self.executor.start_execution_from_workflow(
                executor_config_override=executor_config_override
            )
        except Exception as exc:
            messagebox.showerror(
                "Не удалось запустить тест кисти",
                f"Штатный исполнитель не запущен: {exc}",
                parent=self.root,
            )
            return
        if not started:
            messagebox.showwarning(
                "Исполнитель не запущен",
                "Штатный исполнитель отклонил запуск. Проверь область и план.",
                parent=self.root,
            )
            return
        self.status_var.set(
            f"Штатный исполнитель запущен для теста кисти {requested_brush}. "
            "После завершения требуется проверка результата и очистки."
        )

    def _load_v3_boardpane_preflight_plan(
        self, task: dict[str, Any], plan_path: Path,
    ) -> None:
        """Opt-in V3: load executor ONLY after fresh passive BoardPane mapping."""
        import time
        import pyautogui
        from datetime import datetime, timezone
        from fill001_boardpane_preflight import boardpane_preflight_transform
        from fill001_smooth_ab_v3 import COORDINATE_PREFLIGHT
        from fill001_monitor_diagnostic import inspect_diagnostic_preflight
        from chalk_fill_runtime_binding import attach_fill001_experiment_context

        source = json.loads(Path(plan_path).read_text(encoding="utf-8"))
        generation = source.get("generation")
        if (not isinstance(generation, dict)
                or source.get("coordinate_system") != "logical_board_pixels"
                or generation.get("chalk_fill001_task") != task
                or generation.get("screen_mapping_policy") != COORDINATE_PREFLIGHT
                or task.get("coordinate_preflight_protocol") != COORDINATE_PREFLIGHT):
            raise ValueError("V3 source plan is not bound to this exact task and preflight method.")
        expected_roi = generation.get("screen_mapping_expected_roi")
        area = getattr(self.executor, "area", None)
        if area is None:
            raise ValueError("V3 executor has no calibrated ROI.")
        current_roi = {"x": int(area.x), "y": int(area.y),
                       "width": int(area.width), "height": int(area.height)}
        if current_roi != expected_roi:
            raise ValueError("V3 ROI has changed since before PNG. Recalibration required.")
        fill_tab = getattr(self, "fill001_tab", None)
        readiness = getattr(fill_tab, "diagnostic_readiness", None)
        if not isinstance(readiness, dict):
            raise ValueError("Missing V3 before-PNG Monitor readiness.")
        bridge_root = self.data_paths["results"] / "brush_behavior_tests" / "game_monitor_bridge"
        # Use the existing FILL diagnostic freshness/snapshot/single-session gate.
        fresh = inspect_diagnostic_preflight(bridge_root, task)
        if (fresh["session_id"] != readiness.get("session_id")
                or not isinstance(fresh.get("boardpane_mapping_sha256"), str)
                or fresh["boardpane_mapping_sha256"] !=
                   readiness.get("boardpane_mapping_sha256")):
            raise ValueError(
                "V3 BoardPane screen projection or Monitor session changed "
                "after before PNG. No game input."
            )
        # A no-button hover probes REAL desktop/browser coordinates while no
        # executor stroke is active. No click, paint or mouse-down is generated.
        self.root.iconify()
        self.root.update_idletasks()
        self.root.update()
        for fx, fy in ((0.34, 0.40), (0.50, 0.52), (0.66, 0.64)):
            px = current_roi["x"] + int(current_roi["width"] * fx)
            py = current_roi["y"] + int(current_roi["height"] * fy)
            pyautogui.moveTo(px, py, duration=0.34)
            time.sleep(0.27)
        # The authenticated Bridge writes each passive witness atomically.
        time.sleep(0.25)
        checked = inspect_diagnostic_preflight(bridge_root, task)
        if (checked["session_id"] != fresh["session_id"]
                or checked["boardpane_mapping_sha256"] !=
                   fresh["boardpane_mapping_sha256"]):
            raise ValueError("V3 BoardPane screen projection changed during passive probe.")
        session = json.loads(Path(checked["session_file"]).read_text(encoding="utf-8"))
        recorded = session.get("passive_preflight_samples")
        if not isinstance(recorded, list) or len(recorded) < 3:
            raise ValueError("V3: no three valid passive BoardPane mouse samples.")
        mapped, mapping = boardpane_preflight_transform(
            source, current_roi, session, recorded[-3:],
            expected_session_id=checked["session_id"],
            now_utc=datetime.now(timezone.utc),
        )
        # Save the run-specific mapping in the source plan evidence before
        # writing a new Stage6 document. Never change frozen logical strokes.
        source["generation"]["screen_transform"] = mapping
        Path(plan_path).write_text(
            json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        runtime_path = self.data_paths["runtime"] / "current_brush_behavior_test.json"
        path = write_validated_execution_plan(mapped, runtime_path, save_plan, DrawingPlan)
        persisted = DrawingPlan.load(path).to_dict()
        bound = attach_fill001_experiment_context(persisted, task)
        temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
        temp.write_text(
            json.dumps(bound, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        temp.replace(path)
        self.executor.load_plan_from_path(path)
        # This is not a promise of game quality, only the input geometry gate.
        self.status_var.set(
            "V3 current BoardPane geometry verified from fresh passive Bridge samples; "
            "Stage6 plan loaded. No brush diameter/target change."
        )

    def _start_fill001_series_stage6(self, **kwargs: Any) -> bool:
        """Exactly one series figure through the single shared Stage6 owner."""
        return bool(self.executor.start_fill001_series_single_run(**kwargs))

    def _start_fill001_v5_stage6(self, **kwargs: Any) -> bool:
        """One opt-in V5 attempt via the existing Stage6 owner, never another executor."""
        return bool(self.executor.start_fill001_v5_single_run(**kwargs))

    def _start_fill001_executor(
        self, requested_brush: int, task: dict[str, Any], plan_path: Path
    ) -> bool:
        """Start exactly one operator-approved FILL-001 task with frozen P1 settings."""
        if self.executor.running:
            messagebox.showwarning(
                "Исполнение уже запущено",
                "FILL-001 не может запускать второй экземпляр исполнителя.",
                parent=self.root,
            )
            return False
        if task.get("experiment_protocol") == "FILL001_SMOOTH_AB_V3":
            try:
                self._load_v3_boardpane_preflight_plan(task, plan_path)
            except Exception as exc:
                try:
                    self.root.deiconify()
                    self.root.lift()
                except tk.TclError:
                    pass
                messagebox.showerror(
                    "V3 BoardPane preflight BLOCKED",
                    f"Game input was NOT started: {exc}",
                    parent=self.root,
                )
                return False
        active_path = getattr(self.executor, "plan_path", None)
        if active_path is None or Path(active_path).resolve() != Path(self.data_paths["runtime"] / "current_brush_behavior_test.json").resolve():
            messagebox.showerror("Нет FILL-001 плана", "В Stage 6 не загружен ожидаемый runtime plan.", parent=self.root)
            return False
        try:
            document = json.loads(Path(active_path).read_text(encoding="utf-8"))
            context = document.get("autodraw_experiment")
            source_document = json.loads(Path(plan_path).read_text(encoding="utf-8"))
            source_generation = source_document.get("generation")
            source_task = source_generation.get("chalk_fill001_task") if isinstance(source_generation, dict) else None
            from chalk_fill_runtime_binding import build_fill001_experiment_context
            from chalk_fill_execution import FILL001_EXECUTOR_OVERRIDE
            from chalk_fill_fixed_radius_planner import build_fixed_radius_fill_plan_for_task

            expected = build_fill001_experiment_context(task)
            if not isinstance(context, dict) or any(context.get(key) != value for key, value in expected.items()):
                raise ValueError("Runtime DrawingPlan не связан с выбранной FILL-001 task.")
            if source_task != task:
                raise ValueError("Исходный logical plan не связан с выбранной manifest task.")
            if source_document.get("coordinate_system") != "logical_board_pixels":
                raise ValueError("FILL-001 source plan должен оставаться в logical_board_pixels.")
            if source_document.get("canvas") != {"width": 460, "height": 240}:
                raise ValueError("FILL-001 source plan не совпадает с frozen 460×240 canvas.")
            if (
                source_generation.get("execution_scope") != "single_task_preflight"
                or source_generation.get("operator_approved") is not True
                or source_generation.get("matrix_batch_execution_allowed") is not False
            ):
                raise ValueError("Source plan не содержит разрешённый single-task preflight contract.")
            rebuilt = build_fixed_radius_fill_plan_for_task(task)
            if (
                source_generation.get("plan_signature") != rebuilt.get("plan_signature")
                or source_generation.get("target_mask_sha256") != rebuilt.get("target_mask_sha256")
                or len(source_document.get("strokes", [])) != task.get("expected_strokes")
            ):
                raise ValueError("Исходный FILL-001 plan не совпадает с повторно построенной frozen geometry.")
            for source_stroke, planned_stroke in zip(source_document["strokes"], rebuilt["strokes"]):
                if source_stroke.get("points") != planned_stroke.get("points"):
                    raise ValueError("Геометрия FILL-001 была изменена после planner handoff.")
            if requested_brush != task.get("requested_radius"):
                raise ValueError("Подтверждённый Game Monitor радиус не совпадает с task.")
            runtime_canvas = document.get("canvas", {})
            if (
                runtime_canvas.get("width") != self.executor.execution_plan.width
                or runtime_canvas.get("height") != self.executor.execution_plan.height
            ):
                raise ValueError("Canvas runtime plan не совпадает с загруженным DrawingPlan.")
            if self.executor.execution_plan.stroke_count != task.get("expected_strokes"):
                raise ValueError("Число штрихов runtime plan не совпадает с frozen task.")
            if document.get("autodraw_experiment", {}).get("phase_id") != "FILL001":
                raise ValueError("Отсутствует FILL-001 experiment context.")
            if task.get("experiment_protocol") == "FILL001_SMOOTH_AB_V3":
                # Last-moment session and geometry check immediately before
                # sending any game input. The plan may not outlive its witness.
                from datetime import datetime, timezone
                from fill001_monitor_diagnostic import inspect_diagnostic_preflight
                preflight = source_generation.get("screen_transform")
                if not isinstance(preflight, dict):
                    raise ValueError("V3 preflight mapping has disappeared.")
                fresh = inspect_diagnostic_preflight(
                    self.data_paths["brush_tests"] / "game_monitor_bridge", task,
                )
                bound_at = datetime.fromisoformat(
                    preflight["preflight_valid_at_utc"].replace("Z", "+00:00")
                )
                age = (datetime.now(timezone.utc) - bound_at).total_seconds()
                if (not 0 <= age <= 5
                        or fresh["session_id"] != preflight["session_id"]
                        or fresh["boardpane_mapping_sha256"]
                           != preflight.get("boardpane_mapping_sha256")):
                    raise ValueError("V3 BoardPane mapping stale or session/geometry changed before input.")
            started = self.executor.start_execution_from_workflow(
                executor_config_override=dict(FILL001_EXECUTOR_OVERRIDE)
            )
            if not started:
                self.status_var.set("Stage 6 отклонил FILL-001 запуск.")
                return False
            self.status_var.set(
                f"FILL-001 {task['task_id']} запущен. P1: step=4, delay=5 ms, line extension=0."
            )
            return True
        except Exception as exc:
            messagebox.showerror(
                "FILL-001 заблокирован",
                f"Исполнитель не запущен: {exc}",
                parent=self.root,
            )
            return False

    def _on_executor_finished(self, summary: dict[str, Any], report_path: str | Path | None) -> bool:
        """Route completion only for the generated brush-test plan."""
        plan_path = getattr(self.executor, "plan_path", None)
        if plan_path is None or Path(plan_path).name != "current_brush_behavior_test.json":
            return False
        try:
            plan_document = json.loads(Path(plan_path).read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            plan_document = {}
        context = plan_document.get("autodraw_experiment")
        if isinstance(context, dict) and context.get("phase_id") == "FILL001":
            fill_tab = getattr(self, "fill001_tab", None)
            return bool(fill_tab and fill_tab.handle_executor_finished(summary, report_path))
        brush_tab = getattr(self, "brush_behavior_tab", None)
        if brush_tab is None:
            return False
        return brush_tab.handle_executor_finished(summary, report_path)

    def _transfer_paint_limit_plan(
        self, plan: dict[str, Any], palette_profile: dict[str, Any], source_path: Path
    ) -> bool:
        """Load an experimental paint-limit plan into the existing color executor."""
        if self.executor.running:
            messagebox.showwarning(
                "Исполнение уже запущено",
                "Нельзя заменить план во время рисования.",
                parent=self.root,
            )
            return False
        area = getattr(self.executor, "area", None)
        if area is None:
            messagebox.showwarning(
                "Не выбрана область рисования",
                "Сначала выберите область рисования на вкладке 1 или 2, затем создайте тест заново.",
                parent=self.root,
            )
            self.notebook.select(self.preparation_tab)
            return False
        canvas = plan.get("canvas", {})
        if (int(canvas.get("width", -1)), int(canvas.get("height", -1))) != (area.width, area.height):
            messagebox.showwarning(
                "Размер теста не совпадает с областью",
                "Размер тестового плана должен точно совпадать с текущей областью рисования. "
                "Создайте тестовый план заново после выбора области.",
                parent=self.root,
            )
            self.notebook.select(self.paint_limit_tab_frame)
            return False
        try:
            scenario = plan.get("source", {}).get("paint_limit_test", {}).get("scenario_id", "test")
            destination = self.data_paths["paint_limit_tests"] / f"current_paint_limit_plan_{scenario}.json"
            save_color_scanline_plan(destination, plan)
            self.executor.load_color_palette_profile_document(palette_profile)
            self.executor.load_color_plan_from_path(destination)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            messagebox.showerror(
                "Не удалось передать тестовый план",
                f"Тест не передан в исполнитель.\n\n{exc}",
                parent=self.root,
            )
            return False
        self.notebook.select(self.execution_tab)
        self.status_var.set(
            f"Тест лимита краски передан: {destination.name}. Проверьте область и профиль палитры перед запуском."
        )
        return True

    def _open_folder(self, folder_name: str) -> None:
        path = self.data_paths.get(folder_name)
        if path is None:
            return
        try:
            if os.name == "nt":
                os.startfile(str(path))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                import subprocess
                subprocess.Popen(["open", str(path)])
            else:
                import subprocess
                subprocess.Popen(["xdg-open", str(path)])
        except (OSError, AttributeError) as exc:
            messagebox.showerror("Не удалось открыть папку", str(exc), parent=self.root)

    def _on_close(self) -> None:
        if self.executor.running:
            should_close = messagebox.askyesno(
                "Исполнение запущено",
                "Запросить остановку, освободить кнопку мыши и закрыть AutoDraw после завершения остановки?",
                parent=self.root,
            )
            if not should_close:
                return
            self.workbench.cleanup()
            self.executor.close_after_execution = True
            self.executor._stop_execution()
            return
        self.workbench.cleanup()
        self.root.destroy()


def main() -> int:
    # Create user folders only when the application is launched, not on module import.
    for path in DATA_PATHS.values():
        path.mkdir(parents=True, exist_ok=True)
    root = tk.Tk()
    AutoDrawUnifiedApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
