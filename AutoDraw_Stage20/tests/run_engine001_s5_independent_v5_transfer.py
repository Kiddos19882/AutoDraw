"""ENGINE-001 S5 V5 T3: mixed open polylines and frozen V4 straight candidates.

Preregistered before native runs: exact T2 direct-RTV targets, palette, ROI,
and weights; no per-image tuning. Generate centerline traces from each brush
occupancy mask, split branches/cycles into open paths, simplify in backing pixels.
Reserve at most 1996 vertices for curved candidates before competing with
unchanged V4 segments within a shared 5990 vertex budget, gain/sqrt(cost).
Report actual native foreground/color/coverage/leakage and boundary F1, no quality
PASS threshold or live CHALK assertion. Baseline artifacts pinned by content SHA.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, math, os, shutil, subprocess, time
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import run_engine001_s5_independent_v4_transfer as v4

EXPERIMENT="ENGINE001_S5_INDEPENDENT_V5_TRANSFER_T3"
BASE_SHA="d07bddaf908a29eb5706beb4f43801933c54bbb9"
BASE_RUN="46983064308"
BUDGET=5990
CPP=Path(__file__).parent/"independent_v5_transfer/optimizer.cpp"
MANIFEST=Path(__file__).parent/"independent_v5_transfer/baseline.json"
sha=v4.sha
write=v4.write

def vertices(paths): return sum(len(p["points"]) for p in paths)

def thin(mask):
    """Deterministic Zhang-Suen thinning, cropped bbox, no native dependency."""
    ys,xs=np.nonzero(mask)
    if not len(xs):return np.zeros_like(mask,bool)
    y0,y1,x0,x1=int(ys.min()),int(ys.max()+1),int(xs.min()),int(xs.max()+1)
    a=np.pad(mask[y0:y1,x0:x1].astype(np.uint8),1)
    while True:
        removed=0
        for step in (0,1):
            p2,p3,p4,p5,p6,p7,p8,p9=(a[:-2,1:-1],a[:-2,2:],a[1:-1,2:],a[2:,2:],a[2:,1:-1],a[2:,:-2],a[1:-1,:-2],a[:-2,:-2])
            ns=(p2,p3,p4,p5,p6,p7,p8,p9)
            total=sum(ns)
            transitions=sum((ns[i]==0)&(ns[(i+1)%8]!=0) for i in range(8))
            flag=(a[1:-1,1:-1]!=0)&(total>=2)&(total<=6)&(transitions==1)
            if step==0:flag&=(p2*p4*p6==0)&(p4*p6*p8==0)
            else:flag&=(p2*p4*p8==0)&(p2*p6*p8==0)
            a[1:-1,1:-1][flag]=0
            removed+=int(flag.sum())
        if not removed:break
    out=np.zeros_like(mask,bool);out[y0:y1,x0:x1]=a[1:-1,1:-1]!=0
    return out

def chains(mask):
    """Edge-disjoint chains and cycles of the pruned 8-neighbor skeleton graph."""
    pts={(int(x),int(y)) for y,x in np.argwhere(mask)}
    graph={}
    for x,y in sorted(pts):
        ns=[]
        for dx,dy in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
            q=(x+dx,y+dy)
            if q in pts and not (dx and dy and ((x+dx,y) in pts or (x,y+dy) in pts)):ns.append(q)
        graph[(x,y)]=sorted(ns)
    visited=set()
    def edge(p,q):return (p,q) if p<q else (q,p)
    def walk(p,q):
        path=[p,q];visited.add(edge(p,q))
        while len(graph[q])==2:
            r=next(v for v in graph[q] if v!=p)
            if edge(q,r) in visited:break
            path.append(r);visited.add(edge(q,r));p,q=q,r
        return path
    for p in graph:
        if len(graph[p])!=2:
            for q in graph[p]:
                if edge(p,q) not in visited:yield walk(p,q)
    for p in graph:
        for q in graph[p]:
            if edge(p,q) not in visited:yield walk(p,q)

def rdp(points,eps):
    """Retain actual skeleton vertices, deterministic distance-to-segment RDP."""
    p=np.asarray(points,dtype=np.float64);keep={0,len(p)-1};stack=[(0,len(p)-1)]
    while stack:
        a,b=stack.pop()
        if b-a<=1:continue
        delta=p[b]-p[a];d=p[a+1:b]-p[a]
        denom=float(delta@delta)
        err=(d*d).sum(1) if denom==0 else ((d-np.clip((d@delta)/denom,0,1)[:,None]*delta)**2).sum(1)
        j=int(err.argmax())
        if err[j]>eps*eps:
            j+=a+1;keep.add(j);stack.extend(((a,j),(j,b)))
    return [points[i] for i in sorted(keep)]

def curve_candidates(out,w,h,k):
    seen=set();stats=Counter()
    with (out/"curves.txt").open("w",encoding="utf8",newline="\n") as f:
        for brush in range(10,0,-1):
            for col in range(k):
                for variant in ((0,1) if brush<=3 else (0,)):
                    m=np.fromfile(out/f"m{brush}_{col}_{variant}.bin",np.uint8).reshape(h,w)>0
                    for trace in chains(thin(m)):
                        if len(trace)<5:continue
                        # Split a closed loop into two open arcs, preserving all edges.
                        if trace[0]==trace[-1]:
                            mid=len(trace)//2
                            parts=[trace[:mid+1],trace[mid:]]
                        else:parts=[trace]
                        for path in parts:
                            # A long trace and overlapping chunks: the latter can win at residuals.
                            for ep in (.65,1.3):
                                simple=rdp(path,ep)
                                for maxv in (128,16):
                                    for i in range(0,len(simple)-2,maxv-1):
                                        p=tuple(simple[i:i+maxv])
                                        if len(p)<3 or p[0]==p[-1]:continue
                                        if sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(p,p[1:]))<5.5:continue
                                        k0=(brush,col,min(p,p[::-1]))
                                        if k0 in seen:continue
                                        seen.add(k0);stats[str(brush)]+=1
                                        f.write(f"{brush} {col} {len(p)} "+" ".join(f"{x} {y}" for x,y in p)+"\n")
    return dict(stats)

def load_baseline(case,root,out):
    # Frozen T2 artifact is consumed read-only. Exact content identity is
    # mandatory for this comparison; other sources require another manifest.
    m=json.loads(MANIFEST.read_text())[case];base=root/"direct-rtv"
    cfg=json.loads((base/"config.json").read_text("utf8"))
    r=json.loads((base/"results.json").read_text("utf8"))
    c=json.loads((root/"comparison.json").read_text("utf8"))
    assert r["run"]==BASE_RUN and r["github_sha"]==BASE_SHA and c["sha"]==BASE_SHA
    assert cfg["case"]==case and cfg["source_sha256"]==sha(v4.ROOT/v4.CASES[case])==m["source"]
    assert sha(base/"target.png")==m["target"]==cfg["raster_input_sha256"]
    assert sha(base/"config.json")==m["config"] and sha(base/"egret-full.png")==m["native"]
    assert sha(base/"egret-full-crop.png")==m["crop"] and sha(base/"plan.json.gz")==m["plan"]
    assert sha(root/"comparison.json")==m["comparison"]
    (out/"source").mkdir()
    shutil.copyfile(base/"source/01-original.png",out/"source/01-original.png")
    shutil.copyfile(base/"target.png",out/"target.png")
    shutil.copyfile(base/"egret-full-crop.png",out/"v4-native.png")
    cfg=dict(cfg,experiment=EXPERIMENT,baseline_run=BASE_RUN,baseline_sha=BASE_SHA)
    write(out/"config.json",cfg)
    v4.prepare_masks(Image.open(out/"target.png").convert("RGB"),np.array(cfg["source_colors"],np.uint8),out)
    return cfg,c["v4"]["direct-rtv"]

def edge_metrics(image,target,colors):
    # Fixed boundary F1 within 2 backing pixels, scored on foreground color
    # boundaries of both the target and native palette classifications.
    pal=np.vstack([colors,np.full((1,3),255)]).astype(np.int16)
    def edge(im):
        l=np.abs(np.asarray(im,dtype=np.int16)[:,:,None,:]-pal).sum(-1).argmin(-1)
        e=np.zeros(l.shape,bool)
        e[1:,:]|=l[1:,:]!=l[:-1,:];e[:-1,:]|=l[1:,:]!=l[:-1,:]
        e[:,1:]|=l[:,1:]!=l[:,:-1];e[:,:-1]|=l[:,1:]!=l[:,:-1]
        return e
    a,t=edge(image),edge(target)
    p=float((a&(ndi.distance_transform_edt(~t)<=2)).sum()/max(1,a.sum()))
    r=float((t&(ndi.distance_transform_edt(~a)<=2)).sum()/max(1,t.sum()))
    return dict(boundary_precision_2px=p,boundary_recall_2px=r,boundary_f1_2px=2*p*r/max(1e-12,p+r))

def measure(im,target,cfg):
    colors=np.unique(np.asarray(target).reshape(-1,3),axis=0)
    colors=colors[np.any(colors!=255,axis=1)]
    return dict(v4.measures(im,target,colors),**edge_metrics(im,target,colors))

def generate(case,out,exe,base):
    start=time.monotonic()
    cfg,baseline=load_baseline(case,base,out)
    x0,y0,w,h=cfg["crop"];pal=cfg["palette"]
    stats=curve_candidates(out,w,h,len(pal))
    with (out/"optimizer.log").open("wb") as log:
        subprocess.run([str(exe),str(w),str(h),str(len(pal)+1)],cwd=out,stdout=log,stderr=log,check=True)
    paths=[]
    for line in (out/"selected-v5.txt").read_text().splitlines():
        wid,col,n,g,*xy=map(int,line.split())
        assert 1<=wid<=10 and 0<=col<len(pal) and 2<=n<=128 and len(xy)==2*n
        pts=[dict(x=(x0+a+.5)/3,y=(y0+b+.5)/3) for a,b in zip(xy[::2],xy[1::2])]
        assert pts[0]!=pts[-1] and all(a!=b for a,b in zip(pts,pts[1:]))
        assert all(0<=p["x"]<460 and 0<=p["y"]<240 for p in pts)
        paths.append(dict(strokeId=f"icon-{len(paths)}",width=wid,colorRgb=pal[col],points=pts))
    assert 0<vertices(paths)<=BUDGET
    (out/"plan.json.gz").write_bytes(gzip.compress(json.dumps(paths,separators=(",",":")).encode(),mtime=0))
    for pattern in ("m*.bin","detail.bin","cost.bin","state.bin"):
        for p in out.glob(pattern):p.unlink()
    target=Image.open(out/"target.png").convert("RGB")
    model=v4.render_model(paths,cfg);model.save(out/"model-full.png")
    baseline_measured=measure(Image.open(out/"v4-native.png").convert("RGB"),target,cfg)
    for name,val in baseline["against_same_rtv"].items():assert abs(val-baseline_measured[name])<1e-10,(name,val,baseline_measured[name])
    report=dict(experiment=EXPERIMENT,baseline_run=BASE_RUN,baseline_sha=BASE_SHA,
        github_sha=os.environ.get("GITHUB_SHA","LOCAL"),run=os.environ.get("GITHUB_RUN_ID","LOCAL"),
        config=cfg,source_sha256=cfg["source_sha256"],optimizer_sha256=sha(CPP),frozen_v4_cpp_sha256=sha(v4.CPP),
        plan_sha256=sha(out/"plan.json.gz"),strokes=len(paths),vertices=vertices(paths),
        polyline_strokes=sum(len(p["points"])>2 for p in paths),polyline_vertices=sum(len(p["points"]) for p in paths if len(p["points"])>2),
        max_vertices_per_stroke=max(len(p["points"]) for p in paths),brush_counts=dict(Counter(p["width"] for p in paths)),
        candidate_curve_counts=stats,curve_first_budget=1996,model=measure(model,target,cfg),
        baseline={"strokes":baseline["strokes"],"vertices":baseline["vertices"],"native":baseline_measured},
        elapsed_generation_seconds=round(time.monotonic()-start,2),mode="normal",smooth=False,
        native_status="NOT_RUN",exact_game_chalk="NOT_RUN",visual_acceptance="PENDING")
    write(out/"results.json",report)
    print("V5_GENERATED",case,report["strokes"],report["vertices"],report["polyline_strokes"],report["model"],flush=True)
    return paths,report

def native_replay(out,paths,report):
    import run_engine001_s5_wv_full_native as native
    native.OUT=out
    x,y,w,h=report["config"]["crop"]
    target=Image.open(out/"target.png").convert("RGB")
    with native.binding.native.p4b7.native_egret_session(v4.ROOT.parent) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        control=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        before=native.render(driver,"control-original",control)
        driver.execute_script(native.full_fixture())
        assert np.array_equal(before,native.render(driver,"control-expanded",control))
        rgba=native.render(driver,"egret-full",paths)
        meta=json.loads((out/"egret-full.json").read_text("utf8"))
        assert meta["paintCounter"]["used"]==vertices(paths)
        im=v4.flatten(Image.fromarray(rgba[y:y+h,x:x+w],"RGBA"));im.save(out/"egret-full-crop.png")
        report["native"]=dict(measure(im,target,report["config"]),raw_rgba_sha256=meta["source_sha256"],
            whole_board_ink_outside_roi=int((rgba[:,:,3]>24).sum()-(rgba[y:y+h,x:x+w,3]>24).sum()))
    report["native_status"]="PASS";report["renderer"]="real Egret 5.4.1 BoardPane/WebGLRenderer"
    write(out/"results.json",report);print("V5_EGRET_RESULT",json.dumps(report["native"]),flush=True)

def comparison(out,report):
    items=[("ORIGINAL","source/01-original.png"),("RTV04","target.png"),("V4 EGRET","v4-native.png"),("V5 MODEL","model-full.png")]
    if report["native_status"]=="PASS":items.append(("V5 EGRET","egret-full-crop.png"))
    im=Image.new("RGB",(320*len(items),480),"white");draw=ImageDraw.Draw(im)
    for i,(name,file) in enumerate(items):
        a=v4.flatten(Image.open(out/file));a.thumbnail((308,435),Image.Resampling.LANCZOS)
        im.paste(a,(i*320+(320-a.width)//2,36+(435-a.height)//2));draw.text((10+i*320,10),name,fill="black")
    im.save(out/"comparison.png")

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--case",required=True,choices=v4.CASES)
    ap.add_argument("--output",required=True,type=Path);ap.add_argument("--optimizer",required=True,type=Path)
    ap.add_argument("--baseline-dir",required=True,type=Path);ap.add_argument("--generate-only",action="store_true")
    a=ap.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    paths,report=generate(a.case,out,a.optimizer.resolve(),a.baseline_dir.resolve())
    if not a.generate_only:native_replay(out,paths,report)
    comparison(out,report)

if __name__=="__main__":main()
