"""ENGINE-001 S5 T4. Isolate curve priority under fixed and V4-derived caps."""
import argparse
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image
import run_engine001_s5_independent_v4_transfer as v4
import run_engine001_s5_independent_v5_transfer as v5

CPP = Path(__file__).resolve().with_name("s5_t4_optimizer.cpp")
EXPERIMENT = "ENGINE001_S5_T4_1"


def build(tmp, fresh):
    # Guard the single parameter substitution and leave the archived source intact.
    code = v5.CPP.read_text(encoding="utf8")
    anchor = "const int cap=phase==0?1996:VERTEX_BUDGET;"
    if code.count(anchor) != 1:
        raise ValueError("Unexpected T3 selector")
    (tmp/"t4_runtime.inc").write_text(code.replace(anchor, "const int cap=phase_cap(phase);"), encoding="utf8")
    compiler = [os.environ.get("CXX", "g++"), "-std=c++17", "-O3"]
    for src, name in [(CPP, "v5"), (v4.CPP, "v4")]:
        if name == "v4" and not fresh:
            continue
        subprocess.run([*compiler, "-I", str(tmp), "-I", str(v5.CPP.parent),
                        str(src), "-o", str(tmp/(name+".exe"))], check=True)


def fresh_input(case, source, out):
    import run_engine001_s5_v4_after_a27_transfer as t2
    if source.is_absolute() or case in v4.CASES:
        raise ValueError("Expected a relative source path and new case ID")
    rel = (v4.ROOT/source).resolve(strict=True).relative_to(v4.ROOT)
    v4.CASES[case] = rel.as_posix()
    prep = out/"preparation"
    prep.mkdir()
    target, layout = t2.prepare(case, prep)
    want, _, _ = t2.transfer.projected(target, layout)
    board = np.full((720, 1380, 3), 255, np.uint8)
    board[:, 465:915] = want
    yy, xx = np.nonzero(np.any(board != 255, axis=2))
    if not len(xx):
        raise ValueError("Empty projected foreground")
    x, y = max(0, int(xx.min())-12), max(0, int(yy.min())-12)
    rgb = board[y:int(yy.max())+13, x:int(xx.max())+13]
    colors = np.unique(rgb.reshape(-1, 3), axis=0)
    colors = colors[np.any(colors != 255, axis=1)]
    if not 1 <= len(colors) <= 8:
        raise ValueError("Unsupported RTV palette size")
    cfg = t2.raster_input(case, out, rgb, colors, (x, y, rgb.shape[1], rgb.shape[0]),
                          "RTV04 projected", prep/"source")
    cfg["source_palette_manifest"]["palette"] = "projected nonwhite RTV colors"
    return cfg


def run_v5(work, arm, cfg, exe, limit, reserve):
    x, y, w, h = cfg["crop"]
    pal = cfg["palette"]
    with (arm/"optimizer.log").open("wb") as log:
        subprocess.run([str(exe), str(w), str(h), str(len(pal)+1)], cwd=work,
                       env=dict(os.environ, T4_LIMIT=str(limit), T4_RESERVE=str(reserve)),
                       stdout=log, stderr=log, check=True)
    selected = (work/"selected-v5.txt").replace(arm/"selected-v5.txt")
    paths = []
    for row in selected.read_text().splitlines():
        width, color, n, gain, *xy = map(int, row.split())
        assert 1 <= width <= 10 and 0 <= color < len(pal) and gain > 0
        assert 2 <= n <= 128 and len(xy) == 2*n
        pts = [dict(x=(x+a+.5)/3, y=(y+b+.5)/3) for a,b in zip(xy[::2], xy[1::2])]
        assert pts[0] != pts[-1] and all(a != b for a,b in zip(pts, pts[1:]))
        assert all(0 <= p["x"] < 460 and 0 <= p["y"] < 240 for p in pts)
        paths.append(dict(strokeId=f"icon-{len(paths)}", width=width, colorRgb=pal[color], points=pts))
    (arm/"plan.json.gz").write_bytes(gzip.compress(json.dumps(paths, separators=(",", ":")).encode(), mtime=0))
    return paths


def ink(image, target):
    colors = np.unique(np.asarray(target).reshape(-1, 3), axis=0)
    pal = np.vstack([colors[np.any(colors != 255, axis=1)], [255]*3]).astype(np.int16)
    return np.abs(np.asarray(image, dtype=np.int16)[:,:,None,:]-pal).sum(-1).argmin(-1) < len(pal)-1


def compare(out, masks, fg, left, right, kind):
    a, b = masks[left], masks[right]
    result = {}
    for label, mask in (("lost", fg & a & ~b), ("gained", fg & ~a & b)):
        result[label] = int(mask.sum())
        Image.fromarray(mask.astype(np.uint8)*255).save(out/f"{left}-to-{right}-{kind}-{label}.png")
    return result


def common_prefixes(straight, mixed):
    """Largest equal cost with complete strokes only. Never pad a plan."""
    if any(len(p["points"]) != 2 for p in straight):
        raise ValueError("Not a V4 plan")
    used = end = budget = 0
    for i, stroke in enumerate(mixed, 1):
        used += len(stroke["points"])
        if used > 2*len(straight):
            break
        if used % 2 == 0:
            end, budget = i, used
    return straight[:budget//2], mixed[:end]


def experiment(args, tmp):
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    build(tmp, args.source is not None)
    direct = out/"v4"
    direct.mkdir()
    if args.baseline:
        cfg, baseline = v5.load_baseline(args.case, args.baseline.resolve(), out)
        shutil.copyfile(args.baseline/"direct-rtv/plan.json.gz", direct/"plan.json.gz")
        paths = json.loads(gzip.decompress((direct/"plan.json.gz").read_bytes()))
        assert v5.vertices(paths) == baseline["vertices"] and len(paths) == baseline["strokes"]
    else:
        cfg = fresh_input(args.case, args.source, out)
        def prepare(_, arm):
            shutil.copyfile(out/"target.png", arm/"target.png")
            v4.prepare_masks(Image.open(arm/"target.png").convert("RGB"), np.array(cfg["source_colors"], np.uint8), arm)
            return cfg
        paths, _ = v4.generate(args.case, direct, tmp/"v4.exe", prepare)
    cfg["experiment"] = EXPERIMENT
    v4.write(out/"config.json", cfg)
    target = Image.open(out/"target.png").convert("RGB")
    fg = np.any(np.asarray(target) != 255, axis=2)
    straight = paths
    v4_count = v5.vertices(paths)
    summary = dict(experiment=EXPERIMENT, github_sha=os.getenv("GITHUB_SHA", "LOCAL"),
                   run=os.getenv("GITHUB_RUN_ID", "LOCAL"), config=cfg, smooth=False, mode="normal",
                   exact_game_chalk="UNKNOWN", visual_acceptance="PENDING",
                   input_mode="frozen_t2" if args.baseline else "fresh_rtv",
                   hashes={str(p.relative_to(v4.ROOT)): v4.sha(p) for p in
                           (Path(__file__).resolve(), CPP, v4.CPP, v5.CPP, v5.MANIFEST)},
                   native_status="NOT_RUN", comparisons={}, arms={})
    if args.baseline:
        measured = v5.measure(Image.open(out/"v4-native.png").convert("RGB"), target, cfg)
        for key, value in baseline["against_same_rtv"].items():
            assert abs(measured[key]-value) < 1e-10
        summary["historical_v4"] = measured
    summary["curves"] = v5.curve_candidates(out, *cfg["crop"][2:], len(cfg["palette"]))
    masks = {"model": {}}
    if not args.generate_only:
        masks["native"] = {}
    pairs = [("v4","v5"), ("v4","v5-zero"), ("v4","v5-matched"), ("v5","v5-zero")]
    arms = [("v4", v5.BUDGET, None), ("v5", v5.BUDGET, 1996),
                                 ("v5-zero", v5.BUDGET, 0), ("v5-matched", v4_count, 1996)]
    prefixes = {}
    for name, limit, reserve in arms:
        arm = out/name
        if name != "v4":
            arm.mkdir()
            if name in prefixes:
                paths = prefixes[name]
                (arm/"plan.json.gz").write_bytes(gzip.compress(
                    json.dumps(paths, separators=(",", ":")).encode(), mtime=0))
            else:
                paths = run_v5(out, arm, cfg, tmp/"v5.exe", limit, reserve)
        if name == "v5-zero":
            zero_paths = paths
        if name == "v5-matched":
            a, b = common_prefixes(straight, paths)
            summary["equal_source"] = name
            if not a:
                # Separate diagnostic only: an odd first stroke may prevent any common prefix.
                a, b = common_prefixes(straight, zero_paths)
                summary["equal_source"] = "v5-zero" if a else None
            if v5.vertices(paths) == v4_count:
                summary["equal_pair"] = ["v4", name]
            elif a:
                prefixes.update({"v4-prefix": a, "v5-prefix": b})
                arms.extend((key, v5.vertices(a), None) for key in prefixes)
                pairs.append(("v4-prefix", "v5-prefix"))
                summary["equal_pair"] = list(prefixes)
            else:
                summary["equal_pair"] = None
        shutil.copyfile(out/"target.png", arm/"target.png")
        n = v5.vertices(paths)
        assert 0 < n <= limit <= 5990
        model = v4.render_model(paths, cfg)
        model.save(arm/"model-full.png")
        report = dict(experiment=EXPERIMENT, run=summary["run"], github_sha=summary["github_sha"],
                      config=cfg, arm=name, limit=limit, reserve=min(limit, reserve) if reserve is not None else None,
                      prefix_of=(summary["equal_source"] if name == "v5-prefix" else "v4") if name in prefixes else None,
                      source_sha256=cfg["source_sha256"], vertices=n, strokes=len(paths),
                      actual_equals_v4=n == v4_count, vertex_delta_vs_v4=n-v4_count,
                      mode="normal", smooth=False, native_status="NOT_RUN", exact_game_chalk="UNKNOWN",
                      plan_sha256=v4.sha(arm/"plan.json.gz"), model=v5.measure(model, target, cfg))
        v4.write(arm/"results.json", report)
        if not args.generate_only:
            v5.native_replay(arm, paths, report)
            if name == "v4" and args.baseline:
                summary["v4_native_identical"] = np.array_equal(
                    np.asarray(Image.open(arm/"egret-full-crop.png").convert("RGB")),
                    np.asarray(Image.open(out/"v4-native.png").convert("RGB")))
        for kind, store in masks.items():
            im = model if kind == "model" else Image.open(arm/"egret-full-crop.png").convert("RGB")
            store[name] = ink(im, target)
            missed = fg & ~store[name]
            assert missed.sum() == report[kind]["missed_foreground_pixels"]
            Image.fromarray(missed.astype(np.uint8)*255).save(arm/f"{kind}-missed.png")
        summary["arms"][name] = report
        v4.write(out/"results.json", summary)
        print("T4", args.case, name, n, "delta vs V4", n-v4_count, flush=True)
    for kind, store in masks.items():
        summary["comparisons"][kind] = {f"{a}-to-{b}": compare(out, store, fg, a, b, kind)
            for a,b in pairs}
    if not args.generate_only:
        summary["native_status"] = "PASS" if summary.get("v4_native_identical", True) else "PARTIAL"
    v4.write(out/"results.json", summary)
    for pattern in ("m*.bin","detail.bin","cost.bin","state.bin"):
        for p in out.glob(pattern):
            p.unlink()


def main():
    if not __debug__:
        raise RuntimeError("Assertions required by archived experiments")
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--generate-only", action="store_true")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--baseline", type=Path)
    group.add_argument("--source", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        experiment(args, Path(tmp).resolve())


if __name__ == "__main__":
    main()
