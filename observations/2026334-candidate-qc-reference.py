#!/usr/bin/env python3
"""Independently recompute all 334 candidate audits with individual-code DP and window recount."""
from pathlib import Path
from collections import Counter,defaultdict
from math import comb
import csv,hashlib,json
R=Path('/home/user');A=R/'archive/task307_333_review_334';Q=A/'analysis';S=A/'stage';I=A/'input';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=J(Q/'candidate_design.json');a=J(Q/'candidate_audit.json');br=J(Q/'brute_model.json');cklog=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 cklog.append(m)
with (S/'data/macau_mark_six_full.csv').open(encoding='utf-8-sig',newline='') as f:rows=sorted(csv.DictReader(f),key=lambda r:int(r['period']))
Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');sign=lambda n:Z[(7-n)%12];bit=lambda z:1<<Z.index(z);mask=lambda v:sum(bit(z) for z in set(v));prev={rows[-1][f'z{i}'] for i in range(1,7)};pm=mask(prev);ck(len(rows)==1064 and max(int(r['period']) for r in rows)==2026333 and prev=={'鼠','牛','龍','馬','狗','豬'} and not d['target_334_result_queried_or_used'],'no 334 outcome in source')
ck(J(I/'structure-continuity.json')['prior_choice']=='fully_disjoint' and d['structure_continuity_sha256']==H(I/'structure-continuity.json') and J(Q/'candidate_design_count_correction.json')['corrected_sha256']==H(Q/'candidate_design.json'),'prior user-authorized layout continued; pre-scoring wording correction preserved')
dp={(0,0):1}
for number in range(1,50):
 b=bit(sign(number));nxt=defaultdict(int,dp)
 for (k,m),v in dp.items():
  if k<6:nxt[(k+1,m|b)]+=v
 dp=nxt
ways={m:v for (k,m),v in dp.items() if k==6};ck(sum(ways.values())==comb(49,6)==13983816==br['denominator'],'independent individual-number DP reaches 49 choose 6')
ck(len(d['candidates'])==len(a['candidates'])==18 and d['choice']==a['choice']=='KK01' and a['input_sha256']['design']==H(Q/'candidate_design.json') and a['input_sha256']['history']==H(S/'data/macau_mark_six_full.csv') and a['input_sha256']['brute']==H(Q/'brute_model.json'),'18 related designs and frozen input hashes')
with (Q/'candidate_comparison.csv').open(encoding='utf8',newline='') as f:tab=list(csv.DictReader(f))
ck(len(tab)==18,'18-row candidate comparison')
for src,x,t in zip(d['candidates'],a['candidates'],tab):
 ck(all(src[k]==x[k] for k in src) and src['id']==t['id'],'candidate '+src['id']+' identities')
 ss=mask([src['single']]);pp=mask(src['pair']);tt=mask(src['triple']);total=[0]*4;cond=[[0]*4 for _ in range(7)];cnt=Counter();sub=[Counter() for _ in range(7)]
 for m,v in ways.items():
  s=m&ss==ss;p=m&pp==pp;tr=m&tt==tt;k=(m&pm).bit_count();n=s+p+tr;total[n]+=v;cond[k][n]+=v
  for key,flag in (('single',s),('pair',p),('triple',tr),('pair_and_triple',p and tr)):cnt[key]+=v*flag;sub[k][key]+=v*flag
 u=x['uniform_model'];ck(total==u['distribution'] and sum(total)==13983816 and all(cnt[k]==u[k] for k in cnt) and u['both_combinations_incomplete']==13983816-cnt['pair']-cnt['triple']+cnt['pair_and_triple'],src['id']+' ideal distribution')
 for k in range(7):
  v=x['conditional_repeat'][k];ck(v['repeat_count']==k and v['denominator']==sum(cond[k]) and v['distribution']==cond[k] and all(v[y]==sub[k][y] for y in cnt),f"{src['id']} conditional old-six repeat {k}")
 show={src['single'],*src['pair'],*src['triple']};univ=show|set(src['reserves']);ck(len(univ)==6 and not show&set(src['reserves']) and set(src['previous_333_six_overlap'])==show&prev and set(x['shared_pair_triple'])==set(src['pair'])&set(src['triple']) and x['shared_single_pair']==(src['single'] in src['pair']) and x['shared_single_triple']==(src['single'] in src['triple']),src['id']+' universe, old intersection and slot sharing')
 if src['architecture']=='fully_disjoint':ck(len(show)==6 and not set(src['pair'])&set(src['triple']) and src['single'] not in set(src['pair'])|set(src['triple']) and not src['reserves'],src['id']+' 6 formal disjoint/no reserve')
 else:ck(src['id']=='KK17' and len(show)==5 and set(src['pair'])&set(src['triple'])=={'虎'} and len(src['reserves'])==1,src['id']+' 332 shared comparison only')
 mins={}
 for label,sg in [('single',[src['single']]),('pair',src['pair']),('triple',src['triple']),('all',list(show))]:
  ns=[next(n for n in range(1,50) if sign(n)==z) for z in set(sg)];mins[label]={'road_0_1_2':[sum(n%3==i for n in ns) for i in range(3)],'odd_even':[sum(n%2==i for n in ns) for i in (1,0)]};ck(x['slot_minimum'][label]==mins[label],src['id']+' '+label+' arithmetic minima')
 for w in (35,40,45,60,100,250):
  dist=[0]*4;road=Counter();parity=Counter();both=0
  for row in rows[-w:]:
   have={row[f'z{i}'] for i in range(1,7)};need={'single':{src['single']},'pair':set(src['pair']),'triple':set(src['triple'])};complete=sum(v<=have for v in need.values());dist[complete]+=1;ns=[int(row[f'n{i}']) for i in range(1,7)];rc=[sum(n%3==j for n in ns) for j in range(3)];pc=[sum(n%2==j for n in ns) for j in (1,0)];bad={k:any(rc[j]<mins[k]['road_0_1_2'][j] for j in range(3)) for k in need}
   for k in need:road[k]+=bad[k];parity[k]+=any(pc[j]<mins[k]['odd_even'][j] for j in range(2))
   both+=bad['pair'] and bad['triple']
  v=x['posthoc_fixed_windows'][str(w)];ck(v['complete_0_1_2_3']==dist and sum(dist)==w and v['road_necessary_failure']==dict(road) and v['parity_necessary_failure']==dict(parity) and v['pair_and_triple_road_necessary_failure']==both,src['id']+' nonblind fixed-window '+str(w))
 have=prev;needs=[[src['single']],src['pair'],src['triple']];sl=x['posthoc_333']['slots'];ck(x['posthoc_333']['complete_columns']==sum(set(v)<=have for v in needs) and all(s['required']==v and s['present']==[z for z in v if z in have] and s['missing']==[z for z in v if z not in have] for s,v in zip(sl,needs)),src['id']+' posthoc 333 counterfactual')
 ck(t['posthoc_333_complete_columns']==str(x['posthoc_333']['complete_columns']) and all(t['posthoc_last'+str(w)+'_zero']==str(x['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0]) for w in (35,40,45)) and t['zero_ideal_pct']==f"{100*total[0]/13983816:.4f}" and t['all_ideal_pct']==f"{100*total[3]/13983816:.4f}" and t['posthoc_45_pair_road_forced_fail']==str(x['posthoc_fixed_windows']['45']['road_necessary_failure']['pair']) and t['posthoc_45_triple_road_forced_fail']==str(x['posthoc_fixed_windows']['45']['road_necessary_failure']['triple']),src['id']+' comparison CSV')
 if src['id'] in br['cases']:
  b=br['cases'][src['id']];ck(b['overall']['distribution']==total and all(b['overall'][k]==cnt[k] for k in cnt) and all(b['conditional'][i]['distribution']==cond[i] and all(b['conditional'][i][k]==sub[i][k] for k in cnt) for i in range(7)),src['id']+' direct 13,983,816-subset enumeration')
lookup={x['id']:x for x in a['candidates']};sel=lookup['KK01'];old=lookup['KK00'];ck(sel['single']=='馬' and sel['pair']==['龍','羊'] and sel['triple']==['鷄','虎','蛇'] and sel['reserves']==[] and set(sel['previous_333_six_overlap'])=={'馬','龍'} and set(sel['previous_333_formal_overlap'])=={'馬','龍','蛇'} and set(sel['added_formal_vs_333'])=={'羊','鷄','虎'} and set(sel['removed_formal_vs_333'])=={'狗','兔','豬'},'selected slots and previous intersections')
ck(old['uniform_model']['distribution']==sel['uniform_model']['distribution']==[5280128,7584632,1113936,5120] and [x['repeat_count'] for x in sel['conditional_repeat'] if x['distribution'][3]]==[2] and sel['uniform_model']['distribution'][3]==5*4**5,'old and new same ideal distribution; all complete exactly two old identities necessary')
ck(sel['posthoc_333']['complete_columns']==1 and [x['missing'] for x in sel['posthoc_333']['slots']]==[[],['羊'],['鷄','虎','蛇']] and lookup['KK10']['posthoc_333']['complete_columns']==lookup['KK11']['posthoc_333']['complete_columns']==2,'333 counterfactual only; alternatives outperform selected on the already-observed 333')
ck([sel['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[12,13,16] and [old['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[11,12,15] and [lookup['KK02']['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0] for w in (35,40,45)]==[9,10,13],'unfavorable selected-vs-baseline-vs-same-six KK02 historical zero counts disclosed')
ck(sel['slot_minimum']['pair']=={'road_0_1_2':[2,0,0],'odd_even':[1,1]} and sel['slot_minimum']['triple']=={'road_0_1_2':[0,1,2],'odd_even':[1,2]} and sel['slot_minimum']['all']=={'road_0_1_2':[2,2,2],'odd_even':[3,3]} and sel['posthoc_fixed_windows']['45']['road_necessary_failure']=={'single':1,'pair':19,'triple':20} and sel['posthoc_fixed_windows']['45']['pair_and_triple_road_necessary_failure']==4,'new pair/triple roads disjoint, but 19/20 automatic single-column road failures in observed 45, 4 simultaneous; not a prediction')
ck(sel['conditional_repeat'][0]['single']==sel['conditional_repeat'][0]['pair']==0 and sel['conditional_repeat'][0]['triple']>0 and lookup['KK09']['conditional_repeat'][0]['distribution'][0]==lookup['KK09']['conditional_repeat'][0]['denominator'] and lookup['KK03']['conditional_repeat'][0]['zero_percent']<sel['conditional_repeat'][0]['zero_percent'],'zero-repeat tradeoff; other allocation may be better conditionally')
forms=[{sel['single']},set(sel['pair']),set(sel['triple'])];ck(all(sum(z in c for c in forms)==1 for z in set.union(*forms)) and all(sum(c<=set.union(*forms)-{z} for c in forms)==2 for z in set.union(*forms)),'one absent formal identity directly breaks only its own column')
ck(not ({n%3 for n in range(1,50) if sign(n) in set(sel['pair'])}&{n%3 for n in range(1,50) if sign(n) in set(sel['triple'])}) and sign(1)==sign(13)==sign(49)=='馬' and 1%3==10%3==1 and 3%3==12%3==0 and 5%3==2%3==2,'no whole-road absence directly breaks both pair and triple; no 1-road does break single and triple')
ck(set(next(c for c in d['candidates'] if c['id']=='KK11')['previous_333_six_overlap'])=={'馬','牛','狗'} and '3个旧身份' in next(c for c in d['candidates'] if c['id']=='KK11')['comparison'],'pre-score corrected KK11 previous identities')
out={'status':'PASS','checks_count':len(cklog),'checks':cklog,'audit_sha256':H(Q/'candidate_audit.json'),'design_sha256':H(Q/'candidate_design.json'),'brute_sha256':H(Q/'brute_model.json'),'target_334_result_queried_or_used':False,'scope':'Independent individual-code dynamic programming, direct enumeration for nine cases and nonblind history recount; no official source, target mapping, timing or future accuracy guarantee.'};p=Q/'candidate_independent_qc.json';assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','checks_count':len(cklog),'target_334_result_queried_or_used':False},ensure_ascii=False,indent=2))
