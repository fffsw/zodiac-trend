#!/usr/bin/env python3
"""Portable 333 review / 334 display verifier. Run: python observations/2026334-verify.py
Standard library and local files only. Internal arithmetic/bytes are NOT official-source,
date, pre-draw, target mapping, actual odds, forecast, profits or real-device certification.
"""
from pathlib import Path
from collections import Counter,defaultdict
from math import comb
from datetime import date
from html import escape
import csv,hashlib,json,os,re,shutil,subprocess,sys,tempfile
O=Path(__file__).resolve().parent;P=O.parent;F=O/'2026334-frozen';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda n:json.loads((O/n).read_text(encoding='utf8'));checks=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 checks.append(m)
def verify(path,base):
 seen=set()
 for line in path.read_text(encoding='utf8').splitlines():
  h,n=line.split('  ',1);p=(base/n).resolve();assert re.fullmatch(r'[0-9a-f]{64}',h) and p.is_relative_to(P.resolve()) and p.is_file() and n not in seen and H(p)==h,(path.name,n);seen.add(n)
 return len(seen)
old=('2026313.sha256','2026313-original-style.sha256','2026313-reanalysis-v2.sha256','2026314.sha256','2026315.sha256','2026315-rollback-to-314.sha256','2026315-restored-layout.sha256','2026315-entry-fix.sha256','2026315-initial-layout-no-footer.sha256','2026316.sha256','2026317.sha256','2026318.sha256','2026320.sha256','2026321.sha256','2026321-index-repair.sha256','2026323.sha256','2026325.sha256','2026326.sha256','2026326-rev1.sha256','2026327.sha256','2026328.sha256','2026328-correction.sha256','2026328-deep-inputs.sha256','2026328-deep.sha256','2026329.sha256','2026330.sha256','2026331.sha256','2026331-rev1.sha256','2026332.sha256','2026333.sha256')
ck(all(verify(O/x,O)>0 for x in old) and verify(O/'2026331-rev1-frozen.sha256',O/'2026331-rev1-frozen')>=15 and verify(O/'2026332-frozen.sha256',O/'2026332-frozen')>=25 and verify(O/'2026333-frozen.sha256',O/'2026333-frozen')>=30 and verify(O/'2026334.sha256',O)>=50 and verify(O/'2026334-frozen.sha256',F)>=30,'30 earlier public manifests plus prior and new frozen manifests')
ck(H(P/'zodiac_trend.html')==H(O/'2026334-page.html') and H(O/'README.md')==H(O/'2026334-readme-snapshot.md') and H(F/'333-homepage.html')==H(F/'333-public-page.html')==H(O/'2026333-page.html') and H(F/'333-public-readme-snapshot.md')==H(O/'2026333-readme-snapshot.md'),'current page/readme match snapshots; prior 333 page/readme preserved')
with tempfile.TemporaryDirectory(prefix='334-prior-333-') as td:
 t=Path(td)/'site';shutil.copytree(P,t,ignore=shutil.ignore_patterns('.git','__pycache__'));shutil.copyfile(O/'2026333-page.html',t/'zodiac_trend.html');shutil.copyfile(O/'2026333-readme-snapshot.md',t/'observations/README.md');q=subprocess.run([sys.executable,str(t/'observations/2026333-verify.py')],cwd=t,capture_output=True,text=True,timeout=300);assert q.returncode==0 and 'OFFLINE 332 REVIEW / 333 DISJOINT DISPLAY VERIFICATION PASS' in q.stdout,q.stdout+q.stderr
ck(True,'previous 333 and earlier nested verifiers replay in isolated old-current-view copies')
a=(O/'2026333-source-data.csv').read_bytes().splitlines(keepends=True);b=(O/'2026334-source-data.csv').read_bytes().splitlines(keepends=True);ck(len(a)==1064 and len(b)==1065 and a[0]==b[0] and b[2:]==a[1:] and all(x.endswith(b'\r\n') for x in b) and H(F/'history-through-332.csv')==H(O/'2026333-source-data.csv'),'only 333 user row added; 1063 older rows byte-identical')
with (O/'2026334-source-data.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda x:int(x['period']))
by={int(r['period']):r for r in rows};r=by[2026333];Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');sign=lambda n:Z[(7-n)%12];nums=lambda v:[int(v[f'n{i}']) for i in range(1,7)];zs=lambda v:[v[f'z{i}'] for i in range(1,7)];s6=lambda v:set(zs(v));u=J('2026334-user-333.json');ck(len(rows)==len(by)==1064 and max(by)==2026333 and nums(r)==u['normal_numbers']==[8,15,19,33,37,6] and zs(r)==u['normal_zodiacs']==['豬','龍','鼠','狗','馬','牛'] and int(r['special'])==u['seventh_number']==43 and r['special_zodiac']==u['seventh_zodiac']=='鼠' and u['user_six_seventh_explicitly_confirmed'] and not r['date'] and [sign(n) for n in nums(r)]==zs(r),'confirmed 333 first six/seventh, date unknown, no 334 outcome')
a=J('2026333-manual-decisions.json');b=J('2026334-manual-decisions.json');v=b['decisions']['2026334'];ck(len(a['decisions'])==22 and len(b['decisions'])==23 and all(b['decisions'][k]==x for k,x in a['decisions'].items()) and v['target']==2026334 and v['slot_mode']=='disjoint6' and v['top_zodiac']=='馬' and v['pair_zodiac']==['龍','羊'] and v['triple_zodiac']==['鷄','虎','蛇'] and v['universe_zodiac']==['馬','龍','羊','鷄','虎','蛇'] and v['reserves_zodiac']==[] and all(str(x) not in b['decisions'] for x in (2026319,2026322,2026324,2026335)) and J('2026334-structure-continuity.json')['prior_choice']=='fully_disjoint','22 older decisions intact, 334 disjoint6, previous user structural choice continued')
pat=r'const MANUAL_SITE_DECISIONS_V50=(\{[^\n]+\});';dp=r'const DATA=(\{[^\n]+\}), ZN=DATA.order, ALL=DATA.rows;';parse=lambda s,p:json.loads(re.search(p,s).group(1));oldpage=(O/'2026333-page.html').read_text();page=(O/'2026334-page.html').read_text();m0=parse(oldpage,pat);m1=parse(page,pat);d0=parse(oldpage,dp);d1=parse(page,dp)
def norm(s):return re.sub(pat,'MANUAL',re.sub(dp,'DATA',re.sub(r'新澳门 2026\d{3}–2026\d{3}','新澳门 RANGE',s)))
ck(len(m1)==len(m0)+1 and all(m1[k]==x for k,x in m0.items()) and m1['2026333']=={'U':[6,4,7,9,2,5],'top':6,'pair':[4,7],'triple':[9,2,5],'mode':'disjoint6','top_overlap_mode':'coverage'} and d1['rows'][:-1]==d0['rows'][1:] and d1['rows'][-1]==[2026333,'--/--',[8,15,19,33,37,6],[11,4,0,10,6,1],43,0] and d1['n2z']==d0['n2z'] and d1['order']==d0['order'] and norm(page)==norm(oldpage),'rolling source/payload only change; visual template and JS unchanged')
with tempfile.TemporaryDirectory(prefix='334-repro-') as td:
 t=Path(td);(t/'data').mkdir();(t/'www').mkdir();shutil.copyfile(O/'2026334-source-data.csv',t/'data/macau_mark_six_full.csv');shutil.copyfile(O/'2026334-manual-decisions.json',t/'data/manual_site_decisions.json');env={**os.environ,'POOL_VERSION':'v5.0'};g=lambda:subprocess.run([sys.executable,str(O/'2026334-generator.py')],cwd=t,env=env,capture_output=True,text=True,timeout=90);q=g();assert q.returncode==0,q.stdout+q.stderr;assert H(t/'zodiac_trend.html')==H(t/'www/zodiac_trend.html')==H(P/'zodiac_trend.html')
 for name,mut in [('duplicate identity',lambda x:x.__setitem__('top_zodiac','龍')),('nonempty reserve',lambda x:x.__setitem__('reserves_zodiac',['牛'])),('incomplete pair',lambda x:x.__setitem__('pair_zodiac',['龍'])),('invalid universe',lambda x:x.__setitem__('universe_zodiac',['馬','龍','羊','鷄','虎','牛'])),('wrong target',lambda x:x.__setitem__('target',2026333)),('unknown mode',lambda x:x.__setitem__('slot_mode','bad'))]:
  doc=json.loads(json.dumps(b));mut(doc['decisions']['2026334']);(t/'data/manual_site_decisions.json').write_text(json.dumps(doc,ensure_ascii=False));sent=b'RETAIN PRIOR OUTPUT\n';(t/'zodiac_trend.html').write_bytes(sent);(t/'www/zodiac_trend.html').write_bytes(sent);q=g();assert q.returncode!=0 and (t/'zodiac_trend.html').read_bytes()==(t/'www/zodiac_trend.html').read_bytes()==sent,name
ck(True,'reproduced both staged pages and malformed decisions fail closed')
rev=J('2026334-retrospective.json');records=rev['historical_outcomes'];previous=J('2026333-retrospective.json');recon=rev['unpublished_reconstructions'];ck(len(records)==40 and records[:-1]==previous['historical_outcomes'] and [x['period'] for x in records]==[i for i in range(2026291,2026334) if i not in (2026319,2026322,2026324)] and recon==previous['unpublished_reconstructions'] and [x['period'] for x in recon]==[2026319,2026322,2026324],'40 retained records, 3 separately marked after-outcome reconstructions')
with (O/'2026334-retrospective-history.csv').open(encoding='utf8',newline='') as f:tab=list(csv.DictReader(f))
with (O/'2026334-reconstructions.csv').open(encoding='utf8',newline='') as f:rtab=list(csv.DictReader(f))
assert len(tab)==40 and len(rtab)==3
for x,t in list(zip(records,tab))+list(zip(recon,rtab)):
 row=by[x['period']];got=s6(row);role=x['roles'];dis=x.get('slot_mode')=='disjoint6';needs=[[role['top']],role['pair'],role['triple']] if dis else [[role['top']],[role['A'],role['B']],[role['A'],role['C'],role['D']]];assert x['normal_numbers']==nums(row) and x['normal_zodiacs']==zs(row) and x['special_number']==int(row['special']) and x['special_zodiac']==row['special_zodiac'] and int(t['period'])==x['period']
 for sl,need,key in zip(x['slots'],needs,('single','pair','triple')):
  have=[z for z in need if z in got];missing=[z for z in need if z not in got];assert sl['required']==need and sl['present']==have and sl['missing']==missing and sl['complete']==(not missing) and sl['present_count']==len(have) and t[key+'_present'].split()==have and t[key+'_missing'].split()==missing and t[key+'_hits']==f'{len(have)}/{len(need)}'
 assert x['complete_columns']==sum(set(need)<=got for need in needs)==int(t['complete_columns']) and (x['shared_missing'] is None if dis else x['shared_missing']==(role['A'] not in got))
 if x['universe_zodiacs'] is None:assert x['reserve_hits'] is None and x['outside_universe_hits'] is None
 else:assert set(x['reserve_hits'])==(set(x['universe_zodiacs'])-set().union(*map(set,needs)))&got and set(x['outside_universe_hits'])==got-set(x['universe_zodiacs'])
known=[x for x in records if x['universe_zodiacs'] is not None];last=records[-1];ck([sum(x['complete_columns']==i for x in records) for i in range(4)]==[17,18,4,1] and [sum(x['slots'][i]['complete'] for x in records) for i in range(3)]==[15,10,4] and sum(x.get('shared_missing') is True for x in records)==18 and last['slot_mode']=='disjoint6' and last['roles']=={'top':'馬','pair':['狗','蛇'],'triple':['龍','兔','豬']} and last['shared_missing'] is None and [sl['missing'] for sl in last['slots']]==[[],['蛇'],['兔']] and [sl['present_count'] for sl in last['slots']]==[1,1,2] and last['complete_columns']==1 and len(known)==32 and sum(bool(x['reserve_hits']) for x in known)==14 and sum(bool(x['outside_universe_hits']) for x in known)==32 and len(records)-len(known)==8,'333 is one complete column, different missing identities; history and universe classification')
plans=J('2026333-design.json')['candidates'];counter=rev['candidate_counterfactuals'];assert len(plans)==len(counter)==21
for p,c in zip(plans,counter):
 need=[{p['single']},set(p['pair']),set(p['triple'])];got=s6(r);assert c['id']==p['id'] and c['actual_333_release']==(p['id']=='JJ01') and c['complete_columns']==sum(x<=got for x in need) and all(sl['present_count']==len(x&got) and set(sl['missing'])==x-got for sl,x in zip(c['slots'],need))
ck(Counter(x['complete_columns'] for x in counter)=={0:3,1:15,2:3} and {x['id'] for x in counter if x['complete_columns']==2}=={'JJ02','JJ18','JJ19'},'333 actual JJ01 vs 21 related after-result alternatives')
study=J('2026334-six-sign-study.json');assert study['current_pending']['previous_six']==study['current_pending']['previous_seven']==['鼠','牛','龍','馬','狗','豬'] and not study['current_pending']['target_result_queried_or_used'] and not study['current_pending']['included_in_followup_denominators'] and study['groups']['previous_six_6_seven_6']=={'n':133,'six_to_six_counts_0_to_6':[2,9,45,47,27,3,0],'seven_to_seven_counts_0_to_6':[0,3,33,54,36,6,1]}
with (O/'2026334-six-sign-pairs.csv').open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
def adjacent(a,b):
 p,q=int(a['period']),int(b['period'])
 if p//1000==q//1000:return q==p+1
 if q//1000==p//1000+1 and q%1000==1:
  try:return (date.fromisoformat(b['date'])-date.fromisoformat(a['date'])).days==1
  except ValueError:return False
 return False
era=lambda p:3 if p<=2024040 else 4 if p<=2025028 else 5 if p<=2026047 else 6
assert len(pairs)==839 and (pairs[-1]['previous'],pairs[-1]['next'])==('2026332','2026333')
for x in pairs:
 a0=by[int(x['previous'])];b0=by[int(x['next'])];a6=s6(a0);b6=s6(b0);a7=a6|{a0['special_zodiac']};b7=b6|{b0['special_zodiac']};assert adjacent(a0,b0) and era(int(x['previous']))==era(int(x['next'])) and int(x['prev6_distinct'])==len(a6) and int(x['prev7_distinct'])==len(a7) and int(x['repeat6_count'])==len(a6&b6) and int(x['repeat7_count'])==len(a7&b7)
for n,k in ((5,5),(5,6),(6,6),(6,7)):
 xs=[x for x in pairs if int(x['prev6_distinct'])==n and int(x['prev7_distinct'])==k];v=study['groups'][f'previous_six_{n}_seven_{k}'];assert v['n']==len(xs) and v['six_to_six_counts_0_to_'+str(n)]==[sum(int(x['repeat6_count'])==i for x in xs) for i in range(n+1)] and v['seven_to_seven_counts_0_to_'+str(k)]==[sum(int(x['repeat7_count'])==i for x in xs) for i in range(k+1)]
ck(True,'839 adjacent historical pairs and four subgroups recounted; 333→334 excluded')
design=J('2026334-design.json');audit=J('2026334-candidate-audit.json');br=J('2026334-brute.json');cor=J('2026334-design-count-correction.json');assert design['choice']==audit['choice']=='KK01' and len(design['candidates'])==len(audit['candidates'])==18 and not design['target_334_result_queried_or_used'] and design['structure_continuity_sha256']==H(O/'2026334-structure-continuity.json') and cor['initial_sha256']==H(O/'2026334-design-initial.json') and cor['corrected_sha256']==H(O/'2026334-design.json')
bit=lambda z:1<<Z.index(z);mask=lambda signs:sum(bit(z) for z in set(signs));pb=mask(s6(r));dp0={(0,0):1}
for number in range(1,50):
 bitnum=bit(sign(number));nxt=defaultdict(int,dp0)
 for (k,m),count in dp0.items():
  if k<6:nxt[k+1,m|bitnum]+=count
 dp0=nxt
ways={m:v0 for (k,m),v0 in dp0.items() if k==6};assert sum(ways.values())==comb(49,6)==13983816==br['denominator']
for source,x in zip(design['candidates'],audit['candidates']):
 assert all(source[k]==x[k] for k in source);s=mask([source['single']]);p=mask(source['pair']);t=mask(source['triple']);dist=[0]*4;co=[[0]*4 for _ in range(7)];counts=Counter();sub=[Counter() for _ in range(7)]
 for m,w in ways.items():
  sl=[m&s==s,m&p==p,m&t==t];n=sum(sl);k=(m&pb).bit_count();dist[n]+=w;co[k][n]+=w
  for key,v0 in zip(('single','pair','triple','pair_and_triple'),(*sl,sl[1] and sl[2])):counts[key]+=w*v0;sub[k][key]+=w*v0
 assert dist==x['uniform_model']['distribution'] and all(counts[k]==x['uniform_model'][k] for k in counts) and all(co[k]==x['conditional_repeat'][k]['distribution'] and all(sub[k][n]==x['conditional_repeat'][k][n] for n in ('single','pair','triple','pair_and_triple')) for k in range(7))
 for window in (35,40,45,60,100,250):
  hist=[0]*4
  for row in rows[-window:]:
   got=s6(row);hist[int(source['single'] in got)+int(set(source['pair'])<=got)+int(set(source['triple'])<=got)]+=1
  assert hist==x['posthoc_fixed_windows'][str(window)]['complete_0_1_2_3']
 got=s6(r);assert x['posthoc_333']['complete_columns']==sum(ns<=got for ns in ({source['single']},set(source['pair']),set(source['triple'])))
 if source['id'] in br['cases']:
  v0=br['cases'][source['id']];assert v0['overall']['distribution']==dist and all(v0['overall'][k]==counts[k] for k in counts) and all(v0['conditional'][k]['distribution']==co[k] for k in range(7))
lookup={x['id']:x for x in audit['candidates']};sel=lookup['KK01'];old=lookup['KK00'];kk02=lookup['KK02'];kk06=lookup['KK06'];assert (sel['single'],sel['pair'],sel['triple'],sel['reserves'])==('馬',['龍','羊'],['鷄','虎','蛇'],[]) and set(sel['previous_333_six_overlap'])=={'馬','龍'} and old['uniform_model']['distribution']==sel['uniform_model']['distribution']==[5280128,7584632,1113936,5120] and [x['repeat_count'] for x in sel['conditional_repeat'] if x['distribution'][3]]==[2] and sel['posthoc_333']['complete_columns']==1 and [x['missing'] for x in sel['posthoc_333']['slots']]==[[],['羊'],['鷄','虎','蛇']] and all(lookup[k]['posthoc_333']['complete_columns']==2 for k in ('KK10','KK11','KK15'))
assert [sel['posthoc_fixed_windows'][str(k)]['complete_0_1_2_3'][0] for k in (35,40,45)]==[12,13,16] and [old['posthoc_fixed_windows'][str(k)]['complete_0_1_2_3'][0] for k in (35,40,45)]==[11,12,15] and [kk02['posthoc_fixed_windows'][str(k)]['complete_0_1_2_3'][0] for k in (35,40,45)]==[9,10,13] and [kk06['posthoc_fixed_windows'][str(k)]['complete_0_1_2_3'][0] for k in (35,40,45)]==[9,10,12] and len(br['cases'])==9
mins=sel['slot_minimum'];rf=lambda row,need:any(sum(n%3==i for n in nums(row))<need[i] for i in range(3));assert mins['pair']['road_0_1_2']==[2,0,0] and mins['triple']['road_0_1_2']==[0,1,2] and mins['all']=={'road_0_1_2':[2,2,2],'odd_even':[3,3]} and sum(rf(x,mins['pair']['road_0_1_2']) for x in rows[-45:])==19 and sum(rf(x,mins['triple']['road_0_1_2']) for x in rows[-45:])==20 and sum(rf(x,mins['pair']['road_0_1_2']) and rf(x,mins['triple']['road_0_1_2']) for x in rows[-45:])==4
ck(True,'18 related designs independently recounted via code-level DP, nine direct-enumerator artifacts, adverse hindsight and road concentration disclosed')
report=(O/'2026334-analysis.md').read_text();index=(O/'2026334-index.html').read_text();readme=(O/'README.md').read_text();assert all(x in report for x in ('333实际盘不是零栏','第七不进入正码栏目结算','19期因0路','20期因1／2路','其中4期','37.7588%／54.2386%／7.9659%／0.0366%','KK02为9／10／13','KK06为9／10／12','17／18／4／1','133对','2／9／45／47／27／3／0','不能保证')) and all(x in index for x in ('334人工栏位','333实际盘：1个完整栏','17／18／4／1','官方来源与日期未认证','19、20期','不同身份缺失仍可断多栏')) and '2026334-index.html' in readme and '2026333-index.html' in readme
for x in records+recon:
 def cell(v0):return f"{''.join(v0['required'])} {v0['present_count']}/{v0['needed_count']}（中{''.join(v0['present']) or '—'}；缺{''.join(v0['missing']) or '—'}）"
 row='<tr data-period="'+str(x['period'])+'"><td>'+str(x['period']%1000)+'</td>'+''.join('<td>'+escape(cell(v0))+'</td>' for v0 in x['slots'])+'<td>'+str(x['complete_columns'])+'</td></tr>';assert index.count(row)==1
for name,txt in [('analysis',report),('index',index)]:
 links=re.findall(r'href="([^"]+)"',txt) if name=='index' else re.findall(r'\]\(([^)]+)\)',txt)
 for l in links:
  if not l.startswith(('http://','https://','#','mailto:')):assert (O/l).is_file(),(name,l)
for n in ('2026334-review-qc.json','2026334-candidate-qc.json','2026334-report-qc.json','2026334-local-static-qc.json','2026334-local-browser-qc.json','2026334-local-mobile-qc.json','2026334-local-index-qc.json'):assert J(n)['status']=='PASS',n
ck(True,'report/index caveats, 43 table rows, links, old release preservation and local QA')
print('OFFLINE 333 REVIEW / 334 DISJOINT DISPLAY VERIFICATION PASS: '+str(len(checks))+' checks — internal bytes and arithmetic only; NOT official draw, pre-draw, actual odds, forecast, profit or real WeChat safety')
