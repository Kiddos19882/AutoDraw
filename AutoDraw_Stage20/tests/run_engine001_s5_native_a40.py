"""A40: repair A39 failed final candidates across all affected widths, using native feedback."""
import argparse
from collections import defaultdict
import gzip
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import maximum_filter
import run_engine001_s5_native_a39 as a39

a37=a39.a37
a29=a39.a29
ARMS=("prune-w01-try1","local-w01-try0","local-w01-try1","local-w01-fallback-width")
MAX_REPAIRS=16
HASHES={
    "a39-results.json": "002b7b04c8217ac2957547ac7e112e828ee69a9eac1964efbcc4072d0c9474b5",
    "baseline-contour-plan.json.gz": "e36cbc6bc7bdaa8e0fd8e71e988f388c94a749851447ff72041df489da84e9b1",
    "baseline-full-plan.json.gz": "88c28e2541c62e27dcc47a343f41882fa6335e48e8aad844158dc30fc60d8edc",
    "baseline-contour.png": "c26dcc64c5e9d6576f2188df0d06933bbea01ff984648fd5966054c7e67a715c",
    "baseline-full.png": "74798a51809084ac8b5569a6c1e55ade5017d4b9f1ca67311f3fb2706ff26c49",
    "baseline-w10.png": "de698e5a11a430fe7a2f8c253e68fa0bccf97a496e9fc8f040050a07ab9ec25c",
    "baseline-w09.png": "81f85acd8800178446ce838a031be1b530923094c8241d9c8761e8ea685928e2",
    "baseline-w08.png": "7709df4f26f036004e510607b3df471caaf9d5744568844c7a92bc24a388649a",
    "baseline-w07.png": "7b77ad9a33b9f5c1ddeaa6b328b5b4498f4c517b00576c245d50af75f7150707",
    "baseline-w06.png": "5fa96de4b03f9e305573537782ac0afcde159f047bb02dbceb5a9c48f155e365",
    "baseline-w05.png": "9553cdb0ce3138ead709ae8f209c676ad8098a804d8207fe7c4523742a0c883e",
    "baseline-w04.png": "5d989464c69f99fc67ff1101a45941a65a1868b39d6c53d3dd49b7ef17f4f686",
    "baseline-w03.png": "a9bb4e65bf57d9f9a7b3fc8b19f9dffda0aeca7cb95e7d93fc3e189c1b3424a3",
    "baseline-w02.png": "8f7cced28271c53f61266a5e769746ebd2abcab601103be4fc31053a8b86f580",
    "prune-w01-try1-plan.json.gz": "098a1a43109ef0424df074577f3b48b5a8127c539d0987f4413b72ccbf447190",
    "prune-w01-try1.png": "3841b44919077b157ffbae2c4bd4b0930d4f6de65d69bd8f2d01a66592472818",
    "local-w01-try0-plan.json.gz": "a1afba346f638e5db5239e33823bb9dd3f5dcb2d38cc3952cc6836074fa2eb92",
    "local-w01-try0.png": "6fc5f3eb6747eea7a3811bb9aaf2b919835879a9844503427f16c579ad1ee589",
    "local-w01-try1-plan.json.gz": "e02c0d632596f651b43f9a50f198cf52eb489bd65423c0338059480fb36602c8",
    "local-w01-try1.png": "45d4fc14c6efbeac84d76c2621ab96beba6dd9511b4dea2eab878d6f3f346a8a",
    "local-w01-fallback-width-plan.json.gz": "5c9bf92029ac64ed9f27c3c5eff84ac22b96f8702981f4f7f649e0b0d4c49eec",
    "local-w01-fallback-width.png": "ade74594fc72a2b1eaded0ae5da44654663441252230edfda260ea861a10e80d"
}

def plan(folder,label):
    with gzip.open(folder/(label+"-plan.json.gz"),"rt",encoding="utf8") as f:
        return json.load(f)

def png(folder,label):
    return np.asarray(Image.open(folder/(label+".png")).convert("RGBA"))

def source_groups(original, candidate, audit):
    """Retained/split strokes remain in frozen source order; accept no new geometry."""
    by_id={s["strokeId"]:s for s in original}
    assert len(by_id)==len(original)
    accepted={}
    for rec in audit:
        if not rec["accepted"]:continue
        s=rec["candidate"]; sid=s["strokeId"]
        assert sid not in accepted and sid not in by_id
        assert rec["original"] in by_id
        assert rec["ink"]>0 and rec["foreign"]*100<=10*rec["ink"] and rec["gain"]>0
        assert a37.long(s)
        accepted[sid]=(rec["original"],s)
    order={s["strokeId"]:i for i,s in enumerate(original)}
    groups={k:[] for k in by_id}; seen=set(); prior=-1
    for s in candidate:
        sid=s["strokeId"]
        assert sid not in seen
        seen.add(sid)
        if sid in by_id:
            src=sid
            assert s==by_id[src]
        else:
            src,exact=accepted[sid]
            assert s==exact
        assert order[src]>=prior
        prior=order[src]
        orig=by_id[src]
        assert (s["colorRgb"],s["width"])==(orig["colorRgb"],orig["width"])
        groups[src].append(s)
    for k,g in groups.items():
        assert not any(s["strokeId"]==k for s in g) or g==[by_id[k]]
    return groups

def assemble(contour,tail,groups,width=1):
    return contour+[p for s in tail if s["width"]>=width for p in groups[s["strokeId"]]]

def changed(tail,groups,width):
    return [s for s in tail if s["width"]>=width and groups[s["strokeId"]]!=[s]]

def repair_ids(tail,groups,bad,width,iteration):
    """Candidate selection only: full native render remains final authority."""
    remaining=changed(tail,groups,width)
    if not remaining:return [],"none"
    # Include original AND changed proposal support; a proxy may miss actual edge pixels.
    masks={s["strokeId"]:np.unique(np.concatenate([a37.model_mask(p) for p in [s]+groups[s["strokeId"]]]))
           for s in remaining}
    if bad.any():
        # Growing backing-pixel search radius; do not discard other unaffected widths.
        for radius in sorted(set([min(8,iteration//2+1),4,8])):
            near=maximum_filter(bad.reshape(a37.SHAPE),size=2*radius+1).ravel()
            hits=[s["strokeId"] for s in remaining if near[masks[s["strokeId"]]].any()]
            if hits:return hits,f"native_bad_near_{radius}_backing_px"
    # If only MAE failed or no proxy hits, conservatively restore one changed width.
    w=min(s["width"] for s in remaining)
    return [s["strokeId"] for s in remaining if s["width"]==w],f"restore_width_{w}"

def contracts():
    s=dict(points=[dict(x=160.,y=20.),dict(x=190.,y=20.)],width=2,colorRgb=0,strokeId="old")
    t=dict(s,strokeId="old2",width=1,points=[dict(x=160.,y=30.),dict(x=190.,y=30.)])
    p=dict(s,strokeId="new",points=[dict(x=170.,y=20.),dict(x=180.,y=20.)])
    audit=[dict(accepted=True,candidate=p,original="old",ink=100,foreign=0,gain=10)]
    g=source_groups([s,t],[p,t],audit)
    assert assemble([], [s,t],g)==[p,t]
    m=a37.model_mask(s);bad=np.zeros(np.prod(a37.SHAPE),bool);bad[m[0]]=True
    ids,reason=repair_ids([s,t],g,bad,1,0)
    assert ids==["old"] and "native_bad" in reason
    g["old"]=[s]
    assert assemble([], [s,t],g)==[s,t]
    assert repair_ids([s,t],g,bad,1,0)[0]==[]
    # Mapping must reject geometry that wasn't audited in A39.
    try:source_groups([s,t],[dict(p,points=s["points"]),t],audit)
    except AssertionError:pass
    else:raise AssertionError("mutated proposal accepted")
    print("A40 contracts PASS",flush=True)

def intake(a27,a37_folder,a39_folder):
    for name,h in HASHES.items():assert a29.sha(a39_folder/name)==h,name
    c,f,cr,fr=a39.read(a37_folder)
    ac,af,_,_,target,want=a29.read_baseline(a27)
    assert f[360:]==af[len(ac):]
    assert plan(a39_folder,"baseline-contour")==c and plan(a39_folder,"baseline-full")==f
    assert np.array_equal(cr,png(a39_folder,"baseline-contour"))
    assert np.array_equal(fr,png(a39_folder,"baseline-full"))
    r=json.loads((a39_folder/"a39-results.json").read_text("utf8"))
    assert r["schema"]=="ENGINE001_S5_A39_V1" and r["sha"]=="c119a267dad3830ed3798f6f386c8ae867e5b989"
    assert str(r["run"])=="46322773133" and r["smooth"] is False
    phases={w:png(a39_folder,f"baseline-w{w:02}") if w>1 else fr for w in range(10,0,-1)}
    groups={}
    for name in ARMS:
        arm=name.split("-")[0]
        pp=plan(a39_folder,name)
        assert pp[:360]==c
        g=source_groups(f[360:],pp[360:],r["results"][arm]["audit"])
        assert assemble(c,f[360:],g)==pp
        groups[name]=g
    return c,f,cr,fr,target,want,phases,groups

def main(a27,a37_folder,a39_folder):
    import run_engine001_s5_wv_full_native as native
    import run_engine001_s5_originals_native_transfer as transfer
    c,f,cr,fr,target,want,phases,groups=intake(a27,a37_folder,a39_folder)
    tail=f[360:]; by_id={s["strokeId"]:s for s in tail}
    geo=transfer.layout(414,483)
    assert np.array_equal(transfer.projected(target,geo)[0],want)
    out=Path(os.environ["RUNNER_TEMP"])/"s5-a40"
    out.mkdir(exist_ok=False);native.OUT=out
    def save(label,pp):
        path=out/(label+"-plan.json.gz")
        with gzip.open(path,"wt",encoding="utf8") as file:json.dump(pp,file,separators=(",",":"))
        return a29.sha(path)
    def stats(pp):
        return dict(strokes=len(pp),vertices=sum(len(s["points"]) for s in pp),logical_length=a37.total(pp))
    results={}
    report=dict(schema="ENGINE001_S5_A40_V1",sha=os.environ["GITHUB_SHA"],run=os.environ["GITHUB_RUN_ID"],
                baseline_a39=HASHES,baseline_a37=a39.HASHES,baseline_a27=a29.EXPECTED,
                smooth=False,exact_CHALK="NOT_RUN",live_E4="NOT_RUN",E5="NOT_RUN",user_visual_review="PENDING",results=results)
    def checkpoint():native.binding.write_json(out/"a40-results.json",report)
    with native.binding.native.p4b7.native_egret_session(Path.cwd()) as driver:
        driver.set_script_timeout(480)
        assert not native.render(driver,"blank",[])[:,:,3].any()
        line=[native.stroke(native.segment(200,100,12,0),4,0,0)]
        ref=native.render(driver,"reference-original",line)
        js=native.full_fixture();a=js.index("function renderComplexHoldoutColorProbe(");b=js.index("const board = makeTemporalBoard(",a)
        guard=js[a:b];anchor=" ||\n          stroke.points.length > 128";assert guard.count(anchor)==1
        driver.execute_script(js[:a]+guard.replace(anchor,"")+js[b:])
        assert np.array_equal(ref,native.render(driver,"reference-expanded",line))
        assert np.array_equal(cr,native.render(driver,"baseline-contour",c))
        assert np.array_equal(fr,native.render(driver,"baseline-full",f))
        save("baseline-contour",c);save("baseline-full",f)
        # Replay every reference phase to prove identical native geometry in current run.
        for w in range(10,1,-1):
            baseline=c+[s for s in tail if s["width"]>=w]
            assert np.array_equal(phases[w],native.render(driver,f"baseline-w{w:02}",baseline))
        grid=Image.new("RGB",(450*3,760*2),"white");draw=ImageDraw.Draw(grid)
        def panel(i,label,im):
            x=i%3*450;y=i//3*760
            picture=Image.new("RGBA",(450,720),"white")
            picture.alpha_composite(Image.fromarray(im[:,465:915],"RGBA"))
            grid.paste(picture.convert("RGB"),(x,y+40));draw.text((x+5,y+5),label,fill="black")
        panel(0,"A38 frozen baseline",fr)
        for index,name in enumerate(ARMS,1):
            g=groups[name];initial=assemble(c,tail,g)
            # Native replay equality includes rejected A39 candidate, not only baseline.
            assert np.array_equal(png(a39_folder,name),native.render(driver,name+"-input",initial))
            save(name+"-input",initial)
            history=[];results[name]=dict(initial=stats(initial),history=history)
            accepted=False
            for attempt in range(MAX_REPAIRS+1):
                tests=[]
                # Final first; only if final passes, verify the intermediate widths.
                for w in (1,*range(10,1,-1)):
                    pp=assemble(c,tail,g,w)
                    label=f"{name}-r{attempt:02}-w{w:02}"
                    sha=save(label,pp)
                    image=native.render(driver,label,pp)
                    q,bad=a39.quality(image,phases[w],want)
                    tests.append(dict(width=w,quality=q,plan=stats(pp),plan_sha256=sha,
                                      png_sha256=a29.sha(out/(label+".png"))))
                    if w==1:full_image=image
                    if not q["pass"]:break
                row=dict(attempt=attempt,tests=tests);history.append(row)
                if all(t["quality"]["pass"] for t in tests) and len(tests)==10:
                    accepted=True;checkpoint();break
                if attempt==MAX_REPAIRS:break
                ids,reason=repair_ids(tail,g,bad,w,attempt)
                row.update(restored=ids,restored_widths={str(k):sum(by_id[i]["width"]==k for i in ids) for k in range(1,11)},reason=reason)
                if not ids:break
                for sid in ids:g[sid]=[by_id[sid]]
                checkpoint()
                print(name,attempt,w,q,len(ids),reason,flush=True)
            if not accepted:
                g={s["strokeId"]:[s] for s in tail};full_image=fr
            pp=assemble(c,tail,g)
            assert pp[:360]==c and len({s["strokeId"] for s in pp})==len(pp)
            assert all(a37.long(s) for s in pp)
            q,_=a39.quality(full_image,fr,want);assert q["pass"]
            final=stats(pp)
            final.update(fill=stats(pp[360:]),baseline=stats(f),baseline_fill=stats(tail),quality=q,
                         fallback=None if accepted else "original_full",plan_sha256=save(name+"-full",pp),
                         full_score=transfer.score(name+"-full",full_image,target,geo,out)[0])
            Image.fromarray(full_image).save(out/(name+"-full.png"))
            final["png_sha256"]=a29.sha(out/(name+"-full.png"))
            results[name]["final"]=final
            panel(index,f"{name}: {len(pp)} strokes",full_image)
            grid.save(out/"comparison.png");checkpoint()
            print(name,"FINAL",final,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--contracts",action="store_true")
    for n in ("a27","a37","a39"):p.add_argument("--"+n,type=Path)
    args=p.parse_args()
    if args.contracts:contracts()
    else:
        if not all((args.a27,args.a37,args.a39)):p.error("a27, a37, a39 required")
        main(args.a27,args.a37,args.a39)
