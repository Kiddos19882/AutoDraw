"""A37 frozen-RDP3 contour-only reduction; proxy proposals, native Egret evidence."""
import argparse
from collections import defaultdict
import gzip
import itertools
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import run_engine001_s5_native_a31 as a31

a30=a31.a30
a29=a30.a29
SCALE=a29.SCALE
SPANS=(4,7,10,13,15,19,21,25,27,31)
SHAPE=(720,1380)
HASHES={
 "rdp3-contour-plan.json.gz":"504eb345192ae2aa6fd4a5d56e9e41e56b14ea5d070194a1109ba1965ebe195c",
 "rdp3-full-plan.json.gz":"3ac4d5a071d57001ae01e84aa222415ec383aeec67589c0987a931d7edb63343",
 "rdp3-contour.png":"06a2523b5f37052ecd457568ccc05057da027937bec70f3744fac8740be3681d",
 "rdp3-full.png":"ba3cccd6eaf9840b8869bf35ffa0ea1a58417008c44442919dd5438ab355233f",
}
def length(p):return a30.length(p["points"])
def total(p):return math.fsum(length(s) for s in p)
def long(s):return length(s)>5*SCALE+1e-10
def groups(p):
    return [(c,list(g)) for c,g in itertools.groupby(p,key=lambda s:s["colorRgb"])]
def poly(p,w=1):
    return dict(points=[dict(x=float(x),y=float(y)) for x,y in p],width=w,colorRgb=0,strokeId="contract")
def model_mask(s):
    """Sparse backing-pixel capsule-like proxy, NOT a native stroke mask."""
    q=np.asarray([(v["x"],v["y"]) for v in s["points"]])*3
    w=SPANS[s["width"]-1]; r=w/2
    x0,y0=np.maximum(np.floor(q.min(0)-r-2).astype(int),0)
    x1,y1=np.minimum(np.ceil(q.max(0)+r+2).astype(int)+1,[SHAPE[1],SHAPE[0]])
    if x1<=x0 or y1<=y0:return np.array([],dtype=np.int64)
    p=[(float(x-x0),float(y-y0)) for x,y in q]
    im=Image.new("1",(int(x1-x0),int(y1-y0)));d=ImageDraw.Draw(im)
    d.line(p,fill=1,width=w,joint="curve")
    for x,y in p:d.ellipse((x-r,y-r,x+r,y+r),fill=1)
    yy,xx=np.nonzero(np.array(im))
    return np.sort((yy+y0)*SHAPE[1]+xx+x0)
def prune(plan,tail=()):
    # Only same-color support, no reliance on later different-colored paint.
    supported=defaultdict(list)
    for s in tail:supported[s["colorRgb"]].append(model_mask(s))
    result=[]; removed=[]; trimmed=[]
    for c,g in groups(plan):
        masks=[model_mask(s) for s in g]
        count=np.zeros(math.prod(SHAPE),np.int32)
        for m in masks+supported[c]:count[m]+=1
        paths=list(g)
        # Whole-stroke deletions before trimming; update support after every edit.
        for i in sorted(range(len(g)),key=lambda i:(-length(g[i]),i)):
            m=masks[i]
            if len(m) and (count[m]>=2).all():
                count[m]-=1;paths[i]=None;removed.append(g[i]["strokeId"])
        for i,p in enumerate(paths):
            if p is None:continue
            q=p["points"];m=masks[i];n=0
            for side in (0,-1):
                while len(q)>2:
                    qq=q[1:] if side==0 else q[:-1]
                    s=dict(p,points=qq)
                    if not long(s):break
                    mm=model_mask(s);lost=np.setdiff1d(m,mm,assume_unique=True)
                    if len(lost) and not (count[lost]>=2).all():break
                    count[m]-=1;count[mm]+=1
                    q=qq;m=mm;n+=1
            paths[i]=dict(p,points=q)
            if n:trimmed.append((p["strokeId"],n))
        result.extend(p for p in paths if p is not None)
    return result,dict(removed_ids=removed,trimmed_vertices=trimmed)

def parallel(plan):
    """Pair two straight W1 lines; width2/3 and <=20% extra proxy footprint."""
    out=[];replacements=[]
    for c,g in groups(plan):
        two=[i for i,s in enumerate(g) if s["width"]==1 and len(s["points"])==2]
        q={i:np.array([[v["x"],v["y"]] for v in g[i]["points"]]) for i in two}
        masks={i:model_mask(g[i]) for i in two}; candidates=[]
        for i,j in itertools.combinations(two,2):
            a,b=q[i],q[j]
            if np.linalg.norm(a-b[::-1],axis=1).sum()<np.linalg.norm(a-b,axis=1).sum():b=b[::-1]
            if np.linalg.norm(a-b,axis=1).max()>3*SCALE:continue
            da,db=a[1]-a[0],b[1]-b[0]
            if np.dot(da,db)<.95*np.linalg.norm(da)*np.linalg.norm(db):continue
            m=np.union1d(masks[i],masks[j])
            for w in (2,3):
                s=dict(poly((a+b)/2,w),colorRgb=c,strokeId=g[i]["strokeId"])
                if not long(s):continue
                mm=model_mask(s)
                if len(np.setdiff1d(m,mm,assume_unique=True)):continue
                extra=len(np.setdiff1d(mm,m,assume_unique=True))/max(1,len(m))
                if extra>.2 or length(s)>=length(g[i])+length(g[j]):continue
                candidates.append((-(length(g[i])+length(g[j])-length(s)),extra,i,j,w,s));break
        used=set();replace={}
        for _,extra,i,j,w,s in sorted(candidates,key=lambda x:x[:5]):
            if i in used or j in used:continue
            used.update((i,j));replace[i]=s
            replacements.append(dict(ids=[g[i]["strokeId"],g[j]["strokeId"]],width=w,proxy_extra=extra))
        out.extend(replace[i] if i in replace else p for i,p in enumerate(g) if i not in used or i in replace)
    return out,dict(replacements=replacements)
def widen_cover(plan):
    """Widen one path only if this covers another complete same-color path."""
    out=[];changes=[]
    for c,g in groups(plan):
        paths=dict(enumerate(g));masks={i:model_mask(s) for i,s in paths.items()}
        count=np.zeros(math.prod(SHAPE),np.int32)
        for m in masks.values():count[m]+=1
        for i in sorted(paths,key=lambda i:(-length(paths[i]),i)):
            if i not in paths or paths[i]["width"]!=1:continue
            original=paths[i];old=masks[i];choices=[]
            unique={j:m[count[m]==1] for j,m in masks.items() if j!=i}
            for w in (2,3):
                candidate=dict(original,width=w);m=model_mask(candidate)
                if len(np.setdiff1d(old,m,assume_unique=True)):continue
                extra=float((count[m]==0).mean())
                if extra>.2:continue
                covered=[j for j,u in unique.items() if len(u) and not len(np.setdiff1d(u,m,assume_unique=True))]
                if covered:choices.append((-sum(length(paths[j]) for j in covered),extra,w,candidate,m,covered))
            if not choices:continue
            _,extra,w,candidate,m,covered=min(choices,key=lambda k:k[:3])
            count[old]-=1;count[m]+=1
            deleted=[]
            for j in sorted(covered,key=lambda j:(-length(paths[j]),j)):
                if (count[masks[j]]>=2).all():
                    count[masks[j]]-=1;deleted.append(paths[j]["strokeId"])
                    del masks[j];del paths[j]
            assert deleted
            paths[i]=candidate;masks[i]=m
            changes.append(dict(widened=original["strokeId"],width=w,removed=deleted,proxy_extra=extra))
        out.extend(paths[i] for i in sorted(paths))
    return out,dict(changes=changes)
def route(plan,raw,projected,radius,interior,budget):
    """Reuse A29/A31; restrict W1 and preserve same-color block order."""
    out=[];joins=[]
    remaining=max(0.,budget-total(plan))
    for c,g in groups(plan):
        w1=[s for s in g if s["width"]==1];other=[s for s in g if s["width"]!=1]
        if not w1:out.extend(g);continue
        allowed=a30.masks(raw,projected,c)[0]
        n=total(w1)
        if interior:
            old=a31.CAP
            try:
                a31.CAP=radius*SCALE
                start=[dict(s,members=[s["strokeId"]]) for s in w1]
                pp,rec=a31.optimize(start,{c:allowed},n+remaining,True)
            finally:a31.CAP=old
            assert not a31.edges_of(w1)-a31.edges_of(pp)
            pp=[{k:v for k,v in s.items() if k!="members"} for s in pp]
        else:
            pp,mem,added=a29.stitch(w1,allowed,radius,SCALE,.8)
            if added>remaining+1e-8:pp=w1;mem=[[p["strokeId"]] for p in w1];added=0.
            rec=[dict(members=m) for m in mem if len(m)>1]
            assert not a31.edges_of(w1)-a31.edges_of(pp)
        remaining=max(0.,remaining-(total(pp)-n))
        out.extend(pp+other);joins.extend(rec)
    assert total(out)<=max(total(plan),budget)+1e-7
    return out,dict(radius=radius,interior=interior,joins=joins)
def build(c,tail,raw,projected):
    base=total(c); variants={}
    for r in (8,12):variants[f"endpoint-r{r}"]=route(c,raw,projected,r,False,base*1.05)
    for r in (6,12):variants[f"interior-r{r}"]=route(c,raw,projected,r,True,base*1.05)
    variants["prune-contour"]=prune(c)
    variants["prune-fill"]=prune(c,tail)
    variants["parallel-w23"]=parallel(c)
    pp,pr=prune(variants["parallel-w23"][0],tail)
    pp,rt=route(pp,raw,projected,12,True,min(base,total(pp)*1.05))
    variants["combined"]=(pp,dict(parallel=variants["parallel-w23"][1],prune=pr,route=rt))
    pp,rt=route(variants["prune-fill"][0],raw,projected,12,False,base)
    variants["combined-endpoint"]=(pp,dict(prune=variants["prune-fill"][1],route=rt))
    variants["widen-cover"]=widen_cover(c)
    result={}
    for name,(pp,detail) in variants.items():
        pp=[dict(s,strokeId=f"icon-{9200000+i}") for i,s in enumerate(pp)]
        assert len(pp)<=len(c) and all(long(s) for s in pp)
        assert all(s["width"] in (1,2,3) for s in pp)
        assert [x[0] for x in groups(pp)]==[x[0] for x in groups(c)] # no color block omitted
        assert not (set(s["strokeId"] for s in pp)&set(s["strokeId"] for s in tail))
        stats=dict(contour_strokes=len(pp),full_strokes=len(pp)+len(tail),contour_vertices=sum(len(s["points"]) for s in pp),
                   contour_length=total(pp),length_delta=total(pp)-base,details=detail,
                   width_counts={str(w):sum(s["width"]==w for s in pp) for w in (1,2,3)})
        print(name,json.dumps({k:v for k,v in stats.items() if k!="details"}),flush=True)
        result[name]=(pp,pp+tail,stats)
    return result
def contracts():
    a=a31.contracts()
    p=poly([(10,10),(20,10)]);q=dict(p,strokeId="dup")
    r,stat=prune([p,q]);assert len(r)==1 and len(stat["removed_ids"])==1
    r,stat=prune([p],[dict(p,strokeId="fill")]);assert not r
    r,stat=prune([p],[dict(p,colorRgb=1)]);assert len(r)==1
    assert len(model_mask(dict(p,width=3)))>len(model_mask(p))
    a=poly([(10,10),(20,10)]);b=dict(poly([(10,10.8),(20,10.8)]),strokeId="b")
    r,stat=parallel([a,b])
    if len(r)==1:assert r[0]["width"] in (2,3)
    print("A37 proxy contracts PASS",flush=True)
def intake(folder,tail):
    for n,h in HASHES.items():assert a29.sha(folder/n)==h,n
    rep=json.loads((folder/"a35-results.json").read_text("utf8"))
    assert rep["schema"]=="ENGINE001_S5_A35_V1" and rep["sha"]=="8fc8112b135dc9f19302c260ec6ea67d74bab3be" and str(rep["run"])=="46205403930" and rep["smooth"] is False
    def read(n):
        with gzip.open(folder/n,"rt",encoding="utf8") as f:return json.load(f)
    c=read("rdp3-contour-plan.json.gz");f=read("rdp3-full-plan.json.gz")
    assert len(c)==419 and f==c+tail and sum(len(s["points"]) for s in c)==6088 and len(tail)==2106
    return c,f,*[np.array(Image.open(folder/n).convert("RGBA")) for n in ("rdp3-contour.png","rdp3-full.png")]
def main(baseline,folder,model_only):
    ac,af,ar,ap,target,projected=a29.read_baseline(baseline);tail=af[len(ac):]
    c,f,r,p=intake(folder,tail)
    plans=build(c,tail,r,projected)
    if model_only:return
    import run_engine001_s5_wv_full_native as native
    import run_engine001_s5_originals_native_transfer as transfer
    out=Path(os.environ["RUNNER_TEMP"])/"s5-a37";out.mkdir(exist_ok=False);native.OUT=out
    geo=transfer.layout(414,483);assert np.array_equal(transfer.projected(target,geo)[0],projected)
    def save(label,pp):
        path=out/(label+"-plan.json.gz")
        with gzip.open(path,"wt",encoding="utf8") as s:json.dump(pp,s,separators=(",",":"))
        return a29.sha(path)
    results={}
    with native.binding.native.p4b7.native_egret_session(Path.cwd()) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        line=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        ref=native.render(driver,"reference-original",line)
        js=native.full_fixture();a=js.index("function renderComplexHoldoutColorProbe(");b=js.index("const board = makeTemporalBoard(",a)
        guard=js[a:b];anchor=" ||\n          stroke.points.length > 128";assert guard.count(anchor)==1
        driver.execute_script(js[:a]+guard.replace(anchor,"")+js[b:])
        assert np.array_equal(ref,native.render(driver,"reference-expanded",line))
        assert np.array_equal(r,native.render(driver,"rdp3-contour",c))
        assert np.array_equal(p,native.render(driver,"rdp3-full",f))
        grid=Image.new("RGB",(450*3,760*math.ceil((len(plans)+1)/3)),"white");draw=ImageDraw.Draw(grid)
        def panel(i,label,im):
            x=i%3*450;y=i//3*760
            pic=Image.new("RGBA",(450,720),"white");pic.alpha_composite(Image.fromarray(im[:,465:915],"RGBA"))
            grid.paste(pic.convert("RGB"),(x,y+40));draw.text((x+5,y+5),label,fill="black")
        panel(0,"RDP3 419 strokes",p)
        for i,(name,(cc,ff,stats)) in enumerate(plans.items(),1):
            assert ff==cc+tail
            rr=native.render(driver,name+"-contour",cc);pp=native.render(driver,name+"-full",ff)
            d=a29.difference(rr,r);e=a29.difference(pp,p)
            per_color={}
            for color in set(s["colorRgb"] for s in c):
                rgb=a29.rgb_value(color)
                old=(r[:,:,3]>24)&np.all(r[:,:,:3]==rgb,axis=2)
                new=(rr[:,:,3]>24)&np.all(rr[:,:,:3]==rgb,axis=2)
                per_color[f"{color:06x}"]=dict(lost=int((old&~new).sum()),gained=int((new&~old).sum()))
            stats.update(contour_diff_rdp3=d,full_diff_rdp3=e,per_color_alpha24=per_color,
                         full_score=transfer.score(name+"-full",pp,target,geo,out)[0],
                         quality="PIXEL_IDENTICAL" if d["rgba_changed"]==e["rgba_changed"]==0 else "VISUAL_REVIEW_REQUIRED",
                         contour_plan_sha256=save(name+"-contour",cc),full_plan_sha256=save(name+"-full",ff),
                         contour_png_sha256=a29.sha(out/(name+"-contour.png")),full_png_sha256=a29.sha(out/(name+"-full.png")))
            results[name]=stats;panel(i,name+" "+str(len(cc))+" strokes",pp)
            native.binding.write_json(out/"a37-results.json",dict(schema="ENGINE001_S5_A37_V1",sha=os.environ["GITHUB_SHA"],
                 run=os.environ["GITHUB_RUN_ID"],baseline_rdp3=HASHES,baseline_a27=a29.EXPECTED,results=results,smooth=False,
                 exact_CHALK="NOT_RUN",live_E4="NOT_RUN",E5="NOT_RUN",user_visual_review="PENDING"))
            print(name,json.dumps({k:v for k,v in stats.items() if k!="details"}),flush=True)
        grid.save(out/"comparison.png")
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--contracts",action="store_true");parser.add_argument("--baseline",type=Path)
    parser.add_argument("--a35",type=Path);parser.add_argument("--model-only",action="store_true")
    args=parser.parse_args()
    if args.contracts:contracts()
    else:
        if not all((args.baseline,args.a35)):parser.error("baseline and a35 required")
        main(args.baseline,args.a35,args.model_only)
