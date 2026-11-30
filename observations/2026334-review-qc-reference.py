#!/usr/bin/env python3
"""Independently audit the retained displays, 333 disjoint slots and descriptive inputs."""
from pathlib import Path
from collections import Counter
from datetime import date
from itertools import combinations
from math import comb
import csv,hashlib,json,re,subprocess
R=Path('/home/user');A=R/'archive/task307_333_review_334';B=A/'before';S=A/'stage';Q=A/'analysis';I=A/'input';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text());checks=[]
def ck(x,label):
 if not x:raise AssertionError(label)
 checks.append(label)
subprocess.run(['sha256sum','--quiet','-c',str(A/'before.sha256')],cwd=B,check=True);ck(len(list(B.iterdir()))==40,'40 frozen 333 public and local baseline files match hashes')
old=(B/'history-through-332.csv').read_bytes().splitlines(keepends=True);new=(S/'data/macau_mark_six_full.csv').read_bytes().splitlines(keepends=True);ck(len(old)==1064 and len(new)==1065 and new[0]==old[0] and new[2:]==old[1:] and all(x.endswith(b'\r\n') for x in new),'1063 pre-existing data rows byte-identical, only user-confirmed 333 added')
with (S/'data/macau_mark_six_full.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda x:int(x['period']))
by={int(r['period']):r for r in rows};r=by[2026333];u=J(I/'user-333-confirmed.json');nums=lambda x:[int(x[f'n{i}']) for i in range(1,7)];zs=lambda x:[x[f'z{i}'] for i in range(1,7)];Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');n2z=lambda n:Z[(7-n)%12];ck(len(rows)==len(by)==1064 and max(by)==2026333 and not r['date'] and nums(r)==u['normal_numbers']==[8,15,19,33,37,6] and zs(r)==u['normal_zodiacs']==['豬','龍','鼠','狗','馬','牛'] and int(r['special'])==u['seventh_number']==43 and r['special_zodiac']==u['seventh_zodiac']=='鼠' and u['user_six_seventh_explicitly_confirmed'],'333 explicit user-confirmed six/seventh, unknown date, no target outcome')
ck(all([n2z(n) for n in nums(x)]==zs(x) and n2z(int(x['special']))==x['special_zodiac'] and len(set(nums(x)+[int(x['special'])]))==7 for x in rows[-250:]),'last 250 records consistent with assumed current mapping and unique numbers')
pg=(B/'333-homepage.html').read_text();m=json.loads(re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{[^\n]+\});',pg).group(1));ds=json.loads(re.search(r'const DATA=(\{[^\n]+\}), ZN=DATA.order, ALL=DATA.rows;',pg).group(1));ck(m['2026332']=={'U':[6,10,5,4,3,11],'top':6,'pair':[10,5],'triple':[4,3,11],'mode':'disjoint6','top_overlap_mode':'coverage'} and ds['rows'][-1][0]==2026332 and H(B/'333-homepage.html')==J(B/'333-release-receipt.json')['page_sha256'],'333 actual JJ01 slots match frozen public page; no assumed shared A')
rev=J(Q/'retrospective.json');oldrev=J(B/'333-public-retrospective.json');records=rev['historical_outcomes'];recon=rev['unpublished_reconstructions'];ck(len(records)==40 and records[:-1]==oldrev['historical_outcomes'] and recon==oldrev['unpublished_reconstructions'] and [x['period'] for x in records]==[p for p in range(2026291,2026334) if p not in (2026319,2026322,2026324)] and [x['period'] for x in recon]==[2026319,2026322,2026324],'39 older retained displays unchanged, plus 333; three post-outcome reconstructions separate')
with (Q/'historical_display_outcomes.csv').open(encoding='utf8',newline='') as f:tab=list(csv.DictReader(f))
with (Q/'reconstructed_outcomes_separate.csv').open(encoding='utf8',newline='') as f:recsv=list(csv.DictReader(f))
ck(len(tab)==40 and len(recsv)==3,'separate retained and reconstructed CSV row counts')
for x,t in list(zip(records,tab))+list(zip(recon,recsv)):
 row=by[x['period']];got=set(zs(row));role=x['roles'];dis=x.get('slot_mode')=='disjoint6';needs=[[role['top']],role['pair'],role['triple']] if dis else [[role['top']],[role['A'],role['B']],[role['A'],role['C'],role['D']]]
 ck(x['normal_numbers']==nums(row) and x['normal_zodiacs']==zs(row) and x['special_number']==int(row['special']) and x['special_zodiac']==row['special_zodiac'] and int(t['period'])==x['period'],f"{x['period']} balls, separately stored seventh and CSV")
 for label,sl,need in zip(('single','pair','triple'),x['slots'],needs):
  present=[z for z in need if z in got];missing=[z for z in need if z not in got];balls=[{'number':n,'zodiac':z} for n,z in zip(nums(row),zs(row)) if z in need]
  ck(sl['required']==need and sl['present']==present and sl['missing']==missing and sl['balls']==balls and sl['present_count']==len(present) and sl['needed_count']==len(need) and sl['complete']==(not missing) and t[label+'_present'].split()==present and t[label+'_missing'].split()==missing and t[label+'_hits']==f'{len(present)}/{len(need)}',f"{x['period']} {label} first-six hits and exact misses")
 ck(x['complete_columns']==sum(set(v)<=got for v in needs)==int(t['complete_columns']) and (x['shared_missing'] is None if dis else x['shared_missing']==(role['A'] not in got)),f"{x['period']} complete columns and structural shared identity scope")
 if x['universe_zodiacs'] is None:ck(x['reserve_hits'] is None and x['outside_universe_hits'] is None,f"{x['period']} unknown universe not falsely classified")
 else:
  univ=set(x['universe_zodiacs']);shown=set().union(*map(set,needs));ck(set(x['reserve_hits'])==(univ-shown)&got and set(x['outside_universe_hits'])==got-univ and not shown&(univ-shown),f"{x['period']} explicit universe and outside identities")
x=records[-1];ck(x['roles']=={'top':'馬','pair':['狗','蛇'],'triple':['龍','兔','豬']} and x['shared_missing'] is None and [s['present_count'] for s in x['slots']]==[1,1,2] and [s['missing'] for s in x['slots']]==[[],['蛇'],['兔']] and x['complete_columns']==1 and set(x['outside_universe_hits'])=={'鼠','牛'} and not x['reserve_hits'],'333 actual JJ01: 37馬 complete, pair lacks 蛇, triple lacks 兔, outside 鼠牛; seventh never supplements')
summary=rev['historical_groups']['all_40_mixed_sources_versions'];ck(summary['complete_columns_distribution_0_to_3']==[sum(y['complete_columns']==i for y in records) for i in range(4)]==[17,18,4,1] and [summary[k] for k in ('single_complete','pair_complete','triple_complete')]==[sum(y['slots'][i]['complete'] for y in records) for i in range(3)]==[15,10,4] and summary['legacy_shared_identity_missing']==18 and summary['legacy_shared_records']==39 and summary['disjoint_records']==1,'40 mixed-version distribution and 18 shared-identity absences only among 39 legacy records')
known=[x for x in records if x['universe_zodiacs'] is not None];ck(len(known)==32 and len(records)-len(known)==8 and sum(bool(x['reserve_hits']) for x in known)==14 and sum(bool(x['outside_universe_hits']) for x in known)==32,'32 explicit/8 unknown universes; 14 reserve and 32 outside incidence may overlap')
for fn,src in [('retained_universe_reserve_audit.csv',records),('reconstructed_universe_reserve_audit.csv',recon)]:
 with (Q/fn).open(encoding='utf8',newline='') as f:aa=list(csv.DictReader(f))
 ck(len(aa)==len(src),fn+' rows')
 for x,t in zip(src,aa):ck(int(t['period'])==x['period'] and set(t['universe'].split())==set(x['universe_zodiacs'] or []) and set(t['non_column_hits_in_first_six'].split())==set(x['reserve_hits'] or []) and set(t['outside_explicit_universe_in_first_six'].split())==set(x['outside_universe_hits'] or []) and set(t['non_display_hits_with_unknown_universe'].split())==set(x['unknown_nondisplay_hits'] or []),fn+' period '+str(x['period']))
plans=J(B/'333-public-design.json')['candidates'];counter=rev['candidate_counterfactuals'];ck(len(plans)==len(counter)==21,'21 pre-existing related 333 alternatives separately labeled')
for p,c in zip(plans,counter):
 needs=[{p['single']},set(p['pair']),set(p['triple'])];got=set(zs(r));ck(c['id']==p['id'] and c['actual_333_release']==(p['id']=='JJ01') and c['complete_columns']==sum(v<=got for v in needs) and all(sl['present_count']==len(v&got) and set(sl['missing'])==v-got for sl,v in zip(c['slots'],needs)),p['id']+' 333 result hindsight, only JJ01 actually displayed')
ck(Counter(x['complete_columns'] for x in counter)=={0:3,1:15,2:3} and {x['id'] for x in counter if x['complete_columns']==2}=={'JJ02','JJ18','JJ19'},'333 related posthoc candidate distribution and stronger alternatives, no blind claim')
e=J(Q/'evidence.json');ck(e['history_sha256']==H(S/'data/macau_mark_six_full.csv') and e['latest_period']==2026333 and not e['target_334_result_queried_or_used'],'descriptive input ends 333; no 334 outcome')
for z in Z:
 v=e['per_zodiac'][z];ck(v['numbers']==[n for n in range(1,50) if n2z(n)==z] and v['last_normal_age']==next(i for i,x in enumerate(reversed(rows)) if z in zs(x)) and v['in_333_six']==(z in zs(r)) and v['in_333_seven']==(z in set(zs(r))|{r['special_zodiac']}),z+' assumed mapping and age')
 for w in e['windows']:ck(v['windows'][str(w)]=={'balls':sum(zs(x).count(z) for x in rows[-w:]),'periods':sum(z in zs(x) for x in rows[-w:])},f'{z} W{w} balls and periods')
for n in range(1,50):
 v=e['per_number'][str(n)];ck(v['zodiac']==n2z(n) and v['road']==n%3 and v['odd_even']==('odd' if n%2 else 'even') and v['last_normal_age']==next(i for i,x in enumerate(reversed(rows)) if n in nums(x)),f'{n} age and assumed mapping')
 for w in e['windows']:ck(v['windows'][str(w)]==sum(n in nums(x) for x in rows[-w:]),f'{n} W{w} occurrence')
for w in e['windows']:
 rr=rows[-w:];v=e['structural_windows'][str(w)];ck(v['road_ball_counts']==[sum(n%3==i for x in rr for n in nums(x)) for i in range(3)] and v['odd_even_ball_counts']==[sum(n%2==i for x in rr for n in nums(x)) for i in (1,0)] and v['at_most_one_road_periods']==[sum(sum(n%3==i for n in nums(x))<=1 for x in rr) for i in range(3)],f'W{w} road/parity counts')
 for a,b in combinations(Z,2):ck(e['joint_zodiac_absence_periods'][str(w)][a+'|'+b]==sum(a not in zs(x) and b not in zs(x) for x in rr),f'W{w} {a}/{b} joint absence')
st=J(Q/'six_sign_repeat_study.json');ck(st['current_pending']['previous_six']==st['current_pending']['previous_seven']==['鼠','牛','龍','馬','狗','豬'] and not st['current_pending']['target_result_queried_or_used'] and not st['current_pending']['included_in_followup_denominators'] and st['groups']['previous_six_6_seven_6']=={'n':133,'six_to_six_counts_0_to_6':[2,9,45,47,27,3,0],'seven_to_seven_counts_0_to_6':[0,3,33,54,36,6,1]} and st['groups']['previous_six_6_seven_7']['n']==132,'333 belongs to 6/6, not 6/7; current pending 334 excluded')
with (Q/'six_sign_repeat_pairs.csv').open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
ck(len(pairs)==839 and (pairs[-1]['previous'],pairs[-1]['next'],pairs[-1]['repeat6_count'],pairs[-1]['repeat7_count'])==('2026332','2026333','3','4') and not any(int(p['next'])>=2026334 for p in pairs),'839 observed pairs, ends 332→333, no 333→334 pair')
for p in pairs:
 a=by[int(p['previous'])];b=by[int(p['next'])];a6=set(zs(a));b6=set(zs(b));a7=a6|{a['special_zodiac']};b7=b6|{b['special_zodiac']};ck(int(p['prev6_distinct'])==len(a6) and int(p['prev7_distinct'])==len(a7) and int(p['repeat6_count'])==len(a6&b6) and int(p['repeat7_count'])==len(a7&b7) and set(p['repeat6'].split())==a6&b6 and set(p['repeat7'].split())==a7&b7,f"{p['previous']}→{p['next']} identity intersections")
for n,k in ((5,5),(5,6),(6,6),(6,7)):
 xs=[x for x in pairs if int(x['prev6_distinct'])==n and int(x['prev7_distinct'])==k];v=st['groups'][f'previous_six_{n}_seven_{k}'];ck(v['n']==len(xs) and v['six_to_six_counts_0_to_'+str(n)]==[sum(int(x['repeat6_count'])==j for x in xs) for j in range(n+1)] and v['seven_to_seven_counts_0_to_'+str(k)]==[sum(int(x['repeat7_count'])==j for x in xs) for j in range(k+1)],f'cohort {n}/{k}')
for m in st['uniform_49_independent_model'].values():ck(sum(m['counts'])==m['denominator']==comb(49,m['draw_count']) and m['sizes']==[4,4,4,5,4,4],'uniform-model repeat denominator and one five-code previous identity')
ck(J(I/'structure-continuity.json')['prior_choice']=='fully_disjoint' and not J(Q/'retrospective.json')['target_334_result_queried_or_used'],'continue prior user-selected structure; no 334 result')
out={'status':'PASS','checks_count':len(checks),'checks':checks,'retrospective_sha256':H(Q/'retrospective.json'),'evidence_sha256':H(Q/'evidence.json'),'study_sha256':H(Q/'six_sign_repeat_study.json'),'target_334_result_queried_or_used':False,'scope':'Independent internal recount and user six/seventh confirmation; not official source, date, future mapping, predraw timing, actual odds, independent blind test or guarantee.'};p=Q/'review_independent_qc.json';assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','checks_count':len(checks),'target_334_result_queried_or_used':False},ensure_ascii=False,indent=2))
