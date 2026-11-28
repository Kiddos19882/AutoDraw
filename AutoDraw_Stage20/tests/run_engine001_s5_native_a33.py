"""A33: frozen A31.6, simplify only within contour strokes; research only."""
import argparse
import gzip
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import run_engine001_s5_native_a29 as a29

SCALE = 150 / 414
ARMS = (("exact", None), ("rdp025", .25), ("rdp05", .5),
        ("rdp1", 1.), ("rdp15", 1.5), ("rdp2", 2.))
HASHES = {
    "hybrid-20pct-full-plan.json.gz":"14ebbe7a8ee88c089c312200550ff08082096cbf739c8794660f2a77fb227929",
    "hybrid-20pct-contour-plan.json.gz":"3ad0c57ea9398aa4ae25b0ba4be492a3d065cd45cef92cae0ae99059a466db2b",
    "hybrid-20pct-full.png":"fd14688e161da2424892e1132f0b194122313df5d52b3142e6473643fbdcc949",
    "hybrid-20pct-contour.png":"32c3da6af3ef3a6f1d49e0485c915a4bbaf918fc0673f2821e10738973e9fb10",
}
def coords(points):
    return np.array([[p["x"], p["y"]] for p in points], dtype=float)

def distance_to_segment(q, a, b):
    delta = b-a
    den = float(delta @ delta)
    if den == 0:
        return np.linalg.norm(q-a, axis=1)
    t = np.clip(((q-a) @ delta)/den, 0, 1)
    return np.linalg.norm(q-a-t[:,None]*delta, axis=1)

def exact_indices(q):
    # Tolerance only for floating-point evaluation of collinear source-grid points.
    keep = []
    for i in range(len(q)):
        while len(keep) >= 2:
            a,b = keep[-2:]
            if distance_to_segment(q[b:b+1],q[a],q[i])[0] > 1e-10:
                break
            keep.pop()
        keep.append(i)
    return keep

def rdp_indices(q, eps):
    keep = {0,len(q)-1}
    todo = [(0,len(q)-1)]
    while todo:
        a,b = todo.pop()
        if b-a < 2:
            continue
        distances=distance_to_segment(q[a+1:b],q[a],q[b])
        k=int(distances.argmax())
        if distances[k] > eps:
            j=a+1+k
            keep.add(j)
            todo.extend(((a,j),(j,b)))
    return sorted(keep)

def length(q):
    return float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum())

def simplify(plan, eps):
    out=[]; max_deviation=0.; reverted=0; orig_len=0.; new_len=0.
    for stroke in plan:
        p=stroke["points"];q=coords(p)
        assert len(q)>=2 and np.isfinite(q).all()
        ids=exact_indices(q) if eps is None else rdp_indices(q,eps*SCALE)
        if len({tuple(q[i]) for i in ids})<2:
            ids=list(range(len(q)));reverted+=1
        assert ids[0]==0 and ids[-1]==len(q)-1 and ids==sorted(set(ids))
        for a,b in zip(ids,ids[1:]):
            if b-a>1:
                max_deviation=max(max_deviation,float(distance_to_segment(q[a+1:b],q[a],q[b]).max()))
        out.append(dict(stroke,points=[p[i] for i in ids]))
        orig_len+=length(q);new_len+=length(q[ids])
    assert max_deviation <= (1e-8 if eps is None else eps*SCALE+1e-10)
    assert new_len <= orig_len+1e-8
    return out,dict(max_source_deviation=max_deviation/SCALE,contour_length= new_len,
                    baseline_contour_length=orig_len,length_delta=new_len-orig_len,reverted=reverted)

def contracts():
    q=np.array([[0.,0.],[1.,0.],[2.,0.],[1.,0.],[0.,0.]])
    assert exact_indices(q)==[0,2,4]
    assert exact_indices(np.array([[0.,0.],[0.,0.],[1.,0.]]))==[0,2]
    assert rdp_indices(np.array([[0.,0.],[1.,1.],[2.,0.]]),.5)==[0,1,2]
    assert rdp_indices(np.array([[0.,0.],[1.,.1],[2.,0.]]),.2)==[0,2]
    p=dict(strokeId="x",colorRgb=0,width=1,points=[dict(x=x,y=y) for x,y in q])
    assert simplify([p],99)[0]==[p] # closed stroke must not collapse
    print("A33 contracts PASS",flush=True)

def accepted(folder,tail):
    for n,h in HASHES.items(): assert a29.sha(folder/n)==h,n
    def load(n):
        with gzip.open(folder/n,"rt",encoding="utf8") as f:return json.load(f)
    c=load("hybrid-20pct-contour-plan.json.gz");f=load("hybrid-20pct-full-plan.json.gz")
    assert len(c)==419 and len(f)==2525 and f==c+tail
    assert sum(len(p["points"]) for p in c)==76813
    assert sum(len(p["points"]) for p in f)==82525
    assert all(p["width"]==1 for p in c)
    assert len({p["strokeId"] for p in f})==len(f)
    return c,f,*[np.array(Image.open(folder/n).convert("RGBA")) for n in
                ("hybrid-20pct-contour.png","hybrid-20pct-full.png")]

def main(baseline,folder,model_only):
    a27c,a27f,a27r,a27p,target,projected=a29.read_baseline(baseline)
    tail=a27f[len(a27c):]
    c,f,r,p=accepted(folder,tail)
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
                     reduction_pct=100*(76813-n)/82525)
        plans[name]=(pp,full,stats)
        print(name,json.dumps(stats),flush=True)
    if model_only:return
    import run_engine001_s5_wv_full_native as native
    import run_engine001_s5_originals_native_transfer as transfer
    out=Path(os.environ["RUNNER_TEMP"])/"s5-a33";out.mkdir(exist_ok=False);native.OUT=out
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
        grid=Image.new("RGB",(450*4,760*2),"white");draw=ImageDraw.Draw(grid)
        def panel(i,label,im):
            x=i%4*450;y=i//4*760
            pic=Image.new("RGBA",(450,720),"white");pic.alpha_composite(Image.fromarray(im[:,465:915],"RGBA"))
            grid.paste(pic.convert("RGB"),(x,y+40));draw.text((x+5,y+5),label,fill="black")
        for i,(name,cc,ff,rr,pp) in enumerate((("a27",a27c,a27f,a27r,a27p),("a31",c,f,r,p))):
            assert np.array_equal(rr,native.render(driver,name+"-contour",cc)),name
            assert np.array_equal(pp,native.render(driver,name+"-full",ff)),name
            panel(i,name,pp)
        for i,(name,(cc,ff,stats)) in enumerate(plans.items(),2):
            rr=native.render(driver,name+"-contour",cc);pp=native.render(driver,name+"-full",ff)
            d=a29.difference(rr,r);e=a29.difference(pp,p)
            stats.update(contour_diff_a31=d,full_diff_a31=e,contour_diff_a27=a29.difference(rr,a27r),
                         full_diff_a27=a29.difference(pp,a27p),full_score=transfer.score(name+"-full",pp,target,geo,out)[0],
                         quality="PIXEL_IDENTICAL" if d["rgba_changed"]==e["rgba_changed"]==0 else "VISUAL_REVIEW_REQUIRED",
                         contour_plan_sha256=save(name+"-contour",cc),full_plan_sha256=save(name+"-full",ff),
                         contour_png_sha256=a29.sha(out/(name+"-contour.png")),full_png_sha256=a29.sha(out/(name+"-full.png")))
            results[name]=stats;panel(i,name+" "+str(stats["full_vertices"]),pp)
            print(name,json.dumps(stats),flush=True)
            native.binding.write_json(out/"a33-results.json",dict(schema="ENGINE001_S5_A33_V1",sha=os.environ["GITHUB_SHA"],
                run=os.environ["GITHUB_RUN_ID"],baseline_a31=HASHES,baseline_a27=a29.EXPECTED,results=results,
                smooth=False,exact_CHALK="NOT_RUN",live_E4="NOT_RUN",E5="NOT_RUN",user_visual_review="PENDING"))
        grid.save(out/"comparison.png")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--contracts",action="store_true")
    parser.add_argument("--baseline",type=Path);parser.add_argument("--a31",type=Path)
    parser.add_argument("--model-only",action="store_true")
    args=parser.parse_args()
    if args.contracts:contracts()
    else:
        if not all((args.baseline,args.a31)):parser.error("baseline and a31 required")
        main(args.baseline,args.a31,args.model_only)
