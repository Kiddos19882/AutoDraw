"""A27-INDEPENDENT-01-STRONG native replay, frozen before run.
Scope: offline only, no optimization, no production/executor modifications.
Baseline: A27 Joined artifact 15069251714 from CI45704720111, native RGBA.
Candidate: exact independent Strong plan; 631 contour + 1051 fill, 29111 vertices.
Require blank alpha0, small reference unchanged after fixture guard expansion,
exact archived full and contour baseline RGBA, mode normal, accepted counters,
and unchanged candidate bytes. No visual equivalence assumption: report actual
RGBA, alpha loss/gain, RGB and target-nearest correctness. Game CHALK NOT_RUN.
"""
import argparse,gzip,hashlib,json,os,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
SHA='11aefae34985a82390dc3a9e0435d8833fc823f72f99d604c99dae3b7c2cbf93'
BASE='f33791afe82dee25d88c8fc0aef521b27c550861'
PLAN='08fd735c86bb8403fe797f8bdbcceab344e6a2635bd4b4bed391211480be6bb8'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 with gzip.open(p,'rt',encoding='utf8') as f:return json.load(f)
def validate(paths,n,v):
 assert len(paths)==n and sum(len(s['points']) for s in paths)==v
 assert len({s['strokeId'] for s in paths})==n
 assert all(1<=s['width']<=10 and len(s['points'])>=2 and all(0<=p['x']<460 and 0<=p['y']<240 for p in s['points']) for s in paths)
def white(a):
 return np.rint(a[:,:,:3].astype(float)*(a[:,:,3:4]/255.)+255*(1-a[:,:,3:4]/255.)).astype(np.uint8)
def diff(a,b):
 return dict(rgba_changed_pixels=int(np.any(a!=b,axis=2).sum()),alpha_lost24=int(((a[:,:,3]>24)&(b[:,:,3]<=24)).sum()),alpha_gained24=int(((a[:,:,3]<=24)&(b[:,:,3]>24)).sum()),rgb_mae=float(np.abs(white(a).astype(float)-white(b).astype(float)).mean()))
def main():
 p=argparse.ArgumentParser();p.add_argument('--a27',type=Path,required=True);p.add_argument('--strong',type=Path,required=True);args=p.parse_args()
 assert sha(args.strong)==SHA
 plan=load(args.strong);validate(plan,1682,29111)
 src=args.a27;report=json.loads((src/'a27-results.json').read_text('utf8'))
 assert str(report['run'])=='45704720111' and report['sha']==BASE and report['case']=='illustration' and report['contour']=='joined'
 assert sha(src/'stage3-small-plan.json.gz')==PLAN
 full=load(src/'stage3-small-plan.json.gz');contour=load(src/'stage1-contour-plan.json.gz')
 validate(full,3270,72128);validate(contour,1164,66416);assert full[:1164]==contour
 out=Path(os.environ['RUNNER_TEMP'])/'s5-independent-strong';out.mkdir(exist_ok=True)
 from run_engine001_s5_wv_full_native import full_fixture,render,stroke,segment
 import run_engine001_s5_wv_full_native as native
 native.OUT=out
 shutil.copyfile(args.strong,out/'strong-plan.json.gz')
 for f in ('stage1-contour.png','stage3-small.png','projected-target.png'):
  shutil.copyfile(src/f,out/('archived-'+f))
 archived=np.asarray(Image.open(src/'stage3-small.png').convert('RGBA'))
 archivedc=np.asarray(Image.open(src/'stage1-contour.png').convert('RGBA'))
 with native.binding.native.p4b7.native_egret_session(Path.cwd()) as driver:
  driver.set_script_timeout(480)
  assert not render(driver,'blank',[])[:,:,3].any()
  line=[stroke(segment(200,100,12,0),4,0,0)]
  control=render(driver,'reference-original',line)
  js=full_fixture();a=js.index('function renderComplexHoldoutColorProbe(');b=js.index('const board = makeTemporalBoard(',a)
  part=js[a:b];anchor=' ||\n          stroke.points.length > 128';assert part.count(anchor)==1
  driver.execute_script(js[:a]+part.replace(anchor,'')+js[b:])
  assert np.array_equal(control,render(driver,'reference-expanded',line))
  oldc=render(driver,'a27-contour',contour);old=render(driver,'a27-full',full)
  assert np.array_equal(oldc,archivedc) and np.array_equal(old,archived), 'A27 native control drift'
  newc=render(driver,'strong-contour',plan[:631]);new=render(driver,'strong-full',plan)
 data=dict(experiment='A27-INDEPENDENT-01-STRONG',run=os.environ['GITHUB_RUN_ID'],sha=os.environ['GITHUB_SHA'],strong_plan_sha256=SHA,baseline_run='45704720111',baseline_rgba_exact=True,blank_pass=True,small_reference_exact=True,contour_diff=diff(oldc,newc),full_diff=diff(old,new),full_crop_diff=diff(old[:,465:915],new[:,465:915]),exact_CHALK='NOT_RUN',human_visual_review='PENDING',strong_strokes=1682,strong_vertices=29111)
 target=np.asarray(Image.open(src/'projected-target.png').convert('RGB'))
 if target.shape==(720,450,3):
  colors=np.unique(target.reshape(-1,3),axis=0).astype(float)
  def score(a):
   c=a[:,465:915];rgb=white(c);delta=rgb.astype(float)
   nearest=colors[np.stack([np.square(delta-x).sum(axis=2) for x in colors],axis=-1).argmin(axis=-1)]
   fg=np.any(target!=255,axis=2)
   return fg&(c[:,:,3]>24)&np.all(nearest==target,axis=2),float(np.abs(delta-target.astype(float)).mean()),int((fg&(c[:,:,3]<=24)).sum())
  a,mae,ga=score(old);b,mb,gb=score(new)
  data['target']={'baseline_correct':int(a.sum()),'strong_correct':int(b.sum()),'lost_correct':int((a&~b).sum()),'gained_correct':int((~a&b).sum()),'baseline_mae':mae,'strong_mae':mb,'baseline_gap_alpha24':ga,'strong_gap_alpha24':gb}
 sheet=Image.new('RGB',(1800,760),'white');draw=ImageDraw.Draw(sheet)
 for i,(lab,im) in enumerate([('A27 contour',oldc),('Strong contour',newc),('A27 final',old),('Strong final',new)]):
  sheet.paste(Image.fromarray(white(im[:,465:915])),(450*i,40));draw.text((450*i+10,10),lab,fill='black')
  Image.fromarray(white(im[:,465:915])).save(out/(lab.replace(' ','-')+'.png'))
 sheet.save(out/'comparison.png')
 (out/'report.json').write_text(json.dumps(data,indent=2),encoding='utf8')
 print(json.dumps(data),flush=True)
if __name__=='__main__':main()
