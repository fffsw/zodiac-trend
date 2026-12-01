#!/usr/bin/env python3
"""Independently reconcile frozen 335 date cutoffs; never infer real draw dates.

Run from a public observation directory: python 2026335-date-audit.py
The first bound is the frozen 2026-10-13 reference, not proof of the date at
publication. The second is one day after the maximum stored date and is only a
synthetic data-boundary comparison, not an as-of-today or pre-draw claim.
"""
from pathlib import Path
from datetime import date,timedelta
import argparse,csv,json

parser=argparse.ArgumentParser();parser.add_argument('--observations-dir',type=Path,default=Path(__file__).resolve().parent);parser.add_argument('--write',type=Path);args=parser.parse_args();P=args.observations_dir
J=lambda n:json.loads((P/n).read_text(encoding='utf8'))
with (P/'2026335-source-data.csv').open(encoding='utf-8-sig',newline='') as f:rs=sorted(csv.DictReader(f),key=lambda r:int(r['period']))
by={int(r['period']):r for r in rs};assert len(rs)==len(by)==1065 and max(by)==2026334 and not by[2026334]['date']
normal=lambda r:{r['z'+str(i)] for i in range(1,7)}
seven=lambda r:normal(r)|{r['special_zodiac']}
dated=[r for r in rs if r['date']];maxdate=max(date.fromisoformat(r['date']) for r in dated);ref=date(2026,10,13);end=maxdate+timedelta(days=1);assert maxdate==date(2026,11,8) and end>ref
rv=J('2026335-retrospective.json');design=J('2026335-design.json');old=J('2026335-candidate-audit.json');study=J('2026335-five-six-study.json');oldby={x['id']:x for x in old['candidate_results']};checks=[]
def ck(name,ok):
 if not ok:raise AssertionError(name)
 checks.append(name)
with (P/'2026335-adjacent-pairs.csv').open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
ck('840 saved adjacent-pair identifiers unique',len(pairs)==840 and len({(int(x['previous']),int(x['next'])) for x in pairs})==840)
# Independently verify each saved pair's labels and repeats against raw data.
for x in pairs:
 a,b=by[int(x['previous'])],by[int(x['next'])];p,q=int(a['period']),int(b['period']);n1,n2=normal(a),normal(b);s1,s2=seven(a),seven(b)
 ck(f'{p}-{q} labels and repeat counts',x['previous_date']==a['date'] and x['next_date']==b['date'] and int(x['prev6_distinct'])==len(n1) and int(x['prev7_distinct'])==len(s1) and int(x['repeat6_count'])==len(n1&n2) and int(x['repeat7_count'])==len(s1&s2))
 ck(f'{p}-{q} chronological period adjacency',q==p+1 or (q//1000==p//1000+1 and q%1000==1 and a['date'] and b['date'] and (date.fromisoformat(b['date'])-date.fromisoformat(a['date'])).days==1))
ids=[int(x['period']) for x in rv['missed_identity_records']];ck('41 retained records and 334 undated',len(ids)==len(set(ids))==41 and ids[-1]==2026334 and by[2026334]['date']=='')
def classify(p,cut):
 d=by[p]['date']
 return 'undated' if not d else 'before' if date.fromisoformat(d)<cut else 'on' if date.fromisoformat(d)==cut else 'after'
def window_result(c,r):
 slots=[{c['single']},set(c['pair']),set(c['triple'])];n=[sum(z<=normal(row) for z in slots) for row in r]
 return {'first_period':int(r[0]['period']),'last_period':int(r[-1]['period']),'number_of_rows':len(r),'complete_columns_0_to_3':[sum(i==k for i in n) for k in range(4)],'column_complete_counts':[sum(slot<=normal(row) for row in r) for slot in slots]}
def data_boundary(cut):
 filtered=[r for r in rs if r['date'] and date.fromisoformat(r['date'])<cut];out={'cutoff_exclusive':cut.isoformat(),'dated_rows_before':len(filtered),'last_period':int(filtered[-1]['period']),'last_recorded_date':filtered[-1]['date'],'retained_41_date_categories':{k:sum(classify(p,cut)==k for p in ids) for k in ['before','on','after','undated']},'candidate_windows':{}}
 for c in design['candidates']:
  out['candidate_windows'][c['id']]={str(w):window_result(c,filtered[-w:]) for w in (35,40,45)}
 these=[x for x in pairs if x['previous_date'] and x['next_date'] and date.fromisoformat(x['previous_date'])<cut and date.fromisoformat(x['next_date'])<cut]
 group=[x for x in these if len(normal(by[int(x['previous'])]))==5 and len(seven(by[int(x['previous'])]))==6];out['all_eligible_adjacent_pairs']=len(these);out['five_in_first_six_six_in_seven']={'pairs':len(group),'first_six_repeat_0_to_5':[sum(len(normal(by[int(x['previous'])])&normal(by[int(x['next'])]))==i for x in group) for i in range(6)],'seven_repeat_0_to_6':[sum(len(seven(by[int(x['previous'])])&seven(by[int(x['next'])]))==i for x in group) for i in range(7)]}
 return out
first=data_boundary(ref);second=data_boundary(end)
ck('fixed reference preserved as historical boundary only',first['last_period']==2026285 and first['last_recorded_date']=='2026-10-12' and first['retained_41_date_categories']=={'before':0,'on':0,'after':22,'undated':19})
ck('maximum stored date boundary includes 22 stored dates only',second['last_period']==2026312 and second['last_recorded_date']=='2026-11-08' and second['retained_41_date_categories']=={'before':22,'on':0,'after':0,'undated':19})
for c in design['candidates']:
 for w in ('35','40','45'):
  a=first['candidate_windows'][c['id']][w];b=oldby[c['id']]['dated_strict_before_today_windows'][w]
  ck(f"{c['id']} fixed 2026-10-13 W{w} independently reproduced",a['first_period']==b['first_period'] and a['last_period']==b['last_period'] and a['number_of_rows']==b['n'] and a['complete_columns_0_to_3']==b['complete_columns_0_to_3'] and a['column_complete_counts']==b['column_complete_counts'])
legacy=study['groups_both_dates_before_system_today']['previous_six_5_seven_6'];g=first['five_in_first_six_six_in_seven'];ck('original dated repeat subgroup independently reproduced',g['pairs']==legacy['n'] and g['first_six_repeat_0_to_5']==legacy['six_to_six_counts_0_to_5'] and g['seven_repeat_0_to_6']==legacy['seven_to_seven_counts_0_to_6'] and first['all_eligible_adjacent_pairs']==study['pairs_both_dates_before_today'])
ck('MM01 authorized plan unchanged',[(x['single'],x['pair'],x['triple']) for x in design['candidates'] if x['id']=='MM01']==[('馬',['狗','蛇'],['兔','牛','虎'])])
result={'status':'PASS_DATE_BOUNDARY_RECONCILIATION_NOT_CALENDAR_AUTHENTICATION','scope':'Recomputes two explicit DATE CUTOFFS on stored data, not dates of real draws, not a current-date claim, not before-draw proof, and not a forecast. 2026-10-13 is the frozen original comparison boundary. The second bound includes all recorded dates through the stored maximum 2026-11-08; these recorded dates are unverified, and later-than-2026-10-13 entries must not be treated as verified past observations. Period 334 remains user-supplied with no date; no 335 outcome used.','fixed_reference_cutoff':first,'stored_maximum_date_plus_one_day_boundary':second,'frozen_date_wording_note':'The old JSON/CSV names system_today, before_today, and future_dated refer only to the frozen 2026-10-13 cutoff. They must not be read as claims about the current calendar or actual draw timing.','checks_count':len(checks),'target_335_outcome_used':False}
serialized=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
if args.write:
 assert not args.write.exists();args.write.write_text(serialized,encoding='utf8')
else:
 q=J('2026335-date-audit.json');assert q==result;print('PASS: independent fixed date-boundary arithmetic; old labels are NOT real-calendar or draw-time certification;',len(checks),'checks')
print(json.dumps({'fixed_2026_10_13_MM01_zero_35_40_45':[first['candidate_windows']['MM01'][str(w)]['complete_columns_0_to_3'][0] for w in (35,40,45)],'fixed_2026_10_13_MM03_zero_35_40_45':[first['candidate_windows']['MM03'][str(w)]['complete_columns_0_to_3'][0] for w in (35,40,45)],'all_dated_records_MM01_zero_35_40_45':[second['candidate_windows']['MM01'][str(w)]['complete_columns_0_to_3'][0] for w in (35,40,45)],'all_dated_records_MM03_zero_35_40_45':[second['candidate_windows']['MM03'][str(w)]['complete_columns_0_to_3'][0] for w in (35,40,45)],'cutoff_group_first':first['five_in_first_six_six_in_seven'],'cutoff_group_all_dated':second['five_in_first_six_six_in_seven'],'check_count':len(checks)},ensure_ascii=False))
