"""Immutable independent Strong native archive intake; experimental Stage6 replay."""
from __future__ import annotations

import gzip
import io
import json
import math
from pathlib import Path
import zipfile

from engine001_a28_live import BOARD, digest, finite, require

SCHEMA = "ENGINE001_S5_INDEPENDENT_STRONG_NATIVE_STAGE6_V1"
LABEL = "Strong / original independent optimization"
SOURCE_RUN = "46520009203"
ARTIFACT_ID = 15426627568
BASE_SHA = "c32b405f979d8eb524323d1208835cbef29269dd"
ARCHIVE_SHA = "a22c68e8e4dbe1bcc2bfa3214a56e2abd5f04f5f189ec0741e9c829a67babedc"
PLAN_MEMBER = "strong-plan.json.gz"
PLAN_SHA = "11aefae34985a82390dc3a9e0435d8833fc823f72f99d604c99dae3b7c2cbf93"
CANONICAL_SHA = "15f842e27f15dc7df63fcc6b24ee9c056f901338081d3c798971d1491ae81fd5"
REPORT_SHA = "5cf3efe3aa9bfc8a0b5802710b53287c34838e09aca38787cd30f9408fc8c883"
REFERENCE_MEMBER = "strong-full.png"
REFERENCE_SHA = "42cbc19b2bb08ebc158fbb83800ec99e0663a5b0baf89ca94ddede7db4e2897a"
CONTROL_MEMBER = "a27-full.png"
CONTROL_SHA = "0654e2ee8224df98615048f0d7981d62ea2b59893970e31f50962c34569e5b2b"
CONTOUR_STROKES, CONTOUR_VERTICES = 631, 24400
FULL_STROKES, FULL_VERTICES = 1682, 29111
QUOTA_RESERVE, QUOTA_STOP_POINT_COUNT, QUOTA_MAX_POINTS = 10, 5990, 6000


def report_identity():
    return dict(schema=SCHEMA, baseline_sha=BASE_SHA, baseline_run=SOURCE_RUN,
                archive_sha256=ARCHIVE_SHA, plan_sha256=PLAN_SHA,
                source_artifact_id=ARTIFACT_ID, plan_member=PLAN_MEMBER,
                plan_canonical_sha256=CANONICAL_SHA, plan_label=LABEL,
                native_reference_sha256=REFERENCE_SHA, native_control_sha256=CONTROL_SHA,
                source_arm="prune-15pct-strong", planned_contour_strokes=CONTOUR_STROKES,
                planned_fill_strokes=FULL_STROKES-CONTOUR_STROKES,
                requested_quota_reserve=QUOTA_RESERVE,
                requested_quota_stop_point_count=QUOTA_STOP_POINT_COUNT)


def validate_paths(paths):
    require(isinstance(paths,list) and len(paths)==FULL_STROKES,
            "Wrong original Strong stroke count")
    ids=set()
    count=0
    for p in paths:
        require(isinstance(p,dict) and isinstance(p.get("strokeId"),str)
                and p["strokeId"] not in ids, "Invalid/duplicate Strong stroke")
        ids.add(p["strokeId"])
        require(type(p.get("width")) is int and 1<=p["width"]<=10
                and type(p.get("colorRgb")) is int and 0<=p["colorRgb"]<=0xffffff,
                "Invalid Strong brush")
        pts=p.get("points")
        require(isinstance(pts,list) and len(pts)>=2, "Invalid Strong polyline")
        for q in pts:
            require(isinstance(q,dict) and finite(q.get("x")) and finite(q.get("y"))
                    and 0<=q["x"]<BOARD[0] and 0<=q["y"]<BOARD[1],
                    "Strong vertex outside board")
            count+=1
        require(math.fsum(math.hypot(b["x"]-a["x"],b["y"]-a["y"]) for a,b in zip(pts,pts[1:]))>5*150/414,
                "Strong stroke below source minimum length")
    require(count==FULL_VERTICES,"Wrong original Strong vertex count")
    require(all(p["width"]==1 for p in paths[:CONTOUR_STROKES])
            and sum(len(p["points"]) for p in paths[:CONTOUR_STROKES])==CONTOUR_VERTICES,
            "Wrong original Strong contour")
    require(digest(json.dumps(paths,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8"))==CANONICAL_SHA,
            "Strong parsed plan identity changed")
    return paths


def load_plan(archive):
    data=Path(archive).read_bytes()
    require(digest(data)==ARCHIVE_SHA,"Wrong Strong native archive SHA-256 (artifact 15426627568 required)")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None,"Strong archive CRC failure")
        def checked(member,expected):
            packed=z.read(member)
            require(digest(packed)==expected,"Wrong original Strong member SHA-256: "+member)
            return packed
        report=json.loads(checked("report.json",REPORT_SHA))
        require(report["experiment"]=="A27-INDEPENDENT-01-STRONG"
                and report["sha"]==BASE_SHA and str(report["run"])==SOURCE_RUN
                and report["strong_plan_sha256"]==PLAN_SHA
                and report["strong_strokes"]==FULL_STROKES and report["strong_vertices"]==FULL_VERTICES
                and report["baseline_rgba_exact"] is True and report["blank_pass"] is True
                and report["small_reference_exact"] is True,"Wrong Strong native replay provenance")
        paths=validate_paths(json.loads(gzip.decompress(checked(PLAN_MEMBER,PLAN_SHA))))
        return paths,checked(REFERENCE_MEMBER,REFERENCE_SHA),checked(CONTROL_MEMBER,CONTROL_SHA)
