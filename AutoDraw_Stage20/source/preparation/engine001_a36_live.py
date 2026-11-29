"""Immutable A35 RDP 3 plan intake for the A36 live-only Stage6 experiment."""
from __future__ import annotations

import gzip
import io
import json
from pathlib import Path
import zipfile

from engine001_a28_live import BOARD, digest, finite, require

SCHEMA = "ENGINE001_S5_A36_NATIVE_STAGE6_V1"
LABEL = "A36 / A35 RDP 3 px"
SOURCE_RUN = "46205403930"
ARTIFACT_ID = 15287955053
BASE_SHA = "8fc8112b135dc9f19302c260ec6ea67d74bab3be"
ARCHIVE_SHA = "0dc5a601a1cb96aabb103ec7fd0d8bdce7848d9da1e2e0ddf11a9cf630e3e267"
PLAN_MEMBER = "rdp3-full-plan.json.gz"
PLAN_SHA = "3ac4d5a071d57001ae01e84aa222415ec383aeec67589c0987a931d7edb63343"
CANONICAL_SHA = "278aee10eb53142eae88a3fb74e4adb6761228b53a17e0a703726bc611baea8e"
CONTOUR_MEMBER = "rdp3-contour-plan.json.gz"
CONTOUR_SHA = "504eb345192ae2aa6fd4a5d56e9e41e56b14ea5d070194a1109ba1965ebe195c"
REFERENCE_MEMBER = "rdp3-full.png"
REFERENCE_SHA = "ba3cccd6eaf9840b8869bf35ffa0ea1a58417008c44442919dd5438ab355233f"
CONTROL_MEMBER = "rdp2-full.png"
CONTROL_SHA = "571256f18256ca943a4930266cff1a024a0532f649b9bd70703ecb69d2fd8c31"
CONTOUR_STROKES, CONTOUR_VERTICES = 419, 6088
FULL_STROKES, FULL_VERTICES = 2525, 11800


def report_identity():
    return dict(schema=SCHEMA, baseline_sha=BASE_SHA, baseline_run=SOURCE_RUN,
                archive_sha256=ARCHIVE_SHA, plan_sha256=PLAN_SHA,
                source_artifact_id=ARTIFACT_ID, plan_member=PLAN_MEMBER,
                plan_canonical_sha256=CANONICAL_SHA, plan_label=LABEL,
                native_reference_sha256=REFERENCE_SHA, contour_plan_sha256=CONTOUR_SHA,
                native_control_sha256=CONTROL_SHA, tolerance_source_px=3.0,
                planned_contour_strokes=CONTOUR_STROKES,
                planned_fill_strokes=FULL_STROKES-CONTOUR_STROKES)


def validate_paths(paths):
    """Fail closed if the parsed frozen plan changed before Stage6 preflight."""
    require(isinstance(paths, list) and len(paths) == FULL_STROKES,
            "Wrong A35 RDP 3 full stroke count")
    ids = set()
    count = 0
    for p in paths:
        require(isinstance(p, dict) and isinstance(p.get("strokeId"), str)
                and p["strokeId"] not in ids, "Invalid/duplicate A35 RDP 3 stroke")
        ids.add(p["strokeId"])
        require(type(p.get("width")) is int and 1 <= p["width"] <= 10
                and type(p.get("colorRgb")) is int and 0 <= p["colorRgb"] <= 0xffffff,
                "Invalid A35 RDP 3 brush")
        require(isinstance(p.get("points"), list) and len(p["points"]) >= 2,
                "Invalid A35 RDP 3 polyline")
        for q in p["points"]:
            require(isinstance(q, dict) and finite(q.get("x")) and finite(q.get("y"))
                    and 0 <= q["x"] < BOARD[0] and 0 <= q["y"] < BOARD[1],
                    "A35 RDP 3 vertex outside board")
            count += 1
    require(count == FULL_VERTICES, "Wrong A35 RDP 3 full vertex count")
    require(all(p["width"] == 1 for p in paths[:CONTOUR_STROKES])
            and sum(len(p["points"]) for p in paths[:CONTOUR_STROKES]) == CONTOUR_VERTICES,
            "Wrong A35 RDP 3 contour")
    require(digest(json.dumps(paths, sort_keys=True, separators=(",", ":"),
                              allow_nan=False).encode("utf-8")) == CANONICAL_SHA,
            "A35 RDP 3 parsed plan identity changed")
    return paths


def load_plan(archive):
    data = Path(archive).read_bytes()
    require(digest(data) == ARCHIVE_SHA, "Wrong A35 RDP archive SHA-256 (artifact 15287955053 required)")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None, "A35 archive CRC failure")
        def checked(member, expected):
            packed = z.read(member)
            require(digest(packed) == expected, "Wrong A35 RDP 3 member SHA-256: " + member)
            return packed
        report = json.loads(z.read("a35-results.json"))
        require(report["schema"] == "ENGINE001_S5_A35_V1" and report["sha"] == BASE_SHA
                and report["run"] == SOURCE_RUN
                and report["smooth"] is False, "Wrong A35 source provenance")
        arm = report["results"]["rdp3"]
        require(arm["full_plan_sha256"] == PLAN_SHA and arm["contour_plan_sha256"] == CONTOUR_SHA
                and arm["full_png_sha256"] == REFERENCE_SHA
                and arm["tolerance_source_px"] == 3.0
                and arm["contour_strokes"] == CONTOUR_STROKES and arm["contour_vertices"] == CONTOUR_VERTICES
                and arm["full_strokes"] == FULL_STROKES and arm["full_vertices"] == FULL_VERTICES,
                "Wrong A35 RDP 3 result manifest")
        paths = validate_paths(json.loads(gzip.decompress(checked(PLAN_MEMBER, PLAN_SHA))))
        contour = json.loads(gzip.decompress(checked(CONTOUR_MEMBER, CONTOUR_SHA)))
        require(len(contour) == CONTOUR_STROKES and paths[:CONTOUR_STROKES] == contour,
                "A35 RDP 3 contour prefix changed")
        return paths, checked(REFERENCE_MEMBER, REFERENCE_SHA), checked(CONTROL_MEMBER, CONTROL_SHA)
