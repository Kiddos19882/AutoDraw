"""ENGINE-001 S5 V4 transfer T2: A27 Joined -> V4 on the same five T1 originals.

Pre-registered experimental comparison: same 2995 straight two-point V4 budget,
same C++ optimizer and mask weights frozen from T1. Two V4 inputs per case:
RTV04 projected source and final true-native A27 Joined RGBA. Native A27 uses
the original A26/A17 F1 R3 width-1 contour then A27 width10..1 residual fill,
10% native spill gate, small same-ink joins with native residual support check.
No original/frozen A27 files modified. No live execution.
Both V4 arms are scored on the same projected RTV04 and on their respective
input, preserving old failures. Quality exploratory, user review pending.
"""
import argparse
import gzip
import json
import math
import os
from pathlib import Path
import shutil
import numpy as np
from PIL import Image, ImageDraw
import run_engine001_s5_independent_v4_transfer as v4
import run_engine001_s5_wv_full_native as native
import run_engine001_s5_originals_native_transfer as transfer
import engine001_s5_native_brush_overlap as physical
import engine001_s5_zone_methods as methods
import engine001_s5_a14_free_angle as free
from run_engine001_s5_native_a14 import bands
from run_engine001_s5_native_a16 import normalize
from run_engine001_s5_native_a17 import join
from run_engine001_s5_native_a24 import proposals,actual
from run_engine001_s5_native_a27 import merge_candidates
from run_engine001_s5_native_a14_nodot_l5 import length_source

EXPERIMENT="ENGINE001_S5_V4_TRANSFER_T2_A27_JOINED"
ROOT=v4.ROOT
TOLERANCE=10

def prepare(case,out):
    src=out/"source"
    native.binding.pipeline.run(ROOT,Path(v4.CASES[case]),src,palette_only=True)
    original=np.asarray(Image.open(src/"01-original.png").convert("RGBA"))
    rgba=np.asarray(Image.open(src/"palette-8.png").convert("RGBA"))
    target=np.where((rgba[:,:,3]==255)[:,:,None],rgba[:,:,:3],255).astype(np.uint8)
    rtv,before,after,protected,report,ledger=methods.run_variant(original,target,"rtv")
    assert report["neutral_to_chromatic"]==report["chromatic_to_neutral"]==0
    Image.fromarray(rtv).save(out/"rtv-prepared.png")
    v4.write(out/"rtv-report.json",report)
    v4.write(out/"rtv-ledger.json",ledger)
    return rtv,transfer.layout(target.shape[1],target.shape[0])

def contours(band,g,proof):
    colors=[c for c in np.unique(band.reshape(-1,3),axis=0) if np.any(c!=255)]
    colors.sort(key=lambda c:(-sum(int(v)*k for v,k in zip(c,(2126,7152,722))),tuple(map(int,c))))
    paths=[]
    for color in colors:
        rgb=int.from_bytes(bytes(color),"big")
        mask=np.all(band==color,axis=2)
        target=np.where(mask[:,:,None],color,255).astype(np.uint8)
        # Exact selected arm of A26 A17 R3 W1, not a new contour strategy.
        pp=free.proposals(target,g,proof,"f1",native.stroke,native.segment)
        pp,_=normalize(pp,rgb,g["scale"],"f1")
        joined,_=normalize(join(pp,g["scale"],3),rgb,g["scale"],"joined")
        paths.extend(joined)
    paths=[dict(p,strokeId="icon-"+str(700000+i)) for i,p in enumerate(paths)]
    assert all(p["width"]==1 and length_source(p,g["scale"])>5+1e-9 for p in paths)
    return paths

def a27_joined(case,out,target,g):
    native.OUT=out
    want,_,_=transfer.projected(target,g)
    band,_,_=bands(target,2)
    fg=np.any(want!=255,axis=2)
    Image.fromarray(want).save(out/"projected-target.png")
    Image.fromarray(band).save(out/"source-contour-band.png")
    history=[]
    tolerance=TOLERANCE
    contour="joined"
    def save_plan(label,pp):
        with gzip.open(out/(label+"-plan.json.gz"),"wt",encoding="utf8") as f:
            json.dump(pp,f,separators=(",",":"))
    def save_stage(label,raw,pp):
        Image.fromarray(raw).save(out/(label+".png"))
        metrics,_,_,_=transfer.score(label,raw,target,g,out)
        _,missing=actual(raw,want)
        Image.fromarray(missing.astype(np.uint8)*255).save(out/(label+"-residual.png"))
        save_plan(label,pp)
        return dict(stage=label,strokes=len(pp),vertices=sum(len(p["points"]) for p in pp),
                    source_length=math.fsum(length_source(p,g["scale"]) for p in pp),
                    metrics=metrics,residual_pixels=int(missing.sum()))
    with native.binding.native.p4b7.native_egret_session(Path.cwd()) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        control=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        first=native.render(driver,"reference-original",control)
        js=native.full_fixture()
        a=js.index("function renderComplexHoldoutColorProbe(")
        b=js.index("const board = makeTemporalBoard(",a)
        guard=js[a:b]
        anchor=" ||\n          stroke.points.length > 128"
        assert guard.count(anchor)==1
        driver.execute_script(js[:a]+guard.replace(anchor,"")+js[b:])
        assert np.array_equal(first,native.render(driver,"reference-expanded",control))
        proof=physical.native_footprints(driver)
        v4.write(out/"egret-physical-footprints.json",proof)
        paths=contours(band,g,proof)
        raw=native.render(driver,"stage1-contour",paths)
        history.append(save_stage("stage1-contour",raw,paths))
        print("A27_TRANSFER_CONTOUR",case,len(paths),sum(len(p["points"]) for p in paths),flush=True)
        trial_log=[]
        for width in range(10,0,-1):
            good,missing=actual(raw,want)
            accepted=[]
            seen=set()
            # Same original coordinates; no translated or approximate footprints.
            for extra in (0,-max(1, min(proof["measurements"][d+":"+str(width)]["lateral_max_backing_px"] for d in ("horizontal","vertical"))//8)):
                batch=proposals(want,missing,g,proof,width,extra,native.stroke,1000000+width*100000)
                for p in batch:
                    key=(p["colorRgb"],tuple((v["x"],v["y"]) for v in p["points"]))
                    if key in seen:continue
                    seen.add(key)
                    assert len(p["points"])>=2 and length_source(p,g["scale"])>5+1e-9
                    p=dict(p,strokeId=f"icon-{1000000+width*100000+len(seen)}")
                    assert p["strokeId"] not in {q["strokeId"] for q in paths+accepted}
                    # Render using the same native fixture, but avoid writing hundreds of
                    # full-size PNGs: retain the per-stroke audit and packed native alpha crop.
                    response=driver.execute_script(native.binding.native.CMD,[p])
                    label=f"probe-w{width:02d}"
                    solo,meta=native.binding.native.read_webgl_result(response,out,label)
                    assert meta["renderer"]=="real Egret 5.4.1 BoardPane/WebGLRenderer"
                    assert meta["strokeCount"]==1
                    alpha=solo[:,:,3]
                    ink=alpha>0
                    n=int(ink.sum())
                    crop=alpha[:,465:915]
                    rgb=np.array([(p["colorRgb"]>>16)&255,(p["colorRgb"]>>8)&255,p["colorRgb"]&255],np.uint8)
                    own=np.all(want==rgb,axis=2)
                    foreign=n-int(((crop>0)&own).sum())
                    gain=int(((crop>24)&own&missing).sum())
                    ok=n>0 and foreign*100<=tolerance*n and gain>0
                    trial_log.append(dict(width=width,extra=extra,stroke=p,ink_pixels=n,foreign_pixels=foreign,residual_contact=gain,accepted=ok))
                    if ok:accepted.append(p)
            # Only after ordinary per-lane native acceptance, join W3/W2/W1.
            # Same nearest endpoint rule as A17, preserve original vertices.
            original_count=len(accepted)
            if contour=="joined" and width<=3 and accepted:
                merged=[]
                used=set()
                for candidate,members in merge_candidates(accepted,g["scale"]):
                    fresh=[q for q in members if q["strokeId"] not in used]
                    if not fresh:continue
                    # Ambiguous duplicate/subsequence membership must fail closed.
                    if len(fresh)!=len(members) or len(members)==1:
                        merged.extend(fresh)
                        used.update(q["strokeId"] for q in fresh)
                        continue
                    response=driver.execute_script(native.binding.native.CMD,[candidate])
                    solo,meta=native.binding.native.read_webgl_result(response,out,f"join-w{width:02d}")
                    assert meta["renderer"]=="real Egret 5.4.1 BoardPane/WebGLRenderer" and meta["strokeCount"]==1
                    alpha=solo[:,:,3]
                    n=int((alpha>0).sum())
                    crop=alpha[:,465:915]
                    rgb=np.array([(candidate["colorRgb"]>>16)&255,(candidate["colorRgb"]>>8)&255,candidate["colorRgb"]&255],np.uint8)
                    own=np.all(want==rgb,axis=2)
                    foreign=n-int(((crop>0)&own).sum())
                    gain=int(((crop>24)&own&missing).sum())
                    ok=n>0 and foreign*100<=tolerance*n and gain>0
                    # Require no loss of own-color residual support from the original lanes.
                    if ok:
                        union=np.zeros_like(crop,bool)
                        for q in members:
                            rr=driver.execute_script(native.binding.native.CMD,[q])
                            ss,mm=native.binding.native.read_webgl_result(rr,out,"join-control")
                            assert mm["strokeCount"]==1
                            union|=ss[:,465:915,3]>24
                        lost=int((union&own&missing&~(crop>24)).sum())
                        ok=lost==0
                    else:lost=None
                    trial_log.append(dict(kind="join",width=width,stroke=candidate,member_ids=[q["strokeId"] for q in members],ink_pixels=n,foreign_pixels=foreign,residual_contact=gain,lost_residual=lost,accepted=ok))
                    merged.extend([candidate] if ok else members)
                    used.update(q["strokeId"] for q in members)
                assert used=={q["strokeId"] for q in accepted}
                accepted=[dict(p,strokeId=f"icon-{3000000+width*100000+i}") for i,p in enumerate(merged)]
            print("A27 joining",width,"before",original_count,"after",len(accepted),flush=True)
            if accepted:
                paths=paths+accepted
                new=native.render(driver,f"accepted-w{width:02d}",paths)
                new_good,new_missing=actual(new,want)
                delta=dict(lost_correct=int((good&~new_good).sum()),gained_correct=int((missing&new_good).sum()),
                           new_outside=int(((new[:,465:915,3]>0)&(raw[:,465:915,3]==0)&~fg).sum()))
                raw=new
            else:delta=dict(lost_correct=0,gained_correct=0,new_outside=0)
            save_plan(f"accepted-w{width:02d}",accepted)
            history.append(dict(width=width,accepted=bool(accepted),added_strokes=len(accepted),**delta,**save_stage(f"after-w{width:02d}",raw,paths)))
            if width in (4,1):
                history.append(save_stage("stage2-big" if width==4 else "stage3-small",raw,paths))
            native.binding.write_json(out/"per-stroke-audit.json",trial_log)
            v4.write(out/"a27-checkpoint.json",{"case":case,"history":history,"last_width":width})
            print("A27 width",width,"accepted",len(accepted),"tested",len(seen),flush=True)

    result=dict(experiment=EXPERIMENT,case=case,run=os.environ.get("GITHUB_RUN_ID"),
                sha=os.environ.get("GITHUB_SHA"),source=v4.CASES[case],
                source_sha256=v4.sha(ROOT/v4.CASES[case]),geometry=g,rtv="rtv",
                contour="A17 R3 F1 W1",tolerance_percent=10,radius_source_px=2,
                history=history,trials=trial_log,exact_CHALK="NOT_RUN",native_status="PASS",
                strokes=len(paths),vertices=sum(len(p["points"]) for p in paths),
                plan_sha256=v4.sha(out/"after-w01-plan.json.gz"),raw_sha256=v4.sha(out/"after-w01.png"))
    v4.write(out/"a27-results.json",result)
    return raw,paths,want,result

def raster_input(case,work,rgb,colors,crop,source_name,source_dir):
    # Same T1 weights, mask math, candidate generator and quantized coordinates.
    # Native RGB is not first quantized away: the original V4 objective scored
    # actual composited A27 RGB against the plan's authentic game colors.
    x,y,w,h=crop
    assert rgb.shape==(h,w,3)
    Image.fromarray(rgb).save(work/"target.png")
    v4.prepare_masks(Image.fromarray(rgb),colors,work)
    src=work/"source";src.mkdir()
    shutil.copyfile(source_dir/"01-original.png",src/"01-original.png")
    Image.fromarray(rgb).save(src/"palette-8.png")
    cfg=dict(case=case,source=v4.CASES[case],source_sha256=v4.sha(ROOT/v4.CASES[case]),
             source_size=list(Image.open(src/"01-original.png").size),source_colors=colors.tolist(),
             board_size=[1380,720],crop=list(crop),inner_size=[w,h],no_crop=True,
             palette=[int.from_bytes(bytes(c),"big") for c in colors],
             weights={"boundary":1.25,"narrow":1.5,"dark":.35},
             short_min_backing_px=2.5,ordinary_min_backing_px=5.5,
             source_palette_manifest={"source":source_name,"palette":"A27 used colors"},
             raster_input_sha256=v4.sha(work/"target.png"))
    v4.write(work/"config.json",cfg)
    return cfg

def flatten_rgba(raw):
    return np.rint(raw[:,:,:3].astype(np.float32)*(raw[:,:,3:4]/255)+255*(1-raw[:,:,3:4]/255)).astype(np.uint8)

def main(case,out,exe):
    out.mkdir(parents=True,exist_ok=False)
    ao=out/"a27";ao.mkdir()
    target,g=prepare(case,ao)
    raw,paths,want,result=a27_joined(case,ao,target,g)
    colors=np.array(sorted({p["colorRgb"] for p in paths}),dtype=np.int64)
    colors=np.array([[(c>>16)&255,(c>>8)&255,c&255] for c in colors],np.uint8)
    assert 1<=len(colors)<=8 and not np.any(np.all(colors==255,axis=1))
    # Keep the exact board coordinates and input raster scale. Common ROI
    # covers the entire projected source and true native ink, with 12px
    # horizontal margin (A27/V4 original had the same central strip).
    projected=np.full((720,1380,3),255,np.uint8);projected[:,465:915]=want
    native_rgb=flatten_rgba(raw)
    support=(np.any(projected!=255,axis=2)|(raw[:,:,3]>0))
    yy,xx=np.nonzero(support)
    x=max(0,int(xx.min())-12);y=max(0,int(yy.min())-12)
    w=min(1380,int(xx.max())+13)-x;h=min(720,int(yy.max())+13)-y
    assert w<=1023 and h<=1023
    crop=(x,y,w,h);rtv=projected[y:y+h,x:x+w]
    common=Image.fromarray(rtv);common.save(out/"rtv-common-target.png")
    a27img=Image.fromarray(native_rgb[y:y+h,x:x+w]);a27img.save(out/"a27-native-common-target.png")
    evaluation_colors=np.unique(rtv.reshape(-1,3),axis=0)
    evaluation_colors=evaluation_colors[np.any(evaluation_colors!=255,axis=1)]
    comparison={"experiment":EXPERIMENT,"case":case,"run":os.environ.get("GITHUB_RUN_ID"),"sha":os.environ.get("GITHUB_SHA"),
                "source_sha256":result["source_sha256"],"crop":crop,"a27":result,
                "a27_against_rtv":v4.measures(a27img,common,evaluation_colors),"v4":{}}
    for arm,pixels,source_name in (("direct-rtv",rtv,"RTV04 projected"),("after-a27",np.array(a27img),"native A27 Joined")):
        work=out/arm;work.mkdir()
        prep=lambda c,o:raster_input(c,o,pixels,colors,crop,source_name,ao/"source")
        vpaths,report=v4.generate(case,work,exe,prepare_fn=prep)
        report["experiment"]=EXPERIMENT;report["baseline_sha"]="cc0ca9fe5110d1d0f265b5e342ca4e5cc95e7366"
        report["arm"]=arm
        v4.native_replay(work,vpaths,report)
        v4.comparison(work,report)
        actual_img=Image.open(work/"egret-full-crop.png")
        comparison["v4"][arm]={"strokes":report["strokes"],"vertices":report["vertices"],
                               "native":report["native"],"against_same_rtv":v4.measures(actual_img,common,evaluation_colors),
                               "native_png_sha256":v4.sha(work/"egret-full.png"),"plan_sha256":report["plan_sha256"]}
        v4.write(out/"comparison.json",comparison)
    names=[("ORIGINAL",ao/"source/01-original.png"),("RTV04",out/"rtv-common-target.png"),
           ("A27 JOINED / EGRET",out/"a27-native-common-target.png"),
           ("V4 DIRECT / EGRET",out/"direct-rtv/egret-full-crop.png"),
           ("A27 -> V4 / EGRET",out/"after-a27/egret-full-crop.png")]
    atlas=Image.new("RGB",(5*310,470),"white");draw=ImageDraw.Draw(atlas)
    for i,(name,p) in enumerate(names):
        im=v4.flatten(Image.open(p));im.thumbnail((298,425),Image.Resampling.LANCZOS)
        atlas.paste(im,(i*310+(310-im.width)//2,36+(425-im.height)//2));draw.text((i*310+8,10),name,fill="black")
    atlas.save(out/"comparison.png")
    v4.write(out/"comparison.json",comparison)
    print("T2_RESULT",json.dumps({k:v for k,v in comparison.items() if k!="a27"}),flush=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--case",required=True,choices=v4.CASES)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--optimizer",type=Path,required=True)
    args=ap.parse_args();main(args.case,args.output.resolve(),args.optimizer.resolve())
