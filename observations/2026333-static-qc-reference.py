#!/usr/bin/env python3
"""Validate staged 333 page, 332 screenshot input, old decisions and malformed new-mode fail-closed behavior."""
from pathlib import Path
from html.parser import HTMLParser
import csv,hashlib,json,os,re,shutil,subprocess,sys,tempfile
R=Path('/home/user');A=R/'archive/task306_332_review_333';B=A/'before';I=A/'input';Q=A/'analysis';S=A/'stage';D=Path('/tmp/task306_333_deploy');J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();checks=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 checks.append(m)
pat=r'const MANUAL_SITE_DECISIONS_V50=(\{[^\n]+\});';dp=r'const DATA=(\{[^\n]+\}), ZN=DATA.order, ALL=DATA.rows;';before=(B/'332-homepage.html').read_text();after=(S/'zodiac_trend.html').read_text();parse=lambda s,p:json.loads(re.search(p,s).group(1));m0=parse(before,pat);m1=parse(after,pat);d0=parse(before,dp);d1=parse(after,dp)
ck(H(S/'zodiac_trend.html')==H(S/'www/zodiac_trend.html')==J(Q/'manual_stage_target_binding.json')['page_sha256_unchanged'] and H(D/'zodiac_trend.html')==H(B/'332-homepage.html')==H(R/'zodiac_trend.html')==H(R/'www/zodiac_trend.html'),'staged page copies identical; prior clone and main page unchanged')
ck(d1['rows'][:-1]==d0['rows'][1:] and d1['n2z']==d0['n2z'] and d1['order']==d0['order'] and len(d1['rows'])==250 and d1['rows'][-1]==[2026332,'--/--',[22,7,16,9,35,42],[9,0,3,10,8,1],13,6] and H(R/'data/macau_mark_six_full.csv')==H(B/'history-through-331.csv'),'only 332 user screenshot row added to rolling chart; prior rolling data and mapping unchanged')
expect={'U':[6,10,5,4,3,11],'top':6,'pair':[10,5],'triple':[4,3,11],'mode':'disjoint6','top_overlap_mode':'coverage'};ck(m1['2026332']==expect and len(m1)==len(m0)+1 and all(m1[k]==v for k,v in m0.items()) and all(k not in m1 for k in ('2026318','2026321','2026323','2026333')),'one explicit target-333 decision added; 21 prior payloads preserved; reconstructed and future absent')
norm=lambda s:re.sub(r'新澳门 2026\d{3}–2026\d{3}',r'新澳门 <RANGE>',s[:s.index('<script')]);ck(norm(before)==norm(after),'full pre-script HTML and CSS/layout unchanged except rolling chart range')
old=J(B/'manual-decisions-through-332.json');cur=J(S/'data/manual_site_decisions.json');v=cur['decisions']['2026333'];ck(len(old['decisions'])==21 and len(cur['decisions'])==22 and all(cur['decisions'][k]==x for k,x in old['decisions'].items()) and v['universe_zodiac']==['馬','狗','蛇','龍','兔','豬'] and [v['top_zodiac'],v['pair_zodiac'],v['triple_zodiac'],v['reserves_zodiac']]==['馬',['狗','蛇'],['龍','兔','豬'],[]] and v['slot_mode']=='disjoint6' and H(S/'data/manual_site_decisions.json')==J(Q/'manual_stage_target_binding.json')['manual_decisions_sha256_unchanged'] and H(R/'data/manual_site_decisions.json')==H(B/'manual-decisions-through-332.json'),'21 older decisions unchanged; staged 333 explicitly six distinct formal slots with no reserve')
ck(H(S/'scripts/gen_trend.py')==J(Q/'manual_stage_target_binding.json')['corrected_generator_sha256'] and H(R/'scripts/gen_trend.py')==H(B/'page-generator.py') and H(R/'www/index.html')==H(D/'index.html')==H(B/'root-entry.html'),'staged generator extended; prior generator and entry unchanged')
class Page(HTMLParser):
 def __init__(self):super().__init__();self.foot=0;self.assets=[];self.scripts=0
 def handle_starttag(self,t,a):
  v=dict(a);self.foot+=t=='footer';self.scripts+=t=='script'
  if t in ('script','link','img','iframe','object','embed','audio','video','source') and any(v.get(k) for k in ('href','src','data','srcset')):self.assets.append((t,v))
p=Page();p.feed(after);ck(p.foot==0 and p.scripts==1 and not p.assets and all(x not in after for x in ('fetch(','XMLHttpRequest','footSrc')),'no footer, external assets or automatic network requests')
subprocess.run(['sha256sum','--quiet','-c',str(A/'before.sha256')],cwd=B,check=True);ck(len(list(B.iterdir()))==45,'45 frozen baseline inputs match')
for p in (Q/'review_independent_qc.json',Q/'candidate_independent_qc.json',Q/'report_qc.json'):ck(J(p)['status']=='PASS','independent '+p.name)
with tempfile.TemporaryDirectory(prefix='task306-repro-') as td:
 t=Path(td);(t/'data').mkdir();(t/'www').mkdir();shutil.copyfile(S/'data/macau_mark_six_full.csv',t/'data/macau_mark_six_full.csv');shutil.copyfile(S/'data/manual_site_decisions.json',t/'data/manual_site_decisions.json');env={**os.environ,'POOL_VERSION':'v5.0'};g=lambda:subprocess.run([sys.executable,str(S/'scripts/gen_trend.py')],cwd=t,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 run=g();ck(run.returncode==0 and (t/'zodiac_trend.html').read_bytes()==(S/'zodiac_trend.html').read_bytes()==(t/'www/zodiac_trend.html').read_bytes(),'clean staged generation reproduces page bytes')
 src=(t/'data/macau_mark_six_full.csv').read_bytes();head,rest=src.split(b'\n',1);fixture='2026333,,01,02,03,04,05,06,红,红,蓝,蓝,绿,绿,馬,蛇,龍,兔,虎,牛,07,红,鼠\r\n'.encode();(t/'data/macau_mark_six_full.csv').write_bytes(head+b'\n'+fixture+rest);run=g();f=(t/'zodiac_trend.html').read_text();ck(run.returncode==0 and parse(f,dp)['rows'][-1][0]==2026333 and '2026333' not in parse(f,pat),'explicitly synthetic 333 row cannot create a 334 decision')
 (t/'data/macau_mark_six_full.csv').write_bytes(src);good=J(S/'data/manual_site_decisions.json');sent=b'ORIGINAL FILE MUST REMAIN WHEN INVALID\n';
 cases=[
 ('single overlaps pair',lambda d:d['decisions']['2026333'].__setitem__('top_zodiac','狗')),
 ('pair overlaps triple',lambda d:d['decisions']['2026333'].__setitem__('pair_zodiac',['狗','龍'])),
 ('pair length too short',lambda d:d['decisions']['2026333'].__setitem__('pair_zodiac',['狗'])),
 ('triple length too long',lambda d:d['decisions']['2026333'].__setitem__('triple_zodiac',['龍','兔','豬','牛'])),
 ('universe duplicate',lambda d:d['decisions']['2026333'].__setitem__('universe_zodiac',['馬','狗','蛇','龍','兔','兔'])),
 ('universe not equal to six formal identities',lambda d:d['decisions']['2026333'].__setitem__('universe_zodiac',['馬','狗','蛇','龍','兔','牛'])),
 ('unknown zodiac',lambda d:d['decisions']['2026333'].__setitem__('top_zodiac','不明')),
 ('invalid numerical zodiac index',lambda d:d['decisions']['2026333'].__setitem__('top_zodiac',12)),
 ('boolean zodiac',lambda d:d['decisions']['2026333'].__setitem__('top_zodiac',True)),
 ('nonempty reserve',lambda d:d['decisions']['2026333'].__setitem__('reserves_zodiac',['牛'])),
 ('wrong overlap mode',lambda d:d['decisions']['2026333'].__setitem__('top_overlap_mode','concentrated')),
 ('unknown explicit slot mode',lambda d:d['decisions']['2026333'].__setitem__('slot_mode','unknown')),
 ('target and key mismatch',lambda d:d['decisions']['2026333'].__setitem__('target',2026332)),
 ('target collides with an earlier malformed record',lambda d:d['decisions']['2026332'].__setitem__('target',2026333)),
 ('missing slot_mode cannot silently create old roles',lambda d:d['decisions']['2026333'].pop('slot_mode')),
 ]
 for label,mutate in cases:
  x=json.loads(json.dumps(good));mutate(x);(t/'data/manual_site_decisions.json').write_text(json.dumps(x,ensure_ascii=False));(t/'zodiac_trend.html').write_bytes(sent);(t/'www/zodiac_trend.html').write_bytes(sent);run=g();ck(run.returncode!=0 and (t/'zodiac_trend.html').read_bytes()==(t/'www/zodiac_trend.html').read_bytes()==sent,'malformed disjoint6 rejects without overwriting page: '+label)
mans=['2026313.sha256','2026313-original-style.sha256','2026313-reanalysis-v2.sha256','2026314.sha256','2026315.sha256','2026315-rollback-to-314.sha256','2026315-restored-layout.sha256','2026315-entry-fix.sha256','2026315-initial-layout-no-footer.sha256','2026316.sha256','2026317.sha256','2026318.sha256','2026320.sha256','2026321.sha256','2026321-index-repair.sha256','2026323.sha256','2026325.sha256','2026326.sha256','2026326-rev1.sha256','2026327.sha256','2026328.sha256','2026328-correction.sha256','2026328-deep-inputs.sha256','2026328-deep.sha256','2026329.sha256','2026330.sha256','2026331.sha256','2026331-rev1.sha256','2026332.sha256']
for man in mans:subprocess.run(['sha256sum','--quiet','-c',man],cwd=D/'observations',check=True)
for n in ('2026331-rev1','2026332'):subprocess.run(['sha256sum','--quiet','-c','../'+n+'-frozen.sha256'],cwd=D/'observations'/(n+'-frozen'),check=True)
ck(True,'27 earlier, two 331 revision, and two 332 public manifests unchanged')
ck(not J(Q/'candidate_design.json')['target_333_result_queried_or_used'],'no 333 target outcome queried; no timing claim')
ck(subprocess.check_output(['git','status','--porcelain','-uall'],cwd=R/'deploy',text=True)==(B/'old-dirty-deploy-status.txt').read_text(),'old dirty deploy untouched')
out={'status':'PASS','checks':checks,'checks_count':len(checks),'page_sha256':H(S/'zodiac_trend.html'),'history_sha256':H(S/'data/macau_mark_six_full.csv'),'decisions_sha256':H(S/'data/manual_site_decisions.json'),'generator_sha256':H(S/'scripts/gen_trend.py'),'scope':'Static local consistency and strictly synthetic fixture, not official source, prediction, target time or real WeChat authentication.'};p=Q/'local_static_qc.json';assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('status','checks_count','page_sha256','generator_sha256')},ensure_ascii=False,indent=2))
