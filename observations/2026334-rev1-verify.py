#!/usr/bin/env python3
"""Offline 334 revision verifier: python observations/2026334-rev1-verify.py.
Internal identities, arithmetic and bytes only. NOT official results, source, draw date,
predraw timing, target mapping, actual odds, forecast, profits or real-device safety.
The nested historical view copies use TMPDIR; set it to a sufficiently large volume.
"""
from pathlib import Path
from collections import Counter,defaultdict
from math import comb
import csv,hashlib,json,os,re,shutil,subprocess,sys,tempfile
O=Path(__file__).resolve().parent;P=O.parent;F=O/'2026334-rev1-frozen';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda n:json.loads((O/n).read_text(encoding='utf8'));checks=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 checks.append(m)
def verify(path,base):
 seen=set()
 for line in path.read_text(encoding='utf8').splitlines():
  h,n=line.split('  ',1);p=(base/n).resolve();assert re.fullmatch(r'[0-9a-f]{64}',h) and p.is_relative_to(P.resolve()) and p.is_file() and n not in seen and H(p)==h,(path.name,n);seen.add(n)
 return len(seen)
ck(verify(O/'2026334-rev1.sha256',O)>=45 and verify(O/'2026334-rev1-frozen.sha256',F)>=35 and verify(O/'2026334.sha256',O)==89,'new and old public manifests and safe frozen originals')
ck(H(O/'2026334.sha256')==H(F/'334-initial-public-manifest.sha256') and H(O/'2026334-page.html')==H(F/'334-initial-homepage.html')==H(F/'334-initial-public-page.html') and H(O/'2026334-manual-decisions.json')==H(F/'manual-decisions-including-334-initial.json') and H(O/'2026334-source-data.csv')==H(F/'history-through-333.csv'),'original 334 page, decisions, data and manifest preserved byte-for-byte')
ck(H(P/'zodiac_trend.html')==H(O/'2026334-rev1-page.html') and H(O/'README.md')==H(O/'2026334-rev1-readme-snapshot.md') and H(O/'2026334-rev1-source-data.csv')==H(O/'2026334-source-data.csv'),'current revision page/readme match snapshots and source data unchanged')
with tempfile.TemporaryDirectory(prefix='334rev1-prior-334-') as td:
 t=Path(td)/'site';shutil.copytree(P,t,ignore=shutil.ignore_patterns('.git','__pycache__'));shutil.copyfile(O/'2026334-page.html',t/'zodiac_trend.html');shutil.copyfile(O/'2026334-readme-snapshot.md',t/'observations/README.md');q=subprocess.run([sys.executable,str(t/'observations/2026334-verify.py')],cwd=t,capture_output=True,text=True,timeout=600);assert q.returncode==0 and 'OFFLINE 333 REVIEW / 334 DISJOINT DISPLAY VERIFICATION PASS' in q.stdout,q.stdout+q.stderr
ck(True,'original 334 and nested earlier verifiers replay successfully in an isolated old-current view')
with (O/'2026334-rev1-source-data.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda r:int(r['period']))
by={int(r['period']):r for r in rows};Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');ns=lambda r:[int(r[f'n{i}']) for i in range(1,7)];zs=lambda r:{r[f'z{i}'] for i in range(1,7)};sign=lambda n:Z[(7-n)%12];current=by[2026333];ck(len(rows)==len(by)==1064 and max(by)==2026333 and ns(current)==[8,15,19,33,37,6] and [current[f'z{i}'] for i in range(1,7)]==['豬','龍','鼠','狗','馬','牛'] and current['special']=='43' and current['special_zodiac']=='鼠' and not current['date'] and [sign(n) for n in ns(current)]==[current[f'z{i}'] for i in range(1,7)],'333 user-confirmed first six plus separate seventh, no fabricated date or 334 result')
old=J('2026334-manual-decisions.json');new=J('2026334-rev1-manual-decisions.json');a=old['decisions']['2026334'];b=new['decisions']['2026334'];JJ=old['decisions']['2026333'];prev=old['decisions']['2026332'];ck(len(old['decisions'])==len(new['decisions'])==23 and all(new['decisions'][k]==v for k,v in old['decisions'].items() if k!='2026334') and (a['top_zodiac'],a['pair_zodiac'],a['triple_zodiac'])==('馬',['龍','羊'],['鷄','虎','蛇']) and (b['top_zodiac'],b['pair_zodiac'],b['triple_zodiac'],b['reserves_zodiac'],b['slot_mode'],b['revision'])==('馬',['狗','蛇'],['兔','鼠','牛'],[],'disjoint6','rev1') and all(str(k) not in new['decisions'] for k in (2026319,2026322,2026324,2026335)),'22 old decisions retained; revision is the six-disjoint marked choice; no 335 choice')
old332={prev['top_zodiac'],prev['a_zodiac'],prev['b_zodiac'],prev['c_zodiac'],prev['d_zodiac']};old333={JJ['top_zodiac'],*JJ['pair_zodiac'],*JJ['triple_zodiac']};initial={a['top_zodiac'],*a['pair_zodiac'],*a['triple_zodiac']};revised={b['top_zodiac'],*b['pair_zodiac'],*b['triple_zodiac']};actual=zs(current);actual332=zs(by[2026332]);ck(old332&old333=={'馬'} and initial&old333=={'馬','龍','蛇'} and revised&old333=={'馬','狗','蛇','兔'} and initial&actual=={'馬','龍'} and revised&actual=={'鼠','牛','馬','狗'} and actual332&actual=={'鼠','牛','狗'} and (actual332&actual)&old333=={'狗'} and (actual332&actual)-old333=={'鼠','牛'},'three repeat definitions and 333 missed normal-six identities')
oldslots=[{JJ['top_zodiac']},set(JJ['pair_zodiac']),set(JJ['triple_zodiac'])];newslots=[{b['top_zodiac']},set(b['pair_zodiac']),set(b['triple_zodiac'])];initslots=[{a['top_zodiac']},set(a['pair_zodiac']),set(a['triple_zodiac'])];ck(sum(len(x&y) for x,y in zip(oldslots,newslots))==4 and sum(len(x&y) for x,y in zip(oldslots,initslots))==1 and [x-actual for x in oldslots]==[set(),{'蛇'},{'兔'}] and sum(x<=actual for x in oldslots)==1,'same-column count and actual 333 original settlement, no seventh substitution')
pat=r'const MANUAL_SITE_DECISIONS_V50=(\{[^\n]+\});';dp=r'const DATA=(\{[^\n]+\}), ZN=DATA.order, ALL=DATA.rows;';parse=lambda txt,p:json.loads(re.search(p,txt).group(1));page=(P/'zodiac_trend.html').read_text();initialpage=(O/'2026334-page.html').read_text();m0=parse(initialpage,pat);m1=parse(page,pat);marker='<span id="current-revision-label"> · 334修订版</span>';tick="\n  const rt=document.getElementById('current-revision-label'); if(rt) rt.hidden=(pd!==2026334);";ck(parse(initialpage,dp)==parse(page,dp) and len(m0)==len(m1)==23 and all(m0[k]==m1[k] for k in m0 if k!='2026333') and m1['2026333']=={'U':[6,10,5,3,0,1],'top':6,'pair':[10,5],'triple':[3,0,1],'mode':'disjoint6','top_overlap_mode':'coverage'} and re.sub(pat,'MANUAL',page.replace(marker,'').replace(tick,''))==re.sub(pat,'MANUAL',initialpage) and page.count(marker)==page.count(tick)==1,'only payload and target-aware existing-label marker change; layout/buttons intact')
with tempfile.TemporaryDirectory(prefix='334rev1-regenerate-') as td:
 t=Path(td);(t/'data').mkdir();(t/'www').mkdir();shutil.copyfile(O/'2026334-rev1-source-data.csv',t/'data/macau_mark_six_full.csv');env={**os.environ,'POOL_VERSION':'v5.0'}
 def run():return subprocess.run([sys.executable,str(O/'2026334-rev1-generator.py')],cwd=t,env=env,capture_output=True,text=True,timeout=90)
 for source,expected in [('2026334-rev1-manual-decisions.json',O/'2026334-rev1-page.html'),('2026334-manual-decisions.json',O/'2026334-page.html')]:
  shutil.copyfile(O/source,t/'data/manual_site_decisions.json');q=run();assert q.returncode==0 and H(t/'zodiac_trend.html')==H(t/'www/zodiac_trend.html')==H(expected),q.stdout+q.stderr
 for key,value in [('top_zodiac','狗'),('reserves_zodiac',['牛']),('pair_zodiac',['狗']),('universe_zodiac',['馬','狗','蛇','兔','鼠','龍']),('target',2026333),('slot_mode','bad')]:
  doc=json.loads(json.dumps(new));doc['decisions']['2026334'][key]=value;(t/'data/manual_site_decisions.json').write_text(json.dumps(doc,ensure_ascii=False));sent=b'PRESERVE_PREVIOUS_BYTES\n';(t/'zodiac_trend.html').write_bytes(sent);(t/'www/zodiac_trend.html').write_bytes(sent);q=run();assert q.returncode!=0 and (t/'zodiac_trend.html').read_bytes()==(t/'www/zodiac_trend.html').read_bytes()==sent,key
ck(True,'new generator reproduces both versions; six malformed cases fail before page overwrite')
miss=J('2026334-rev1-missed-audit.json');oldrev=J('2026334-retrospective.json');oldrec={r['period']:r for r in oldrev['historical_outcomes']};assert len(miss['records'])==len(oldrec)==40 and [r['period'] for r in oldrev['unpublished_reconstructions']]==[2026319,2026322,2026324]
show=lambda r:set().union(*(set(s['required']) for s in r['slots']))
for x in miss['records']:
 p=x['period'];cur=zs(by[p]);prev6=zs(by[p-1]);source=oldrec[p];s=show(source);repeat=cur&prev6;last=oldrec.get(p-1);pr=show(last) if last else None;assert set(x['previous_normal_six'])==prev6 and set(x['actual_normal_six'])==cur and x['actual_normal_numbers']==ns(by[p]) and set(x['formal_shown'])==s and set(x['actual_repeat_previous_six'])==repeat and set(x['actual_repeat_selected'])==repeat&s and set(x['actual_repeat_not_selected'])==repeat-s and set(x['actual_unshown_identities'])==cur-s and set(x['shown_but_not_appearing'])==s-cur and x['complete_columns']==sum(set(v['required'])<=cur for v in source['slots']) and ((set(x['prior_formal_retained_in_current_formal'])==s&pr) if pr is not None else x['prior_formal_retained_in_current_formal'] is None),p
summary=miss['summary'];ck(summary['recorded_actual_repeat_identity_total']==91 and summary['recorded_actual_repeat_selected_identity_total']==39 and summary['recorded_actual_repeat_unselected_identity_total']==52 and summary['periods_with_at_least_one_actual_repeat_unselected']==33 and summary['prior_formal_comparisons_available']==36 and sum(len(x['actual_repeat_not_selected']) for x in miss['records'])==52,'40 retained-period actual repeats and missed identities independently recounted')
orig=J('2026333-design.json');cand={x['id']:x for x in orig['candidates']};e=J('2026333-evidence.json');ck(orig['choice']=='JJ01' and '鼠' in set(cand['JJ13']['pair']+cand['JJ13']['triple']) and '牛' in set(cand['JJ15']['pair']+cand['JJ15']['triple']) and 'retains only 馬' in orig['selection_basis'] and e['per_zodiac']['鼠']['windows']['10']=={'balls':5,'periods':5} and e['per_zodiac']['牛']['windows']['10']=={'balls':4,'periods':4},'original 333 design evidence and mouse/ox alternative candidates')
design=J('2026334-rev1-design.json');audit=J('2026334-rev1-candidate-audit.json');brute=J('2026334-rev1-brute.json');assert design['choice']==audit['choice']=='LL01' and len(design['candidates'])==len(audit['candidates'])==len(brute['cases'])==14 and not design['target_334_result_queried_or_used'] and not audit['target_334_result_queried_or_used']
bit=lambda z:1<<Z.index(z);mask=lambda arr:sum(bit(z) for z in set(arr));pb=mask(actual);dp0={(0,0):1}
for number in range(1,50):
 nd=defaultdict(int);v=bit(sign(number))
 for (k,m),n in dp0.items():
  nd[(k,m)]+=n
  if k<6:nd[(k+1,m|v)]+=n
 dp0=nd
ways={m:v for (k,m),v in dp0.items() if k==6};assert sum(ways.values())==brute['denominator']==comb(49,6)==13983816;groups={z:[n for n in range(1,50) if sign(n)==z] for z in Z}
for source,x in zip(design['candidates'],audit['candidates']):
 assert all(source[k]==x[k] for k in source);slots=[{source['single']},set(source['pair']),set(source['triple'])];formal=set().union(*slots);assert len(formal)==6 and len(slots[1])==2 and len(slots[2])==3 and not source['reserves'] and set(x['formal_retained_from_333'])==formal&old333 and set(x['normal_333_retained'])==formal&actual and x['same_column_retained_count']==sum(len(u&v) for u,v in zip(slots,oldslots));sm=list(map(mask,slots));dist=[0]*4;cond=[[0]*4 for _ in range(7)];sums=Counter();sub=[Counter() for _ in range(7)]
 for m,n in ways.items():
  flags=[m&v==v for v in sm];k=(m&pb).bit_count();dist[sum(flags)]+=n;cond[k][sum(flags)]+=n
  for name,flag in zip(('single','pair','triple','pair_and_triple'),(*flags,flags[1] and flags[2])):sums[name]+=n*flag;sub[k][name]+=n*flag
 v=x['model']['overall'];assert v['distribution']==dist and all(v[k]==sums[k] for k in ('single','pair','triple','pair_and_triple')) and v==brute['cases'][x['id']]['overall']
 for k in range(7):
  v=x['model']['conditional_repeat_0_to_6'][k];assert v['distribution']==cond[k] and all(v[s]==sub[k][s] for s in ('single','pair','triple','pair_and_triple')) and v==brute['cases'][x['id']]['conditional'][k]
 for w in (35,40,45):
  hist=[0]*4;rf=[0]*3;both=0
  for r in rows[-w:]:
   present=zs(r);flags=[s<=present for s in slots];hist[sum(flags)]+=1;roads=Counter(n%3 for n in ns(r));needed=[Counter(groups[z][0]%3 for z in s) for s in slots];fail=[any(roads[j]<v for j,v in need.items()) for need in needed];rf=[n+int(v) for n,v in zip(rf,fail)];both+=fail[1] and fail[2]
  p=x['posthoc_fixed_windows'][str(w)];assert p['complete_0_1_2_3']==hist and p['road_necessary_condition_forced_fail']==rf and p['both_pair_and_triple_forced_fail_by_road_counts']==both
 assert x['posthoc_333']['complete_columns']==sum(s<=actual for s in slots)
lookup={x['id']:x for x in audit['candidates']};s=lookup['LL01'];q=lookup['LL02'];n=lookup['LL10'];ck(s['posthoc_333']['complete_columns']==1 and q['posthoc_333']['complete_columns']==2 and lookup['LL11']['posthoc_333']['complete_columns']==3 and [s['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[9,10,13] and [n['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[12,13,16] and s['model']['overall']['distribution']==[5280128,7584632,1113936,5120] and s['model']['zero_repeat_zero_columns_percent']==100 and round(q['model']['zero_repeat_zero_columns_percent'],4)==51.6449 and round(n['model']['zero_repeat_zero_columns_percent'],4)==69.2294,'14 layouts, 35/40/45 replays and all exact model distributions match independently')
assert s['all_complete_necessary']['road_ball_counts_0_1_2']==[2,3,1] and s['all_complete_necessary']['odd_even_ball_counts']==[3,3] and s['all_complete_necessary']['repeat_333_first_six_count']==4 and not s['zero_previous_normal_repeat_theoretically_possible_columns'] and q['zero_previous_normal_repeat_theoretically_possible_columns']==['pair'];ck(True,'selected all-complete necessary conditions and zero-repeat counterexample')
with (O/'2026334-rev1-missed-identities.csv').open(encoding='utf8',newline='') as f:table=list(csv.DictReader(f))
assert len(table)==40
for t,x in zip(table,miss['records']):assert int(t['period'])==x['period'] and set(t['actual_previous_normal_repeats'].split())==set(x['actual_repeat_previous_six']) and set(t['repeated_actual_not_selected'].split())==set(x['actual_repeat_not_selected']) and int(t['complete_columns'])==x['complete_columns']
with (O/'2026334-rev1-candidates.csv').open(encoding='utf8',newline='') as f:ct={x['id']:x for x in csv.DictReader(f)}
assert len(ct)==14 and all(int(ct[x['id']]['formal_retained_count'])==x['prior_formal_retained_count'] and int(ct[x['id']]['same_column_count'])==x['same_column_retained_count'] and int(ct[x['id']]['posthoc_333_complete_columns'])==x['posthoc_333']['complete_columns'] for x in audit['candidates']);ck(True,'published missed-identity and candidate CSVs independently checked against JSON')
report=(O/'2026334-rev1-analysis.md').read_text();index=(O/'2026334-rev1-index.html').read_text();readme=(O/'README.md').read_text();assert all(x in report.replace('**','') for x in ('馬、狗、蛇、兔，4肖','馬、龍、蛇，3肖','鼠、牛、狗3肖','JJ13包含鼠','JJ15包含牛','零重生肖','必要而非充分','LL11把333六个已开生肖原样','37.7588%／54.2386%／7.9659%／0.0366%','未查询334结果不证明这次修订发生在开奖前','不能保证命中')) and all(x in index for x in ('334修订栏位','狗、蛇','兔、鼠、牛','52次未选','不是盲测','未查询334结果不证明赛前')) and '2026334-rev1-index.html' in readme and '2026334-index.html' in readme
for r in miss['records']:assert len([line for line in report.splitlines() if line.startswith('| '+str(r['period'])[-3:]+' |')])==1 and index.count('data-period="'+str(r['period'])+'"')==1
for r in audit['candidates']:assert index.count('data-candidate="'+r['id']+'"')==1
for name,txt in [('report',report),('index',index)]:
 links=re.findall(r'\]\(([^)]+)\)',txt) if name=='report' else re.findall(r'href="([^"]+)"',txt)
 for link in links:
  if not link.startswith(('http://','https://','#','mailto:')):assert (O/link).resolve().is_file(),(name,link)
ck(True,'marked report, 40/14 table rows, evidence links, initial archive and risk disclosures')
for filename,count in [('2026334-rev1-independent-qc.json',1165),('2026334-rev1-report-qc.json',153),('2026334-rev1-static-qc.json',19),('2026334-rev1-desktop-qc.json',77),('2026334-rev1-mobile-qc.json',21),('2026334-rev1-index-qc.json',41)]:
 q=J(filename);assert q['status']=='PASS' and q['checks_count' if 'checks_count' in q else 'checks'] and (q.get('checks_count') or len(q['checks']))==count and not q.get('errors',[]),filename
scope=J('2026334-rev1-scope.json');ck(not scope['target_334_result_queried_or_used'] and not scope['official_source_date_target_mapping_or_predraw_certified'] and scope['prior_user_structure_continuity_not_new_vote'] and scope['original_334_public_material_preserved'],'scope and independent QA receipts preserved')
print('OFFLINE 333 MISSED-IDENTITY / 334 REV1 VERIFICATION PASS: '+str(len(checks))+' checks — internal bytes and arithmetic only; NOT official source, draw date, predraw, actual odds, forecast, profit or real WeChat safety')
