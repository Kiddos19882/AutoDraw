"""ENGINE-001 S5 GEO1. Compare open centerline reconstructions in native Egret."""
import argparse
import gzip
import json
import math
import os
from pathlib import Path
import shutil
import tempfile

import numpy as np
from PIL import Image
import geo_arcs
import geo_curves
import run_s5_t4 as t4
from run_s5_t4 import v4, v5

ID = 'ENGINE001_S5_GEO1'
BASE = 'e651d94b4f2f92dbd299a0ad9fd9f0a05728cbc7'
MODES = ('v5', 'A', 'B', 'C', 'D', 'E')


def split(path):
    # Find persistent turns on a coarse scaffold, then fit the dense subchain.
    outline = v5.rdp(path, 2.0)
    start = 0
    for a, b, c in zip(outline, outline[1:], outline[2:]):
        dot = (b[0]-a[0])*(c[0]-b[0]) + (b[1]-a[1])*(c[1]-b[1])
        if dot <= 0.5*math.dist(a,b)*math.dist(b,c):
            end = path.index(b, start+1)
            yield path[start:end+1]
            start = end
    yield path[start:]


def reconstruct(parts, mode):
    fit = geo_arcs.fit if mode in 'AB' else geo_curves.fit
    out = [parts[0][0]]
    for part in parts:
        for j in range(0, len(part)-1, 127):
            chunk = part[j:j+128]
            coords = fit(chunk, mode) if len(chunk)>2 else chunk
            for x,y in coords[1:]:
                p = (round(x), round(y))
                if p != out[-1]:
                    out.append(p)
            assert out[-1] == chunk[-1]
    return out


def generate(work, cfg):
    w, h = cfg['crop'][2:]
    candidates = {m: {} for m in MODES[1:]}
    for brush in range(10,0,-1):
        for col in range(len(cfg['palette'])):
            for variant in range(2 if brush <= 3 else 1):
                m = np.fromfile(work/f'm{brush}_{col}_{variant}.bin', np.uint8).reshape(h,w)
                for trace in v5.chains(v5.thin(m > 0)):
                    if len(trace)<5:
                        continue
                    mid = len(trace)//2
                    parts = [trace[:mid+1],trace[mid:]] if trace[0]==trace[-1] else [trace]
                    for path in parts:
                        pieces = list(split(path))
                        for mode in 'ABCD':
                            points = reconstruct(pieces, mode)
                            for size in (128,16):
                                for j in range(0,len(points)-2,size-1):
                                    p = tuple(points[j:j+size])
                                    if len(p)!=len(set(p)) or sum(map(math.dist,p,p[1:]))<5.5:
                                        continue
                                    key = (brush, col, min(p,p[::-1]))
                                    candidates[mode].setdefault(key,p)
                                    candidates['E'].setdefault(key,p)
    return candidates


def describe(paths):
    lengths = [sum(math.hypot(a['x']-b['x'], a['y']-b['y'])
                   for a,b in zip(s['points'],s['points'][1:])) for s in paths]
    moves = [math.hypot(a['points'][-1]['x']-b['points'][0]['x'],
                        a['points'][-1]['y']-b['points'][0]['y']) for a,b in zip(paths,paths[1:])]
    return dict(length_logical=sum(lengths), travel_logical=sum(moves),
                brush_changes=sum(a['width']!=b['width'] for a,b in zip(paths,paths[1:])),
                color_changes=sum(a['colorRgb']!=b['colorRgb'] for a,b in zip(paths,paths[1:])),
                polyline_strokes=sum(len(s['points'])>2 for s in paths))


def prepare(args, out):
    if args.source:
        return t4.fresh_input(args.case,args.source,out)
    root = args.baseline
    old = json.loads((root/'results.json').read_bytes())
    cfg = old['config']
    assert old['github_sha']==BASE and old['run']=='51634792798' and old['native_status']=='PASS'
    assert cfg['case']==args.case and cfg['source_sha256']==v4.sha(v4.ROOT/cfg['source'])
    assert v4.sha(root/'target.png')==cfg['raster_input_sha256']
    assert v4.sha(root/'v5/plan.json.gz')==old['arms']['v5']['plan_sha256']
    (out/'source').mkdir()
    for file in ('source/01-original.png','target.png'):
        shutil.copyfile(root/file,out/file)
    v4.prepare_masks(Image.open(out/'target.png').convert('RGB'),np.array(cfg['source_colors'],np.uint8),out)
    return cfg


def run(args, tmp):
    out = args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    t4.build(tmp,False)
    cfg = prepare(args,out)
    cfg['experiment'] = ID
    v4.write(out/'config.json',cfg)
    summary = dict(experiment=ID, config=cfg, run=os.getenv('GITHUB_RUN_ID','LOCAL'),
                   github_sha=os.getenv('GITHUB_SHA','LOCAL'), frozen_run='51634792798' if args.baseline else None,
                   hashes={str(p.resolve().relative_to(v4.ROOT).as_posix()):v4.sha(p) for p in
                           [Path(__file__),Path(geo_arcs.__file__),Path(geo_curves.__file__),
                            Path(t4.__file__),Path(v4.__file__),Path(v5.__file__),v4.CPP,v5.CPP,t4.CPP]},
                   native_status='NOT_RUN', arms={}, exact_game_chalk='UNKNOWN')
    stats = v5.curve_candidates(out,*cfg['crop'][2:],len(cfg['palette']))
    candidates = generate(out,cfg)
    for mode in MODES:
        arm = out/mode
        arm.mkdir()
        if mode!='v5':
            with (out/'curves.txt').open('w',encoding='utf8') as f:
                for (brush,col,_),p in candidates[mode].items():
                    f.write(f'{brush} {col} {len(p)} '+' '.join(f'{x} {y}' for x,y in p)+'\n')
        shutil.copyfile(out/'curves.txt',arm/'curves.txt')
        paths = t4.run_v5(out,arm,cfg,tmp/'v5.exe',5990,1996)
        assert 0 < v5.vertices(paths) <= 5990
        if args.baseline and mode=='v5':
            assert paths == json.loads(gzip.decompress((args.baseline/'v5/plan.json.gz').read_bytes()))
        report = dict(experiment=ID, run=summary['run'],github_sha=summary['github_sha'],arm=mode,
                      config=cfg,source_sha256=cfg['source_sha256'],plan_sha256=v4.sha(arm/'plan.json.gz'),
                      mode='normal',smooth=False,strokes=len(paths),vertices=v5.vertices(paths),
                      candidates=sum(stats.values()) if mode=='v5' else len(candidates[mode]),
                      native_status='NOT_RUN',exact_game_chalk='UNKNOWN',**describe(paths))
        shutil.copyfile(out/'target.png',arm/'target.png')
        v4.write(arm/'results.json',report)
        if not args.generate_only:
            v5.native_replay(arm,paths,report)
            if args.baseline and mode=='v5':
                assert Image.open(arm/'egret-full-crop.png').convert('RGB') == Image.open(
                    args.baseline/'v5/egret-full-crop.png').convert('RGB')
        summary['arms'][mode] = report
        v4.write(out/'results.json',summary)
        print(args.case,mode,report['vertices'],report['strokes'],flush=True)
    if not args.generate_only:
        summary['native_status']='PASS'
    v4.write(out/'results.json',summary)
    for p in out.glob('*.bin'):
        p.unlink()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--case',required=True)
    parser.add_argument('--generate-only',action='store_true')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--source',type=Path)
    group.add_argument('--baseline',type=Path)
    with tempfile.TemporaryDirectory() as directory:
        run(parser.parse_args(),Path(directory).resolve())
