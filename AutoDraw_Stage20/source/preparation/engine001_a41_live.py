"""Immutable A40 Local 2 intake for A41 live-only Stage6 experiment."""
from __future__ import annotations

import gzip
import io
import json
import math
from pathlib import Path
import zipfile

from engine001_a28_live import BOARD, digest, finite, require

SCHEMA = "ENGINE001_S5_A41_NATIVE_STAGE6_V1"
LABEL = "A41 / A40 Local 2"
SOURCE_RUN = "46454647637"
ARTIFACT_ID = 15394894476
BASE_SHA = "ef4b6e232358dccd6cd9aa4a231fb14b21a322fa"
ARCHIVE_SHA = "c05e333338ed3e4d683ed46488c3f31ab0bdc7c590ece6c3272a249bf635ac9b"
PLAN_MEMBER = "local-w01-try1-full-plan.json.gz"
PLAN_SHA = "15148e7ae57806611337f02ba5e872e5fb7f66eda1a915716bfb63515aae06ef"
CANONICAL_SHA = "80efa49c8f4b3893700b9a6ba0f3bff3d99d2e840e647da46ac11c0aca1286f6"
CONTOUR_MEMBER = "baseline-contour-plan.json.gz"
CONTOUR_SHA = "fbd17c2ec0c15eb2b3c36839b1f60abc9472bb0a90e6f5285c22f82f512a1aef"
REFERENCE_MEMBER = "local-w01-try1-full.png"
REFERENCE_SHA = "e4b4ef0fb5bf37ff839d3c54be5c5c225198ce9242960f52b5609d9bd5e5d48c"
CONTROL_MEMBER = "baseline-full.png"
CONTROL_SHA = "ce214b3be010f42b9689fb778b5e6c69b902323e10e00b6789c0ba15ecb2ea95"
CONTOUR_STROKES, CONTOUR_VERTICES = 360, 5982
FULL_STROKES, FULL_VERTICES = 2456, 11369
QUOTA_RESERVE = 10
QUOTA_STOP_POINT_COUNT = 5990
QUOTA_MAX_POINTS = 6000


def report_identity():
    return dict(schema=SCHEMA, baseline_sha=BASE_SHA, baseline_run=SOURCE_RUN,
                archive_sha256=ARCHIVE_SHA, plan_sha256=PLAN_SHA,
                source_artifact_id=ARTIFACT_ID, plan_member=PLAN_MEMBER,
                plan_canonical_sha256=CANONICAL_SHA, plan_label=LABEL,
                native_reference_sha256=REFERENCE_SHA, contour_plan_sha256=CONTOUR_SHA,
                native_control_sha256=CONTROL_SHA, source_arm="local-w01-try1",
                planned_contour_strokes=CONTOUR_STROKES,
                planned_fill_strokes=FULL_STROKES-CONTOUR_STROKES,
                requested_quota_reserve=QUOTA_RESERVE,
                requested_quota_stop_point_count=QUOTA_STOP_POINT_COUNT)


def validate_paths(paths):
    require(isinstance(paths,list) and len(paths)==FULL_STROKES,
            "Wrong A40 Local 2 full stroke count")
    ids=set()
    count=0
    for p in paths:
        require(isinstance(p,dict) and isinstance(p.get("strokeId"),str)
                and p["strokeId"] not in ids, "Invalid/duplicate A40 Local 2 stroke")
        ids.add(p["strokeId"])
        require(type(p.get("width")) is int and 1<=p["width"]<=10
                and type(p.get("colorRgb")) is int and 0<=p["colorRgb"]<=0xffffff,
                "Invalid A40 Local 2 brush")
        pts=p.get("points")
        require(isinstance(pts,list) and len(pts)>=2, "Invalid A40 Local 2 polyline")
        for q in pts:
            require(isinstance(q,dict) and finite(q.get("x")) and finite(q.get("y"))
                    and 0<=q["x"]<BOARD[0] and 0<=q["y"]<BOARD[1],
                    "A40 Local 2 vertex outside board")
            count+=1
        require(math.fsum(math.hypot(b["x"]-a["x"],b["y"]-a["y"]) for a,b in zip(pts,pts[1:]))>5*150/414,
                "A40 Local 2 stroke below source minimum length")
    require(count==FULL_VERTICES,"Wrong A40 Local 2 full vertex count")
    require(all(p["width"]==1 for p in paths[:CONTOUR_STROKES])
            and sum(len(p["points"]) for p in paths[:CONTOUR_STROKES])==CONTOUR_VERTICES,
            "Wrong A40 Local 2 contour")
    require(digest(json.dumps(paths,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8"))==CANONICAL_SHA,
            "A40 Local 2 parsed plan identity changed")
    return paths


def load_plan(archive):
    data=Path(archive).read_bytes()
    require(digest(data)==ARCHIVE_SHA,"Wrong A40 cross-width repair archive SHA-256 (artifact 15394894476 required)")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None,"A40 archive CRC failure")
        def checked(member,expected):
            packed=z.read(member)
            require(digest(packed)==expected,"Wrong A40 Local 2 member SHA-256: "+member)
            return packed
        report=json.loads(z.read("a40-results.json"))
        require(report["schema"]=="ENGINE001_S5_A40_V1" and report["sha"]==BASE_SHA
                and str(report["run"])==SOURCE_RUN and report["smooth"] is False,
                "Wrong A40 source provenance")
        arm=report["results"]["local-w01-try1"]
        final=arm["final"]
        require(final["plan_sha256"]==PLAN_SHA and final["png_sha256"]==REFERENCE_SHA
                and final["strokes"]==FULL_STROKES and final["vertices"]==FULL_VERTICES
                and final["fill"]["strokes"]==FULL_STROKES-CONTOUR_STROKES
                and final["fill"]["vertices"]==FULL_VERTICES-CONTOUR_VERTICES
                and final["fallback"] is None and final["quality"]["pass"] is True,
                "Wrong A40 Local 2 result manifest")
        tests=arm["history"][-1]["tests"]
        require(len(tests)==10 and {t["width"] for t in tests}==set(range(1,11))
                and all(t["quality"]["pass"] is True for t in tests),
                "A40 Local 2 quality gate provenance missing")
        paths=validate_paths(json.loads(gzip.decompress(checked(PLAN_MEMBER,PLAN_SHA))))
        contour=json.loads(gzip.decompress(checked(CONTOUR_MEMBER,CONTOUR_SHA)))
        require(len(contour)==CONTOUR_STROKES and paths[:CONTOUR_STROKES]==contour,
                "A40 Local 2 contour prefix changed")
        return paths,checked(REFERENCE_MEMBER,REFERENCE_SHA),checked(CONTROL_MEMBER,CONTROL_SHA)
