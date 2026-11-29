"""Immutable A37 combined-endpoint plan intake for the A38 live-only Stage6 experiment."""
from __future__ import annotations

import gzip
import io
import json
from pathlib import Path
import zipfile

from engine001_a28_live import BOARD, digest, finite, require

SCHEMA = "ENGINE001_S5_A38_NATIVE_STAGE6_V1"
LABEL = "A38 / A37 combined-endpoint 360"
SOURCE_RUN = "46208016759"
ARTIFACT_ID = 15288712149
BASE_SHA = "a938eb6db9b3359a0fb59abca9262535d9ee8712"
ARCHIVE_SHA = "8bc248bd11f8333dbf520e1be8d4f0b8cf69d9d8c3d0c76ab4307a8818136165"
PLAN_MEMBER = "combined-endpoint-full-plan.json.gz"
PLAN_SHA = "c649ad59ccda7cc99ed73209886c4c869c72ee95167e5b37921cb1ef1a3ce00c"
CANONICAL_SHA = "22c13ff16caf27e1125f619878931c4875ccced37e1eaf09a376ec67d0dcdda8"
CONTOUR_MEMBER = "combined-endpoint-contour-plan.json.gz"
CONTOUR_SHA = "2307ed8d0bc1c83340642098ef6352981403a73bee47916ef1ac11a6ade98cc3"
REFERENCE_MEMBER = "combined-endpoint-full.png"
REFERENCE_SHA = "b15ee364066df51d710cf2d55fb1183661528f5c5528fc666474c59ff551327e"
CONTROL_MEMBER = "rdp3-full.png"
CONTROL_SHA = "e4a2df33101c8ba5ecf7de5c503ecbf597b11be4d4e15eae72e966b135ec2038"
CONTOUR_STROKES, CONTOUR_VERTICES = 360, 5982
FULL_STROKES, FULL_VERTICES = 2466, 11694


def report_identity():
    return dict(schema=SCHEMA, baseline_sha=BASE_SHA, baseline_run=SOURCE_RUN,
                archive_sha256=ARCHIVE_SHA, plan_sha256=PLAN_SHA,
                source_artifact_id=ARTIFACT_ID, plan_member=PLAN_MEMBER,
                plan_canonical_sha256=CANONICAL_SHA, plan_label=LABEL,
                native_reference_sha256=REFERENCE_SHA, contour_plan_sha256=CONTOUR_SHA,
                native_control_sha256=CONTROL_SHA, tolerance_source_px=3.0,
                endpoint_join_radius_source_px=12, source_arm="combined-endpoint",
                planned_contour_strokes=CONTOUR_STROKES,
                planned_fill_strokes=FULL_STROKES-CONTOUR_STROKES)


def validate_paths(paths):
    """Fail closed if the parsed frozen plan changed before Stage6 preflight."""
    require(isinstance(paths, list) and len(paths) == FULL_STROKES,
            "Wrong A37 combined-endpoint full stroke count")
    ids = set()
    count = 0
    for p in paths:
        require(isinstance(p, dict) and isinstance(p.get("strokeId"), str)
                and p["strokeId"] not in ids, "Invalid/duplicate A37 combined-endpoint stroke")
        ids.add(p["strokeId"])
        require(type(p.get("width")) is int and 1 <= p["width"] <= 10
                and type(p.get("colorRgb")) is int and 0 <= p["colorRgb"] <= 0xffffff,
                "Invalid A37 combined-endpoint brush")
        require(isinstance(p.get("points"), list) and len(p["points"]) >= 2,
                "Invalid A37 combined-endpoint polyline")
        for q in p["points"]:
            require(isinstance(q, dict) and finite(q.get("x")) and finite(q.get("y"))
                    and 0 <= q["x"] < BOARD[0] and 0 <= q["y"] < BOARD[1],
                    "A37 combined-endpoint vertex outside board")
            count += 1
    require(count == FULL_VERTICES, "Wrong A37 combined-endpoint full vertex count")
    require(all(p["width"] == 1 for p in paths[:CONTOUR_STROKES])
            and sum(len(p["points"]) for p in paths[:CONTOUR_STROKES]) == CONTOUR_VERTICES,
            "Wrong A37 combined-endpoint contour")
    require(digest(json.dumps(paths, sort_keys=True, separators=(",", ":"),
                              allow_nan=False).encode("utf-8")) == CANONICAL_SHA,
            "A37 combined-endpoint parsed plan identity changed")
    return paths


def load_plan(archive):
    data = Path(archive).read_bytes()
    require(digest(data) == ARCHIVE_SHA, "Wrong A37 contour reduction archive SHA-256 (artifact 15288712149 required)")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None, "A37 archive CRC failure")
        def checked(member, expected):
            packed = z.read(member)
            require(digest(packed) == expected, "Wrong A37 combined-endpoint member SHA-256: " + member)
            return packed
        report = json.loads(z.read("a37-results.json"))
        require(report["schema"] == "ENGINE001_S5_A37_V1" and report["sha"] == BASE_SHA
                and report["run"] == SOURCE_RUN
                and report["smooth"] is False, "Wrong A37 source provenance")
        arm = report["results"]["combined-endpoint"]
        require(arm["full_plan_sha256"] == PLAN_SHA and arm["contour_plan_sha256"] == CONTOUR_SHA
                and arm["full_png_sha256"] == REFERENCE_SHA
                and arm["contour_strokes"] == CONTOUR_STROKES and arm["contour_vertices"] == CONTOUR_VERTICES
                and arm["full_strokes"] == FULL_STROKES,
                "Wrong A37 combined-endpoint result manifest")
        paths = validate_paths(json.loads(gzip.decompress(checked(PLAN_MEMBER, PLAN_SHA))))
        contour = json.loads(gzip.decompress(checked(CONTOUR_MEMBER, CONTOUR_SHA)))
        require(len(contour) == CONTOUR_STROKES and paths[:CONTOUR_STROKES] == contour,
                "A37 combined-endpoint contour prefix changed")
        return paths, checked(REFERENCE_MEMBER, REFERENCE_SHA), checked(CONTROL_MEMBER, CONTROL_SHA)
