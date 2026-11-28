#!/usr/bin/env python3
"""Portable 332 review / 333 disjoint display verifier (standard library, no network).
Run from an extracted site root: python observations/2026333-verify.py
It checks internal bytes and arithmetic only, not official results, source/date, pre-draw
status, real odds, predictions, profits or actual iOS/WeChat safety.
"""
from pathlib import Path
from collections import Counter,defaultdict
from math import comb
from html import escape
from datetime import date
import csv,hashlib,json,os,re,shutil,subprocess,sys,tempfile
O=Path(__file__).resolve().parent;P=O.parent;F=O/'2026333-frozen';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda n:json.loads((O/n).read_text(encoding='utf8'));checks=[]
def ck(x,s):
 if not x:raise AssertionError(s)
 checks.append(s)
def verify(path,base):
 seen=set()
 for line in path.read_text(encoding='utf8').splitlines():
  h,n=line.split('  ',1);p=(base/n).resolve();assert re.fullmatch(r'[0-9a-f]{64}',h) and p.is_relative_to(P.resolve()) and p.is_file() and n not in seen and H(p)==h,(path.name,n);seen.add(n)
 return len(seen)
old=('2026313.sha256','2026313-original-style.sha256','2026313-reanalysis-v2.sha256','2026314.sha256','2026315.sha256','2026315-rollback-to-314.sha256','2026315-restored-layout.sha256','2026315-entry-fix.sha256','2026315-initial-layout-no-footer.sha256','2026316.sha256','2026317.sha256','2026318.sha256','2026320.sha256','2026321.sha256','2026321-index-repair.sha256','2026323.sha256','2026325.sha256','2026326.sha256','2026326-rev1.sha256','2026327.sha256','2026328.sha256','2026328-correction.sha256','2026328-deep-inputs.sha256','2026328-deep.sha256','2026329.sha256','2026330.sha256','2026331.sha256','2026331-rev1.sha256','2026332.sha256')
assert all(verify(O/x,O)>0 for x in old) and verify(O/'2026331-rev1-frozen.sha256',O/'2026331-rev1-frozen')>=15 and verify(O/'2026332-frozen.sha256',O/'2026332-frozen')>=25 and verify(O/'2026333.sha256',O)>=50 and verify(O/'2026333-frozen.sha256',F)>=30
ck(True,'27 earlier, two revision, two 332 and two 333/frozen public manifests')
assert H(P/'zodiac_trend.html')==H(O/'2026333-page.html') and H(O/'README.md')==H(O/'2026333-readme-snapshot.md') and H(F/'332-homepage.html')==H(F/'332-public-page.html')==H(O/'2026332-page.html') and H(F/'332-public-readme.md')==H(O/'2026332-readme-snapshot.md')
ck(True,'current page/readme match new snapshots; previous 332 page/readme preserved')
with tempfile.TemporaryDirectory(prefix='333-prior-332-') as td:
 t=Path(td)/'site';shutil.copytree(P,t,ignore=shutil.ignore_patterns('.git','__pycache__'));shutil.copyfile(O/'2026332-page.html',t/'zodiac_trend.html');shutil.copyfile(O/'2026332-readme-snapshot.md',t/'observations/README.md');q=subprocess.run([sys.executable,str(t/'observations/2026332-verify.py')],cwd=t,capture_output=True,text=True,timeout=300);assert q.returncode==0 and 'OFFLINE 331 REVIEW / 332 DISPLAY VERIFICATION PASS' in q.stdout,q.stdout+q.stderr
ck(True,'prior 332 and earlier nested verifiers replay in isolated old-current-view copies')
a=(O/'2026332-source-data.csv').read_bytes().splitlines(keepends=True);b=(O/'2026333-source-data.csv').read_bytes().splitlines(keepends=True);assert len(a)==1063 and len(b)==1064 and a[0]==b[0] and b[2:]==a[1:] and all(x.endswith(b'\r\n') for x in b) and H(F/'history-through-331.csv')==H(O/'2026332-source-data.csv')
with (O/'2026333-source-data.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda r:int(r['period']))
by={int(r['period']):r for r in rows};r=by[2026332];Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');sign=lambda n:Z[(7-n)%12];s6=lambda v:{v[f'z{i}'] for i in range(1,7)};nums=lambda v:[int(v[f'n{i}']) for i in range(1,7)];u=J('2026333-user-332.json');assert len(rows)==len(by)==1063 and max(by)==2026332 and nums(r)==[22,7,16,9,35,42] and [r[f'z{i}'] for i in range(1,7)]==['鷄','鼠','兔','狗','猴','牛'] and not r['date'] and int(r['special'])==13 and r['special_zodiac']=='馬' and u['six_plus_one_partition_visible_in_user_image'] and u['normal_numbers']==nums(r) and u['seventh_number']==13 and u['visible_screenshot_zodiac_glyphs'][0]=='雞' and u['input_screenshot_sha256']=='1230e6c1de8390e5a260be957967e3c56b7c347e47d3b1e0d939b2f3521d1a7c' and [sign(n) for n in nums(r)]==[r[f'z{i}'] for i in range(1,7)]
ck(True,'one user-image 332 row added; first six / + seventh visibly transcribed, date unknown; original image not published and no 333 result is in source')
a=J('2026332-manual-decisions.json');b=J('2026333-manual-decisions.json');v=b['decisions']['2026333'];assert len(a['decisions'])==21 and len(b['decisions'])==22 and all(b['decisions'][k]==v0 for k,v0 in a['decisions'].items()) and v['target']==2026333 and v['slot_mode']=='disjoint6' and v['top_zodiac']=='馬' and v['pair_zodiac']==['狗','蛇'] and v['triple_zodiac']==['龍','兔','豬'] and v['universe_zodiac']==['馬','狗','蛇','龍','兔','豬'] and v['reserves_zodiac']==[] and all(str(x) not in b['decisions'] for x in (2026319,2026322,2026324,2026334)) and J('2026333-user-structure.json')['selected_option_id']=='fully_disjoint'
pat=r'const MANUAL_SITE_DECISIONS_V50=(\{[^\n]+\});';dp=r'const DATA=(\{[^\n]+\}), ZN=DATA.order, ALL=DATA.rows;';parse=lambda s,p:json.loads(re.search(p,s).group(1));oldpage=(O/'2026332-page.html').read_text();page=(O/'2026333-page.html').read_text();m0=parse(oldpage,pat);m1=parse(page,pat);d0=parse(oldpage,dp);d1=parse(page,dp);assert len(m1)==len(m0)+1 and all(m1[k]==x for k,x in m0.items()) and m1['2026332']=={'U':[6,10,5,4,3,11],'top':6,'pair':[10,5],'triple':[4,3,11],'mode':'disjoint6','top_overlap_mode':'coverage'} and d1['rows'][:-1]==d0['rows'][1:] and d1['rows'][-1]==[2026332,'--/--',[22,7,16,9,35,42],[9,0,3,10,8,1],13,6] and d1['n2z']==d0['n2z'] and d1['order']==d0['order']
norm=lambda s:re.sub(r'新澳门 2026\d{3}–2026\d{3}',r'新澳门 <RANGE>',s[:s.index('<script')]);assert norm(oldpage)==norm(page)
with tempfile.TemporaryDirectory(prefix='333-repro-') as td:
 t=Path(td);(t/'data').mkdir();(t/'www').mkdir();shutil.copyfile(O/'2026333-source-data.csv',t/'data/macau_mark_six_full.csv');shutil.copyfile(O/'2026333-manual-decisions.json',t/'data/manual_site_decisions.json');env={**os.environ,'POOL_VERSION':'v5.0'};g=lambda:subprocess.run([sys.executable,str(O/'2026333-generator.py')],cwd=t,env=env,capture_output=True,text=True,timeout=90);q=g();assert q.returncode==0,q.stdout+q.stderr;assert H(t/'zodiac_trend.html')==H(t/'www/zodiac_trend.html')==H(P/'zodiac_trend.html')
 for name,mut in [('duplicate identity',lambda x:x.__setitem__('top_zodiac','狗')),('nonempty reserve',lambda x:x.__setitem__('reserves_zodiac',['牛'])),('incomplete pair',lambda x:x.__setitem__('pair_zodiac',['狗'])),('invalid universe',lambda x:x.__setitem__('universe_zodiac',['馬','狗','蛇','龍','兔','牛'])),('wrong target',lambda x:x.__setitem__('target',2026332)),('unknown mode',lambda x:x.__setitem__('slot_mode','bad'))]:
  doc=json.loads(json.dumps(b));mut(doc['decisions']['2026333']);(t/'data/manual_site_decisions.json').write_text(json.dumps(doc,ensure_ascii=False));sent=b'RETAIN PRIOR OUTPUT\n';(t/'zodiac_trend.html').write_bytes(sent);(t/'www/zodiac_trend.html').write_bytes(sent);q=g();assert q.returncode!=0 and (t/'zodiac_trend.html').read_bytes()==(t/'www/zodiac_trend.html').read_bytes()==sent,name
ck(True,'21 earlier decisions preserved, six disjoint 333 identities, generator reproducible, malformed new records fail closed and visual template unchanged')
rev=J('2026333-retrospective.json');records=rev['historical_outcomes'];previous=J('2026332-retrospective.json');assert len(records)==39 and records[:-1]==previous['historical_outcomes'] and [x['period'] for x in records]==[i for i in range(2026291,2026333) if i not in (2026319,2026322,2026324)] and rev['unpublished_reconstructions']==previous['unpublished_reconstructions'] and [x['period'] for x in rev['unpublished_reconstructions']]==[2026319,2026322,2026324]
with (O/'2026333-retrospective-history.csv').open(encoding='utf8',newline='') as f:tab=list(csv.DictReader(f))
assert len(tab)==39
for x,t in zip(records,tab):
 row=by[x['period']];got=s6(row);role=x['roles'];need=[[role['top']],[role['A'],role['B']],[role['A'],role['C'],role['D']]];assert x['normal_numbers']==nums(row) and x['normal_zodiacs']==[row[f'z{i}'] for i in range(1,7)] and x['special_number']==int(row['special']) and x['special_zodiac']==row['special_zodiac'] and int(t['period'])==x['period']
 for sl,ns0,key in zip(x['slots'],need,('single','pair','triple')):
  have=[z for z in ns0 if z in got];missing=[z for z in ns0 if z not in got];assert sl['required']==ns0 and sl['present']==have and sl['missing']==missing and sl['complete']==(not missing) and sl['present_count']==len(have) and t[key+'_present'].split()==have and t[key+'_missing'].split()==missing and t[key+'_hits']==f'{len(have)}/{len(ns0)}'
 assert x['complete_columns']==sum(set(ns0)<=got for ns0 in need)==int(t['complete_columns']) and x['shared_missing']==(role['A'] not in got)
 if x['universe_zodiacs'] is None:assert x['reserve_hits'] is None and x['outside_universe_hits'] is None
 else:assert set(x['reserve_hits'])==(set(x['universe_zodiacs'])-set(role.values()))&got and set(x['outside_universe_hits'])==got-set(x['universe_zodiacs'])
known=[x for x in records if x['universe_zodiacs'] is not None];cla=J('2026333-classification-clarification.json');assert [sum(x['complete_columns']==i for x in records) for i in range(4)]==[17,17,4,1] and [sum(x['slots'][i]['complete'] for x in records) for i in range(3)]==[14,10,4] and sum(x['shared_missing'] for x in records)==18 and [sl['missing'] for sl in records[-1]['slots']]==[['馬'],['虎'],['虎','羊']] and records[-1]['complete_columns']==0 and len(known)==31 and sum(bool(x['reserve_hits']) for x in known)==cla['known_universe_periods_with_unallocated_inside_universe_in_six']==14 and sum(bool(x['outside_universe_hits']) for x in known)==cla['known_universe_periods_with_outside_universe_in_six']==31 and len(records)-len(known)==8
ck(True,'39 retained displays/117 columns settled; 3 reconstructions separate; 332 actual zero complete; reserve-inside versus outside-Universe counts clarified')
plans=J('2026332-design.json')['candidates'];counter=rev['candidate_counterfactuals'];assert len(plans)==len(counter)==16
for source,c in zip(plans,counter):
 needs=[{source['single']},set(source['pair']),set(source['triple'])];got=s6(r);assert c['id']==source['id'] and c['actual_332_release']==(source['id']=='HH01') and c['complete_columns']==sum(ns0<=got for ns0 in needs) and all(sl['present_count']==len(ns0&got) and set(sl['missing'])==ns0-got for sl,ns0 in zip(c['slots'],needs))
assert Counter(x['complete_columns'] for x in counter)=={0:12,1:4} and next(x for x in counter if x['id']=='HH00')['slots'][1]['complete'] and next(x for x in counter if x['id']=='HH01')['complete_columns']==0
ck(True,'332 actual HH01 and 16 hindsight alternatives distinguished; previous GG01 is only a counterfactual')
study=J('2026333-six-sign-study.json');assert study['current_pending']['previous_six']==['鼠','牛','兔','猴','鷄','狗'] and not study['current_pending']['target_result_queried_or_used'] and not study['current_pending']['included_in_followup_denominators'] and study['groups']['previous_six_6_seven_7']=={'n':131,'six_to_six_counts_0_to_6':[2,12,51,47,16,3,0],'seven_to_seven_counts_0_to_7':[0,7,13,54,41,13,3,0]}
with (O/'2026333-six-sign-pairs.csv').open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
assert len(pairs)==838 and pairs[-1]['previous']=='2026331' and pairs[-1]['next']=='2026332'
def adjacent(a,b):
 p,q=int(a['period']),int(b['period'])
 if p//1000==q//1000:return q==p+1
 if q//1000==p//1000+1 and q%1000==1:
  try:return (date.fromisoformat(b['date'])-date.fromisoformat(a['date'])).days==1
  except ValueError:return False
 return False
era=lambda p:3 if p<=2024040 else 4 if p<=2025028 else 5 if p<=2026047 else 6
for x in pairs:
 r0=by[int(x['previous'])];r1=by[int(x['next'])];a6=s6(r0);b6=s6(r1);a7=a6|{r0['special_zodiac']};b7=b6|{r1['special_zodiac']};assert adjacent(r0,r1) and era(int(x['previous']))==era(int(x['next'])) and int(x['prev6_distinct'])==len(a6) and int(x['prev7_distinct'])==len(a7) and int(x['repeat6_count'])==len(a6&b6) and int(x['repeat7_count'])==len(a7&b7)
for n,k in ((5,5),(5,6),(6,6),(6,7)):
 xs=[x for x in pairs if int(x['prev6_distinct'])==n and int(x['prev7_distinct'])==k];v=study['groups'][f'previous_six_{n}_seven_{k}'];assert v['n']==len(xs) and v['six_to_six_counts_0_to_'+str(n)]==[sum(int(x['repeat6_count'])==i for x in xs) for i in range(n+1)] and v['seven_to_seven_counts_0_to_'+str(k)]==[sum(int(x['repeat7_count'])==i for x in xs) for i in range(k+1)]
ck(True,'838 consecutive historical pairs and four subgroups recounted; 332→333 excluded')
design=J('2026333-design.json');audit=J('2026333-candidate-audit.json');br=J('2026333-brute.json');assert design['choice']==audit['choice']=='JJ01' and len(design['candidates'])==len(audit['candidates'])==21 and not design['target_333_result_queried_or_used'] and design['user_structure_choice_sha256']==H(O/'2026333-user-structure.json');bit=lambda z:1<<Z.index(z);maskof=lambda zs:sum(bit(z) for z in set(zs));pb=maskof(s6(r));dp0={(0,0):1}
for number in range(1,50):
 b0=bit(sign(number));nxt=defaultdict(int,dp0)
 for (k,m),v0 in dp0.items():
  if k<6:nxt[k+1,m|b0]+=v0
 dp0=nxt
ways={m:v0 for (k,m),v0 in dp0.items() if k==6};assert sum(ways.values())==comb(49,6)==13983816==br['denominator']
for source,x in zip(design['candidates'],audit['candidates']):
 assert all(source[k]==x[k] for k in source);s=maskof([source['single']]);p=maskof(source['pair']);t=maskof(source['triple']);dist=[0]*4;co=[[0]*4 for k in range(7)];counts=Counter();sub=[Counter() for k in range(7)]
 for m,w in ways.items():
  sl=[m&s==s,m&p==p,m&t==t];n=sum(sl);k=(m&pb).bit_count();dist[n]+=w;co[k][n]+=w
  for key,v0 in zip(('single','pair','triple','pair_and_triple'),(*sl,sl[1] and sl[2])):counts[key]+=w*v0;sub[k][key]+=w*v0
 assert dist==x['uniform_model']['distribution'] and all(counts[k]==x['uniform_model'][k] for k in counts) and all(co[k]==x['conditional_repeat'][k]['distribution'] and all(sub[k][n]==x['conditional_repeat'][k][n] for n in ('single','pair','triple','pair_and_triple')) for k in range(7))
 for window in (35,40,45,60,100,250):
  hist=[0]*4
  for row in rows[-window:]:
   got=s6(row);hist[int(source['single'] in got)+int(set(source['pair'])<=got)+int(set(source['triple'])<=got)]+=1
  assert hist==x['posthoc_fixed_windows'][str(window)]['complete_0_1_2_3']
 got=s6(r);assert x['posthoc_332']['complete_columns']==sum(ns0<=got for ns0 in ({source['single']},set(source['pair']),set(source['triple'])))
 if source['id'] in br['cases']:
  d=br['cases'][source['id']];assert d['overall']['distribution']==dist and all(d['overall'][k]==counts[k] for k in counts) and all(d['conditional'][k]['distribution']==co[k] for k in range(7))
sel=audit['selected'];old=audit['baseline'];jj03=next(x for x in audit['candidates'] if x['id']=='JJ03');assert (sel['single'],sel['pair'],sel['triple'],sel['reserves'])==('馬',['狗','蛇'],['龍','兔','豬'],[]) and set(sel['previous_332_six_overlap'])=={'狗','兔'} and sel['previous_332_formal_overlap']==['馬'] and old['uniform_model']['distribution']==[5392128,7401592,1144016,46080] and sel['uniform_model']['distribution']==[5280128,7584632,1113936,5120] and [c['repeat_count'] for c in sel['conditional_repeat'] if c['distribution'][3]]==[2] and sel['posthoc_332']['complete_columns']==0
assert [sel['posthoc_fixed_windows'][str(k)]['complete_0_1_2_3'][0] for k in (35,40,45)]==[11,12,15] and [old['posthoc_fixed_windows'][str(k)]['complete_0_1_2_3'][0] for k in (35,40,45)]==[10,12,15] and [jj03['posthoc_fixed_windows'][str(k)]['complete_0_1_2_3'][0] for k in (35,40,45)]==[9,11,15] and jj03['posthoc_332']['complete_columns']==1 and jj03['conditional_repeat'][0]['zero_percent']<sel['conditional_repeat'][0]['zero_percent'] and len(br['cases'])==7
ck(True,'21 related structures independently recounted via individual-number DP and seven direct-enumerator artifacts; conditional and unfavorable hindsight disclosed')
report=(O/'2026333-analysis.md').read_text();index=(O/'2026333-index.html').read_text();readme=(O/'README.md').read_text();assert all(x in report for x in ('22鷄、07鼠、16兔、09狗、35猴、42牛','第七为**13馬**','330、329的球次仍按顺序推定','二虎牛1/2缺虎','三虎鷄羊1/3缺虎羊','六个正式生肖互不重叠，不设替补','**狗、蛇**','**龍、兔、豬**','37.7588%','0.0366%','79.5069%','JJ03为**9／11／15**次','不是盲测','14期前六出现全集内未分配正式栏位的生肖','31期前六出现全集外生肖','本地核验ZIP与部分本地分析目录在当前工作区快照缺失')) and all(x in index for x in ('单馬、二狗蛇、三龍兔豬','39份','第七13馬','截图不认证官方来源和日期','不能保证命中')) and '2026333-index.html' in readme and '2026332-index.html' in readme and '截图原文件未公开' in readme
for x in records+rev['unpublished_reconstructions']:
 def cell(v0):return f"{''.join(v0['required'])} {v0['present_count']}/{v0['needed_count']}（中{''.join(v0['present']) or '—'}；缺{''.join(v0['missing']) or '—'}）"
 html='<tr><td>'+str(x['period']%1000)+'</td>'+''.join('<td>'+escape(cell(v0))+'</td>' for v0 in x['slots'])+'<td>'+str(x['complete_columns'])+'</td></tr>';assert index.count(html)==1
for name,txt in [('analysis',report),('index',index)]:
 links=re.findall(r'href="([^"]+)"',txt) if name=='index' else re.findall(r'\]\(([^)]+)\)',txt)
 for l in links:
  if not l.startswith(('http://','https://','#','mailto:')):assert (O/l).is_file(),(name,l)
for n in ('2026333-review-qc.json','2026333-candidate-qc.json','2026333-report-qc.json','2026333-local-static-qc.json','2026333-local-browser-qc.json','2026333-local-mobile-qc.json','2026333-local-index-qc.json'):assert J(n)['status']=='PASS',n
ck(True,'report/index caveats, 42 table rows, links, clarified universe classification and local QA agree')
print('OFFLINE 332 REVIEW / 333 DISJOINT DISPLAY VERIFICATION PASS: '+str(len(checks))+' checks — internal bytes and arithmetic only; original screenshot not public; NOT official draw, pre-draw, actual odds, forecast, profit or real WeChat safety')
