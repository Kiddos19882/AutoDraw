"""A42: open-topology replay of A40 Local 2, independent experimental planner.
Native solo alpha support is the topology authority at completed stroke boundaries.
No game behavior, exact CHALK or active-stroke guarantee is inferred.
"""
import argparse
import gzip
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import run_engine001_s5_native_a39 as a39

a37=a39.a37
a29=a39.a29
SHAPE=a37.SHAPE
MIN=5*a37.SCALE+1e-6
SOURCE_SHA="ef4b6e232358dccd6cd9aa4a231fb14b21a322fa"
SOURCE_RUN="46454647637"
HASHES={
    "a40-results.json":"7f80e5bad023d5b54bbab191298a664f25ef88327ab79f126c44b2a93c8d2643",
    "local-w01-try1-full-plan.json.gz":"15148e7ae57806611337f02ba5e872e5fb7f66eda1a915716bfb63515aae06ef",
    "local-w01-try1-full.png":"e4b4ef0fb5bf37ff839d3c54be5c5c225198ce9242960f52b5609d9bd5e5d48c",
    "baseline-contour-plan.json.gz":"fbd17c2ec0c15eb2b3c36839b1f60abc9472bb0a90e6f5285c22f82f512a1aef",
}
# Four-connected background: diagonal corner contact is not an open corridor.
CROSS=ndi.generate_binary_structure(2,1)
def holes(mask):
    return ndi.binary_fill_holes(mask,structure=CROSS)&~mask
def stats_holes(mask,target=None):
    h=holes(mask)
    n=ndi.label(h,structure=CROSS)[1]
    return dict(components=int(n),pixels=int(h.sum()),
                foreground_pixels=int((h&target).sum()) if target is not None else None)

def may_add(occupied,indices):
    # A new footprint must not seal even a single unpainted pixel.
    new=indices[~occupied[indices]]
    if not len(new):return True
    occupied[new]=True
    result=not holes(occupied.reshape(SHAPE)).any()
    occupied[new]=False
    return result

def split(s,serial):
    q=a39.xy(s)
    q=q[np.r_[True,np.any(np.diff(q,axis=0)!=0,axis=1)]]
    a=a39.arc(q);L=float(a[-1])
    if L<=2*MIN:return []
    p1=a39.slice_path(s,q,a,0,L/2)
    p2=a39.slice_path(s,q,a,L/2,L)
    if not all(a37.long(p) for p in (p1,p2)):return []
    p1["strokeId"]=f"icon-{serial}";p2["strokeId"]=f"icon-{serial+1}"
    return [p1,p2]

def intake(folder):
    for name,digest in HASHES.items():assert a29.sha(folder/name)==digest,name
    report=json.loads((folder/"a40-results.json").read_text("utf8"))
    assert report["schema"]=="ENGINE001_S5_A40_V1" and report["sha"]==SOURCE_SHA
    assert str(report["run"])==SOURCE_RUN and report["smooth"] is False
    arm=report["results"]["local-w01-try1"]["final"]
    assert arm["fallback"] is None and arm["quality"]["pass"] is True
    def read(name):
        with gzip.open(folder/(name+"-plan.json.gz"),"rt",encoding="utf8") as f:return json.load(f)
    full=read("local-w01-try1-full");contour=read("baseline-contour")
    assert len(full)==2456 and len(contour)==360 and full[:360]==contour
    assert sum(len(s["points"]) for s in full)==11369 and all(a37.long(s) for s in full)
    assert len({s["strokeId"] for s in full})==len(full)
    return full,np.asarray(Image.open(folder/"local-w01-try1-full.png").convert("RGBA"))

def schedule(entries,probe,allow_split):
    """Monotone union, no closure after each completed stroke.
    Entries retain originating ID and all original path metadata. Deferred
    strokes are retried after the interior has a chance to be filled.
    """
    occupied=np.zeros(math.prod(SHAPE),bool)
    accepted=[];deferred=[];trace=[];serial=9700000
    queue=list(entries)
    while queue:
        deferred=[];progress=0
        for s,source,depth in queue:
            m,valid=probe(s,source)
            if valid and may_add(occupied,m):
                occupied[m]=True;accepted.append(s);progress+=1
                trace.append(dict(event="accept",stroke=s["strokeId"],source=source,depth=depth))
            else:
                deferred.append((s,source,depth))
                trace.append(dict(event="defer",stroke=s["strokeId"],source=source,depth=depth,
                                  reason="closed_pocket" if valid else "invalid_probe"))
        if progress:
            queue=deferred
            continue
        # Only split after a complete pass could not make progress; this avoids
        # needless new starts while interior painting might still open a route.
        if allow_split:
            retry=[];splits=0
            for s,source,depth in deferred:
                m,valid=probe(s,source)
                pp=split(s,serial) if valid and depth<4 else []
                if pp:
                    serial+=2
                    if all(probe(p,source)[1] for p in pp):
                        trace.append(dict(event="split",stroke=s["strokeId"],source=source,
                                          pieces=[p["strokeId"] for p in pp],depth=depth))
                        retry.extend((p,source,depth+1) for p in pp);splits+=1
                        continue
                retry.append((s,source,depth))
            if splits:
                queue=retry
                continue
        break
    assert not holes(occupied.reshape(SHAPE)).any()
    return accepted,deferred,trace,occupied.reshape(SHAPE)

def contracts():
    mask=np.zeros(SHAPE,bool)
    # Three sides of a box; fourth side must be deferred.
    mask[10,10:21]=True;mask[10:21,10]=True;mask[10:21,20]=True
    bottom=np.arange(10,21)+20*SHAPE[1]
    assert not may_add(mask.ravel(),bottom)
    assert not holes(mask).any()
    mask[11:20,11:20]=True
    assert may_add(mask.ravel(),bottom)
    # Diagonal closure with no four-connected outlet is also blocked.
    m=np.zeros(SHAPE,bool)
    m[30,31]=m[31,30]=m[31,32]=True
    assert not may_add(m.ravel(),np.array([32*SHAPE[1]+31]))
    s=dict(strokeId="test",width=1,colorRgb=0,points=[dict(x=160.,y=20.),dict(x=190.,y=20.)])
    pp=split(s,9700000)
    assert len(pp)==2 and all(a37.long(p) for p in pp)
    assert pp[0]["points"][-1]==pp[1]["points"][0]
    assert abs(a37.total(pp)-a37.total([s]))<1e-9
    # Synthetic closure/defer ordering.
    p=[dict(s,strokeId=str(i)) for i in range(5)]
    ys=[np.arange(10,21)+10*SHAPE[1],np.arange(10,21)*SHAPE[1]+10,
        np.arange(10,21)*SHAPE[1]+20,bottom,
        np.array([y*SHAPE[1]+x for y in range(11,20) for x in range(11,20)])]
    masks={v["strokeId"]:m for v,m in zip(p,ys)}
    result,d,_,_=schedule([(v,v["strokeId"],0) for v in p],
                          lambda v,source:(masks[v["strokeId"]],True),False)
    assert [v["strokeId"] for v in result]==["0","1","2","4","3"] and not d
    print("A42 contracts PASS",flush=True)

def main(a27,folder):
    import run_engine001_s5_wv_full_native as native
    import run_engine001_s5_originals_native_transfer as transfer
    full,base=intake(folder)
    source_report=json.loads((folder/"a40-results.json").read_text("utf8"))
    final_history=source_report["results"]["local-w01-try1"]["history"][-1]
    phase_images={}
    for phase in final_history["tests"]:
        w=phase["width"];label=f"local-w01-try1-r{final_history['attempt']:02}-w{w:02}"
        assert a29.sha(folder/(label+".png"))==phase["png_sha256"]
        phase_images[w]=np.asarray(Image.open(folder/(label+".png")).convert("RGBA"))
    _,_,_,_,target,want=a29.read_baseline(a27)
    geo=transfer.layout(414,483)
    assert np.array_equal(transfer.projected(target,geo)[0],want)
    fg=np.zeros(SHAPE,bool)
    fg[:,465:915]=np.any(want!=255,axis=2)
    out=Path(os.environ["RUNNER_TEMP"])/"s5-a42"
    out.mkdir(exist_ok=False);native.OUT=out
    (out/"alpha").mkdir()
    def save(label,pp):
        path=out/(label+"-plan.json.gz")
        with gzip.open(path,"wt",encoding="utf8") as f:json.dump(pp,f,separators=(",",":"))
        return a29.sha(path)
    def stats(pp):return dict(strokes=len(pp),vertices=sum(len(s["points"]) for s in pp),logical_length=a37.total(pp))
    report=dict(schema="ENGINE001_S5_A42_V1",sha=os.environ["GITHUB_SHA"],run=os.environ["GITHUB_RUN_ID"],
                baseline_a40=HASHES,baseline_a27=a29.EXPECTED,source_run=SOURCE_RUN,smooth=False,
                topology="native solo alpha>0 union; 4-connected background; completed stroke boundaries",
                exact_CHALK="NOT_RUN",live_E4="NOT_RUN",E5="NOT_RUN",user_visual_review="PENDING",results={})
    audit=[];cache={};original={s["strokeId"]:s for s in full}
    def checkpoint():native.binding.write_json(out/"a42-results.json",report)
    with native.binding.native.p4b7.native_egret_session(Path.cwd()) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        line=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        ref=native.render(driver,"reference-original",line)
        js=native.full_fixture();a=js.index("function renderComplexHoldoutColorProbe(");b=js.index("const board = makeTemporalBoard(",a)
        guard=js[a:b];anchor=" ||\n          stroke.points.length > 128";assert guard.count(anchor)==1
        driver.execute_script(js[:a]+guard.replace(anchor,"")+js[b:])
        assert np.array_equal(ref,native.render(driver,"reference-expanded",line))
        assert np.array_equal(base,native.render(driver,"baseline-full",full))
        baseline_contour=native.render(driver,"baseline-contour",full[:360])
        save("baseline-full",full);save("baseline-contour",full[:360])
        def probe(s,source):
            sid=s["strokeId"]
            if sid in cache:
                assert cache[sid][2]==s
                return cache[sid][:2]
            raw=native.render(driver,"probe",[s])
            alpha=raw[:,:,3];m=np.flatnonzero(alpha.ravel()>0)
            cc=alpha[:,465:915];own=np.all(want==a29.rgb_value(s["colorRgb"]),axis=2)
            n=len(m);foreign=n-int(((cc>0)&own).sum())
            valid=n>0 and a37.long(s) and (sid in original or foreign*100<=10*n)
            ys,xs=np.nonzero(alpha)
            if n:
                box=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
                filename=f"alpha/{len(audit):05}.png"
                Image.fromarray(alpha[box[1]:box[3],box[0]:box[2]]).save(out/filename)
            else:box=None;filename=None
            audit.append(dict(stroke=s,source=source,ink=n,foreign=foreign,valid=valid,
                              alpha_bbox=box,alpha_png=filename,
                              alpha_sha256=a29.sha(out/filename) if filename else None))
            cache[sid]=(m,valid,s)
            if len(audit)%100==0:native.binding.write_json(out/"probe-audit.json",audit)
            return m,valid
        # Diagnose every original completed-stroke prefix; validate aggregate support
        # against actual Egret cumulative contour and full snapshots.
        occupied=np.zeros(math.prod(SHAPE),bool);baseline_history=[];baseline_phases=[];contour_parity=None
        for i,s in enumerate(full,1):
            m,valid=probe(s,s["strokeId"]);assert valid
            occupied[m]=True
            v=stats_holes(occupied.reshape(SHAPE),fg);baseline_history.append(dict(index=i,**v))
            if i==360:
                contour_parity=bool(np.array_equal(occupied.reshape(SHAPE),baseline_contour[:,:,3]>0))
            if i>360 and (i==len(full) or full[i]["width"]!=s["width"]):
                im=phase_images[s["width"]]
                baseline_phases.append(dict(width=s["width"],index=i,
                    parity=bool(np.array_equal(occupied.reshape(SHAPE),im[:,:,3]>0)),
                    alpha0=stats_holes(im[:,:,3]>0,fg),alpha24=stats_holes(im[:,:,3]>24,fg)))
        full_parity=bool(np.array_equal(occupied.reshape(SHAPE),base[:,:,3]>0))
        report["baseline"]=dict(**stats(full),contour_topology=baseline_history[359],
                                final_topology=baseline_history[-1],
                                closed_prefixes=sum(v["components"]>0 for v in baseline_history),
                                contour_union_parity=contour_parity,full_union_parity=full_parity,
                                phase_native=baseline_phases,
                                max_components=max(v["components"] for v in baseline_history),
                                native_alpha24_contour=stats_holes(baseline_contour[:,:,3]>24,fg),
                                native_alpha24_full=stats_holes(base[:,:,3]>24,fg))
        native.binding.write_json(out/"baseline-topology.json",baseline_history)
        checkpoint()
        grid=Image.new("RGB",(450*3,760),"white");draw=ImageDraw.Draw(grid)
        def panel(i,label,im):
            picture=Image.new("RGBA",(450,720),"white")
            picture.alpha_composite(Image.fromarray(im[:,465:915],"RGBA"))
            grid.paste(picture.convert("RGB"),(450*i,40));draw.text((450*i+5,5),label,fill="black")
        panel(0,"A40 original (closed contours possible)",base)
        for i,(name,allow_split) in enumerate((("defer",False),("split-gates",True)),1):
            pp,left,trace,union=schedule([(s,s["strokeId"],0) for s in full],probe,allow_split)
            assert len({s["strokeId"] for s in pp})==len(pp)
            assert all(a37.long(s) for s in pp)
            raw=native.render(driver,name+"-full",pp)
            q,_=a39.quality(raw,base,want)
            # If union differs from cumulative native support, topology proof is invalid.
            parity=np.array_equal(union,raw[:,:,3]>0)
            topo=stats_holes(raw[:,:,3]>0,fg)
            prefixes=[]
            # Native cumulative checks at systematic checkpoints and final state.
            occ=np.zeros(math.prod(SHAPE),bool)
            for j,s in enumerate(pp,1):
                occ[cache[s["strokeId"]][0]]=True
                if j%100==0 or j==len(pp):
                    im=raw if j==len(pp) else native.render(driver,f"{name}-prefix-{j:04}",pp[:j])
                    same=np.array_equal(occ.reshape(SHAPE),im[:,:,3]>0)
                    tt=stats_holes(im[:,:,3]>0,fg)
                    prefixes.append(dict(index=j,parity=bool(same),topology=tt,
                                         alpha24=stats_holes(im[:,:,3]>24,fg)))
            topology_pass=bool(parity) and topo["components"]==0 and all(x["parity"] and x["topology"]["components"]==0 for x in prefixes)
            rr=dict(**stats(pp),baseline=stats(full),deferred_count=len(left),
                    deferred_source_ids=sorted({source for _,source,_ in left}),quality=q,
                    topology_pass=topology_pass,native_union_parity=bool(parity),final_topology=topo,
                    native_alpha24_final=stats_holes(raw[:,:,3]>24,fg),
                    prefixes=prefixes,plan_sha256=save(name+"-full",pp),
                    png_sha256=a29.sha(out/(name+"-full.png")),
                    full_score=transfer.score(name+"-full",raw,target,geo,out)[0],
                    status="PASS" if topology_pass and q["pass"] else "PARTIAL_OR_FAIL")
            save(name+"-deferred",[s for s,_,_ in left])
            native.binding.write_json(out/(name+"-trace.json"),trace)
            native.binding.write_json(out/"probe-audit.json",audit)
            report["results"][name]=rr
            panel(i,f"{name}: {len(pp)} strokes, holes={topo['components']}",raw)
            grid.save(out/"comparison.png");checkpoint()
            print(name,json.dumps(rr),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--contracts",action="store_true")
    p.add_argument("--a27",type=Path);p.add_argument("--a40",type=Path)
    a=p.parse_args()
    if a.contracts:contracts()
    else:
        if not a.a27 or not a.a40:p.error("a27 and a40 required")
        main(a.a27,a.a40)
