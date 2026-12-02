"""ENGINE-001 S5 independent V4 transfer T1, exploratory, no live tests.

Hypothesis: the V4 straight-segment greedy objective transfers to new prepared
images without manual image-specific settings. Five whole originals; frozen
budget 2995 strokes / 5990 vertices, widths 1..10, normal, smooth=False.
Adapt V4's hardcoded ROI/palette and face/eye priority to a centered fit and
automatic local boundary priority. Use pinned engine palette, per-image deterministic 8-color reduction (not planner).
Read pure board RGBA from pinned Egret; compare prepared vs model vs native,
and 1971-stroke prefix as a descriptive checkpoint (not a CHALK prediction).
Technical gates: valid source hash, nonzero two-point paths, palette membership,
full containment, budget, true native blank/control equality, accepted count.
Quality: report foreground correctness/coverage, leakage, precision/recall of
darkest target color, RGB MAE; no post-hoc acceptance threshold, human pending.
"""
from __future__ import annotations
import argparse
import csv
import gzip
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import time
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
CPP = Path(__file__).resolve().parent / "independent_v4_transfer/optimizer.cpp"
CASES = {
    "home": "data/generated_autodraw_plan/images_31_first/free-icon-font-home-3917033.png",
    "hello": "data/generated_autodraw_plan/images_31_first/Sanrio_Characters_Hello_Kitty_Image026.webp",
    "pink": "data/generated_autodraw_plan/images_31_first/images (1).png",
    "second-png": "data/generated_autodraw_plan/images2_50_second/32543623432543.png",
    "wv": "testImages/wV6VeZI9S1Y.png",
}
EXPERIMENT = "ENGINE001_S5_INDEPENDENT_V4_TRANSFER_T1"
BUDGET = 2995
PREFIX = 1971
BOARD_W, BOARD_H = 1380, 720

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p, data): p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def flatten(img):
    base = Image.new("RGBA", img.size, "white")
    base.alpha_composite(img.convert("RGBA"))
    return base.convert("RGB")

def prepare(case, out):
    # Reuse the exact archived game palette; independent deterministic L1 swatch
    # selection from the whole resized image (not AutoDraw geometry/planner).
    engine=(ROOT/"gameEngine/main.min_653f95bc.js").read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(engine)).encode()+b"\0"+engine).hexdigest()
    assert blob=="46cc74de00b6cb5d207b1e1a2ffcd81613b6d388"
    js=engine.decode("utf8")
    arr=re.findall(r"o\.prototype\.createElaborateEasterEggs=function\(\)\{if\(0==this\._isPainterExtend\)return void this\.oldCreateElaborateEasterEggs\(\);var e=\[([0-9,]+)\]",js)
    old=re.findall(r"o\.prototype\.oldCreateElaborateEasterEggs=function\(\)\{var e=\[([0-9,]+)\]",js)
    assert len(arr)==len(old)==1 and arr==old
    ints=[int(v) for v in arr[0].split(",")]
    assert len(ints)==len(set(ints))==128 and ints[6]==0xffffff
    engine_palette=np.array([[c>>16&255,c>>8&255,c&255] for c in ints],np.int16)
    source=out/"source";source.mkdir()
    original=Image.open(ROOT/CASES[case]).convert("RGBA");original.save(source/"01-original.png")
    # Entire source, fit into the same center strip as S5; 10 backing px margin vertically.
    scale=min(450/original.width,700/original.height)
    iw,ih=max(1,round(original.width*scale)),max(1,round(original.height*scale))
    rgb=np.asarray(flatten(original).resize((iw,ih),Image.Resampling.LANCZOS),dtype=np.int16)
    flat=rgb.reshape(-1,3)
    labels=np.concatenate([np.abs(flat[j:j+8192,None,:]-engine_palette[None,:,:]).sum(-1).argmin(-1)
                           for j in range(0,len(flat),8192)])
    counts=np.bincount(labels,minlength=128)
    pair=np.abs(engine_palette[:,None,:]-engine_palette[None,:,:]).sum(-1)
    selected=[6];current=pair[:,6].copy()
    for _ in range(8):
        gains=(np.maximum(current[:,None]-pair,0)*counts[:,None]).sum(0)
        gains[selected]=-1
        idx=int(gains.argmax())
        if gains[idx]<=0:break
        selected.append(idx); current=np.minimum(current,pair[:,idx])
    colors=engine_palette[sorted(selected[1:])].astype(np.uint8)
    assert 1<=len(colors)<=8
    swatches=np.vstack((colors, np.full((1,3),255,np.uint8))).astype(np.int16)
    prepared=Image.fromarray(swatches[np.abs(rgb[:,:,None,:]-swatches[None,None,:,:]).sum(-1).argmin(-1)].astype(np.uint8))
    prepared.save(source/"palette-8.png")
    palette_manifest={"source":"archived engine128","engine_blob":blob,"selected_indices":selected,
                      "algorithm":"frequency-weighted greedy L1 swatches; white background + up to 8 nonwhite colors"}
    write(source/"palette.json",palette_manifest)
    w,h=iw+24,ih+20
    crop=Image.new("RGB",(w,h),"white");crop.paste(prepared,(12,10))
    x0,y0=(BOARD_W-w)//2,(BOARD_H-h)//2
    assert x0>=0 and y0>=0
    crop.save(out/"target.png")
    prepare_masks(crop,colors,out)
    cfg=dict(case=case,source=CASES[case],source_sha256=sha(ROOT/CASES[case]),source_size=list(original.size),source_colors=colors.tolist(),
             board_size=[BOARD_W,BOARD_H],crop=[x0,y0,w,h],inner_size=[iw,ih],no_crop=True,
             palette=list(map(lambda c:int.from_bytes(bytes(c),"big"),colors)),weights={"boundary":1.25,"narrow":1.5,"dark":.35},
             short_min_backing_px=2.5,ordinary_min_backing_px=5.5,source_palette_manifest=json.loads((source/"palette.json").read_text("utf8")))
    write(out/"config.json",cfg)
    return cfg

def prepare_masks(crop,colors,out):
    w,h=crop.size
    pal = np.vstack([colors,np.full((1,3),255,np.uint8)]).astype(np.int16)
    a = np.asarray(crop,dtype=np.int16)
    diff = np.abs(a[:,:,None,:]-pal[None,None,:,:]).sum(-1)
    label = diff.argmin(-1).astype(np.uint8)
    dist=np.zeros((h,w),np.float32)
    for i in range(len(colors)):
        m=label==i
        dt=ndi.distance_transform_edt(m)
        dist[m]=dt[m]
    fg=label<len(colors)
    dark = np.dot(pal[:-1],[.2126,.7152,.0722]).argmin()
    # Single rule, all cases: stronger near color boundaries and on narrow features.
    weight = 1 + fg*(1.25*np.exp(-((dist-1)/4)**2)+1.5*(dist<=2.5)+.35*(label==dark))
    detail=(fg & (dist<=3.5)).astype(np.uint8)
    detail.tofile(out/"detail.bin")
    cost = np.rint((diff+(label[:,:,None]!=np.arange(len(pal)))*35)*weight[:,:,None]).astype("<u2")
    cost.tofile(out/"cost.bin")
    for brush in range(1,11):
        r=1.5*brush
        yy,xx=np.mgrid[-int(r)-1:int(r)+2,-int(r)-1:int(r)+2]
        k=((xx**2+yy**2)<=r*r).astype(np.float32); k/=k.sum()
        for i in range(len(colors)):
            occ=ndi.convolve((label==i).astype(np.float32),k,mode="constant",cval=0)
            for v,thresh in enumerate((.82,.56)):
                (occ>=thresh).astype(np.uint8).tofile(out/f"m{brush}_{i}_{v}.bin")

def measures(image,target,colors):
    a=np.asarray(image,dtype=np.int16); t=np.asarray(target,dtype=np.int16)
    pal=np.vstack([np.asarray(colors,dtype=np.int16),np.full((1,3),255,np.int16)])
    tl=np.abs(t[:,:,None,:]-pal).sum(-1).argmin(-1)
    il=np.abs(a[:,:,None,:]-pal).sum(-1).argmin(-1)
    fg=tl<len(colors); ink=il<len(colors); d=np.dot(pal[:-1],[.2126,.7152,.0722]).argmin()
    n=int(fg.sum()); dark=int((tl==d).sum())
    return dict(nearest_palette_agreement=float((tl==il).mean()),foreground_correct=float((tl[fg]==il[fg]).mean()),
                foreground_coverage=float(ink[fg].mean()),foreground_pixels=n,
                wrong_color_foreground_pixels=int((fg&ink&(tl!=il)).sum()),
                missed_foreground_pixels=int((fg&~ink).sum()),leakage_pixels=int((~fg&ink).sum()),
                dark_recall=float(((il==d)&(tl==d)).sum()/max(1,dark)),dark_precision=float(((il==d)&(tl==d)).sum()/max(1,(il==d).sum())),
                rgb_mae=float(np.abs(a-t).mean()))

def render_model(paths, cfg):
    x0,y0,w,h=cfg["crop"]
    scale=3
    im=Image.new("RGB",(w*scale,h*scale),"white"); d=ImageDraw.Draw(im)
    for s in paths:
        pts=[((3*p["x"]-x0)*scale,(3*p["y"]-y0)*scale) for p in s["points"]]
        c=s["colorRgb"];rgb=(c>>16&255,c>>8&255,c&255)
        width=s["width"]*3*scale; r=width/2
        d.line(pts,fill=rgb,width=width)
        for x,y in pts:d.ellipse((x-r,y-r,x+r,y+r),fill=rgb)
    return im.resize((w,h),Image.Resampling.LANCZOS)

def generate(case,out,exe,prepare_fn=None):
    start=time.monotonic()
    cfg=(prepare_fn or prepare)(case,out); x0,y0,w,h=cfg["crop"]; pal=cfg["palette"]
    with (out/"optimizer.log").open("wb") as log:
        subprocess.run([str(exe),str(w),str(h),str(len(pal)+1)],cwd=out,stdout=log,stderr=log,check=True)
    paths=[]
    for i,s in enumerate(csv.DictReader((out/"selected.csv").open())):
        pts=[dict(x=(x0+int(s["x"+str(j)])+.5)/3,y=(y0+int(s["y"+str(j)])+.5)/3) for j in (1,2)]
        assert pts[0]!=pts[1] and all(0<=p["x"]<460 and 0<=p["y"]<240 for p in pts)
        width=int(s["width"]);c=pal[int(s["color"])]
        assert 1<=width<=10
        paths.append(dict(strokeId=f"icon-{i}",width=width,colorRgb=c,points=pts))
    assert 0<len(paths)<=BUDGET
    raw=json.dumps(paths,separators=(",",":")).encode()
    (out/"plan.json.gz").write_bytes(gzip.compress(raw,mtime=0))
    for pattern in ("m*.bin","detail.bin","cost.bin","state.bin"):
        for p in out.glob(pattern):p.unlink()
    target=Image.open(out/"target.png").convert("RGB")
    report=dict(experiment=EXPERIMENT,baseline_sha="7e21b3882baf8b43177e3a11326fffc289d76880",
                github_sha=os.environ.get("GITHUB_SHA","LOCAL"),run=os.environ.get("GITHUB_RUN_ID","LOCAL"),
                config=cfg,source_sha256=cfg["source_sha256"],optimizer_sha256=sha(CPP),plan_sha256=sha(out/"plan.json.gz"),
                strokes=len(paths),vertices=2*len(paths),brush_counts=dict(Counter(s["width"] for s in paths)),
                colors_used=len({s["colorRgb"] for s in paths}),elapsed_generation_seconds=round(time.monotonic()-start,2),
                exact_game_chalk="NOT_RUN",visual_acceptance="PENDING",mode="normal",smooth=False,native_status="NOT_RUN",model={})
    for label,ps in (("full",paths),("prefix",paths[:PREFIX])):
        im=render_model(ps,cfg);im.save(out/f"model-{label}.png")
        report["model"][label]=measures(im,target,cfg["source_colors"])
    write(out/"results.json",report)
    print("V4_GENERATED",case,len(paths),2*len(paths),report["model"]["full"],flush=True)
    return paths,report

def native_replay(out, paths, report):
    from run_engine001_s5_wv_full_native import binding
    import run_engine001_s5_wv_full_native as native
    native.OUT=out
    x,y,w,h=report["config"]["crop"]
    target=Image.open(out/"target.png").convert("RGB")
    report["native"]={}
    # Existing native renderer; capacity instrumented by existing research fixture.
    with binding.native.p4b7.native_egret_session(ROOT.parent) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        control=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        before=native.render(driver,"control-original",control)
        driver.execute_script(native.full_fixture())
        after=native.render(driver,"control-expanded",control)
        assert np.array_equal(before,after)
        for label,ps in (("full",paths),("prefix",paths[:PREFIX])):
            rgba=native.render(driver,"egret-"+label,ps)
            meta=json.loads((out/f"egret-{label}.json").read_text("utf8"))
            assert meta["paintCounter"]["used"]==2*len(ps)
            crop=flatten(Image.fromarray(rgba[y:y+h,x:x+w],"RGBA"))
            crop.save(out/f"egret-{label}-crop.png")
            m=measures(crop,target,report["config"]["source_colors"])
            m.update(strokes=len(ps),vertices=2*len(ps),simulation_chalk=meta["paintCounter"]["used"],
                     raw_rgba_sha256=meta["source_sha256"],whole_board_ink_outside_roi=int((rgba[:,:,3]>24).sum()-(rgba[y:y+h,x:x+w,3]>24).sum()))
            report["native"][label]=m
    report["native_status"]="PASS";report["renderer"]="real Egret 5.4.1 BoardPane/WebGLRenderer"
    write(out/"results.json",report)
    print("V4_EGRET_RESULT",json.dumps({"case":report["config"]["case"],"full":report["native"]["full"],"prefix":report["native"]["prefix"]}),flush=True)

def comparison(out, report):
    names=[("ORIGINAL",out/"source/01-original.png"),("8 GAME COLORS",out/"target.png"),
           ("V4 MODEL",out/"model-full.png")]
    if report["native_status"]=="PASS":names.extend([("EGRET FULL",out/"egret-full-crop.png"),("EGRET PREFIX",out/"egret-prefix-crop.png")])
    panel_w,panel_h=310,455
    atlas=Image.new("RGB",(len(names)*panel_w,panel_h),(248,248,248));d=ImageDraw.Draw(atlas)
    for i,(name,p) in enumerate(names):
        im=flatten(Image.open(p));im.thumbnail((panel_w-12,panel_h-40),Image.Resampling.LANCZOS)
        atlas.paste(im,(i*panel_w+(panel_w-im.width)//2,32+(panel_h-40-im.height)//2))
        d.text((i*panel_w+10,10),name,fill=(20,20,20))
    atlas.save(out/"comparison.png")

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--case",required=True,choices=CASES)
    ap.add_argument("--output",type=Path,required=True);ap.add_argument("--optimizer",type=Path,required=True)
    ap.add_argument("--generate-only",action="store_true");ap.add_argument("--replay-only",action="store_true")
    a=ap.parse_args();out=a.output.resolve()
    if a.replay_only:
        paths=json.loads(gzip.decompress((out/"plan.json.gz").read_bytes()))
        report=json.loads((out/"results.json").read_text("utf8"))
        assert report["plan_sha256"]==sha(out/"plan.json.gz")
    else:
        out.mkdir(parents=True,exist_ok=False);paths,report=generate(a.case,out,a.optimizer.resolve())
    if not a.generate_only:native_replay(out,paths,report)
    comparison(out,report)
if __name__=="__main__":main()
