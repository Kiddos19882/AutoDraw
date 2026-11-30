"""Frozen independently simplified Strong-14000; isolated diagnostic live replay."""
from __future__ import annotations

import gzip
import io
import json
import math
from pathlib import Path
import zipfile

from engine001_a28_live import BOARD, digest, finite, require
from engine001_strong_live import (
    BASE_SHA, SOURCE_RUN, ARTIFACT_ID, PLAN_SHA as ORIGINAL_PLAN_SHA,
    REFERENCE_SHA as CONTROL_SHA,
)

SCHEMA = "ENGINE001_S5_INDEPENDENT_STRONG_14000_STAGE6_V1"
LABEL = "Strong-14000 / independent geometry reduction (MODEL_ONLY)"
ARCHIVE_SHA = "28e2b88ba6a8c8017b8fe858e425d30c240cce4fd47af98fa1e31d5f1f2e27ce"
PLAN_MEMBER = "strong-14000-plan.json.gz"
PLAN_SHA = "52cdff84526847ccd6cd3ce93acc5c07fc4d032545b3cc3e9d8b9148333bae3d"
CANONICAL_SHA = "97cd34fc673f402200df427406b726b0d3ec3965e4962c454807ed4e663a2aa7"
REFERENCE_MEMBER = "strong-14000-model-full.png"
REFERENCE_SHA = "b3dafd06d73dd8fa8f0794818e21ad2aaa2a5ebb5ab48c649095bf42d14f23e5"
CONTROL_MEMBER = "original-frozen-native.png"
CONTOUR_STROKES, CONTOUR_VERTICES = 631, 9289
FULL_STROKES, FULL_VERTICES = 1682, 14000
SHORT_STROKES = 69
QUOTA_RESERVE, QUOTA_STOP_POINT_COUNT = 10, 5990


def report_identity():
    return dict(schema=SCHEMA, baseline_sha=BASE_SHA, baseline_run=SOURCE_RUN,
                source_artifact_id=ARTIFACT_ID, source_original_plan_sha256=ORIGINAL_PLAN_SHA,
                archive_sha256=ARCHIVE_SHA, plan_sha256=PLAN_SHA,
                plan_member=PLAN_MEMBER, plan_canonical_sha256=CANONICAL_SHA,
                plan_label=LABEL, model_reference_sha256=REFERENCE_SHA,
                model_reference_status="MODEL_ONLY_NOT_EGRET",
                native_control_sha256=CONTROL_SHA, source_arm="strong-14000",
                planned_contour_strokes=CONTOUR_STROKES,
                planned_fill_strokes=FULL_STROKES-CONTOUR_STROKES,
                planned_below_original_min_length_strokes=SHORT_STROKES,
                requested_quota_reserve=QUOTA_RESERVE,
                requested_quota_stop_point_count=QUOTA_STOP_POINT_COUNT)


def validate_paths(paths):
    require(isinstance(paths, list) and len(paths)==FULL_STROKES,
            "Wrong Strong-14000 stroke count")
    count = short = 0
    ids = set()
    for p in paths:
        require(isinstance(p, dict) and isinstance(p.get("strokeId"), str)
                and p["strokeId"] not in ids, "Invalid/duplicate Strong-14000 stroke")
        ids.add(p["strokeId"])
        require(type(p.get("width")) is int and 1<=p["width"]<=10
                and type(p.get("colorRgb")) is int and 0<=p["colorRgb"]<=0xffffff,
                "Invalid Strong-14000 brush")
        pts = p.get("points")
        require(isinstance(pts, list) and len(pts)>=2, "Invalid Strong-14000 polyline")
        for q in pts:
            require(isinstance(q, dict) and finite(q.get("x")) and finite(q.get("y"))
                    and 0<=q["x"]<BOARD[0] and 0<=q["y"]<BOARD[1],
                    "Strong-14000 vertex outside board")
            count += 1
        length = math.fsum(math.hypot(b["x"]-a["x"], b["y"]-a["y"]) for a,b in zip(pts,pts[1:]))
        require(length>0, "Degenerate Strong-14000 stroke")
        # This exact selected candidate contains short nonzero polylines.
        # Never relax the original Strong or shared desktop no-collapse gate.
        short += length<=5*150/414
    require(count==FULL_VERTICES and short==SHORT_STROKES, "Wrong Strong-14000 geometry counts")
    require(all(p["width"]==1 for p in paths[:CONTOUR_STROKES])
            and sum(len(p["points"]) for p in paths[:CONTOUR_STROKES])==CONTOUR_VERTICES,
            "Wrong Strong-14000 contour")
    require(digest(json.dumps(paths,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8"))==CANONICAL_SHA,
            "Strong-14000 parsed plan identity changed")
    return paths


def load_plan(archive):
    data = Path(archive).read_bytes()
    require(digest(data)==ARCHIVE_SHA, "Wrong Strong-14000 archive SHA-256 (Strong-vertex-optimization.zip required)")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None, "Strong-14000 archive CRC failure")
        def checked(member, expected):
            packed = z.read(member)
            require(digest(packed)==expected, "Wrong Strong-14000 member SHA-256: "+member)
            return packed
        paths = validate_paths(json.loads(gzip.decompress(checked(PLAN_MEMBER,PLAN_SHA))))
        return paths, checked(REFERENCE_MEMBER,REFERENCE_SHA), checked(CONTROL_MEMBER,CONTROL_SHA)
