"""A35: stronger fixed-count contour-only RDP from frozen A31.6."""
import argparse
import gzip
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import run_engine001_s5_native_a33 as a33
a29 = a33.a29

ARMS = (("rdp225",2.25),("rdp25",2.5),("rdp3",3.0),
        ("rdp35",3.5),("rdp4",4.0),("rdp5",5.0))
RDP2_HASHES = {
    "rdp2-full-plan.json.gz":"416c8670e0667abbb4d584425c3753af1673d635776cf450316275ae177def4c",
    "rdp2-contour-plan.json.gz":"2948bf2246235c38523d01bb0476293c1e2ba2195b372874ee4664a82516eaf6",
    "rdp2-full.png":"cdf648df489fff93cf24bfefc4e94822b0fb2c9f35d6dbe65f11d1c9e774fb50",
    "rdp2-contour.png":"17843727b6c73d21255ab9b41fb92dfd4b24143ee49d5af934202b198f2741e9",
}

def length(stroke):
    return a33.length(a33.coords(stroke["points"]))

def short(stroke):
    return length(stroke) <= 5*a33.SCALE + 1e-10

def simplify(plan, eps):
    out, stats = a33.simplify(plan, eps)
    restored = 0
    for i, (old, new) in enumerate(zip(plan, out)):
        if short(new) and new != old:
            out[i] = old
            restored += 1
    stats.update(contour_length=sum(length(s) for s in out),
                 short_restored=restored, short_count=sum(short(s) for s in out),
                 original_short_count=sum(short(s) for s in plan))
    stats["length_delta"] = stats["contour_length"] - stats["baseline_contour_length"]
    assert stats["short_count"] == stats["original_short_count"]
    assert stats["length_delta"] <= 1e-8
    return out, stats

def contracts():
    a33.contracts()
    p=dict(strokeId="loop",colorRgb=0,width=1,
           points=[dict(x=x,y=y) for x,y in [(0.,0.),(0.5,1.),(1.,0.)]])
    assert not short(p)
    out,stat=simplify([p],5.)
    assert out==[p] and stat["short_restored"]==1 and stat["short_count"]==0
    print("A35 contracts PASS",flush=True)

def accepted_rdp2(folder,tail):
    for name,expected in RDP2_HASHES.items():
        assert a29.sha(folder/name)==expected,name
    report=json.loads((folder/"a33-results.json").read_text("utf8"))
    assert report["sha"]=="ce324ef25566253cc917825444c73a3da5cc31c0"
    assert str(report["run"])=="46200828037" and report["smooth"] is False
    def load(name):
        with gzip.open(folder/name,"rt",encoding="utf8") as f:return json.load(f)
    c=load("rdp2-contour-plan.json.gz");f=load("rdp2-full-plan.json.gz")
    assert len(c)==419 and len(f)==2525 and f==c+tail
    assert sum(len(p["points"]) for p in c)==11441 and sum(len(p["points"]) for p in f)==17153
    return c,f,*[np.array(Image.open(folder/n).convert("RGBA")) for n in ("rdp2-contour.png","rdp2-full.png")]

def main(baseline,folder,rdp2folder,model_only):
    a27c,a27f,a27r,a27p,target,projected=a29.read_baseline(baseline)
    tail=a27f[len(a27c):]
    c,f,r,p=a33.accepted(folder,tail)
    c2,f2,r2,p2=accepted_rdp2(rdp2folder,tail)
    print("RDP2 control short paths",sum(short(s) for s in c2),flush=True)
    plans={}
    for name,eps in ARMS:
        pp,stats=simplify(c,eps);full=pp+tail
        assert len(pp)==419 and len(full)==2525 and full[419:]==tail
        for old,new in zip(f,full):
            assert {k:v for k,v in old.items() if k!="points"}=={k:v for k,v in new.items() if k!="points"}
            assert old["points"][0]==new["points"][0] and old["points"][-1]==new["points"][-1]
        n=sum(len(s["points"]) for s in pp)
        stats.update(tolerance_source_px=eps,contour_strokes=419,full_strokes=2525,
                     contour_vertices=n,full_vertices=n+5712,removed_vertices=76813-n,
                     reduction_pct=100*(76813-n)/82525,
                     reduction_vs_rdp2_contour_pct=100*(11441-n)/11441,
                     reduction_vs_rdp2_full_pct=100*(11441-n)/17153)
        plans[name]=(pp,full,stats)
        print(name,json.dumps(stats),flush=True)
    if model_only:return
    import run_engine001_s5_wv_full_native as native
    import run_engine001_s5_originals_native_transfer as transfer
    out=Path(os.environ["RUNNER_TEMP"])/"s5-a35";out.mkdir(exist_ok=False);native.OUT=out
    geo=transfer.layout(414,483)
    assert np.array_equal(transfer.projected(target,geo)[0],projected)
    results={}
    def save(label,pp):
        f=out/(label+"-plan.json.gz")
        with gzip.open(f,"wt",encoding="utf8") as s:json.dump(pp,s,separators=(",",":"))
        return a29.sha(f)
    with native.binding.native.p4b7.native_egret_session(Path.cwd()) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        line=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        ref=native.render(driver,"reference-original",line)
        js=native.full_fixture();a=js.index("function renderComplexHoldoutColorProbe(");b=js.index("const board = makeTemporalBoard(",a)
        guard=js[a:b];anchor=" ||\n          stroke.points.length > 128";assert guard.count(anchor)==1
        driver.execute_script(js[:a]+guard.replace(anchor,"")+js[b:])
        assert np.array_equal(ref,native.render(driver,"reference-expanded",line))
        grid=Image.new("RGB",(450*3,760*3),"white");draw=ImageDraw.Draw(grid)
        def panel(i,label,im):
            x=i%3*450;y=i//3*760
            pic=Image.new("RGBA",(450,720),"white");pic.alpha_composite(Image.fromarray(im[:,465:915],"RGBA"))
            grid.paste(pic.convert("RGB"),(x,y+40));draw.text((x+5,y+5),label,fill="black")
        for i,(name,cc,ff,rr,pp) in enumerate((("a27",a27c,a27f,a27r,a27p),("a31",c,f,r,p),("rdp2",c2,f2,r2,p2))):
            assert np.array_equal(rr,native.render(driver,name+"-contour",cc)),name
            assert np.array_equal(pp,native.render(driver,name+"-full",ff)),name
            panel(i,name,pp)
        for i,(name,(cc,ff,stats)) in enumerate(plans.items(),3):
            rr=native.render(driver,name+"-contour",cc);pp=native.render(driver,name+"-full",ff)
            d=a29.difference(rr,r);e=a29.difference(pp,p)
            stats.update(contour_diff_a31=d,full_diff_a31=e,
                         contour_diff_rdp2=a29.difference(rr,r2),full_diff_rdp2=a29.difference(pp,p2),contour_diff_a27=a29.difference(rr,a27r),
                         full_diff_a27=a29.difference(pp,a27p),full_score=transfer.score(name+"-full",pp,target,geo,out)[0],
                         quality="PIXEL_IDENTICAL" if d["rgba_changed"]==e["rgba_changed"]==0 else "VISUAL_REVIEW_REQUIRED",
                         contour_plan_sha256=save(name+"-contour",cc),full_plan_sha256=save(name+"-full",ff),
                         contour_png_sha256=a29.sha(out/(name+"-contour.png")),full_png_sha256=a29.sha(out/(name+"-full.png")))
            results[name]=stats;panel(i,name+" "+str(stats["full_vertices"]),pp)
            print(name,json.dumps(stats),flush=True)
            native.binding.write_json(out/"a35-results.json",dict(schema="ENGINE001_S5_A35_V1",sha=os.environ["GITHUB_SHA"],
                run=os.environ["GITHUB_RUN_ID"],baseline_a31=a33.HASHES,baseline_rdp2=RDP2_HASHES,baseline_a27=a29.EXPECTED,results=results,
                smooth=False,exact_CHALK="NOT_RUN",live_E4="NOT_RUN",E5="NOT_RUN",user_visual_review="PENDING"))
        grid.save(out/"comparison.png")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--contracts",action="store_true")
    parser.add_argument("--baseline",type=Path);parser.add_argument("--a31",type=Path)
    parser.add_argument("--a33",type=Path);parser.add_argument("--model-only",action="store_true")
    args=parser.parse_args()
    if args.contracts:contracts()
    else:
        if not all((args.baseline,args.a31,args.a33)):parser.error("baseline, a31 and a33 required")
        main(args.baseline,args.a31,args.a33,args.model_only)
