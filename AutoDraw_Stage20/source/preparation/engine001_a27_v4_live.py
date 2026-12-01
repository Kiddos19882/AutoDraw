"""Frozen independent A27-V4-5990; isolated model-only diagnostic live replay."""
from __future__ import annotations

import gzip
import io
import json
import math
from pathlib import Path
import zipfile

from engine001_a28_live import BOARD, digest, finite, require

SCHEMA = "ENGINE001_S5_A27_INDEPENDENT_V4_STAGE6_V1"
LABEL = "A27-V4-5990 / independent raster model (MODEL_ONLY)"
BASE_SHA = "f33791afe82dee25d88c8fc0aef521b27c550861"
SOURCE_RUN = "45704720111"
SOURCE_ARCHIVE_SHA = "a17074538f9ba1015d7495cce6a9adc22567081f836d29c0457f4bff1874f583"
SOURCE_PLAN_SHA = "98c8bfa95d5e4008426eab76e76c1908cb30325ffe1e0c59bd9c19b1ff13e654"
OPTIMIZATION_ARCHIVE_SHA = "fe15724a55a0b5416ee5dc987c43fcb8d0068f20262bce6bdfc296f831892827"
ARCHIVE_SHA = "855561a77711a390268408a7f0971128236fc1e6e9af73629e9d3a6c1760b7f1"
PLAN_MEMBER = "v4-plan.json.gz"
PLAN_SHA = "46e8ac47cf8b7206b17ad8eb1a10194e7c1eae505f67c191a25cccc189717c14"
CANONICAL_SHA = "aa77745e3035cdfbd8b821e4f88bc68b211821f6a0bdf34dd8865903fb9c6930"
REFERENCE_MEMBER = "v4-model-full.png"
REFERENCE_SHA = "0806103ee967620f6cbfb63fdefe49802eec0698f4bcccabccff7fd9628f0136"
CONTROL_MEMBER = "a27-native-control.png"
CONTROL_SHA = "55a807d38b63d2f4c15db4876a53a3c88875a8ee3597d074de90c38f2ae2c877"
FULL_STROKES, FULL_VERTICES = 2995, 5990
SHORT_STROKES, AT_MOST_ONE_LOGICAL = 137, 57
COLORS = frozenset((0x535353, 0x9082BD, 0x9F9F9F, 0xB38851,
                    0xEEEEEE, 0xF29C9F, 0xFCD2BC, 0xFEFD04))
QUOTA_RESERVE, QUOTA_STOP_POINT_COUNT = 10, 5990


def report_identity():
    return dict(schema=SCHEMA, baseline_sha=BASE_SHA, baseline_run=SOURCE_RUN,
                source_a27_archive_sha256=SOURCE_ARCHIVE_SHA,
                source_original_plan_sha256=SOURCE_PLAN_SHA,
                source_optimization_archive_sha256=OPTIMIZATION_ARCHIVE_SHA,
                archive_sha256=ARCHIVE_SHA, plan_sha256=PLAN_SHA,
                plan_member=PLAN_MEMBER, plan_canonical_sha256=CANONICAL_SHA,
                plan_label=LABEL, model_reference_sha256=REFERENCE_SHA,
                model_reference_status="MODEL_ONLY_NOT_EGRET",
                native_control_sha256=CONTROL_SHA, source_arm="v4",
                planned_below_original_min_length_strokes=SHORT_STROKES,
                planned_at_most_one_logical_pixel_strokes=AT_MOST_ONE_LOGICAL,
                planned_geometry="ALL_TWO_VERTEX_STRAIGHT_STROKES",
                requested_quota_reserve=QUOTA_RESERVE,
                requested_quota_stop_point_count=QUOTA_STOP_POINT_COUNT)


def validate_paths(paths):
    require(isinstance(paths, list) and len(paths) == FULL_STROKES,
            "Wrong A27-V4 stroke count")
    ids, colors = set(), set()
    count = short = tiny = 0
    for p in paths:
        require(isinstance(p, dict) and isinstance(p.get("strokeId"), str)
                and p["strokeId"] not in ids, "Invalid/duplicate A27-V4 stroke")
        ids.add(p["strokeId"])
        require(type(p.get("width")) is int and 1 <= p["width"] <= 10
                and type(p.get("colorRgb")) is int and p["colorRgb"] in COLORS,
                "Invalid A27-V4 brush")
        colors.add(p["colorRgb"])
        pts = p.get("points")
        require(isinstance(pts, list) and len(pts) == 2, "Expected two-vertex A27-V4 stroke")
        for q in pts:
            require(isinstance(q, dict) and finite(q.get("x")) and finite(q.get("y"))
                    and 0 <= q["x"] < BOARD[0] and 0 <= q["y"] < BOARD[1],
                    "A27-V4 vertex outside board")
            count += 1
        length = math.hypot(pts[1]["x"] - pts[0]["x"], pts[1]["y"] - pts[0]["y"])
        require(length > 0, "Degenerate A27-V4 stroke")
        # Exact candidate-specific exception; the shared desktop gate still
        # rejects any two points that collapse after verified mapping/rounding.
        short += length <= 5 * 150 / 414
        tiny += length <= 1
    require(count == FULL_VERTICES and short == SHORT_STROKES and tiny == AT_MOST_ONE_LOGICAL
            and colors == COLORS, "Wrong A27-V4 geometry/color counts")
    require(digest(json.dumps(paths, sort_keys=True, separators=(",", ":"),
                              allow_nan=False).encode("utf-8")) == CANONICAL_SHA,
            "A27-V4 parsed plan identity changed")
    return paths


def load_plan(archive):
    data = Path(archive).read_bytes()
    require(digest(data) == ARCHIVE_SHA,
            "Wrong A27-V4 archive SHA-256 (A27-V4-5990-live.zip required)")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None, "A27-V4 archive CRC failure")
        def checked(member, expected):
            packed = z.read(member)
            require(digest(packed) == expected, "Wrong A27-V4 member SHA-256: " + member)
            return packed
        paths = validate_paths(json.loads(gzip.decompress(checked(PLAN_MEMBER, PLAN_SHA))))
        return paths, checked(REFERENCE_MEMBER, REFERENCE_SHA), checked(CONTROL_MEMBER, CONTROL_SHA)
