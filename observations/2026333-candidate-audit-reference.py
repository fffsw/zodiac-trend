#!/usr/bin/env python3
"""Exact ideal-model, previous-repeat and non-blind historical comparisons for 333."""
from pathlib import Path
from collections import Counter
from math import comb
import csv,hashlib,json
R=Path('/home/user');A=R/'archive/task306_332_review_333';Q=A/'analysis';S=A/'stage';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=J(Q/'candidate_design.json');br=J(Q/'brute_model.json');assert d['choice']=='JJ01' and len(d['candidates'])==21 and d['user_explicit_structure_authorization']=='fully_disjoint' and not d['target_333_result_queried_or_used'] and br['denominator']==comb(49,6)==13983816 and not (Q/'candidate_audit.json').exists()
with (S/'data/macau_mark_six_full.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda r:int(r['period']))
assert len(rows)==1063 and int(rows[-1]['period'])==2026332
Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');sign=lambda n:Z[(7-n)%12];G={z:[n for n in range(1,50) if sign(n)==z] for z in Z};prev={'鼠','牛','兔','猴','鷄','狗'};pb=sum(1<<Z.index(z) for z in prev);bit=lambda z:1<<Z.index(z);maskof=lambda ss:sum(bit(z) for z in set(ss));order=lambda ss:[z for z in Z if z in ss];ways={}
for mask in range(1<<12):
 if mask.bit_count()>6:continue
 poly=[1,0,0,0,0,0,0]
 for i,z in enumerate(Z):
  if not (mask>>i)&1:continue
  nxt=[0]*7
  for n in range(7):
   for k in range(1,min(len(G[z]),6-n)+1):nxt[n+k]+=poly[n]*comb(len(G[z]),k)
  poly=nxt
 if poly[6]:ways[mask]=poly[6]
assert sum(ways.values())==comb(49,6) and len(ways)>1000
def minima(zs):
 vals=[G[z][0] for z in set(zs)];return {'road_0_1_2':[sum(n%3==k for n in vals) for k in range(3)],'odd_even':[sum(n%2==k for n in vals) for k in (1,0)]}
def settle(x,row):
 got={row[f'z{i}'] for i in range(1,7)};slots=[]
 for label,need in (('single',[x['single']]),('pair',x['pair']),('triple',x['triple'])):
  have=[z for z in need if z in got];missing=[z for z in need if z not in got];slots.append({'name':label,'required':need,'present':have,'missing':missing,'present_count':len(have),'needed_count':len(need),'complete':not missing})
 return {'slots':slots,'complete_columns':sum(v['complete'] for v in slots)}
results=[]
for x in d['candidates']:
 shown={x['single']}|set(x['pair'])|set(x['triple']);assert order(shown&prev)==x['previous_332_six_overlap'];ss=bit(x['single']);pp=maskof(x['pair']);tt=maskof(x['triple']);total=[0]*4;cond=[[0]*4 for k in range(7)];cn=Counter();condn=[Counter() for k in range(7)]
 for mask,w in ways.items():
  s=mask&ss==ss;p=mask&pp==pp;t=mask&tt==tt;k=(mask&pb).bit_count();n=s+p+t;total[n]+=w;cond[k][n]+=w
  for label,v in (('single',s),('pair',p),('triple',t),('pair_and_triple',p and t)):
   cn[label]+=w*v;condn[k][label]+=w*v
 ideal={'distribution':total,**dict(cn),'both_combinations_incomplete':comb(49,6)-cn['pair']-cn['triple']+cn['pair_and_triple'],'denominator':comb(49,6),'distribution_percent':[100*v/comb(49,6) for v in total]};conditional=[]
 for k in range(7):
  den=sum(cond[k]);conditional.append({'repeat_count':k,'denominator':den,'distribution':cond[k],**dict(condn[k]),'zero_percent':100*cond[k][0]/den if den else None,'all_percent':100*cond[k][3]/den if den else None})
 hist={}
 for w in (35,40,45,60,100,250):
  vals=[settle(x,r)['complete_columns'] for r in rows[-w:]];hist[str(w)]={'first_period':int(rows[-w]['period']),'last_period':2026332,'complete_0_1_2_3':[vals.count(k) for k in range(4)]}
 common=set(x['pair'])&set(x['triple']);info={z:{'numbers':G[z],'road':G[z][0]%3,'odd_even':'odd' if G[z][0]%2 else 'even','from_previous_six':z in prev} for z in order(shown)}
 result={**x,'shared_pair_triple':order(common),'shared_single_pair':x['single'] in x['pair'],'shared_single_triple':x['single'] in x['triple'],'formal_distinct':order(shown),'formal_code_count':sum(len(G[z]) for z in shown),'universe_code_count':sum(len(G[z]) for z in shown|set(x['reserves'])),'single_minimum':minima([x['single']]),'pair_minimum':minima(x['pair']),'triple_minimum':minima(x['triple']),'all_minimum':minima(shown),'per_sign':info,'uniform_model':ideal,'conditional_repeat':conditional,'posthoc_332':settle(x,rows[-1]),'posthoc_fixed_windows':hist};results.append(result)
 if x['id'] in br['cases']:
  o=br['cases'][x['id']]['overall'];assert all(o[k]==ideal[k] for k in ('distribution','single','pair','triple','pair_and_triple'))
  for i,c in enumerate(br['cases'][x['id']]['conditional']):assert all(c[k]==conditional[i][k] for k in ('distribution','single','pair','triple','pair_and_triple'))
lookup={x['id']:x for x in results};old,new=lookup['JJ00'],lookup['JJ01'];assert old['uniform_model']['distribution']==[5392128,7401592,1144016,46080] and new['uniform_model']['distribution']==[5280128,7584632,1113936,5120] and [c['repeat_count'] for c in old['conditional_repeat'] if c['distribution'][3]]==[2,3] and [c['repeat_count'] for c in new['conditional_repeat'] if c['distribution'][3]]==[2] and new['pair_minimum']=={'road_0_1_2':[1,0,1],'odd_even':[1,1]} and new['triple_minimum']=={'road_0_1_2':[1,1,1],'odd_even':[1,2]} and new['all_minimum']=={'road_0_1_2':[2,2,2],'odd_even':[3,3]} and new['posthoc_332']['complete_columns']==0 and len(new['formal_distinct'])==6 and not new['reserves'] and not new['shared_pair_triple'] and not new['shared_single_pair'] and not new['shared_single_triple']
assert new['conditional_repeat'][0]['pair']==new['conditional_repeat'][0]['triple']==0 and new['conditional_repeat'][0]['single']>0 and lookup['JJ03']['conditional_repeat'][0]['triple']>0 and lookup['JJ03']['conditional_repeat'][0]['zero_percent']<new['conditional_repeat'][0]['zero_percent'] and not lookup['JJ16']['shared_pair_triple'] and lookup['JJ16']['shared_single_triple'] and lookup['JJ17']['shared_pair_triple']==['狗']
assert [new['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[11,12,15] and [old['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[10,12,15] and [lookup['JJ03']['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[9,11,15] and lookup['JJ03']['posthoc_332']['complete_columns']==1
out={'status':'PASS_EXACT_MODEL_AND_POSTHOC_NOT_A_FORECAST','choice':'JJ01','target_333_result_queried_or_used':False,'history_scope':'All fixed windows end at screenshot-transcribed 332 and were inspected before selection; windows overlap and are retrospective, not a blind performance test.','model_scope':'49 equiprobable numbers without replacement, six normal balls, current mapping held fixed. Group-mask counts compared with direct enumeration of all 13,983,816 sets for 7 contrasting structures. Hypothetical arithmetic, not actual odds or forecast advantage.','user_332_normal':order(prev),'candidates':results,'selected':new,'baseline':old,'input_sha256':{'design':H(Q/'candidate_design.json'),'history':H(S/'data/macau_mark_six_full.csv'),'brute':H(Q/'brute_model.json')}};(Q/'candidate_audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
with (Q/'candidate_comparison.csv').open('x',encoding='utf8',newline='') as f:
 cols=['id','architecture','single','pair','triple','reserve','previous_332_six_overlap','previous_332_formal_kept','zero_ideal_pct','all_ideal_pct','both_combinations_incomplete_ideal_pct','possible_all_repeat_counts','posthoc_332_complete_columns','posthoc_last35_zero','posthoc_last40_zero','posthoc_last45_zero','scope'];w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
 for x in results:
  v=x['uniform_model'];w.writerow({'id':x['id'],'architecture':x['architecture'],'single':x['single'],'pair':' '.join(x['pair']),'triple':' '.join(x['triple']),'reserve':' '.join(x['reserves']),'previous_332_six_overlap':' '.join(x['previous_332_six_overlap']),'previous_332_formal_kept':' '.join(x['previous_332_formal_overlap']),'zero_ideal_pct':f"{v['distribution_percent'][0]:.4f}",'all_ideal_pct':f"{v['distribution_percent'][3]:.4f}",'both_combinations_incomplete_ideal_pct':f"{100*v['both_combinations_incomplete']/v['denominator']:.4f}",'possible_all_repeat_counts':' '.join(str(y['repeat_count']) for y in x['conditional_repeat'] if y['distribution'][3]),'posthoc_332_complete_columns':x['posthoc_332']['complete_columns'],'posthoc_last35_zero':x['posthoc_fixed_windows']['35']['complete_0_1_2_3'][0],'posthoc_last40_zero':x['posthoc_fixed_windows']['40']['complete_0_1_2_3'][0],'posthoc_last45_zero':x['posthoc_fixed_windows']['45']['complete_0_1_2_3'][0],'scope':'post-hoc/hypothetical, not prediction'})
print(json.dumps({'status':out['status'],'selected':'JJ01','selected_model_percent':[round(v,4) for v in new['uniform_model']['distribution_percent']],'baseline_model_percent':[round(v,4) for v in old['uniform_model']['distribution_percent']],'selected_both_pair_triple_incomplete_pct':round(100*new['uniform_model']['both_combinations_incomplete']/new['uniform_model']['denominator'],4),'baseline_both_pair_triple_incomplete_pct':round(100*old['uniform_model']['both_combinations_incomplete']/old['uniform_model']['denominator'],4),'selected_posthoc_332':new['posthoc_332'],'historical_zero_35_40_45':{k:[lookup[k]['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)] for k in ('JJ00','JJ01','JJ03','JJ04','JJ05','JJ07')},'target_333_result_queried_or_used':False},ensure_ascii=False,indent=2))
