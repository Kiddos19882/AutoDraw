"""UI-03: trusted in-process catalog. No UI, ZIP reads or live actions on discovery."""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import PureWindowsPath
import re
from typing import Protocol

# Static imports keep frozen builds discoverable. Bind the whole module so the
# loader, validation and report can never come from three different records.
import engine001_a32_live
import engine001_a34_live
import engine001_a36_live
import engine001_a38_live
import engine001_a41_live
import engine001_strong_live
import engine001_strong14000_live
import engine001_a27_v4_live


class PlanAdapter(Protocol):
    SCHEMA: str
    FULL_STROKES: int
    FULL_VERTICES: int

    def load_plan(self, path): ...
    def validate_paths(self, paths): ...
    def report_identity(self) -> dict: ...


@dataclass(frozen=True)
class FrozenPlan:
    adapter: PlanAdapter
    archive: str
    reference: str
    control: str
    label: str
    button: str
    warning: str = ""

    def quota_text(self, default_reserve: int) -> str:
        # Never grant an override from UI metadata. Ask the same policy as Stage6.
        from engine001_a285_native import replay_quota_policy
        reserve, limit = replay_quota_policy(self.adapter.report_identity(), default_reserve)
        if limit is None:
            return f"резерв {reserve} CHALK"
        return (f"остановка перед новым штрихом при pointCount ≥ {limit}/6000 "
                f"(резерв {reserve} CHALK; текущий штрих может превысить порог)")


@dataclass(frozen=True)
class Variant:
    id: str  # Stable run key, independent of display name or list position.
    name: str
    plan: FrozenPlan | None = None  # Missing adapter always means preview only.


@dataclass(frozen=True)
class Experiment:
    id: str
    title: str
    group: str
    variants: tuple[Variant, ...]
    version: int = 1


def _valid_key(key: str) -> bool:
    return isinstance(key, str) and bool(re.fullmatch(r"[A-Z0-9][A-Z0-9_-]*", key))


def _check_plan(plan: FrozenPlan) -> None:
    if not isinstance(plan, FrozenPlan) or not all(
            value.strip() for value in (plan.archive, plan.label, plan.button)):
        raise ValueError("Incomplete frozen plan")
    for name in (plan.reference, plan.control):
        if not re.fullmatch(r"[a-zA-Z0-9_-]+[.]png", name) or PureWindowsPath(name).is_reserved():
            raise ValueError("Expected local PNG filename")
    if plan.reference.casefold() == plan.control.casefold():
        raise ValueError("Reference and control must be distinct")
    for method in ("load_plan", "validate_paths", "report_identity"):
        if not callable(getattr(plan.adapter, method, None)):
            raise ValueError(f"Missing plan operation: {method}")


class ExperimentRegistry:
    def __init__(self, entries):
        self._entries = tuple(entries)
        experiment_ids = set()
        schemas = set()
        self._variants = {}
        for item in self._entries:
            if (not _valid_key(item.id) or item.id in experiment_ids or type(item.version) is not int or item.version != 1
                    or not item.title.strip() or not item.group.strip()
                    or not isinstance(item.variants, tuple) or not item.variants):
                raise ValueError(f"Invalid or duplicate experiment: {item.id}")
            experiment_ids.add(item.id)
            for variant in item.variants:
                if (not _valid_key(variant.id) or variant.id in self._variants
                        or not variant.name.strip()):
                    raise ValueError(f"Invalid or duplicate variant: {variant.id}")
                if variant.plan is not None:
                    _check_plan(variant.plan)
                    schema = variant.plan.adapter.SCHEMA
                    if not schema or schema in schemas:
                        raise ValueError(f"Invalid or duplicate report schema: {schema}")
                    schemas.add(schema)
                self._variants[variant.id] = variant

    def search(self, query: str = "", *, group: str | None = None,
               live_only: bool = False) -> tuple[Experiment, ...]:
        """Retain only matching variants, keeping the declared family order."""
        words = query.casefold().split()
        matches = []
        for item in self._entries:
            if group is not None and item.group != group:
                continue
            variants = []
            for variant in item.variants:
                if live_only and variant.plan is None:
                    continue
                text = " ".join((item.id, item.title, variant.id, variant.name,
                                 variant.plan.label if variant.plan else "")).casefold()
                if all(word in text for word in words):
                    variants.append(variant)
            if variants:
                matches.append(replace(item, variants=tuple(variants)))
        return tuple(matches)

    def require_plan(self, variant_id: str) -> FrozenPlan:
        """Only concrete live keys are accepted, with no default on lookup failure."""
        variant = self._variants.get(variant_id)
        if variant is None or variant.plan is None:
            raise ValueError(f"Unknown or unavailable frozen live experiment: {variant_id}")
        return variant.plan


CATALOG = ExperimentRegistry((
    Experiment("A32", "A32", "archive", (
        Variant("A32", "Blossom R6", FrozenPlan(
            engine001_a32_live, "S5-A31-R6-budgeted-blossom",
            "a31-native-reference.png", "a27-native-control.png",
            "A32 — A31.6 R6 / 20%",
            "A32: A31.6 R6 / 20% — Stage6 мышь + Monitor + Bridge",
        )),
    )),
    Experiment("A34", "A34", "archive", (
        Variant("A34", "RDP 2 px", FrozenPlan(
            engine001_a34_live, "S5-A33-fixed-count-vertices",
            "a33-rdp2-native-reference.png", "a31-native-control.png",
            "A34 — A33.6 RDP 2 px (эксперимент)",
            "A34: A33.6 RDP 2 px — Stage6 мышь + Monitor + Bridge",
        )),
    )),
    Experiment("A36", "A36", "archive", (
        Variant("A36", "RDP 3 px", FrozenPlan(
            engine001_a36_live, "S5-A35-stronger-contour-vertices",
            "a35-rdp3-native-reference.png", "rdp2-native-control.png",
            "A36 — A35 RDP 3 px (эксперимент)",
            "A36: A35 RDP 3 px — Stage6 мышь + Monitor + Bridge",
        )),
    )),
    Experiment("A38", "A38", "archive", (
        Variant("A38", "Combined endpoint", FrozenPlan(
            engine001_a38_live, "S5-A37-contour-reduction",
            "a37-combined-endpoint-native-reference.png", "rdp3-native-control.png",
            "A38 — A37 combined-endpoint / 360 (эксперимент)",
            "A38: A37 combined-endpoint / 360 — Stage6 мышь + Monitor + Bridge",
        )),
    )),
    Experiment("A41", "A41", "archive", (
        Variant("A41", "Local 2", FrozenPlan(
            engine001_a41_live, "S5-A40-cross-width-repair",
            "a40-local2-native-reference.png", "a38-native-control.png",
            "A41 — A40 Local 2 (эксперимент)",
            "A41: A40 Local 2 / 360 — Stage6 мышь + Monitor + Bridge (5990 CHALK)",
        )),
    )),
    Experiment("STRONG", "Strong", "drawing", (
        Variant("STRONG", "Исходный", FrozenPlan(
            engine001_strong_live, "S5-independent-strong-native",
            "strong-native-reference.png", "a27-native-control.png",
            "Strong — исходный независимый план (эксперимент)",
            "Strong: исходный / 1682 — Stage6 мышь + Monitor + Bridge (5990 CHALK)",
        )),
        Variant("STRONG14000", "14 000 вершин", FrozenPlan(
            engine001_strong14000_live, "Strong-vertex-optimization",
            "strong14000-model-reference.png", "strong-original-native-control.png",
            "Strong-14000 — независимое упрощение (MODEL_ONLY)",
            "Strong-14000: 1682 штрихов / 14000 вершин — Stage6 + Monitor + Bridge (5990 CHALK)",
            warning='69 коротких ненулевых штрихов; эталон — MODEL_ONLY, не Egret.\n',
        )),
    )),
    Experiment("A27-V4", "A27-V4", "drawing", (
        Variant("A27V4", "Illustration", FrozenPlan(
            engine001_a27_v4_live, "A27-V4-5990-live.zip",
            "v4-model-reference.png", "a27-native-control.png",
            "A27-V4-5990 — независимый план (MODEL_ONLY)",
            "A27-V4: 2995 штрихов / 5990 вершин — Stage6 + Monitor + Bridge (5990 CHALK)",
            warning='137 коротких ненулевых штрихов; эталон — MODEL_ONLY, не Egret. При схлопывании после калибровки запуск блокируется.\n',
        )),
    )),
    # UI-01 proposals have no live adapter. Neither UI nor Stage6 can launch them.
    Experiment("GEO1-E", "GEO1-E", "drawing", (
        Variant("GEO1-E-HOME", "Home"),
        Variant("GEO1-E-PINK", "Pink"),
        Variant("GEO1-E-HELLO", "Hello"),
        Variant("GEO1-E-SECOND-PNG", "Second PNG"),
        Variant("GEO1-E-WV", "wV"),
    )),
    Experiment("BOARD-CLOSED-01", "Проверка контура", "diagnostics", (
        Variant("BOARD-CLOSED-01-CW", "Круг по часовой стрелке"),
        Variant("BOARD-CLOSED-01-CCW", "Круг против часовой стрелки"),
        Variant("BOARD-CLOSED-01-ARC", "Открытая дуга"),
        Variant("BOARD-CLOSED-01-SEGMENTS", "Отдельные отрезки"),
        Variant("BOARD-CLOSED-01-OUTSIDE", "Старт снаружи"),
    )),
))
