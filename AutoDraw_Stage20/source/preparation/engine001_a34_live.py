"""Immutable A33.6 RDP 2 plan intake for the A34 live-only Stage6 experiment."""
from __future__ import annotations

import gzip
import io
import json
from pathlib import Path
import zipfile

from engine001_a28_live import BOARD, digest, finite, require

SCHEMA = "ENGINE001_S5_A34_NATIVE_STAGE6_V1"
LABEL = "A34 / A33.6 RDP 2 px"
SOURCE_RUN = "46200828037"
ARTIFACT_ID = 15284614343
BASE_SHA = "ce324ef25566253cc917825444c73a3da5cc31c0"
ARCHIVE_SHA = "1db120b43cf444c16dff563bd4cac85944c34bd3fc617ff87e1bc57e91c06cad"
PLAN_MEMBER = "rdp2-full-plan.json.gz"
PLAN_SHA = "416c8670e0667abbb4d584425c3753af1673d635776cf450316275ae177def4c"
CANONICAL_SHA = "3d8927a8067ebbd48fdf48432f4f70c8759b27c7dbbc680b0f58b1db2eb6c488"
CONTOUR_MEMBER = "rdp2-contour-plan.json.gz"
CONTOUR_SHA = "2948bf2246235c38523d01bb0476293c1e2ba2195b372874ee4664a82516eaf6"
REFERENCE_MEMBER = "rdp2-full.png"
REFERENCE_SHA = "cdf648df489fff93cf24bfefc4e94822b0fb2c9f35d6dbe65f11d1c9e774fb50"
CONTROL_MEMBER = "a31-full.png"
CONTROL_SHA = "c0f4f7125cd905810a1bfb8c0a4757d156bf1601de92687165748745a3006fed"
CONTOUR_STROKES, CONTOUR_VERTICES = 419, 11441
FULL_STROKES, FULL_VERTICES = 2525, 17153


def report_identity():
    return dict(schema=SCHEMA, baseline_sha=BASE_SHA, baseline_run=SOURCE_RUN,
                archive_sha256=ARCHIVE_SHA, plan_sha256=PLAN_SHA,
                source_artifact_id=ARTIFACT_ID, plan_member=PLAN_MEMBER,
                plan_canonical_sha256=CANONICAL_SHA, plan_label=LABEL,
                native_reference_sha256=REFERENCE_SHA, contour_plan_sha256=CONTOUR_SHA,
                native_control_sha256=CONTROL_SHA, tolerance_source_px=2.0,
                planned_contour_strokes=CONTOUR_STROKES,
                planned_fill_strokes=FULL_STROKES-CONTOUR_STROKES)


def validate_paths(paths):
    """Fail closed if the parsed frozen plan changed before Stage6 preflight."""
    require(isinstance(paths, list) and len(paths) == FULL_STROKES,
            "Wrong A33.6 full stroke count")
    ids = set()
    count = 0
    for p in paths:
        require(isinstance(p, dict) and isinstance(p.get("strokeId"), str)
                and p["strokeId"] not in ids, "Invalid/duplicate A33.6 stroke")
        ids.add(p["strokeId"])
        require(type(p.get("width")) is int and 1 <= p["width"] <= 10
                and type(p.get("colorRgb")) is int and 0 <= p["colorRgb"] <= 0xffffff,
                "Invalid A33.6 brush")
        require(isinstance(p.get("points"), list) and len(p["points"]) >= 2,
                "Invalid A33.6 polyline")
        for q in p["points"]:
            require(isinstance(q, dict) and finite(q.get("x")) and finite(q.get("y"))
                    and 0 <= q["x"] < BOARD[0] and 0 <= q["y"] < BOARD[1],
                    "A33.6 vertex outside board")
            count += 1
    require(count == FULL_VERTICES, "Wrong A33.6 full vertex count")
    require(all(p["width"] == 1 for p in paths[:CONTOUR_STROKES])
            and sum(len(p["points"]) for p in paths[:CONTOUR_STROKES]) == CONTOUR_VERTICES,
            "Wrong A33.6 contour")
    require(digest(json.dumps(paths, sort_keys=True, separators=(",", ":"),
                              allow_nan=False).encode("utf-8")) == CANONICAL_SHA,
            "A33.6 parsed plan identity changed")
    return paths


def load_plan(archive):
    data = Path(archive).read_bytes()
    require(digest(data) == ARCHIVE_SHA, "Wrong A33 RDP archive SHA-256 (artifact 15284614343 required)")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None, "A33 archive CRC failure")
        def checked(member, expected):
            packed = z.read(member)
            require(digest(packed) == expected, "Wrong A33.6 member SHA-256: " + member)
            return packed
        report = json.loads(z.read("a33-results.json"))
        require(report["schema"] == "ENGINE001_S5_A33_V1" and report["sha"] == BASE_SHA
                and report["run"] == SOURCE_RUN
                and report["smooth"] is False, "Wrong A33 source provenance")
        arm = report["results"]["rdp2"]
        require(arm["full_plan_sha256"] == PLAN_SHA and arm["contour_plan_sha256"] == CONTOUR_SHA
                and arm["full_png_sha256"] == REFERENCE_SHA
                and arm["tolerance_source_px"] == 2.0
                and arm["contour_strokes"] == CONTOUR_STROKES and arm["contour_vertices"] == CONTOUR_VERTICES
                and arm["full_strokes"] == FULL_STROKES and arm["full_vertices"] == FULL_VERTICES,
                "Wrong A33.6 result manifest")
        paths = validate_paths(json.loads(gzip.decompress(checked(PLAN_MEMBER, PLAN_SHA))))
        contour = json.loads(gzip.decompress(checked(CONTOUR_MEMBER, CONTOUR_SHA)))
        require(len(contour) == CONTOUR_STROKES and paths[:CONTOUR_STROKES] == contour,
                "A33.6 contour prefix changed")
        return paths, checked(REFERENCE_MEMBER, REFERENCE_SHA), checked(CONTROL_MEMBER, CONTROL_SHA)
