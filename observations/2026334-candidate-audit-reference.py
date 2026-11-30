#!/usr/bin/env python3
"""Exact ideal-model and clearly post-hoc fixed-window comparisons for the locked 334 designs."""
from pathlib import Path
from collections import Counter
from math import comb
import csv,hashlib,json
R=Path('/home/user');A=R/'archive/task307_333_review_334';Q=A/'analysis';S=A/'stage';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text());d=J(Q/'candidate_design.json');br=J(Q/'brute_model.json');corr=J(Q/'candidate_design_count_correction.json');assert d['choice']=='KK01' and len(d['candidates'])==18 and not d['target_334_result_queried_or_used'] and corr['corrected_sha256']==H(Q/'candidate_design.json') and corr['scores_preexisting'] is False and br['denominator']==comb(49,6)==13983816 and not (Q/'candidate_audit.json').exists()
with (S/'data/macau_mark_six_full.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda r:int(r['period']))
assert len(rows)==1064 and int(rows[-1]['period'])==2026333 and not any(int(r['period'])>2026333 for r in rows)
Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');sign=lambda n:Z[(7-n)%12];G={z:[n for n in range(1,50) if sign(n)==z] for z in Z};prev={rows[-1][f'z{i}'] for i in range(1,7)};assert prev=={'鼠','牛','龍','馬','狗','豬'};bit=lambda z:1<<Z.index(z);mask=lambda v:sum(bit(z) for z in set(v));pb=mask(prev);order=lambda v:[z for z in Z if z in v];ways={}
for m in range(1<<12):
 if m.bit_count()>6:continue
 poly=[1,0,0,0,0,0,0]
 for i,z in enumerate(Z):
  if not(m>>i)&1:continue
  nxt=[0]*7
  for n in range(7):
   for k in range(1,min(len(G[z]),6-n)+1):nxt[n+k]+=poly[n]*comb(len(G[z]),k)
  poly=nxt
 if poly[6]:ways[m]=poly[6]
assert sum(ways.values())==comb(49,6) and len(ways)>1000
def minimum(zs):
 ns=[G[z][0] for z in set(zs)];return {'road_0_1_2':[sum(n%3==k for n in ns) for k in range(3)],'odd_even':[sum(n%2==k for n in ns) for k in (1,0)]}
def settle(x,row):
 got={row[f'z{i}'] for i in range(1,7)};sl=[]
 for label,need in (('single',[x['single']]),('pair',x['pair']),('triple',x['triple'])):
  have=[z for z in need if z in got];missing=[z for z in need if z not in got];sl.append({'name':label,'required':need,'present':have,'missing':missing,'present_count':len(have),'needed_count':len(need),'complete':not missing})
 return {'slots':sl,'complete_columns':sum(v['complete'] for v in sl)}
def force(mins,row):
 ns=[int(row[f'n{i}']) for i in range(1,7)];road=[sum(n%3==k for n in ns) for k in range(3)];par=[sum(n%2==k for n in ns) for k in (1,0)];return {'road':any(road[k]<mins['road_0_1_2'][k] for k in range(3)),'parity':any(par[k]<mins['odd_even'][k] for k in range(2))}
results=[]
for x in d['candidates']:
 show={x['single'],*x['pair'],*x['triple']};assert order(show&prev)==x['previous_333_six_overlap'];sm=bit(x['single']);pm=mask(x['pair']);tm=mask(x['triple']);dist=[0]*4;cond=[[0]*4 for _ in range(7)];cnt=Counter();condn=[Counter() for _ in range(7)]
 for m,w in ways.items():
  s=m&sm==sm;p=m&pm==pm;t=m&tm==tm;k=(m&pb).bit_count();n=s+p+t;dist[n]+=w;cond[k][n]+=w
  for label,v in (('single',s),('pair',p),('triple',t),('pair_and_triple',p and t)):cnt[label]+=w*v;condn[k][label]+=w*v
 ideal={'distribution':dist,**dict(cnt),'both_combinations_incomplete':comb(49,6)-cnt['pair']-cnt['triple']+cnt['pair_and_triple'],'denominator':comb(49,6),'distribution_percent':[100*v/comb(49,6) for v in dist]};conditional=[]
 for k in range(7):
  den=sum(cond[k]);conditional.append({'repeat_count':k,'denominator':den,'distribution':cond[k],**dict(condn[k]),'zero_percent':100*cond[k][0]/den if den else None,'all_percent':100*cond[k][3]/den if den else None})
 mins={label:minimum(zs) for label,zs in [('single',[x['single']]),('pair',x['pair']),('triple',x['triple']),('all',show)]};hist={}
 for w in (35,40,45,60,100,250):
  rr=rows[-w:];vals=[settle(x,r)['complete_columns'] for r in rr];forces={k:[force(mins[k],r) for r in rr] for k in ('single','pair','triple')};hist[str(w)]={'first_period':int(rr[0]['period']),'last_period':2026333,'complete_0_1_2_3':[vals.count(k) for k in range(4)],'road_necessary_failure':{k:sum(y['road'] for y in v) for k,v in forces.items()},'parity_necessary_failure':{k:sum(y['parity'] for y in v) for k,v in forces.items()},'pair_and_triple_road_necessary_failure':sum(forces['pair'][i]['road'] and forces['triple'][i]['road'] for i in range(w))}
 info={z:{'numbers':G[z],'road':G[z][0]%3,'odd_even':'odd' if G[z][0]%2 else 'even','from_previous_six':z in prev} for z in order(show)};result={**x,'shared_pair_triple':order(set(x['pair'])&set(x['triple'])),'shared_single_pair':x['single'] in x['pair'],'shared_single_triple':x['single'] in x['triple'],'formal_distinct':order(show),'formal_code_count':sum(len(G[z]) for z in show),'universe_code_count':sum(len(G[z]) for z in show|set(x['reserves'])),'slot_minimum':mins,'per_sign':info,'uniform_model':ideal,'conditional_repeat':conditional,'posthoc_333':settle(x,rows[-1]),'posthoc_fixed_windows':hist};results.append(result)
 if x['id'] in br['cases']:
  o=br['cases'][x['id']]['overall'];assert all(o[k]==ideal[k] for k in ('distribution','single','pair','triple','pair_and_triple'))
  for i,c in enumerate(br['cases'][x['id']]['conditional']):assert all(c[k]==conditional[i][k] for k in ('distribution','single','pair','triple','pair_and_triple'))
lookup={x['id']:x for x in results};old,new=lookup['KK00'],lookup['KK01'];assert old['uniform_model']['distribution']==new['uniform_model']['distribution']==[5280128,7584632,1113936,5120] and new['slot_minimum']['pair']=={'road_0_1_2':[2,0,0],'odd_even':[1,1]} and new['slot_minimum']['triple']=={'road_0_1_2':[0,1,2],'odd_even':[1,2]} and new['slot_minimum']['all']=={'road_0_1_2':[2,2,2],'odd_even':[3,3]} and new['conditional_repeat'][0]['single']==new['conditional_repeat'][0]['pair']==0 and new['conditional_repeat'][0]['triple']>0 and [y['repeat_count'] for y in new['conditional_repeat'] if y['distribution'][3]]==[2] and new['posthoc_333']['complete_columns']==1 and [s['missing'] for s in new['posthoc_333']['slots']]==[[],['羊'],['鷄','虎','蛇']] and lookup['KK09']['conditional_repeat'][0]['distribution'][0]==lookup['KK09']['conditional_repeat'][0]['denominator'] and lookup['KK10']['posthoc_333']['complete_columns']==lookup['KK11']['posthoc_333']['complete_columns']==2
out={'status':'PASS_EXACT_MODEL_AND_POSTHOC_NOT_A_FORECAST','choice':'KK01','target_334_result_queried_or_used':False,'history_scope':'All fixed windows end at user-confirmed 333; history and designs were known before scoring, windows overlap, candidate identities are related and this is not a blind performance test.','model_scope':'49 equiprobable numbers without replacement, six normal balls, current 2026 identity mapping held fixed without target confirmation. Group-polynomial counts are compared with direct enumeration of all 13,983,816 sets for 9 designs. Hypothetical arithmetic, not actual odds, advantage or profit.','user_333_normal':order(prev),'candidates':results,'selected':new,'baseline_333_actual_structure':old,'input_sha256':{'design':H(Q/'candidate_design.json'),'history':H(S/'data/macau_mark_six_full.csv'),'brute':H(Q/'brute_model.json')}};(Q/'candidate_audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
with (Q/'candidate_comparison.csv').open('x',encoding='utf8',newline='') as f:
 cols=['id','architecture','single','pair','triple','reserve','previous_333_six_overlap','previous_333_formal_kept','pair_roads','triple_roads','zero_ideal_pct','all_ideal_pct','both_pair_triple_incomplete_ideal_pct','possible_all_repeat_counts','posthoc_333_complete_columns','posthoc_last35_zero','posthoc_last40_zero','posthoc_last45_zero','posthoc_45_pair_road_forced_fail','posthoc_45_triple_road_forced_fail','posthoc_45_both_road_forced_fail','scope'];w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
 for x in results:
  v=x['uniform_model'];w.writerow({'id':x['id'],'architecture':x['architecture'],'single':x['single'],'pair':' '.join(x['pair']),'triple':' '.join(x['triple']),'reserve':' '.join(x['reserves']),'previous_333_six_overlap':' '.join(x['previous_333_six_overlap']),'previous_333_formal_kept':' '.join(x['previous_333_formal_overlap']),'pair_roads':str(x['slot_minimum']['pair']['road_0_1_2']),'triple_roads':str(x['slot_minimum']['triple']['road_0_1_2']),'zero_ideal_pct':f"{v['distribution_percent'][0]:.4f}",'all_ideal_pct':f"{v['distribution_percent'][3]:.4f}",'both_pair_triple_incomplete_ideal_pct':f"{100*v['both_combinations_incomplete']/v['denominator']:.4f}",'possible_all_repeat_counts':' '.join(str(y['repeat_count']) for y in x['conditional_repeat'] if y['distribution'][3]),'posthoc_333_complete_columns':x['posthoc_333']['complete_columns'],'posthoc_last35_zero':x['posthoc_fixed_windows']['35']['complete_0_1_2_3'][0],'posthoc_last40_zero':x['posthoc_fixed_windows']['40']['complete_0_1_2_3'][0],'posthoc_last45_zero':x['posthoc_fixed_windows']['45']['complete_0_1_2_3'][0],'posthoc_45_pair_road_forced_fail':x['posthoc_fixed_windows']['45']['road_necessary_failure']['pair'],'posthoc_45_triple_road_forced_fail':x['posthoc_fixed_windows']['45']['road_necessary_failure']['triple'],'posthoc_45_both_road_forced_fail':x['posthoc_fixed_windows']['45']['pair_and_triple_road_necessary_failure'],'scope':'post-hoc/hypothetical, not a forecast'})
print(json.dumps({'status':out['status'],'selected':'KK01','selected_model_percent':[round(v,4) for v in new['uniform_model']['distribution_percent']],'baseline_model_percent':[round(v,4) for v in old['uniform_model']['distribution_percent']],'selected_both_pair_triple_incomplete_pct':round(100*new['uniform_model']['both_combinations_incomplete']/new['uniform_model']['denominator'],4),'selected_posthoc_333':new['posthoc_333'],'historical_zero_35_40_45':{k:[lookup[k]['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)] for k in ('KK00','KK01','KK02','KK03','KK08','KK09','KK10','KK11','KK14')},'historical_45_forced_road':{k:lookup[k]['posthoc_fixed_windows']['45'] for k in ('KK00','KK01','KK02','KK08')},'zero_previous_identity_repeat_model_conditional_zero_percent':{k:round(lookup[k]['conditional_repeat'][0]['zero_percent'],4) for k in ('KK00','KK01','KK02','KK03','KK09')},'target_334_result_queried_or_used':False},ensure_ascii=False,indent=2))
