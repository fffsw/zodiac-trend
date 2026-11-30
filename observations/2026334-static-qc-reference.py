#!/usr/bin/env python3
"""Independent staged-page, backward-compatibility and fail-closed static verification."""
from pathlib import Path
from html.parser import HTMLParser
import csv,hashlib,json,os,re,shutil,subprocess,sys,tempfile
R=Path('/home/user');A=R/'archive/task307_333_review_334';B=A/'before';Q=A/'analysis';S=A/'stage';D=Path('/tmp/task307_334_deploy');O=D/'observations';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();checks=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 checks.append(m)
pat=r'const MANUAL_SITE_DECISIONS_V50=(\{[^\n]+\});';dp=r'const DATA=(\{[^\n]+\}), ZN=DATA.order, ALL=DATA.rows;';old=(B/'333-homepage.html').read_text();new=(S/'zodiac_trend.html').read_text();parse=lambda s,p:json.loads(re.search(p,s).group(1));m0=parse(old,pat);m1=parse(new,pat);d0=parse(old,dp);d1=parse(new,dp);receipt=J(Q/'manual_stage_receipt.json')
ck(H(S/'zodiac_trend.html')==H(S/'www/zodiac_trend.html')==receipt['staged_page_sha256'] and H(D/'zodiac_trend.html')==H(R/'zodiac_trend.html')==H(R/'www/zodiac_trend.html')==H(B/'333-homepage.html'),'staged page copies match, current public clone/main baseline untouched')
ck(d1['rows'][:-1]==d0['rows'][1:] and d1['n2z']==d0['n2z'] and d1['order']==d0['order'] and len(d1['rows'])==250 and d1['rows'][-1]==[2026333,'--/--',[8,15,19,33,37,6],[11,4,0,10,6,1],43,0],'only confirmed 333 added to rolling chart; date unknown, seventh separate')
expect={'U':[6,4,7,9,2,5],'top':6,'pair':[4,7],'triple':[9,2,5],'mode':'disjoint6','top_overlap_mode':'coverage'};ck(m1['2026333']==expect and len(m0)==22 and len(m1)==23 and all(m1[k]==v for k,v in m0.items()) and all(k not in m1 for k in ('2026318','2026321','2026323','2026334')),'334 exact explicit slots; 22 prior payloads unchanged; reconstruction/future remain absent')
def norm(s):
 s=re.sub(r'新澳门 2026\d{3}–2026\d{3}','新澳门 RANGE',s);s=re.sub(dp,'DATA PLACEHOLDER',s);s=re.sub(pat,'MANUAL PLACEHOLDER',s);return s
ck(norm(old)==norm(new),'entire style, DOM, controls and JS unchanged except rolling data and added manual payload')
o=J(B/'manual-decisions-through-333.json');c=J(S/'data/manual_site_decisions.json');v=c['decisions']['2026334'];ck(len(c['decisions'])==23 and all(c['decisions'][k]==x for k,x in o['decisions'].items()) and v['universe_zodiac']==['馬','龍','羊','鷄','虎','蛇'] and [v['top_zodiac'],v['pair_zodiac'],v['triple_zodiac'],v['reserves_zodiac']]==['馬',['龍','羊'],['鷄','虎','蛇'],[]] and v['slot_mode']=='disjoint6' and H(S/'data/manual_site_decisions.json')==receipt['decisions_sha256'],'prior 22 decisions unchanged; target 334 fully disjoint, no reserve')
ck(H(S/'scripts/gen_trend.py')==H(R/'scripts/gen_trend.py')==H(B/'page-generator.py') and H(S/'data/macau_mark_six_full.csv')==receipt['history_sha256'] and H(R/'data/macau_mark_six_full.csv')==H(B/'history-through-332.csv') and H(R/'www/index.html')==H(D/'index.html')==H(B/'root-entry.html'),'unchanged generator/entry; main history still baseline')
class Page(HTMLParser):
 def __init__(self):super().__init__();self.foot=0;self.assets=[];self.scripts=0
 def handle_starttag(self,t,a):
  v=dict(a);self.foot+=t=='footer';self.scripts+=t=='script'
  if t in ('script','link','img','iframe','object','embed','audio','video','source') and any(v.get(k) for k in ('href','src','data','srcset')):self.assets.append((t,v))
p=Page();p.feed(new);ck(p.foot==0 and p.scripts==1 and not p.assets and all(x not in new for x in ('fetch(','XMLHttpRequest','footSrc')),'self-contained offline homepage without external assets or automatic network')
subprocess.run(['sha256sum','--quiet','-c',str(A/'before.sha256')],cwd=B,check=True);ck(len(list(B.iterdir()))==40,'40 frozen files intact')
for n in ('review_independent_qc.json','candidate_independent_qc.json','report_qc.json'):ck(J(Q/n)['status']=='PASS','independent '+n)
with tempfile.TemporaryDirectory(prefix='task307-repro-') as td:
 t=Path(td);(t/'data').mkdir();(t/'www').mkdir();shutil.copyfile(S/'data/macau_mark_six_full.csv',t/'data/macau_mark_six_full.csv');shutil.copyfile(S/'data/manual_site_decisions.json',t/'data/manual_site_decisions.json');env={**os.environ,'POOL_VERSION':'v5.0'};g=lambda:subprocess.run([sys.executable,str(S/'scripts/gen_trend.py')],cwd=t,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 run=g();ck(run.returncode==0 and (t/'zodiac_trend.html').read_bytes()==(S/'zodiac_trend.html').read_bytes()==(t/'www/zodiac_trend.html').read_bytes(),'clean generation reproduces staged page bytes')
 src=(t/'data/macau_mark_six_full.csv').read_bytes();head,rest=src.split(b'\n',1);fixture='2026334,,01,02,03,04,05,06,红,红,蓝,蓝,绿,绿,馬,蛇,龍,兔,虎,牛,07,红,鼠\r\n'.encode();(t/'data/macau_mark_six_full.csv').write_bytes(head+b'\n'+fixture+rest);run=g();f=(t/'zodiac_trend.html').read_text();ck(run.returncode==0 and parse(f,dp)['rows'][-1][0]==2026334 and '2026334' not in parse(f,pat),'explicitly synthetic 334 data does not create future target 335 decision')
 (t/'data/macau_mark_six_full.csv').write_bytes(src);good=J(S/'data/manual_site_decisions.json');sent=b'ORIGINAL PAGE MUST REMAIN FOR INVALID DECISION\n';cases=[
 ('single overlaps pair',lambda d:d['decisions']['2026334'].__setitem__('top_zodiac','龍')),
 ('pair overlaps triple',lambda d:d['decisions']['2026334'].__setitem__('pair_zodiac',['龍','鷄'])),
 ('pair too short',lambda d:d['decisions']['2026334'].__setitem__('pair_zodiac',['龍'])),
 ('triple too long',lambda d:d['decisions']['2026334'].__setitem__('triple_zodiac',['鷄','虎','蛇','牛'])),
 ('universe duplicate',lambda d:d['decisions']['2026334'].__setitem__('universe_zodiac',['馬','龍','羊','鷄','虎','虎'])),
 ('universe wrong identity',lambda d:d['decisions']['2026334'].__setitem__('universe_zodiac',['馬','龍','羊','鷄','虎','牛'])),
 ('unknown zodiac',lambda d:d['decisions']['2026334'].__setitem__('top_zodiac','不明')),
 ('invalid index',lambda d:d['decisions']['2026334'].__setitem__('top_zodiac',12)),
 ('boolean identity',lambda d:d['decisions']['2026334'].__setitem__('top_zodiac',True)),
 ('nonempty reserve',lambda d:d['decisions']['2026334'].__setitem__('reserves_zodiac',['牛'])),
 ('wrong overlap mode',lambda d:d['decisions']['2026334'].__setitem__('top_overlap_mode','concentrated')),
 ('unknown slot mode',lambda d:d['decisions']['2026334'].__setitem__('slot_mode','unknown')),
 ('target/key mismatch',lambda d:d['decisions']['2026334'].__setitem__('target',2026333)),
 ('earlier target collides',lambda d:d['decisions']['2026333'].__setitem__('target',2026334)),
 ('missing slot mode cannot silently create shared slots',lambda d:d['decisions']['2026334'].pop('slot_mode'))]
 for label,mutate in cases:
  x=json.loads(json.dumps(good));mutate(x);(t/'data/manual_site_decisions.json').write_text(json.dumps(x,ensure_ascii=False));(t/'zodiac_trend.html').write_bytes(sent);(t/'www/zodiac_trend.html').write_bytes(sent);run=g();ck(run.returncode!=0 and (t/'zodiac_trend.html').read_bytes()==(t/'www/zodiac_trend.html').read_bytes()==sent,'invalid disjoint target fails before overwrite: '+label)
base=['2026313.sha256','2026313-original-style.sha256','2026313-reanalysis-v2.sha256','2026314.sha256','2026315.sha256','2026315-rollback-to-314.sha256','2026315-restored-layout.sha256','2026315-entry-fix.sha256','2026315-initial-layout-no-footer.sha256','2026316.sha256','2026317.sha256','2026318.sha256','2026320.sha256','2026321.sha256','2026321-index-repair.sha256','2026323.sha256','2026325.sha256','2026326.sha256','2026326-rev1.sha256','2026327.sha256','2026328.sha256','2026328-correction.sha256','2026328-deep-inputs.sha256','2026328-deep.sha256','2026329.sha256','2026330.sha256','2026331.sha256','2026331-rev1.sha256','2026332.sha256','2026333.sha256']
for n in base:subprocess.run(['sha256sum','--quiet','-c',n],cwd=O,check=True)
for n in ('2026331-rev1','2026332','2026333'):subprocess.run(['sha256sum','--quiet','-c','../'+n+'-frozen.sha256'],cwd=O/(n+'-frozen'),check=True)
ck(len(base)==30,'30 prior main and three prior frozen public manifests intact')
ck(not J(Q/'candidate_design.json')['target_334_result_queried_or_used'],'no target 334 outcome queried or used, no timing claim');ck(subprocess.check_output(['git','status','--porcelain','-uall'],cwd=R/'deploy',text=True)==(B/'old-dirty-deploy-status.txt').read_text(),'old dirty deploy checkout untouched')
out={'status':'PASS','checks':checks,'checks_count':len(checks),'page_sha256':H(S/'zodiac_trend.html'),'history_sha256':H(S/'data/macau_mark_six_full.csv'),'decisions_sha256':H(S/'data/manual_site_decisions.json'),'generator_sha256':H(S/'scripts/gen_trend.py'),'prior_main_manifests':30,'prior_frozen_manifests':3,'scope':'Static consistency, historical manifests and explicitly synthetic future data; not official source, target time, real odds or actual WeChat safety.'};p=Q/'local_static_qc.json';assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('status','checks_count','page_sha256','prior_main_manifests','prior_frozen_manifests')},ensure_ascii=False,indent=2))
