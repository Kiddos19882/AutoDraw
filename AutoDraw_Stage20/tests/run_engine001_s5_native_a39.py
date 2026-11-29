"""A39: frozen A38 contour; incremental residual-only fill proposals and native gates."""
import argparse
import gzip
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import run_engine001_s5_native_a37 as a37
from run_engine001_s5_native_a24 import actual

a29 = a37.a29
MIN = 5 * a37.SCALE + 1e-6
SHAPE = a37.SHAPE
HASHES = {
    "combined-endpoint-contour-plan.json.gz": "2307ed8d0bc1c83340642098ef6352981403a73bee47916ef1ac11a6ade98cc3",
    "combined-endpoint-full-plan.json.gz": "c649ad59ccda7cc99ed73209886c4c869c72ee95167e5b37921cb1ef1a3ce00c",
    "combined-endpoint-contour.png": "014fcad41358f0a1244f51ba1d8b7bdb829ea0a0f230c4a3d02024e40d295e05",
    "combined-endpoint-full.png": "b15ee364066df51d710cf2d55fb1183661528f5c5528fc666474c59ff551327e",
}

def read(folder):
    for name, digest in HASHES.items():
        assert a29.sha(folder / name) == digest, name
    r = json.loads((folder / "a37-results.json").read_text("utf8"))
    assert r["schema"] == "ENGINE001_S5_A37_V1"
    assert r["sha"] == "a938eb6db9b3359a0fb59abca9262535d9ee8712"
    assert str(r["run"]) == "46208016759" and r["smooth"] is False
    def plan(n):
        with gzip.open(folder / (n + "-plan.json.gz"), "rt", encoding="utf8") as f:
            return json.load(f)
    c, f = (plan("combined-endpoint-" + n) for n in ("contour", "full"))
    assert len(c) == 360 and len(f) == 2466 and f[:360] == c
    assert sum(len(s["points"]) for s in c) == 5982
    assert sum(len(s["points"]) for s in f[360:]) == 5712
    return c, f, *[np.asarray(Image.open(folder / ("combined-endpoint-" + n + ".png")).convert("RGBA"))
                   for n in ("contour", "full")]

def xy(s):
    return np.array([(p["x"], p["y"]) for p in s["points"]], dtype=float)

def arc(q):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]

def slice_path(s, q, a, lo, hi):
    def point(t):
        return np.array([np.interp(t, a, q[:, k]) for k in range(2)])
    points = [point(lo), *q[(a > lo) & (a < hi)], point(hi)]
    return dict(s, points=[dict(x=float(p[0]), y=float(p[1])) for p in points])

def crop(s, required):
    """Local proxy proposals. Keep all exclusively required proxy pixels.
    Actual Egret, not this approximation, decides acceptance.
    """
    if not len(required):
        return []
    q = xy(s)
    # Eliminate adjacent identical vertices for arc interpolation.
    q = q[np.r_[True, np.any(np.diff(q, axis=0) != 0, axis=1)]]
    a = arc(q)
    L = a[-1]
    if L <= MIN or len(q) < 2:
        return [s]
    pixels = np.column_stack((required % SHAPE[1], required // SHAPE[1])) / 3
    best = np.full(len(pixels), np.inf)
    positions = np.zeros(len(pixels))
    for j, (p, v) in enumerate(zip(q, q[1:])):
        d = v - p
        t = np.clip((pixels - p) @ d / (d @ d), 0, 1)
        dist = np.sum((pixels - (p + t[:, None] * d)) ** 2, axis=1)
        nearer = dist < best
        positions[nearer] = a[j] + t[nearer] * (a[j+1] - a[j])
        best[nearer] = dist[nearer]
    pos = np.sort(positions)
    radius = a37.SPANS[s["width"] - 1] / 6
    options = [[s]]
    for gap in (math.inf, max(2 * MIN, 2 * radius + MIN)):
        runs = np.split(pos, np.flatnonzero(np.diff(pos) > gap) + 1)
        for pad in (1/3, 2/3, 1., radius + 1.):
            bounds = []
            for run in runs:
                lo, hi = max(0., run[0] - pad), min(L, run[-1] + pad)
                if hi - lo <= MIN:
                    lo = max(0., min((lo + hi - MIN - .01) / 2, L - MIN - .01))
                    hi = min(L, lo + MIN + .01)
                if bounds and lo <= bounds[-1][1]:
                    bounds[-1] = (bounds[-1][0], max(hi, bounds[-1][1]))
                else:
                    bounds.append((lo, hi))
            pp = [slice_path(s, q, a, lo, hi) for lo, hi in bounds]
            if any(not a37.long(p) for p in pp):
                continue
            # Do not fragment small savings; proxy test excludes lost required pixels.
            if a37.total(pp) + 2 * (len(pp) - 1) >= L - 1e-7:
                continue
            m = np.unique(np.concatenate([a37.model_mask(p) for p in pp]))
            if np.isin(required, m).all():
                options.append(pp)
    return min(options, key=lambda p: (a37.total(p) + 2 * (len(p)-1), len(p)))

def full_mask(crop_mask):
    m = np.zeros(SHAPE, bool)
    m[:, 465:915] = crop_mask
    return m.ravel()

def proposals(strokes, start, control, want, local):
    """Suffix support + immediately updated proxy coverage, in original order.
    Required footprint is the baseline native correct residual of the same color.
    """
    before, _ = actual(start, want)
    after, _ = actual(control, want)
    required = after & ~before
    proposals = {}
    colors = sorted(set(s["colorRgb"] for s in strokes))
    for color in colors:
        ids = [i for i, s in enumerate(strokes) if s["colorRgb"] == color]
        need = full_mask(required & np.all(want == a29.rgb_value(color), axis=2))
        masks = {i: a37.model_mask(strokes[i]) for i in ids}
        counts = np.zeros(math.prod(SHAPE), dtype=np.int32)
        for m in masks.values():
            counts[m] += 1
        for i in ids:
            p, m = strokes[i], masks[i]
            counts[m] -= 1
            unique = m[need[m] & (counts[m] == 0)]
            pp = crop(p, unique) if local else ([p] if len(unique) else [])
            proposals[i] = pp
            for s in pp:
                need[a37.model_mask(s)] = False
        # Any proxy-reachable required pixel must be kept covered.
        support = np.unique(np.concatenate(list(masks.values())))
        assert not need[support].any()
    return [proposals[i] for i in range(len(strokes))]

def quality(raw, control, want):
    g, _ = actual(raw, want)
    b, _ = actual(control, want)
    white = np.all(want == 255, axis=2)
    aa, bb = raw[:,465:915], control[:,465:915]
    def mae(im):
        a = im[:,:,3].astype(float)/255
        rgb = im[:,:,:3]*a[:,:,None] + 255*(1-a[:,:,None])
        return float(np.abs(rgb-want).mean())
    loss = b & ~g
    leakage = white & (aa[:,:,3] > 24) & (bb[:,:,3] <= 24)
    old, new = mae(bb), mae(aa)
    bad = full_mask(loss | leakage).reshape(SHAPE)
    outside = (raw[:,:,3] > 24) & (control[:,:,3] <= 24)
    outside[:,465:915] = False
    bad |= outside
    result = dict(lost_correct=int(loss.sum()), gained_correct=int((g & ~b).sum()),
                  new_white_leakage=int(leakage.sum()), new_outside_crop=int(outside.sum()),
                  baseline_mae=old, mae=new)
    result["pass"] = not bad.any() and new <= old + .1
    return result, bad.ravel()

def contracts():
    s = dict(points=[dict(x=160., y=20.),dict(x=190., y=20.)],
             width=1, colorRgb=0, strokeId="test")
    m = a37.model_mask(s)
    assert crop(s, np.array([],dtype=int)) == []
    r = crop(s, m[(m%SHAPE[1] > 520) & (m%SHAPE[1] < 525)])
    assert a37.total(r) < a37.total([s]) and all(a37.long(p) for p in r)
    assert np.isin(m[(m%SHAPE[1] > 520) & (m%SHAPE[1] < 525)], np.unique(np.concatenate([a37.model_mask(p) for p in r]))).all()
    s2 = dict(s, strokeId="second")
    want = np.full((720,450,3),255,np.uint8);want[55:65,5:110]=0
    start = np.zeros((*SHAPE,4),np.uint8)
    control = start.copy()
    control.reshape(-1,4)[m] = (0,0,0,255)
    pp = proposals([s,s2],start,control,want,False)
    assert pp == [[],[s2]]
    assert quality(control,control,want)[0]["pass"]
    assert not quality(start,control,want)[0]["pass"]
    print("A39 contracts PASS",flush=True)

def main(a27, a37_folder):
    import run_engine001_s5_wv_full_native as native
    import run_engine001_s5_originals_native_transfer as transfer
    ac, af, _, _, target, want = a29.read_baseline(a27)
    contour, full, cr, fr = read(a37_folder)
    tail = full[360:]
    assert tail == af[len(ac):]
    geo = transfer.layout(414,483)
    assert np.array_equal(transfer.projected(target,geo)[0],want)
    out = Path(os.environ["RUNNER_TEMP"]) / "s5-a39"
    out.mkdir(exist_ok=False)
    native.OUT = out
    def save(label, pp):
        path = out / (label + "-plan.json.gz")
        with gzip.open(path,"wt",encoding="utf8") as f:
            json.dump(pp,f,separators=(",",":"))
        return a29.sha(path)
    def stats(pp):
        return dict(strokes=len(pp),vertices=sum(len(s["points"]) for s in pp),logical_length=a37.total(pp))
    results = {}
    report = dict(schema="ENGINE001_S5_A39_V1",sha=os.environ["GITHUB_SHA"],run=os.environ["GITHUB_RUN_ID"],
                  baseline_a37=HASHES,baseline_a27=a29.EXPECTED,smooth=False,exact_CHALK="NOT_RUN",
                  live_E4="NOT_RUN",E5="NOT_RUN",user_visual_review="PENDING",results=results)
    def checkpoint():
        native.binding.write_json(out/"a39-results.json",report)
    with native.binding.native.p4b7.native_egret_session(Path.cwd()) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        line=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        ref=native.render(driver,"reference-original",line)
        js=native.full_fixture();a=js.index("function renderComplexHoldoutColorProbe(");b=js.index("const board = makeTemporalBoard(",a)
        guard=js[a:b];anchor=" ||\n          stroke.points.length > 128";assert guard.count(anchor)==1
        driver.execute_script(js[:a]+guard.replace(anchor,"")+js[b:])
        assert np.array_equal(ref,native.render(driver,"reference-expanded",line))
        assert np.array_equal(cr,native.render(driver,"baseline-contour",contour))
        assert np.array_equal(fr,native.render(driver,"baseline-full",full))
        save("baseline-contour",contour);save("baseline-full",full)
        phases={};prefix=list(contour)
        for w in range(10,0,-1):
            batch=[s for s in tail if s["width"]==w]
            prefix+=batch
            raw=fr if w==1 else native.render(driver,f"baseline-w{w:02}",prefix)
            phases[w]=(batch,list(prefix),raw)
        assert prefix == full
        grid=Image.new("RGB",(450*3,760),"white")
        draw=ImageDraw.Draw(grid)
        def panel(i,label,im):
            picture=Image.new("RGBA",(450,720),"white")
            picture.alpha_composite(Image.fromarray(im[:,465:915],"RGBA"))
            grid.paste(picture.convert("RGB"),(450*i,40))
            draw.text((450*i+5,5),label,fill="black")
        panel(0,"A38 baseline",fr)
        for arm,local in (("prune",False),("local",True)):
            pp=list(contour);raw=cr;history=[];audit=[];serial=0
            results[arm]=dict(history=history,audit=audit)
            for w in range(10,0,-1):
                batch,baseplan,base=phases[w]
                label=f"{arm}-w{w:02}"
                proposed=proposals(batch,raw,base,want,local) if w<10 else [[s] for s in batch]
                # Validate new geometry individually using the same alpha/10% rule as A27.
                _,missing=actual(raw,want)
                for i,group in enumerate(proposed):
                    original=batch[i]
                    if not group or group==[original]:
                        continue
                    valid=True
                    for j,s in enumerate(group):
                        s["strokeId"]=f"icon-{9600000+serial}"
                        serial+=1
                        # Keep original source stroke ID in audit, candidate identity independent.
                        solo=native.render(driver,"probe", [s])
                        alpha=solo[:,:,3]
                        own=np.all(want==a29.rgb_value(s["colorRgb"]),axis=2)
                        n=int((alpha>0).sum())
                        cc=alpha[:,465:915]
                        foreign=n-int(((cc>0)&own).sum())
                        gain=int(((cc>24)&own&missing).sum())
                        ok=n>0 and foreign*100<=10*n and gain>0 and a37.long(s)
                        # Store exact native alpha, cropped to the nonzero bbox, for audit.
                        ys,xs=np.nonzero(alpha)
                        if n:
                            box=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
                            filename=f"probe-{w:02}-{i:04}-{j:02}.png"
                            Image.fromarray(alpha[box[1]:box[3],box[0]:box[2]]).save(out/filename)
                        else:
                            box=None;filename=None
                        audit.append(dict(original=original["strokeId"],candidate=s,ink=n,foreign=foreign,gain=gain,
                                          accepted=ok,alpha_bbox=box,alpha_png=filename,
                                          alpha_sha256=a29.sha(out/filename) if filename else None))
                        valid &= ok
                    if not valid:
                        proposed[i]=[original]
                def assembled():
                    return pp+[s for group in proposed for s in group]
                candidate=assembled();attempts=[]
                for attempt in range(3):
                    name=f"{label}-try{attempt}"
                    save(name,candidate)
                    image=native.render(driver,name,candidate)
                    test,bad=quality(image,base,want)
                    attempts.append(dict(attempt=attempt,quality=test,plan=stats(candidate)))
                    if test["pass"]:
                        break
                    # Restore only changed source strokes touching observed loss;
                    # otherwise fall back to the untouched width.
                    repair=[i for i,g in enumerate(proposed) if g!=[batch[i]]
                            and bad[a37.model_mask(batch[i])].any()]
                    if not repair:break
                    for i in repair:proposed[i]=[batch[i]]
                    candidate=assembled()
                fallback=None
                if not test["pass"]:
                    candidate=pp+batch
                    name=f"{label}-fallback-width"
                    save(name,candidate);image=native.render(driver,name,candidate)
                    test,_=quality(image,base,want)
                    fallback="original_width"
                    if not test["pass"]:
                        candidate=baseplan;image=base
                        fallback="original_prefix"
                        test,_=quality(image,base,want)
                assert test["pass"] and candidate[:360]==contour
                assert len({s["strokeId"] for s in candidate})==len(candidate)
                assert all(a37.long(s) for s in candidate)
                pp,raw=candidate,image
                sha=save(label,pp)
                Image.fromarray(raw).save(out/(label+".png"))
                history.append(dict(width=w,attempts=attempts,fallback=fallback,quality=test,
                                    baseline=stats(baseplan),accepted=stats(pp),plan_sha256=sha,
                                    png_sha256=a29.sha(out/(label+".png"))))
                checkpoint()
                print(arm,w,history[-1]["accepted"],test,fallback,flush=True)
            final=stats(pp);base=stats(full)
            final.update(fill=stats(pp[360:]),baseline=base,baseline_fill=stats(tail),
                         quality=quality(raw,fr,want)[0],plan_sha256=save(arm+"-full",pp),
                         full_score=transfer.score(arm+"-full",raw,target,geo,out)[0])
            Image.fromarray(raw).save(out/(arm+"-full.png"))
            final["png_sha256"]=a29.sha(out/(arm+"-full.png"))
            results[arm]["final"]=final
            panel(1 if arm=="prune" else 2,f"{arm}: {len(pp)} strokes",raw)
            grid.save(out/"comparison.png");checkpoint()
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--contracts",action="store_true")
    p.add_argument("--a27",type=Path);p.add_argument("--a37",type=Path)
    args=p.parse_args()
    if args.contracts:contracts()
    else:
        if not args.a27 or not args.a37:p.error("a27 and a37 required")
        main(args.a27,args.a37)
