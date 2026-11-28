#!/usr/bin/env python3
"""Independent individual-number DP audit of all 21 related 333 structures."""
from pathlib import Path
from collections import Counter,defaultdict
from math import comb
import csv,hashlib,json
R=Path('/home/user');A=R/'archive/task306_332_review_333';Q=A/'analysis';S=A/'stage';I=A/'input';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text());d=J(Q/'candidate_design.json');a=J(Q/'candidate_audit.json');br=J(Q/'brute_model.json');checks=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 checks.append(m)
with (S/'data/macau_mark_six_full.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda r:int(r['period']))
Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');sign=lambda n:Z[(7-n)%12];bit=lambda z:1<<Z.index(z);maskof=lambda ss:sum(bit(z) for z in set(ss));prev={rows[-1][f'z{i}'] for i in range(1,7)};pm=maskof(prev)
ck(len(rows)==1063 and max(int(r['period']) for r in rows)==2026332 and prev=={'鼠','牛','兔','猴','鷄','狗'} and not d['target_333_result_queried_or_used'],'no 333 outcome in screenshot-transcribed 332 source')
ck(J(I/'user-333-structure-selection.json')['selected_option_id']=='fully_disjoint' and d['user_explicit_structure_authorization']=='fully_disjoint' and d['user_structure_choice_sha256']==H(I/'user-333-structure-selection.json'),'explicit user authorization for six non-overlapping formal signs without reserve')
# Independently count individual 49-code subsets rather than the audit's grouped polynomial.
dp={(0,0):1}
for number in range(1,50):
 b=bit(sign(number));nxt=defaultdict(int,dp)
 for (k,m),v in dp.items():
  if k<6:nxt[(k+1,m|b)]+=v
 dp=nxt
ways={m:v for (k,m),v in dp.items() if k==6};ck(sum(ways.values())==comb(49,6)==13983816==br['denominator'],'49-individual-number dynamic program sums to full 49 choose 6')
ck(len(d['candidates'])==len(a['candidates'])==21 and d['choice']==a['choice']=='JJ01' and a['input_sha256']['design']==H(Q/'candidate_design.json') and a['input_sha256']['history']==H(S/'data/macau_mark_six_full.csv'),'21 related recorded designs and chosen identities')
with (Q/'candidate_comparison.csv').open(encoding='utf8',newline='') as f:tab=list(csv.DictReader(f))
ck(len(tab)==21,'21-row candidate comparison CSV')
for src,x,t in zip(d['candidates'],a['candidates'],tab):
 ck(all(src[k]==x[k] for k in src) and src['id']==t['id'] and src['architecture']==t['architecture'],'candidate '+src['id']+' identities unchanged')
 single=maskof([src['single']]);pair=maskof(src['pair']);triple=maskof(src['triple']);c0=[0]*4;cc=[[0]*4 for _ in range(7)];cnt=Counter();sub=[Counter() for _ in range(7)]
 for m,v in ways.items():
  s=m&single==single;p=m&pair==pair;tr=m&triple==triple;k=(m&pm).bit_count();n=s+p+tr;c0[n]+=v;cc[k][n]+=v
  for k1,v1 in (('single',s),('pair',p),('triple',tr),('pair_and_triple',p and tr)):cnt[k1]+=v*v1;sub[k][k1]+=v*v1
 ideal=x['uniform_model'];ck(c0==ideal['distribution'] and sum(c0)==13983816 and all(cnt[k]==ideal[k] for k in cnt) and ideal['both_combinations_incomplete']==13983816-cnt['pair']-cnt['triple']+cnt['pair_and_triple'],src['id']+' unconditional model distribution')
 for k in range(7):
  cond=x['conditional_repeat'][k];ck(cond['repeat_count']==k and cond['denominator']==sum(cc[k]) and cond['distribution']==cc[k] and all(cond[n]==sub[k][n] for n in ('single','pair','triple','pair_and_triple')),f'{src["id"]} conditional repeat {k}')
 for w in (35,40,45,60,100,250):
  dist=[0]*4
  for r in rows[-w:]:
   present={r[f'z{k}'] for k in range(1,7)};n=(src['single'] in present)+int(set(src['pair'])<=present)+int(set(src['triple'])<=present);dist[n]+=1
  ck(dist==x['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'] and sum(dist)==w,src['id']+' fixed hindsight '+str(w))
 got={rows[-1][f'z{k}'] for k in range(1,7)};need=[[src['single']],src['pair'],src['triple']];sl=x['posthoc_332']['slots'];ck(x['posthoc_332']['complete_columns']==sum(set(v)<=got for v in need) and all(s['required']==v and s['present']==[z for z in v if z in got] and s['missing']==[z for z in v if z not in got] for s,v in zip(sl,need)),src['id']+' 332 post-result settlement')
 show={src['single']}|set(src['pair'])|set(src['triple']);univ=show|set(src['reserves']);common=set(src['pair'])&set(src['triple']);ck(len(univ)==6 and not show&set(src['reserves']) and set(x['previous_332_six_overlap'])==show&prev and set(x['shared_pair_triple'])==common and x['shared_single_pair']==(src['single'] in src['pair']) and x['shared_single_triple']==(src['single'] in src['triple']),src['id']+' universe, previous overlap and exact shared identities')
 if src['architecture']=='fully_disjoint':ck(not common and src['single'] not in set(src['pair'])|set(src['triple']) and len(show)==6 and not src['reserves'],src['id']+' six mutually disjoint formal signs; no reserve')
 elif src['architecture']=='pair_triple_disjoint_only':ck(not common and src['single'] in src['triple'] and len(show)==5 and len(src['reserves'])==1 and src['id']=='JJ16',src['id']+' merely pair/triple disjoint comparison, not selected')
 else:ck(len(common)==1 and len(show)==5 and len(src['reserves'])==1 and src['id'] in ('JJ00','JJ17'),src['id']+' shared baseline/comparison, not selected')
 for label,sg in [('pair',src['pair']),('triple',src['triple']),('all',list(show))]:
  nums=[next(n for n in range(1,50) if sign(n)==z) for z in set(sg)];expected={'road_0_1_2':[sum(n%3==i for n in nums) for i in range(3)],'odd_even':[sum(n%2==i for n in nums) for i in (1,0)]};ck(x[label+'_minimum']==expected,src['id']+' '+label+' road/parity necessary minima')
 ck(t['posthoc_332_complete_columns']==str(x['posthoc_332']['complete_columns']) and t['posthoc_last35_zero']==str(x['posthoc_fixed_windows']['35']['complete_0_1_2_3'][0]) and t['posthoc_last40_zero']==str(x['posthoc_fixed_windows']['40']['complete_0_1_2_3'][0]) and t['posthoc_last45_zero']==str(x['posthoc_fixed_windows']['45']['complete_0_1_2_3'][0]) and t['zero_ideal_pct']==f"{100*c0[0]/13983816:.4f}" and t['all_ideal_pct']==f"{100*c0[3]/13983816:.4f}",src['id']+' CSV agrees')
 if src['id'] in br['cases']:
  v=br['cases'][src['id']];ck(v['overall']['distribution']==c0 and all(v['overall'][n]==cnt[n] for n in cnt) and all(v['conditional'][i]['distribution']==cc[i] and all(v['conditional'][i][n]==sub[i][n] for n in cnt) for i in range(7)),src['id']+' separate direct enumerator')
sel=a['selected'];old=a['baseline'];ck(sel['id']=='JJ01' and sel['single']=='馬' and sel['pair']==['狗','蛇'] and sel['triple']==['龍','兔','豬'] and sel['reserves']==[] and set(sel['previous_332_six_overlap'])=={'兔','狗'} and sel['previous_332_formal_overlap']==['馬'] and set(sel['added_formal_vs_332'])=={'狗','蛇','龍','兔','豬'} and set(sel['removed_formal_vs_332'])=={'虎','牛','鷄','羊'},'chosen 333 has six formal distinct signs, two previous normals and one previous formal sign')
ck(old['uniform_model']['distribution']==[5392128,7401592,1144016,46080] and sel['uniform_model']['distribution']==[5280128,7584632,1113936,5120] and [x['repeat_count'] for x in sel['conditional_repeat'] if x['distribution'][3]]==[2] and [x['repeat_count'] for x in old['conditional_repeat'] if x['distribution'][3]]==[2,3],'disjoint zero distribution versus shared baseline, lower all-complete; conditional repeat tradeoff')
ck(sel['posthoc_332']['complete_columns']==0 and [x['present_count'] for x in sel['posthoc_332']['slots']]==[0,1,1] and [sel['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[11,12,15] and [old['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[10,12,15],'selected is also zero on 332; unfavorable 35-window and overlapping hindsight shown')
other=next(x for x in a['candidates'] if x['id']=='JJ03');ck(other['posthoc_332']['complete_columns']==1 and [other['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[9,11,15] and other['conditional_repeat'][0]['triple']>0 and other['conditional_repeat'][0]['zero_percent']<sel['conditional_repeat'][0]['zero_percent'],'JJ03 same formal set has better 35/40 hindsight and zero-repeat conditional but concentrated triple, not selected')
ck(sel['pair_minimum']=={'road_0_1_2':[1,0,1],'odd_even':[1,1]} and sel['triple_minimum']=={'road_0_1_2':[1,1,1],'odd_even':[1,2]} and sel['all_minimum']=={'road_0_1_2':[2,2,2],'odd_even':[3,3]} and sel['conditional_repeat'][0]['pair']==0 and sel['conditional_repeat'][0]['triple']==0 and sel['conditional_repeat'][0]['single']>0,'disjoint selected: 2/2/2 road, 3/3 parity, full outcome requires exactly 2 previous identities')
form=[{sel['single']},set(sel['pair']),set(sel['triple'])]
ck(all(sum(z in c for c in form)==1 for z in set.union(*form)) and all(sum(c.issubset(set.union(*form)-{z}) for c in form)==2 for z in set.union(*form)),'each missing formal zodiac by itself directly breaks exactly one column, not two')
ck(set(sel['pair'])&set(sel['triple'])==set() and sign(9)=='狗' and sign(2)=='蛇' and sign(3)=='龍' and sign(4)=='兔' and sign(8)=='豬' and sign(1)=='馬' and {9%3,3%3}=={0} and {2%3,8%3}=={2} and {1%3,4%3}=={1},'no shared zodiac but missing one whole road may still break two different columns')
ck(old['uniform_model']['both_combinations_incomplete']>sel['uniform_model']['both_combinations_incomplete'] and sel['uniform_model']['distribution'][3]==5*4**5 and next(x for x in a['candidates'] if x['id']=='JJ11')['uniform_model']['distribution'][3]==4**6,'ideal joint incomplete tradeoff and six-distinct exact all-complete counts')
out={'status':'PASS','checks_count':len(checks),'checks':checks,'audit_sha256':H(Q/'candidate_audit.json'),'design_sha256':H(Q/'candidate_design.json'),'brute_sha256':H(Q/'brute_model.json'),'target_333_result_queried_or_used':False,'scope':'Individual-number dynamic programming, direct enumeration and historical recount; no official source, timing or future accuracy guarantee.'};p=Q/'candidate_independent_qc.json';assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':out['status'],'checks_count':len(checks),'target_333_result_queried_or_used':False},ensure_ascii=False,indent=2))
