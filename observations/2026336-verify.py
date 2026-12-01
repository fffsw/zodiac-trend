#!/usr/bin/env python3
"""Offline verify the archived 336 authorized display and 335 manual review; no network."""
from pathlib import Path
from math import comb
from itertools import combinations
import csv,hashlib,json,re
P=Path(__file__).resolve().parent;ROOT=P.parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text(encoding='utf8'));Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');checks=[]
def ck(n,v):
 if not v:raise AssertionError(n)
 checks.append(n)
def manifest(name):
 for line in (P/name).read_text(encoding='utf8').splitlines():
  h,rel=line.split('  ',1);p=(P/rel).resolve();ck(name+' '+rel,p.is_file() and H(p)==h)
for name in ('2026336.sha256','2026335.sha256','2026334-rev1.sha256','2026334.sha256'):manifest(name)
scope=J(P/'2026336-scope.json');ck('335 input and 336 display authorized, not official/predraw',scope['user_confirmed_335_year_first_six_and_seventh'] and scope['user_authorized_336_display'] and not scope['official_source_authenticated'] and not scope['336_predraw_certified'] and not scope['target_336_result_used'])
oldb=(P/'2026335-source-data.csv').read_bytes().splitlines(keepends=True);newb=(P/'2026336-source-data.csv').read_bytes().splitlines(keepends=True);ck('1065 older source lines preserved byte for byte',newb[0]==oldb[0] and newb[2:]==oldb[1:] and len(newb)==len(oldb)+1)
with (P/'2026336-source-data.csv').open(encoding='utf-8-sig',newline='') as f:rows={int(x['period']):x for x in csv.DictReader(f)}
ck('1066 periods through 335, no 336 result',len(rows)==1066 and max(rows)==2026335);r=rows[2026335];ck('335 confirmed first six, independent seventh, blank date',r['date']=='' and [int(r['n'+str(i)]) for i in range(1,7)]==[12,9,5,10,7,46] and [r['z'+str(i)] for i in range(1,7)]==['羊','狗','虎','鷄','鼠','鷄'] and int(r['special'])==22 and r['special_zodiac']=='鷄')
old=J(P/'2026335-decisions.json')['decisions'];new=J(P/'2026336-decisions.json')['decisions'];ck('24 previous decisions preserved',len(old)==24 and len(new)==25 and all(new[k]==v for k,v in old.items()));d=new['2026336'];ck('authorized 336 exact disjoint slots',d['slot_mode']=='disjoint6' and d['universe_zodiac']==['蛇','狗','鷄','兔','虎','羊'] and d['top_zodiac']=='蛇' and d['pair_zodiac']==['狗','鷄'] and d['triple_zodiac']==['兔','虎','羊'] and d['reserves_zodiac']==[] and len(set(d['universe_zodiac']))==6);ck('no invented future and reconstructed decisions',all(str(n) not in new for n in (2026319,2026322,2026324,2026337)))
t=(P/'2026336-page.html').read_text();data=json.loads(t.split('const DATA=',1)[1].split(', ZN=DATA.order',1)[0]);manual=json.loads(t.split('const MANUAL_SITE_DECISIONS_V50=',1)[1].split(';',1)[0]);ck('page snapshot 335 row exact',len(data['rows'])==250 and data['rows'][-1]==[2026335,'--/--',[12,9,5,10,7,46],[7,10,2,9,0,9],22,9]);ck('page snapshot approved 336 payload',manual['2026335']=={'U':[5,10,9,3,2,7],'top':5,'pair':[10,9],'triple':[3,2,7],'mode':'disjoint6','top_overlap_mode':'coverage'} and len(manual)==25);ck('334/335 provenance in unchanged note','334、335为用户手工资料，日期和来源未核验' in t and '手工未核验' in t and '频率≠下期概率' in t)
rev=J(P/'2026336-retrospective.json');records=rev['historical_display_misses'];ck('42 distinct source displays, three reconstructions separate',len(records)==len({x['period'] for x in records})==42 and {x['period'] for x in records}==set(range(2026291,2026336))-{2026319,2026322,2026324} and [x['period'] for x in rev['unpublished_reconstructions']]==[2026319,2026322,2026324])
for x in records:
 period=x['period'];source=rev['source_snapshots'][str(period)];sp=ROOT/source['reference'];ck(str(period)+' original display source',sp.is_file() and H(sp)==source['sha256']);row=rows[period];actual={row['z'+str(i)] for i in range(1,7)};formal=set();count=0
 for slot in x['column_slots']:
  req=slot['required'];hit=[z for z in req if z in actual];miss=[z for z in req if z not in actual];formal.update(req);count+=not miss;ck(f"{period} {slot['name']} source outcome",hit==slot['present'] and miss==slot['missing'] and slot['complete']==(not miss))
 ck(f'{period} total and unselected',count==x['complete_columns'] and set(x['actual_unshown_identities'])==actual-formal);ck(f'{period} ball order',[int(row['n'+str(i)]) for i in range(1,7)]==x['normal_numbers'])
ck('42 period distribution',[sum(x['complete_columns']==i for x in records) for i in range(4)]==[18,19,4,1]);ck('327 to 335 consecutive single horse',[x['period'] for x in records if 2026327<=x['period']<=2026335 and x['column_slots'][0]['required']==['馬']]==list(range(2026327,2026336)) and [x['period'] for x in records if 2026327<=x['period']<=2026335 and x['column_slots'][0]['complete']]==[2026327,2026330,2026333]);cur=records[-1];ck('335 exact 0 columns and omissions',cur['complete_columns']==0 and [x['present_count'] for x in cur['column_slots']]==[0,1,1] and [x['missing'] for x in cur['column_slots']]==[['馬'],['蛇'],['兔','牛']] and set(cur['actual_unshown_identities'])=={'羊','鷄','鼠'})
with (P/'2026336-display-misses.csv').open(encoding='utf-8-sig',newline='') as f:tab={int(x['period']):x for x in csv.DictReader(f)}
ck('42-row CSV exactly retained displays',set(tab)=={x['period'] for x in records})
for x in records:
 row=tab[x['period']];ck(str(x['period'])+' CSV full count and separate seventh',int(row['complete_columns'])==x['complete_columns'] and row['special_separate']==f"{x['special_separate']['number']:02d}{x['special_separate']['zodiac']}")
 for s in x['column_slots']:ck(str(x['period'])+' CSV '+s['name'],row[s['name']+'_required']==' '.join(s['required']) and row[s['name']+'_hit']==' '.join(s['present']) and row[s['name']+'_missing']==' '.join(s['missing']))
# Independent ideal model inclusion-exclusion for six 4-number signs.
reqs=[{0},{1,2},{3,4,5}];inter=[]
for m in range(8):
 q=list(set().union(*(reqs[i] for i in range(3) if m>>i&1)));x=0
 for k in range(len(q)+1):
  for subset in combinations(q,k):x+=(-1)**k*comb(49-4*len(subset),6)
 inter.append(x)
dist=[0]*4
for m in range(8):
 free=[i for i in range(3) if not m>>i&1];x=0
 for k in range(len(free)+1):
  for sub in combinations(free,k):x+=(-1)**k*inter[m|sum(1<<i for i in sub)]
 dist[m.bit_count()]+=x
model=J(P/'2026336-brute.json');case=next(x for x in model['cases'] if x['id']=='NN01');ck('ideal model counts by independent combinatorics',model['total']==comb(49,6)==13983816 and dist==case['complete_0_to_3']==[6178592,6872688,928440,4096])
dates=J(P/'2026336-date-audit.json');ck('date bounds are labels, not official or clock certification',dates['fixed_reference_boundary']=='2026-10-13' and dates['bounds']['2026-10-13']['retained_42_date_categories']=={'before':0,'on':0,'after':22,'undated':20})
plans={'NN01':[['蛇'],['狗','鷄'],['兔','虎','羊']],'MM01':[['馬'],['狗','蛇'],['兔','牛','虎']],'MM03':[['馬'],['狗','蛇'],['兔','牛','豬']]}
for cut,bound in dates['bounds'].items():
 eligible=sorted([x for x in rows.values() if x['date'] and x['date']<cut],key=lambda x:int(x['period']));ck(cut+' dated row count',len(eligible)==bound['dated_rows_before'])
 for code,slots in plans.items():
  for w in (35,40,45):
   n=[sum(set(col)<={x['z'+str(i)] for i in range(1,7)} for col in slots) for x in eligible[-w:]];ck(f'{cut} {code} {w} date window',[n.count(i) for i in range(4)]==bound['candidate_windows'][code][str(w)]['complete_columns_0_to_3'])
with (P/'2026335-adjacent-pairs.csv').open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
for cut,bound in dates['bounds'].items():
 eligible=[p for p in pairs if p['previous_date'] and p['next_date'] and p['previous_date']<cut and p['next_date']<cut and p['prev6_distinct']=='5' and p['prev7_distinct']=='5'];g=bound['prior_adjacent_subgroups']['five_in_six_five_in_seven'];ck(cut+' 5/5 group',len(eligible)==g['n'] and [sum(int(p['repeat6_count'])==i for p in eligible) for i in range(6)]==g['six_repeat_0_to_5'])
for doc in (P/'2026336-analysis.md',P/'2026336-index.html'):
 text=doc.read_text();links=re.findall(r'\]\(([^)]+)\)',text) if doc.suffix=='.md' else re.findall(r'href="([^"]+)"',text)
 for link in links:
  if not link.startswith(('http://','https://','#','mailto:')):ck(doc.name+' link '+link,(P/link).resolve().is_file())
ck('public caveats prominently retained','无法保证命中或收益' in (P/'2026336-analysis.md').read_text() and '未认证' in (P/'2026336-index.html').read_text())
print('OFFLINE CONFIRMED 335 / AUTHORIZED 336 VERIFICATION PASS:',len(checks),'checks; hashes and arithmetic only, NOT official result, timing, real-device safety, future odds or profit.')
