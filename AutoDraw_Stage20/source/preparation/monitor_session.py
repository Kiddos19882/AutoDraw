"""UI-02. One local Bridge owner. Starting it never proves game readiness."""
from __future__ import annotations

import json
from pathlib import Path
import platform
import subprocess
import sys
from urllib.parse import urlsplit
import uuid

from firefox_monitor_session import MONITOR_VERSION, validate_bridge_snippet


def monitor_directory() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "game_monitor"
    return Path(__file__).resolve().parents[1] / "game_monitor"


def connected_monitor_session(bridge_root: Path) -> str:
    """Connection indicator only. Mandatory per-task preflight stays separate."""
    from brush_radius_feedback import read_active_bridge_geometry
    geometry = read_active_bridge_geometry(bridge_root)
    if (not isinstance(geometry, dict) or not geometry.get("board_detected")
            or geometry.get("board_ambiguous")):
        raise ValueError("Нет свежей подключённой Monitor/Bridge сессии и одной обнаруженной игровой доски.")
    sid = geometry.get("session_id")
    if not isinstance(sid, str) or not sid or sid in (".", "..") or Path(sid).name != sid:
        raise ValueError("Отсутствует корректный ID Bridge-сессии.")
    require_telemetry(bridge_root / sid / "session.json", sid, check_version=True)
    return sid


def require_telemetry(path: Path, sid: str, *, check_version: bool = False) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("session_id", sid) != sid:
        raise ValueError("Данные Bridge не соответствуют сессии.")
    if not telemetry_ready(data, check_version=check_version):
        raise ValueError("Input Telemetry ON не подтверждена текущей сессией.")


def telemetry_ready(data: dict, *, check_version: bool = True) -> bool:
    """Both the requested mode and the monitor's actual acknowledgement matter."""
    if not isinstance(data, dict):
        return False
    config = data.get("bridge_configuration")
    diagnostics = data.get("bridge_diagnostics")
    if not isinstance(config, dict) or not isinstance(diagnostics, dict):
        return False
    telemetry = config.get("inputTelemetry")
    status = diagnostics.get("last_monitor_status")
    return (isinstance(telemetry, dict) and isinstance(status, dict)
            and telemetry.get("requested") is True and telemetry.get("enabled") is True
            and (not check_version or status.get("version") == MONITOR_VERSION)
            and status.get("inputTelemetryEnabled") is True)


class BridgeSession:
    """Process state shared by manual and Firefox workflows on the UI thread."""

    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.bridge_process: subprocess.Popen | None = None
        self.bridge_snippet_path: Path | None = None
        self.bridge_input_telemetry_requested = False
        self.origin: str | None = None

    @property
    def running(self) -> bool:
        return self.bridge_process is not None and self.bridge_process.poll() is None

    def check_reuse(self, origin: str | None, *, telemetry: bool) -> None:
        if self.bridge_input_telemetry_requested != telemetry:
            raise ValueError("Режим телеметрии работающего Bridge отличается.")
        if origin is not None and (not self.origin or self.normalize_game_monitor_origin(origin) != self.origin):
            raise ValueError("Origin работающего Bridge не совпадает с адресом игрового iframe.")

    def start(self, origin: str, *, telemetry: bool) -> bool:
        """Return False for compatible reuse, True for a newly started process."""
        if self.running:
            self.check_reuse(origin, telemetry=telemetry)
            return False
        origin = self.normalize_game_monitor_origin(origin)
        if not origin:
            raise ValueError("Нужен точный HTTPS Origin игрового iframe.")
        if platform.system() != "Windows":
            raise RuntimeError("Запуск через .bat доступен только в Windows.")
        batch = monitor_directory() / "start_game_monitor_bridge.bat"
        if not batch.is_file():
            raise FileNotFoundError(str(batch))
        cwd = batch.parent.parent if getattr(sys, "frozen", False) else batch.parents[3]
        folder = self.output_dir / "game_monitor_bridge"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"connection_snippet_{uuid.uuid4().hex}.js"
        path.unlink(missing_ok=True)
        self.bridge_process = subprocess.Popen(
            ["cmd.exe", "/c", "call", str(batch), origin, str(path), str(folder),
             "true" if telemetry else "false"],
            cwd=str(cwd), creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
        )
        self.origin = origin
        self.bridge_snippet_path = path
        self.bridge_input_telemetry_requested = telemetry
        return True

    def read_snippet(self) -> str:
        path = self.bridge_snippet_path
        if not self.running or path is None or not path.is_file():
            raise FileNotFoundError("Нет готового snippet активного Bridge.")
        content = path.read_text(encoding="utf-8")
        validate_bridge_snippet(content)
        return content

    @staticmethod
    def read_monitor() -> str:
        return (monitor_directory() / "game_monitor.js").read_text(encoding="utf-8")

    @staticmethod
    def normalize_game_monitor_origin(value: str) -> str | None:
        """Accept only a bare HTTPS origin copied from the game iframe."""
        raw = str(value).strip()
        if not raw or any(c in raw for c in '?#!%&|^<>"()\r\n\t'):
            return None
        try:
            parsed = urlsplit(raw)
            _ = parsed.port
        except ValueError:
            return None
        if (
            parsed.scheme.lower() != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in ("", "/")
            or parsed.query
            or parsed.fragment
            or any(character.isspace() for character in parsed.netloc)
        ):
            return None
        return raw.rstrip("/")
