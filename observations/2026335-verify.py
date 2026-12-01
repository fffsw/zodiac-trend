#!/usr/bin/env python3
"""Offline reproducibility of the archived 335 display; no network or target outcome required."""
from pathlib import Path
from math import comb
import csv,hashlib,json,re
P=Path(__file__).resolve().parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text(encoding='utf8'));checks=[]
def ck(n,v):
 if not v:raise AssertionError(n)
 checks.append(n)

def manifest(path):
 for line in path.read_text(encoding='utf8').splitlines():
  digest,name=line.split('  ',1);p=(P/name).resolve();ck(f'{path.name} {name}',p.is_file() and H(p)==digest)
manifest(P/'2026335.sha256');manifest(P/'2026334-rev1.sha256');manifest(P/'2026334.sha256')
scope=J(P/'2026335-scope.json');ck('scope authorization and scenario disclosed',scope['user_authorized_335_display'] is True and scope['user_334_first_six_and_seventh_confirmed'] is True and scope['official_source_authenticated'] is False and scope['335_predraw_certified'] is False and scope['target_335_result_used'] is False)
oldb=(P/'2026334-rev1-source-data.csv').read_bytes().splitlines(keepends=True);newb=(P/'2026335-source-data.csv').read_bytes().splitlines(keepends=True);ck('all previous source rows byte-identical',newb[0]==oldb[0] and newb[2:]==oldb[1:] and len(newb)==len(oldb)+1)
with (P/'2026335-source-data.csv').open(encoding='utf-8-sig',newline='') as f:rows={int(x['period']):x for x in csv.DictReader(f)}
ck('source contains 1065 periods only through 334',len(rows)==1065 and max(rows)==2026334)
r=rows[2026334];ck('334 first six and separate seventh user input',r['date']=='' and [int(r[f'n{i}']) for i in range(1,7)]==[14,28,41,20,45,29] and [r[f'z{i}'] for i in range(1,7)]==['蛇','兔','虎','豬','狗','虎'] and int(r['special'])==24 and r['special_zodiac']=='羊')
old=J(P/'2026334-rev1-manual-decisions.json')['decisions'];new=J(P/'2026335-decisions.json')['decisions'];ck('all previous 23 recorded decisions preserved',len(old)==23 and len(new)==24 and all(new[k]==v for k,v in old.items()))
d=new['2026335'];ck('user-authorized MM01 exact slots',d['slot_mode']=='disjoint6' and d['top_zodiac']=='馬' and d['pair_zodiac']==['狗','蛇'] and d['triple_zodiac']==['兔','牛','虎'] and d['reserves_zodiac']==[] and len(set(d['universe_zodiac']))==6 and set(d['universe_zodiac'])=={'馬','狗','蛇','兔','牛','虎'})
ck('no 336 decision or posthoc reconstruction as official',not any(str(x) in new for x in (2026319,2026322,2026324,2026336)))
t=(P/'2026335-page.html').read_text(encoding='utf8');data=json.loads(t.split('const DATA=',1)[1].split(', ZN=DATA.order',1)[0]);manual=json.loads(t.split('const MANUAL_SITE_DECISIONS_V50=',1)[1].split(';',1)[0]);ck('snapshot data tail exact',len(data['rows'])==250 and data['rows'][-1]==[2026334,'--/--',[14,28,41,20,45,29],[5,3,2,11,10,2],24,7]);ck('snapshot MM01 manual slots exact',manual['2026334']=={'U':[6,10,5,3,1,2],'top':6,'pair':[10,5],'triple':[3,1,2],'mode':'disjoint6','top_overlap_mode':'coverage'});ck('manual status visibly present','手工未核验' in t and '334为用户手工资料，日期和来源未核验' in t and '频率≠下期概率' in t)
rev=J(P/'2026335-retrospective.json');records=rev['historical_outcomes'];ck('41 retained records distinct and 3 reconstructions separate',len(records)==41 and {x['period'] for x in records}==set(range(2026291,2026335))-{2026319,2026322,2026324} and [x['period'] for x in rev['unpublished_reconstructions']]==[2026319,2026322,2026324])
for x in records:
 p=x['period'];actual={rows[p][f'z{i}'] for i in range(1,7)};flags=[]
 for col in x['slots']:
  req=col['required'];hit=[z for z in req if z in actual];missing=[z for z in req if z not in actual];flags.append(not missing);ck(f'{p} {col["name"]}',col['present']==hit and col['missing']==missing and col['present_count']==len(hit) and col['complete']==(not missing))
 ck(f'{p} complete column count',x['complete_columns']==sum(flags));ck(f'{p} stored numbers match source',x['normal_numbers']==[int(rows[p][f'n{i}']) for i in range(1,7)])
ck('334 revision specific result',rev['scenario_settlement']['complete_columns']==1 and [c['present_count'] for c in rev['scenario_settlement']['slots']]==[0,2,1] and rev['scenario_settlement']['slots'][2]['missing']==['鼠','牛'])
ck('41 distribution',rev['historical_groups']['all_41_mixed_manual_scenario_records']['complete_columns_distribution_0_to_3']==[17,19,4,1])
cs=J(P/'2026335-design.json');aud=J(P/'2026335-candidate-audit.json');br=J(P/'2026335-brute.json');by={x['id']:x for x in aud['candidate_results']};ck('MM01 selected after analysis and target unused',cs['choice_proposed']=='MM01' and cs['target_335_result_used'] is False and aud['target_335_result_used'] is False)
ck('brute force denominators',br['status']=='PASS_INDEPENDENT_NUMBER_COMBINATIONS' and br['total']==comb(49,6)==13983816 and br['zero_overlap_total']==comb(29,6)==475020)
for c in br['cases']:
 v=by[c['id']];ck(c['id']+' integer model counts',c['complete_0_to_3']==v['uniform_unconditioned']['count_complete_0_to_3'] and c['slot_counts']==v['uniform_unconditioned']['column_complete_counts'] and c['conditional_0_to_3']==v['uniform_condition_no_overlap_with_334_normal']['count_complete_0_to_3'] and c['conditional_slot_counts']==v['uniform_condition_no_overlap_with_334_normal']['column_complete_counts'])
with (P/'2026335-display-misses.csv').open(encoding='utf8',newline='') as f:tab={int(x['period']):x for x in csv.DictReader(f)}
ck('41-period CSV covers records exactly',set(tab)=={x['period'] for x in records})
for x in records:ck(str(x['period'])+' CSV total and seventh',int(tab[x['period']]['complete_columns'])==x['complete_columns'] and tab[x['period']]['seventh_separate']==f"{x['special_number']:02d}{x['special_zodiac']}")
for p in (P/'2026335-analysis.md',P/'2026335-index.html'):
 text=p.read_text(encoding='utf8');links=re.findall(r'\]\(([^)]+)\)',text) if p.suffix=='.md' else re.findall(r'href="([^"]+)"',text)
 for l in links:
  if not l.startswith(('http://','https://','#','mailto:')):ck(p.name+' link '+l,(P/l).resolve().is_file())
ck('analysis explicitly labels prior and current data uncertainty','手工资料' in (P/'2026335-analysis.md').read_text() and '无法保证下一期命中或收益' in (P/'2026335-analysis.md').read_text())
print('OFFLINE 334 SCENARIO / 335 APPROVED DISPLAY VERIFICATION PASS:',len(checks),'checks; internal bytes/arithmetic only, NOT official result, release-before-draw proof, actual odds, forecast, profit or real-device safety.')
