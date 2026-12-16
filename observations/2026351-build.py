#!/usr/bin/env python3
"""Settle 2026350, rebuild the 2026351 v5.0 candidate, then reapply its source review."""
from __future__ import annotations
import argparse,csv,hashlib,html,json,math,re,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations';PRE=ROOT/'pre-registration'
BASE=OBS/'2026350-all7-draws.csv';OUT=OBS/'2026351-all7-draws.csv'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP={'鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
     '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
     '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
WINDOWS=[10,20,35,40,45,60,100,250]
AGE_BLOCKS=[('0–9',10),('10–19',10),('20–29',10),('30–34',5),('35–39',5),('40–44',5)]
RESULT={'period':2026350,'date':'2026-12-16','datetime':'2026-12-16 21:32:32',
 'source':'user_provided_screenshot_issue_and_datetime_visible','numbers':[15,39,37,7,23,20,17],
 'zodiacs':['龍','龍','馬','鼠','猴','豬','虎']}
MANUAL={'target_period':2026351,'analysis_cutoff_period':2026350,
 'universe_zodiacs':['馬','龍','狗','鷄','牛','鼠'],'top_zodiac':'馬',
 'A_zodiac':'龍','B_zodiac':'狗','C_zodiac':'鷄','D_zodiac':'牛',
 'pair_zodiacs':['龍','狗'],'triple_zodiacs':['龍','鷄','牛'],
 'display_zodiacs':['馬','龍','狗','鷄','牛'],'reserve_zodiacs':['鼠'],
 'top_overlap_mode':'coverage'}
SLOT_RATIONALE={
 'top':'馬作为独立Top：5码按4码等效标准化后，W45、W60、W250支持；W35/W40球差轻负、W100负向为反证。W45路线前二占比45.7%，相对分散。它的单栏基线高于四码肖只是码数差异，不是预测优势。',
 'A':'龍改作共享A：W10/W20为+0/+1、+2/+2；W35/W40/W45为+3/0、+6/+2、+12/+6，W60与W250也正向。W100负向，且W45前二路线占66.7%为集中风险。A同时进入二、三肖，缺席会令两栏都不完整。',
 'B':'狗作二肖B：W35/W40/W45为+8/+6、+16/+10、+14/+8，W60/W100亦正；W10/W20分别-2/-4、-4/-1，近端减速，W250球差仅+1，须防中窗延续假设。',
 'C':'鷄作三肖C：W40/W45为+5/+5、+6/+3，W60、W100、W250偏正；W35与W20偏负。46号路线13/34球，保留路线集中风险。',
 'D':'牛作三肖D：W20 +6/+5，W35/W40/W45分别+6/+7、+2/+4、+2/+5；W10 -1/-2、W60 -5/-3、W250 -3/+3为反向，窗口不一致。W45四路分布较均匀。',
 'reserve':'鼠作为唯一未展示替补：W35/W40球数+3/+0、+11/+4，W250 +19/+9；W45出现期差-2、W100双负，31/43路线占60%，不作为展示栏位。'
}
REASONS={
 '鼠':'保留为唯一替补。W35/W40/W250有支持，但W45出现期差-2、W100双负，且19/31路线占W45球数60%；不能把本期07命中当成选肖理由。',
 '牛':'入选D。W20至W45为正，W45出镜面+5；W10与W60球/出镜回落，W250球差负，信号有冲突，保留在三肖而不作共享A。',
 '虎':'拒绝。虽然本期开奖17虎、且为PREV身份，但W40/W45分别-11/-7、-17/-13，W60仍-16/-13；短端改善不足以逆转主窗弱势。',
 '兔':'拒绝。W20 +3/+3，W35/W40/W45仍-10/-6、-11/-9、-6/-6；长窗近中性，当前主窗未恢复。',
 '龍':'入选A。W10/W20和W35/W40/W45同步偏正，W60/W250支持；W100负向、两条路线占66.7%是显著反证。PREV两球只按一个身份计，不作重复配额。',
 '蛇':'拒绝。W35/W40/W45均负，虽W60转正、W250大幅负，时间尺度背离；近期未呈现足够的主窗修复。',
 '馬':'展示并作独立Top。5码校准后W45/W60/W250支持，W35/W40球差轻负、W100负向；路线相对分散，不因上期命中而加权。',
 '羊':'拒绝。W35略正、W40近零、W45转负，W250 -38/-17；短端也未形成稳定同向证据。',
 '猴':'拒绝。尽管W10/W20为正且本期23猴，W40/W45与W60/W100/W250持续负向；11/47路线集中，不能追逐最近一期命中。',
 '鷄':'展示·C。W40/W45和W60/W100/W250偏正；W20/W35为负，46号占W45约38.2%，有路线集中风险。',
 '狗':'展示·B。W35/W40/W45及W60/W100持续强正；W10/W20为负、W250球差接近零，近端减速必须保留为反证。',
 '豬':'拒绝。虽本期20豬且W100为正，W20、W35/W40/W45与W60连续偏负，W250球差也负；不因单期命中改写中窗判断。'
}
PREV_RATIONALE={
 '鼠':'上一期一球身份；留在Universe作替补。W35/W40/W250球数支持，但W45出镜差和W100偏弱、路线集中，故不展示。',
 '虎':'上一期一球身份；本期开出不构成保留理由。W40/W45/W60主窗持续负，拒绝。',
 '龍':'上一期两球但只算一个PREV身份；W10至W45变化偏正并作共享A，同时披露W100逆向和路线集中。',
 '馬':'上一期一球身份；独立Top由W45/W60/W250和路线宽度支持，不设连肖配额。',
 '猴':'上一期一球身份；近两窗改善但W40之后及长窗仍弱，拒绝追逐单期结果。',
 '豬':'上一期一球身份；本期开出20但主窗和W250偏负，拒绝追逐。'
}

def sha_bytes(data):return hashlib.sha256(data).hexdigest()
def sha_file(path):return sha_bytes(Path(path).read_bytes())
def readj(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def writej(path,obj):Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def qhit(k):return 1-math.comb(49-k,7)/math.comb(49,7)
def fmtpct(p):return f'{p*100:.6f}%'
def code_str(codes):return ' '.join(f'{n:02d}' for n in codes)

def read_base():
 with BASE.open(encoding='utf-8-sig',newline='') as f:
  r=csv.DictReader(f);fields=r.fieldnames
  expected=['period','date','source']+[f'ball_{i}' for i in range(1,8)]+[f'zodiac_{i}' for i in range(1,8)]+['distinct_zodiacs','repeat_extra_balls']
  assert fields==expected
  rows=[]
  for raw in r:
   rows.append({'period':int(raw['period']),'date':raw['date'],'source':raw['source'],
    'numbers':[int(raw[f'ball_{i}']) for i in range(1,8)],
    'zodiacs':[raw[f'zodiac_{i}'] for i in range(1,8)]})
 assert len(rows)==1080 and rows[-1]['period']==2026349
 assert all(rows[i]['period']<rows[i+1]['period'] for i in range(len(rows)-1))
 return fields,rows

def validate_result():
 assert RESULT['numbers']==[15,39,37,7,23,20,17]
 assert RESULT['zodiacs']==['龍','龍','馬','鼠','猴','豬','虎']
 for n,z in zip(RESULT['numbers'],RESULT['zodiacs']):assert n in MAP[z],(n,z)
 assert len(set(RESULT['numbers']))==7

def write_input(fields,rows):
 with OUT.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
  for r in rows:
   d={'period':r['period'],'date':r['date'],'source':r['source']}
   for i,(n,z) in enumerate(zip(r['numbers'],r['zodiacs']),1):d[f'ball_{i}']=n;d[f'zodiac_{i}']=z
   d['distinct_zodiacs']=len(set(r['zodiacs']));d['repeat_extra_balls']=7-len(set(r['zodiacs']))
   w.writerow(d)

def count(part,z):return sum(r['zodiacs'].count(z) for r in part),sum(z in r['zodiacs'] for r in part)

def compute_metrics(rows):
 wins={};q4=qhit(4)
 for n in WINDOWS:
  cur=rows[-n:];prev=rows[-2*n:-n];assert len(cur)==len(prev)==n
  rec={'current_periods':[cur[0]['period'],cur[-1]['period']],'previous_periods':[prev[0]['period'],prev[-1]['period']],'zodiacs':{}}
  for z in ORDER:
   cb,ca=count(cur,z);pb,pa=count(prev,z);k=len(MAP[z])
   rec['zodiacs'][z]={'code_count_2026':k,'current_balls':cb,'previous_balls':pb,'delta_balls':cb-pb,
    'current_appearance_periods':ca,'previous_appearance_periods':pa,'delta_appearance_periods':ca-pa,
    'four_code_equivalent_delta_balls':round((cb-pb)*4/k,6),
    'four_code_equivalent_delta_appearance_periods':round((ca-pa)*q4/qhit(k),6)}
  wins[str(n)]=rec
 ages={}
 for z in ORDER:
  end=len(rows);blocks={}
  for label,size in AGE_BLOCKS:
   part=rows[end-size:end];b,a=count(part,z)
   blocks[label]={'periods':[part[0]['period'],part[-1]['period']],'draws':size,'balls':b,'appearance_periods':a};end-=size
  ages[z]=blocks
 routes=[];summary={}
 for z in ORDER:
  bynum={};gaps={}
  for num in MAP[z]:
   vals={f'w{n}_balls':sum(num in r['numbers'] for r in rows[-n:]) for n in WINDOWS}
   occ=[i for i,r in enumerate(rows) if num in r['numbers']]
   gap=len(rows)-1-occ[-1] if occ else None;last=rows[occ[-1]]['period'] if occ else None
   routes.append({'zodiac':z,'number':num,**vals,'last_hit_period':last,'gap_draws_as_of_350':gap})
   bynum[num]=vals['w45_balls'];gaps[num]=gap
  total=sum(bynum.values());top2=sum(sorted(bynum.values(),reverse=True)[:2])
  summary[z]={'window_45_ball_counts_by_number':{str(n):bynum[n] for n in MAP[z]},'window_45_total_balls':total,
   'top_two_route_share':round(top2/total,6) if total else 0,'routes_gap_at_least_10':sum(g is None or g>=10 for g in gaps.values()),
   'route_gaps_draws':{str(n):gaps[n] for n in MAP[z]}}
 return {'schema_version':'2026351-v5-fluctuation-ledger-v1','target_period':2026351,'analysis_cutoff_period':2026350,
  'input_rows':len(rows),'latest_period':rows[-1]['period'],
  'counting':'All seven balls count individually; zodiac appearance identities deduplicate within each draw.',
  'windows':wins,'last_45_age_blocks':ages,'routes':summary,
  'calibration':{'basis':'Normalize a 5-number zodiac to a four-number equivalent on the 2026 map.',
   'balls':'delta_balls * 4/k, where k is zodiac number count.',
   'appearance_periods':'delta_periods * q(4)/q(k), q(k)=1-C(49-k,7)/C(49,7), with seven draws from 49.',
   'scope':'W35/W40/W45 primary; W10/W20 short end; W60/W100/W250 context; descriptive, not predictive.'}},routes

def exact_model(top,A,B,C,D):
 denom=math.comb(49,7);ways=[0,0,0,0];lines={'top':0,'pair':0,'triple':0};sizes=[len(MAP[z]) for z in ORDER]
 def visit(i,left,weight,counts):
  if i==len(ORDER):
   if left:return
   present={ORDER[j] for j,x in enumerate(counts) if x}
   hits=(top in present,A in present and B in present,A in present and C in present and D in present)
   ways[sum(hits)]+=weight
   for key,hit in zip(('top','pair','triple'),hits):
    if hit:lines[key]+=weight
   return
  for x in range(min(sizes[i],left)+1):visit(i+1,left-x,weight*math.comb(sizes[i],x),counts+[x])
 visit(0,7,1,[]);assert sum(ways)==denom
 return {'denominator':denom,
  'distribution_complete_columns_0_1_2_3':{str(i):{'ways':ways[i],'probability':ways[i]/denom,'percent':100*ways[i]/denom} for i in range(4)},
  'individual_column_completion':{k:{'ways':v,'probability':v/denom,'percent':100*v/denom} for k,v in lines.items()}}

def make_candidate(rows,metrics,routes):
 U=MANUAL['universe_zodiacs'];display=MANUAL['display_zodiacs']
 pool=[]
 for z in [MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'],*MANUAL['reserve_zodiacs']]:
  if z not in pool:pool.append(z)
 dc=sorted(n for z in display for n in MAP[z]);uc=sorted(n for z in U for n in MAP[z]);pc=sorted(n for z in pool for n in MAP[z])
 selected=exact_model(MANUAL['top_zodiac'],MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'])
 concentrated=exact_model(MANUAL['B_zodiac'],MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'])
 denom=math.comb(49,7);prev=rows[-1];ids=sorted(set(prev['zodiacs']),key=ORDER.index)
 prob_d=1-math.comb(49-len(dc),7)/denom;prob_u=1-math.comb(49-len(uc),7)/denom
 reserve_only=math.comb(49-len(dc),7)-math.comb(49-len(uc),7)
 selection={'universe_zodiacs':U,'top_zodiac':MANUAL['top_zodiac'],'A_zodiac':MANUAL['A_zodiac'],'B_zodiac':MANUAL['B_zodiac'],
  'C_zodiac':MANUAL['C_zodiac'],'D_zodiac':MANUAL['D_zodiac'],'pair_zodiacs':MANUAL['pair_zodiacs'],'triple_zodiacs':MANUAL['triple_zodiacs'],
  'display_zodiacs':display,'reserve_zodiacs':MANUAL['reserve_zodiacs'],'display_identity_count':len(display),
  'display_previous_identity_count':len(set(display)&set(ids)),'universe_previous_identity_count':len(set(U)&set(ids)),
  'top_overlap_mode':'coverage','top_separate_from_A_to_D':MANUAL['top_zodiac'] not in [MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'],],
  'shared_A_risk':'龍 is shared by pair and triple; if 龍 is absent, both combination columns are incomplete.',
  'display_codes_sorted':dc,'display_code_count':len(dc),'universe_codes_sorted':uc,'universe_code_count':len(uc),
  'pool_zodiacs_v5':pool,'pool_codes_sorted_v5':pc,'number_codes_2026_map':{z:MAP[z] for z in U}}
 candidate={'schema_version':'2026351-v5-manual-candidate-v1','status':'conditional_manual_candidate_nonofficial',
  'target_period':2026351,'analysis_cutoff_period':2026350,
  'input_commitment':{'path':'observations/2026351-all7-draws.csv','rows':len(rows),'latest_period':2026350,'sha256':sha_file(OUT)},
  'source_status':{'period_350':'User-provided screenshot with issue and displayed draw datetime; seven ordered numbers transcribed; no independent endpoint cross-check claimed.',
   'historical_provenance':'Original 2026350 release and prior archives are preserved in their period-specific frozen snapshots.'},
  'method':{'policy':'website manual-selection v5.0; all twelve zodiac identities reviewed before six-member Universe and roles are fixed.',
   'windows':WINDOWS,'comparison':'Current N rows versus immediately preceding non-overlapping N rows, ordered by data rows.',
   'counting':'All seven balls count; repeated balls count individually; zodiac appearances deduplicate within each draw.',
   'calibration':metrics['calibration'],'no_composite_score_or_lottery':True,
   'prev_definition':'Distinct identities among all seven balls, including special; review marker only, no quota.'},
  'previous_draw':{'period':2026350,'date':RESULT['date'],'datetime':RESULT['datetime'],'numbers':prev['numbers'],'zodiacs':prev['zodiacs'],
   'distinct_identities':ids,'ball_counts_by_zodiac':{z:prev['zodiacs'].count(z) for z in ORDER}},
  'selection':selection,
  'manual_architecture_comparison':{'selected_coverage_top_馬':selected,'concentrated_alternative_top_狗':concentrated,
   'concentrated_alternative_display_zodiacs':['龍','狗','鷄','牛'],'concentrated_alternative_reserves':['馬','鼠'],
   'interpretation':'Coverage versus concentration changes overlap among columns; neither is an overall prediction advantage.'},
  'probability_audit':{'uniform_model':'Uniform 7-number subset from 49; exact structural baseline only.','denominator':denom,
   'selected_distribution':selected['distribution_complete_columns_0_1_2_3'],'selected_individual_columns':selected['individual_column_completion'],
   'concentrated_alternative_distribution':concentrated['distribution_complete_columns_0_1_2_3'],
   'display_code_count':len(dc),'universe_code_count':len(uc),'display_any_number_probability':prob_d,'universe_any_number_probability':prob_u,
   'reserve_incremental_ways':reserve_only,'reserve_incremental_probability':reserve_only/denom,
   'shared_A_absence_ways':math.comb(49-len(MAP[MANUAL['A_zodiac']]),7),
   'shared_A_absence_probability':math.comb(49-len(MAP[MANUAL['A_zodiac']]),7)/denom,
   'observed_350_failure_reassessment':'Pair and triple shared 牛 and both failed when 牛 was absent; for this manual review the shared A moves to 龍 based on W10–W45 support. Shared-A common-mode risk remains.'},
  'limitations':['Historical windows are descriptive and overlapping, not independent evidence.','No past pattern changes fair independent draw odds.',
   'The 2026350 result comes directly from the user-provided screenshot.']}
 return candidate

def make_decisions(candidate,metrics):
 s=candidate['selection'];prev=set(candidate['previous_draw']['distinct_identities']);roles={s['top_zodiac']:'top',s['A_zodiac']:'A',s['B_zodiac']:'B',s['C_zodiac']:'C',s['D_zodiac']:'D'};reviews={}
 for z in ORDER:
  status='displayed' if z in s['display_zodiacs'] else ('universe_reserve' if z in s['universe_zodiacs'] else 'not_selected')
  reviews[z]={'status':status,'slot_role':roles.get(z),'previous_draw_identity':z in prev,
   'previous_draw_ball_count':candidate['previous_draw']['ball_counts_by_zodiac'][z],
   'window_deltas':{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in WINDOWS},
   'age_blocks_last_45':metrics['last_45_age_blocks'][z],'route_summary_last_45':metrics['routes'][z],
   'manual_reason':REASONS[z]}
 return {'schema_version':'manual-site-decision-v5.0-351','target_period':2026351,'analysis_cutoff_period':2026350,
  'source_report':'observations/2026351-analysis.md','source_note':'observations/2026351-source-note.json',
  'input_commitment':candidate['input_commitment'],'method':'Manual v5.0: twelve-zodiac review; W35/W40/W45 primary, W10/W20 short, W60/W100/W250 context; no composite score or ranking.',
  'universe_zodiacs':s['universe_zodiacs'],'top_zodiac':s['top_zodiac'],'A_zodiac':s['A_zodiac'],'B_zodiac':s['B_zodiac'],
  'C_zodiac':s['C_zodiac'],'D_zodiac':s['D_zodiac'],'pair_zodiacs':s['pair_zodiacs'],'triple_zodiacs':s['triple_zodiacs'],
  'display_zodiacs':s['display_zodiacs'],'reserve_zodiacs':s['reserve_zodiacs'],'top_overlap_mode':'coverage',
  'observed_350_failure_review':{'original_shared_A':'牛','A_absent_in_350':True,'next_shared_A':'龍',
   'reason':'350 pair and triple shared 牛 and failed together; 351 keeps the v5.0 structure but reassesses the shared identity from updated windows. This does not remove common-mode risk.'},
  'universe_rationale':'六肖取馬、龍、狗、鷄、牛、鼠：馬的校准后W45/W60/W250与分散路线、龍的W10–W60转强、狗的主窗强度、鷄的W40/W45/长窗、牛的W20–W45和鼠的W35/W40/W250构成选择依据；鼠仅替补。反向窗均保留。',
  'slot_rationale':SLOT_RATIONALE,'reserve_rationale':{'鼠':SLOT_RATIONALE['reserve']},
  'previous_draw_review':{'period':2026350,'distinct_identities':candidate['previous_draw']['distinct_identities'],
   'ball_counts':candidate['previous_draw']['ball_counts_by_zodiac'],'identity_count':len(prev),'no_fixed_carryover_quota':True,
   'zodiac_by_zodiac':{z:PREV_RATIONALE[z] for z in candidate['previous_draw']['distinct_identities']}},
  'nonselected_zodiac_rationale':{z:REASONS[z] for z in ORDER},'zodiac_review':reviews,
  'derived_v5_groups':{'display':s['display_zodiacs'],'pool_A_to_D_then_reserve':s['pool_zodiacs_v5'],
   'display_codes_sorted':s['display_codes_sorted'],'pool_codes_sorted':s['pool_codes_sorted_v5'],
   'union_codes_sorted':s['universe_codes_sorted'],'union_equals_universe':set(s['display_zodiacs'])|set(s['pool_zodiacs_v5'])==set(s['universe_zodiacs'])},
  'audit_status':'PASS: all 12 identities reviewed; all 6 PREV identities individually adjudicated; five display identities and one reserve; no PREV quota or composite rank.'}

def settle_350(rows):
 old=readj(OBS/'2026350-candidate.json')['selection'];r=rows[-1];ids=set(r['zodiacs']);nums=set(r['numbers'])
 def col(selection):
  hits=[z for z in selection if z in ids]
  return {'selection':selection,'hits':hits,'missed':[z for z in selection if z not in ids],
   'hit_identity_count':len(hits),'identity_count':len(selection),'complete_column':len(hits)==len(selection)}
 d=set(old['display_codes_sorted']);u=set(old['universe_codes_sorted'])
 return {'schema_version':'2026350-settlement-of-published-candidate-v1','target_period':2026350,
  'candidate_source':'The unchanged published observations/2026350-candidate.json; original release is frozen under observations/archive/2026350-release-snapshot/.',
  'result':{'period':2026350,'displayed_date':RESULT['date'],'displayed_datetime':RESULT['datetime'],
   'issue_and_datetime_visible_in_user_screenshot':True,'numbers':r['numbers'],'main_six':r['numbers'][:6],
   'special_number':r['numbers'][6],'zodiacs':r['zodiacs'],'distinct_zodiacs':sorted(ids,key=ORDER.index),
   'distinct_zodiac_count':len(ids),'repeat_extra_balls':7-len(ids),
   'source_status':'transcribed from user-provided screenshot; no independent endpoint cross-check claimed'},
  'settlement':{'top':col([old['top_zodiac']]),'pair':col(old['pair_zodiacs']),'triple':col(old['triple_zodiacs']),
   'universe':col(old['universe_zodiacs']),'display':col(old['display_zodiacs']),'reserve':col(old['reserve_zodiacs']),
   'display_number_hits':[n for n in r['numbers'] if n in d],'display_number_hit_count':sum(n in d for n in r['numbers']),'display_number_count':len(d),
   'universe_number_hits':[n for n in r['numbers'] if n in u],'universe_number_hit_count':sum(n in u for n in r['numbers']),'universe_number_count':len(u),
   'pair_complete':all(z in ids for z in old['pair_zodiacs']),'triple_complete':all(z in ids for z in old['triple_zodiacs'])},
  'transition_349_to_350':{'previous_zodiacs':sorted(set(rows[-2]['zodiacs']),key=ORDER.index),
   'current_zodiacs':sorted(ids,key=ORDER.index),'shared_identities':sorted(set(rows[-2]['zodiacs'])&ids,key=ORDER.index),
   'shared_identity_count':len(set(rows[-2]['zodiacs'])&ids),'same_number_overlap':sorted(set(rows[-2]['numbers'])&nums),
   'repeated_current_identity_ball_positions':[z for z in r['zodiacs'] if r['zodiacs'].count(z)>1]},
  'interpretation':'Retrospective settlement of the unchanged published 2026350 candidate; descriptive, not an accuracy guarantee.'}

def write_input_and_ledgers(fields,rows,metrics,routes):
 write_input(fields,rows)
 with (OBS/'2026351-zodiac-ledger.csv').open('w',encoding='utf-8',newline='') as f:
  cols=['zodiac','code_count_2026']
  for n in WINDOWS:
   cols += [f'w{n}_current_balls',f'w{n}_previous_balls',f'w{n}_delta_balls',f'w{n}_current_periods',f'w{n}_previous_periods',f'w{n}_delta_periods']
   if n in (35,40,45):cols += [f'w{n}_cal4_ball_delta',f'w{n}_cal4_period_delta']
  cols += ['w45_top2_route_share','w45_routes_gap_at_least_10']
  w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader()
  for z in ORDER:
   row={'zodiac':z,'code_count_2026':len(MAP[z])}
   for n in WINDOWS:
    x=metrics['windows'][str(n)]['zodiacs'][z]
    for k in ('current_balls','previous_balls','delta_balls','current_appearance_periods','previous_appearance_periods','delta_appearance_periods'):
     field={'current_appearance_periods':'current_periods','previous_appearance_periods':'previous_periods','delta_appearance_periods':'delta_periods'}.get(k,k)
     row[f'w{n}_{field}']=x[k]
    if n in (35,40,45):
     row[f'w{n}_cal4_ball_delta']=x['four_code_equivalent_delta_balls'];row[f'w{n}_cal4_period_delta']=x['four_code_equivalent_delta_appearance_periods']
   row['w45_top2_route_share']=metrics['routes'][z]['top_two_route_share'];row['w45_routes_gap_at_least_10']=metrics['routes'][z]['routes_gap_at_least_10'];w.writerow(row)
 with (OBS/'2026351-number-routes.csv').open('w',encoding='utf-8',newline='') as f:
  cols=['zodiac','number']+[f'w{n}_balls' for n in WINDOWS]+['last_hit_period','gap_draws_as_of_350']
  w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader();w.writerows(routes)

def write_source():
 folder=OBS/'archive/2026351-sources';folder.mkdir(parents=True,exist_ok=True)
 src=Path('/home/user/uploads/image-10.png');dest=folder/'2026350-result-user-screenshot.png'
 if src.is_file():shutil.copy2(src,dest)
 elif not dest.is_file():raise FileNotFoundError('2026350 screenshot attachment is missing')
 digest=sha_file(dest)
 note={'target_period':2026351,'analysis_cutoff_period':2026350,
  'period_350_result':{'source_kind':'user_provided_screenshot','attachment_name':'image-10.png','archived_path':'observations/archive/2026351-sources/2026350-result-user-screenshot.png',
   'screenshot_sha256':digest,'issue_visible':True,'displayed_issue':'2026350','displayed_draw_datetime':RESULT['datetime'],
   'numbers_in_display_order':RESULT['numbers'],'zodiacs_in_display_order':RESULT['zodiacs'],
   'transcription_matches_2026_zodiac_map':True,'independent_endpoint_crosscheck':False},
  'interpretation':'The user screenshot is the direct source for period 2026350; its seven ordered balls and zodiac labels were transcribed and checked against the project 2026 map. The exact image bytes are retained.',
  'no_chart_banner_added':True}
 writej(OBS/'2026351-source-note.json',note)
 with (OBS/'2026351-user-input-audit.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['period','screenshot_sha256','issue_visible','datetime_visible','transcription','map_check','independent_crosscheck'],lineterminator='\n');w.writeheader()
  w.writerow({'period':2026350,'screenshot_sha256':digest,'issue_visible':'yes','datetime_visible':'yes',
   'transcription':'15龍,39龍,37馬,07鼠,23猴,20豬 + 17虎','map_check':'all seven number-zodiac pairs match the project 2026 map','independent_crosscheck':'not performed; user screenshot is source'})

def write_settlement_files(st):
 writej(OBS/'2026350-settlement.json',st);s=st['settlement'];r=st['result']
 md=f'''# 2026350 已发布候选结算\n\n> 对应已发布且未改写的 [`2026350-candidate.json`](2026350-candidate.json)。原候选、预注册、审计与发布SHA已完整冻结在[2026350原发布快照](archive/2026350-release-snapshot/README.md)。\n\n## 用户截图转录\n\n截图显示2026350期、开奖时间`{r['displayed_datetime']}`：`15龍、39龍、37馬、07鼠、23猴、20豬 + 17虎`。七球共6个不同生肖身份；龍重复一球。截图副本SHA见[来源记录](2026351-source-note.json)。\n\n## 原350候选结算\n\n|项目|原选择|命中|结果|\n|---|---|---|---:|\n|Top|馬|馬|1/1，完整|\n|二肖|牛＋狗|无|0/2，不完整|\n|三肖|牛＋龍＋鷄|龍|1/3，不完整|\n|六肖Universe|馬、牛、狗、龍、鷄、鼠|馬、龍、鼠|3/6|\n|展示五肖|馬、牛、狗、龍、鷄|馬、龍|2/5|\n|未展示替补|鼠|鼠|1/1|\n|展示21码|原21码|15、37、39|3/21|\n|Universe 25码|原25码|07、15、37、39|4/25|\n\n生肖命中按身份去重，号码命中逐球计（包含特码）。2026350复盘与失败原因见[完整分析](2026351-analysis.md)。这是描述性结算，不代表预测或收益保证。\n\n## 相邻期对照\n\n349→350共享生肖身份：`{'、'.join(st['transition_349_to_350']['shared_identities'])}`（{st['transition_349_to_350']['shared_identity_count']}个）；相同号码：`{'、'.join(map(str,st['transition_349_to_350']['same_number_overlap'])) or '无'}`。\n'''
 (OBS/'2026350-settlement.md').write_text(md,encoding='utf-8')

def render_analysis(candidate,metrics,decisions,settlement,previous_metrics):
 s=candidate['selection'];p=candidate['probability_audit'];ss=settlement['settlement'];res=settlement['result'];prev=candidate['previous_draw']
 rows=[]
 for n in WINDOWS:
  x=metrics['windows'][str(n)]
  rows.append(f"|{n}|{x['previous_periods'][0]}–{x['previous_periods'][1]}|{x['current_periods'][0]}–{x['current_periods'][1]}|")
 md='''# 2026351 v5.0人工候选与2026350失败复盘\n\n## 数据与计数口径\n\n- 截点2026350，目标2026351；底表1081行，完整七球。350结果按用户截图记录：`15龍、39龍、37馬、07鼠、23猴、20豬 + 17虎`。来源与截图SHA见[来源记录](2026351-source-note.json)和[截图副本](archive/2026351-sources/2026350-result-user-screenshot.png)。\n- 延用v5.0：每期七球逐球计数、期内生肖出镜去重；W35/W40/W45为主，W10/W20短端，W60/W100/W250背景；45期年龄分块、逐号码路线复核；不合成总分、不自动排序、不摇号。五码生肖按4码等效校准只作描述。\n\n### 窗口端点\n\n|N|前一组|当前组|\n|---:|---|---|\n'''+ '\n'.join(rows)+'''\n\n窗口相互重叠，不能把多个正窗口当成独立证据。\n\n## 1. 原2026350候选结算\n\n截图结果包含六个不同生肖身份；龍出现两球。原候选Top馬命中，二肖与三肖均未完整，详细机器结果见[结算JSON](2026350-settlement.json)。\n\n|项目|选择|命中|结算|\n|---|---|---|---:|\n|Top|馬|馬|1/1，完整|\n|二肖|牛＋狗|无|0/2，不完整|\n|三肖|牛＋龍＋鷄|龍|1/3，不完整|\n|六肖|馬、牛、狗、龍、鷄、鼠|馬、龍、鼠|3/6|\n|展示五肖|馬、牛、狗、龍、鷄|馬、龍|2/5|\n|替补鼠|鼠|鼠|1/1|\n|展示码|21码|15、37、39|3/21|\n|Universe码|25码|07、15、37、39|4/25|\n\n### 展示位与六肖池的边界\n\n鼠本身并未漏出350六肖Universe：它位于未展示替补，且本期07命中，所以Universe实际为3/6、替补1/1；但鼠不在展示五肖内，故展示栏只有2/5、21码也不含07。这是coverage宽度与展示位取舍的结果，不是六肖池完全漏掉鼠。若仅用21码命中数或只报Top，会掩盖这项展示层失手。\n\n## 2. 重点：350候选未完整命中的原因\n\n### 结构性共同失手：共享A“牛”缺席\n\n原350 pair为牛＋狗，triple为牛＋龍＋鷄；牛是共享A。实际开奖号码身份为`'''+ '、'.join(res['distinct_zodiacs'])+'''`，没有牛或狗；所以pair为0/2。triple只命中龍，为1/3。**牛缺席单独就足以同时令两栏不完整**，这不是号码转录问题，而是共享锚点的共同风险；原350分析已披露此结构（[原报告](2026350-analysis.md)）。本轮调整共享A为龍，但结构仍共享A，风险并没有消失。\n\n### 中窗强势压过短端减速\n\n锁定350时，牛的W20/W35/W40/W45分别为+8/+7、+8/+9、+1/+3、+3/+6；但W10为0/-1，W60为-5/-3，W250球差为-3。狗的W35/W40/W45很强（+12/+8、+16/+10、+14/+8），但W10为0/-2、W20为-4/-1，近端已经减速。人工取舍更倚重W35–W45，实际下一期牛、狗均未出现。可以复盘为**时间窗权重判断的风险**，但单期缺席不能证明中窗本身无效。\n\n### 命中并非全盘归零：号码覆盖与肖栏是不同指标\n\nTop馬为1/1，龍也在原三肖/六肖中；21码逐球命中15、37、39共3码，25码命中07、15、37、39共4码。均匀7/49基线下，21码的期望逐球命中数是`7×21/49=3`，25码是`7×25/49≈3.57`；本期分别为3与4，接近该基线。号码覆盖不能替代pair/triple完整命中。尤其15与39是同一生肖龍：两个号码只算一个生肖身份。\n\n### 结论与下一期处理\n\n这次主要失手落在pair、triple与展示肖的身份覆盖，不是7个号码全无覆盖。任何单期结果都可能偏离历史窗口；当前8个窗口彼此重叠，不构成8次独立验证。不会因一次失手机械地把牛、狗永久剔除，也不会把刚开的虎、猴、豬自动追进候选。351仍逐一复核12肖；共享A从牛改为龍，是依照更新后W10–W45信号作出的人工角色调整，不是事后胜率优化，也不保证改善。\n\n## 3. 更新后的十二肖波动\n\n每格是当前N期减紧邻此前N期的`球差/出镜期差`；W35/W40/W45另列4码等效值。\n\n|生肖|W10|W20|W35原始/校准|W40原始/校准|W45原始/校准|W60|W100|W250|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|'''
 for z in ORDER:
  vals=[]
  for n in WINDOWS:
   x=metrics['windows'][str(n)]['zodiacs'][z]
   q=f"{x['delta_balls']:+d}/{x['delta_appearance_periods']:+d}"
   if n in (35,40,45):q+=f" / {x['four_code_equivalent_delta_balls']:+.2f}/{x['four_code_equivalent_delta_appearance_periods']:+.2f}"
   vals.append(q)
  md+=f"\n|{z}|"+'|'.join(vals)+'|'
 md+='''\n\n### 主窗水平（当前/前一段）\n\n|生肖|W35球|W35出镜|W40球|W40出镜|W45球|W45出镜|\n|---|---:|---:|---:|---:|---:|---:|'''
 for z in ORDER:
  vals=[]
  for n in (35,40,45):
   x=metrics['windows'][str(n)]['zodiacs'][z];vals.extend([f"{x['current_balls']}/{x['previous_balls']}",f"{x['current_appearance_periods']}/{x['previous_appearance_periods']}"])
  md+=f"\n|{z}|"+'|'.join(vals)+'|'
 md+='''\n\n### 最近45期年龄块与路线\n\n每格`球数/出镜期`，年龄从最新期向前分段。\n\n|生肖|0–9|10–19|20–29|30–34|35–39|40–44|W45各号码球数|前二占比|间隔≥10路数|\n|---|---:|---:|---:|---:|---:|---:|---|---:|---:|'''
 for z in ORDER:
  a=metrics['last_45_age_blocks'][z];route=metrics['routes'][z]
  av=[f"{a[k]['balls']}/{a[k]['appearance_periods']}" for k,_ in AGE_BLOCKS]
  rs='，'.join(f"{n:02d}:{route['window_45_ball_counts_by_number'][str(n)]}" for n in MAP[z])
  md+=f"\n|{z}|"+'|'.join(av)+f"|{rs}|{route['top_two_route_share']*100:.1f}%|{route['routes_gap_at_least_10']}|"
 md+='''\n\n### 十二肖逐一裁决\n\n'''
 for z in ORDER:
  q=decisions['zodiac_review'][z];label=('展示·'+q['slot_role']) if q['status']=='displayed' else ('六肖替补' if q['status']=='universe_reserve' else '拒绝')
  if q['previous_draw_identity']:label+='；PREV'
  md+=f"- **{z}（{label}）：**{REASONS[z]}\n"
 md+='''\n### PREV身份逐一复核\n\n350上一期PREV身份为`'''+ '、'.join(prev['distinct_identities'])+'''`；龍出现两球但只计一个身份。v5.0无重肖配额。\n\n|身份|球数|处理|复核|\n|---|---:|---|---|'''
 for z in prev['distinct_identities']:
  q=decisions['zodiac_review'][z];dispo=('展示·'+q['slot_role']) if q['status']=='displayed' else ('替补' if q['status']=='universe_reserve' else '拒绝')
  md+=f"\n|{z}|{prev['ball_counts_by_zodiac'][z]}|{dispo}|{PREV_RATIONALE[z]}|"
 md+='''\n\n## 4. 2026351人工定案\n\n- **六肖：**'''+ '、'.join(s['universe_zodiacs'])+'''；**Top：**'''+s['top_zodiac']+'''；**二肖：**'''+ '＋'.join(s['pair_zodiacs'])+'''；**三肖：**'''+ '＋'.join(s['triple_zodiacs'])+'''。共享A=龍。\n- **结构：coverage。**Top馬与A–D分离；展示五肖`'''+ '、'.join(s['display_zodiacs'])+'''`，鼠为唯一替补。\n- **展示21码：**`'''+code_str(s['display_codes_sorted'])+'''`。**六肖25码：**`'''+code_str(s['universe_codes_sorted'])+'''`。\n- **为何换A：**350中共享A牛缺席导致二、三肖同步不完整；更新后龍在W10/W20与W35/W40/W45均偏正，故在不改v5.0共享A规则下改作A。龍的W100负值与路线集中、以及共享A天然共因风险仍保留。\n\n### 槽位理由\n\n- **Top 馬：**'''+SLOT_RATIONALE['top']+'''\n- **A 龍：**'''+SLOT_RATIONALE['A']+'''\n- **B 狗：**'''+SLOT_RATIONALE['B']+'''\n- **C 鷄：**'''+SLOT_RATIONALE['C']+'''\n- **D 牛：**'''+SLOT_RATIONALE['D']+'''\n- **替补 鼠：**'''+SLOT_RATIONALE['reserve']+'''\n\n### 精确栏位结构基线（均匀49选7）\n\n分母`C(49,7)=85,900,584`；完整栏定义为Top至少一球、pair两肖均出现、triple三肖均出现。\n\n|完整栏数|coverage组合数|coverage比例|Top狗集中组合数|集中比例|\n|---:|---:|---:|---:|---:|'''
 cov=candidate['manual_architecture_comparison']['selected_coverage_top_馬']['distribution_complete_columns_0_1_2_3']
 alt=candidate['manual_architecture_comparison']['concentrated_alternative_top_狗']['distribution_complete_columns_0_1_2_3']
 for k in range(4):md+=f"\n|{k}|{cov[str(k)]['ways']:,}|{cov[str(k)]['percent']:.6f}%|{alt[str(k)]['ways']:,}|{alt[str(k)]['percent']:.6f}%|"
 md+='''\n\nTop/二/三的单栏边际基线分别为'''+fmtpct(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['individual_column_completion']['top']['probability'])+''' / '''+fmtpct(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['individual_column_completion']['pair']['probability'])+''' / '''+fmtpct(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['individual_column_completion']['triple']['probability'])+'''。这只是组合结构基线，不能解释为号码预测准确率。\n\n## 文件\n\n- [351候选JSON](2026351-candidate.json) · [12肖人工决定](2026351-manual-decisions.json) · [预注册](../pre-registration/2026351.json)\n- [350结算](2026350-settlement.md) · [机器结算](2026350-settlement.json) · [350原发布冻结快照](archive/2026350-release-snapshot/README.md)\n- [多窗指标](2026351-metrics.json) · [逐肖CSV](2026351-zodiac-ledger.csv) · [号码路线](2026351-number-routes.csv) · [输入底表](2026351-all7-draws.csv)\n- [截图来源](2026351-source-note.json) · [前端Smoke](2026351-frontend-qc.json) · [独立验证](2026351-verify-report.json) · [SHA-256](2026351.sha256)\n'''
 (OBS/'2026351-analysis.md').write_text(md,encoding='utf-8')

def render_index(candidate,settlement):
 s=candidate['selection'];st=settlement['settlement'];r=settlement['result']
 page='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="2026351 v5.0 manual candidate and 2026350 settlement review."><title>2026351人工候选 · 2026350复盘</title><style>:root{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#202735;background:#f4f6f9}*{box-sizing:border-box}body{max-width:980px;margin:0 auto;padding:28px 18px 54px}header{background:linear-gradient(135deg,#132b55,#2164a5);color:white;padding:26px 24px;border-radius:14px}h1{margin:0 0 8px;font-size:clamp(26px,4vw,38px)}h2{font-size:20px;margin:0 0 12px}h3{font-size:16px;margin:18px 0 8px}p{line-height:1.65;margin:8px 0}.sub{color:#dbeafe}.card{background:white;border:1px solid #dfe5ee;border-radius:12px;padding:20px;margin:15px 0;box-shadow:0 2px 8px #273a5b0a}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}.item{border:1px solid #e1e6ee;border-radius:9px;padding:12px;background:#fbfcfe}.item b{display:block;font-size:13px;color:#5a6575}.item strong{font-size:18px}.codes{font:600 15px/1.8 ui-monospace,monospace;padding:12px;background:#f5f7fa;border-radius:9px;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:8px;border-bottom:1px solid #e1e6ee}.links{display:flex;flex-wrap:wrap;gap:8px 18px}a{color:#1457a6;text-decoration:none}a:hover{text-decoration:underline}.back{color:white;display:inline-block;margin-top:12px;font-weight:600}.muted{font-size:13px;color:#657184}@media(max-width:600px){body{padding:12px}.card{padding:15px}header{padding:22px 17px}}</style></head><body>'''
 page+='<header><p>非官方观察 · 网站人工规则v5.0</p><h1>2026351 条件候选与350期复盘</h1><p class="sub">数据截点2026350；结果按用户截图录入</p><a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>'
 page+='<section class="card"><h2>2026351候选</h2><div class="grid">'
 for k,v in [('六肖',' · '.join(s['universe_zodiacs'])),('Top',s['top_zodiac']),('二肖',' ＋ '.join(s['pair_zodiacs'])),('三肖',' ＋ '.join(s['triple_zodiacs'])),('展示五肖',' · '.join(s['display_zodiacs'])),('未展示替补',' · '.join(s['reserve_zodiacs']))]:
  page+=f'<div class="item"><b>{html.escape(k)}</b><strong>{html.escape(v)}</strong></div>'
 page+='</div><h3>展示21码</h3><div class="codes">'+code_str(s['display_codes_sorted'])+'</div><h3>六肖Universe 25码</h3><div class="codes">'+code_str(s['universe_codes_sorted'])+'</div><p class="muted">Coverage；Top馬与A–D分离，二/三肖共享A=龍。共享A仍有共同失手风险。</p></section>'
 page+='<section class="card"><h2>350原候选结算</h2><p>结果：15龍、39龍、37馬、07鼠、23猴、20豬 + 17虎。Top馬1/1；二牛＋狗0/2；三牛＋龍＋鷄1/3；六肖3/6、展示2/5、替补鼠1/1；展示码3/21、25码4/25。</p><p><strong>复盘重点：</strong>牛缺席使共享A下的二、三肖同步不完整；中窗强势与近端减速的权衡是人工判断风险。号码命中接近均匀基线，不能替代肖栏完整度。</p><div class="links"><a href="2026350-settlement.md">结算说明</a><a href="2026350-settlement.json">机器结算</a><a href="archive/2026350-release-snapshot/README.md">原350发布冻结快照</a></div></section>'
 page+='<section class="card"><h2>复盘与审计</h2><div class="links"><a href="2026351-analysis.md">完整分析（含失败原因）</a><a href="2026351-candidate.json">候选JSON</a><a href="2026351-manual-decisions.json">十二肖与PREV复核</a><a href="../pre-registration/2026351.json">预注册</a><a href="2026351-metrics.json">多窗指标</a><a href="2026351-number-routes.csv">号码路线</a><a href="2026351.sha256">SHA-256</a></div></section></body></html>'
 (OBS/'2026351-index.html').write_text(page,encoding='utf-8')

def update_chart(candidate):
 p=ROOT/'zodiac_trend.html';text=p.read_text(encoding='utf-8')
 m=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;',text,re.S);assert m
 data=json.loads(m.group(1));rows=data['rows']
 expected=[2026350,'12/16',[15,39,37,7,23,20],[4,4,6,0,8,11],17,2]
 if rows[-1][0]==2026349:rows.append(expected)
 else:assert rows[-1]==expected
 assert len(rows)==255 and rows[-1][0]==2026350
 text=text[:m.start()]+'const DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+', ZN=DATA.order, ALL=DATA.rows;'+text[m.end():]
 text=text.replace('新澳门 2026096–2026349 · 254期数据','新澳门 2026096–2026350 · 255期数据')
 old='<a href="observations/2026350-index.html" class="review-link">350人工候选</a>\n  <a href="observations/2026349-settlement.md" class="review-link">349结算</a>\n  <a href="observations/2026348-settlement.md" class="review-link">348结算</a>'
 new='<a href="observations/2026351-index.html" class="review-link">351人工候选</a>\n  <a href="observations/2026350-settlement.md" class="review-link">350结算</a>\n  <a href="observations/2026349-settlement.md" class="review-link">349结算</a>\n  <a href="observations/2026348-settlement.md" class="review-link">348结算</a>'
 if old in text:text=text.replace(old,new,1)
 else:
  assert 'observations/2026351-index.html' in text
 text=text.replace('人工方案展示 · 350条件候选·六肖含替补·无摇号','人工方案展示 · 351条件候选·六肖含替补·无摇号')
 d=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS=',text,re.S);assert d
 configs=json.loads(d.group(1));item={'U':[6,4,10,9,1,0],'top':6,'A':4,'B':10,'C':9,'D':1,'top_overlap_mode':'coverage'}
 revised={'U':[6,4,10,9,1,0],'top':6,'A':10,'B':4,'C':9,'D':1,'top_overlap_mode':'coverage'}
 if '2026350' in configs:assert configs['2026350'] in (item,revised)
 configs['2026350']=item
 text=text[:d.start()]+'const MANUAL_SITE_DECISIONS_V50='+json.dumps(configs,ensure_ascii=False,separators=(',',':'))+'; let COLS='+text[d.end():]
 comment='// 2026350键：350结算后按v5.0重审并锁定351；Top馬，A=龍，B=狗，C=鷄，D=牛，鼠替补；完整复盘与理由见observations/2026351-analysis.md。\n'
 if comment.strip() not in text:text=text.replace('function _manualDecisionV50(){',comment+'function _manualDecisionV50(){',1)
 assert 'sourceWarning' not in text and '来源/日期提示横幅' not in text
 p.write_text(text,encoding='utf-8')

def update_readmes(candidate,settlement):
 s=candidate['selection'];codes=code_str(s['display_codes_sorted']);universe=code_str(s['universe_codes_sorted'])
 root=ROOT/'README.md';old=root.read_text(encoding='utf-8');frozen_readme=OBS/'archive/2026350-release-snapshot/snapshot/README.md';frozen_text=frozen_readme.read_text(encoding='utf-8');historical=frozen_text[frozen_text.index('## 349已发布候选结算'):]
 prefix=f'''# 生肖开奖走势与非官方观察档案\n\n这是GitHub Pages静态站点。**当前入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [351说明与复盘](https://fffsw.github.io/zodiac-trend/observations/2026351-index.html)。走势图保持原样式，不加来源/日期横幅；旧候选与原SHA按期冻结。\n\n## 当前351条件候选（v5.0人工审阅；非官方观察）\n\n- 截点350；目标351。六肖：馬、龍、狗、鷄、牛、鼠。Top馬；二龍＋狗；三龍＋鷄＋牛；展示馬、龍、狗、鷄、牛；鼠替补。coverage结构，二/三肖共享A=龍。展示21码：`{codes}`；Universe 25码：`{universe}`。\n- [351说明页](observations/2026351-index.html) · [失败复盘与全12肖分析](observations/2026351-analysis.md) · [候选JSON](observations/2026351-candidate.json) · [PREV与十二肖裁决](observations/2026351-manual-decisions.json) · [预注册](pre-registration/2026351.json) · [SHA-256](observations/2026351.sha256)。\n\n## 350已发布候选结算（原候选不回写）\n\n- 截图结果：`15龍、39龍、37馬、07鼠、23猴、20豬 + 17虎`。原Top馬1/1；二牛＋狗0/2；三牛＋龍＋鷄1/3；六肖3/6、展示2/5、替补鼠1/1；展示码3/21、Universe码4/25。失败原因重点见[350复盘](observations/2026351-analysis.md)。\n- [350结算](observations/2026350-settlement.md) · [机器结算](observations/2026350-settlement.json) · [350原发布冻结快照](observations/archive/2026350-release-snapshot/README.md)。\n\n## 350历史候选（原发布版本保留）\n\n六肖馬、牛、狗、龍、鷄、鼠；Top馬；二牛＋狗；三牛＋龍＋鷄；展示馬、牛、狗、龍、鷄；鼠替补。原候选、分析、审计与预注册见[350候选报告](observations/2026350-analysis.md)，原发布清单见[冻结SHA](observations/archive/2026350-release-snapshot/2026350-original.sha256)。\n\n## 349已发布候选结算（原候选不回写）\n\n结果`47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊`；原Top龍0/1，二牛＋狗2/2，三牛＋鷄＋馬2/3，六肖4/6、展示3/5、替补羊1/1，21码4/21、25码5/25。详见[349结算](observations/2026349-settlement.md)及[349冻结快照](observations/archive/2026349-release-snapshot/README.md)。\n\n## 349历史候选（原版本保留）\n\n六肖龍、牛、狗、鷄、馬、羊；Top龍；二牛＋狗；三牛＋鷄＋馬；展示龍、牛、狗、鷄、馬，羊替补。原分析与审计见[349候选报告](observations/2026349-analysis.md)；原SHA在[冻结快照](observations/archive/2026349-release-snapshot/2026349-original.sha256)。\n\n## 348已发布候选结算（原候选不回写）\n\n结果`43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴`；Top龍1/1，二虎＋豬1/2，三虎＋馬＋牛1/3，六肖2/6、展示2/5、替补鷄0/1；21码2/21。原始快照保留于[348冻结档案](observations/archive/2026348-release-snapshot/README.md)，结算见[348结算](observations/2026348-settlement.md)。\n\n'''
 prefix=prefix[:prefix.index('## 349已发布候选结算')].rstrip()+'\n\n'
 root.write_text(prefix+historical,encoding='utf-8')
 obsread=OBS/'README.md';text=obsread.read_text(encoding='utf-8')
 marker='## 349历史候选（原版本保留；归档回放）';start=text.index(marker);historical=text[start:]
 intro=f'''# 观察、结算与复盘档案\n\n## 351 v5.0人工候选\n\n- 六肖馬、龍、狗、鷄、牛、鼠；Top馬；二龍＋狗；三龍＋鷄＋牛；展示五肖；鼠替补。coverage，共享A=龍。\n- [说明页](2026351-index.html) · [失败复盘/全12肖分析](2026351-analysis.md) · [人工决定](2026351-manual-decisions.json) · [候选JSON](2026351-candidate.json) · [预注册](../pre-registration/2026351.json) · [SHA](2026351.sha256)。\n\n## 350结算（原候选不回写）\n\n15龍、39龍、37馬、07鼠、23猴、20豬 + 17虎；Top馬1/1，二牛＋狗0/2，三牛＋龍＋鷄1/3，六肖3/6，展示2/5，替补1/1，21码3/21，25码4/25。\n\n- [结算说明](2026350-settlement.md) · [机器结算](2026350-settlement.json) · [350原发布冻结快照](archive/2026350-release-snapshot/README.md)。\n\n## 350历史候选（原发布版本冻结）\n\n馬、牛、狗、龍、鷄、鼠；Top馬；二牛＋狗；三牛＋龍＋鷄；鼠替补。原候选与审计在350原发布快照中逐项保留。\n\n- [原候选说明页](2026350-index.html) · [分析报告](2026350-analysis.md) · [原SHA清单（冻结快照）](archive/2026350-release-snapshot/2026350-original.sha256)。\n\n'''
 obsread.write_text(intro+historical,encoding='utf-8')
 pr=PRE/'README.md';pt=pr.read_text(encoding='utf-8')
 pt=re.sub(r'(?ms)^## 2026351 v5\.0人工候选记录\n.*?(?=^## |\Z)','',pt)
 sec='''## 2026351 v5.0人工候选记录\n\n- 截点350，目标351；六肖馬、龍、狗、鷄、牛、鼠；Top馬，二龍＋狗，三龍＋鷄＋牛，鼠为替补。\n- [候选记录](2026351.json) · [完整分析及350失败复盘](../observations/2026351-analysis.md) · [十二肖决定](../observations/2026351-manual-decisions.json) · [来源](../observations/2026351-source-note.json)。\n\n'''
 marker='## 2026350 v5.0人工候选记录'
 if marker in pt:pt=pt.replace(marker,sec+marker,1)
 else:pt=sec+pt
 pr.write_text(pt,encoding='utf-8')

def update_observations_index(candidate):
 p=OBS/'index.html';text=p.read_text(encoding='utf-8');h0=text.index('<header>');m0=text.index('<main>')
 header='''<header>\n<div class="tag">资料与复盘</div>\n<h1>逐期记录与核验</h1>\n<p>走势图已录入用户截图所示2026350结果；当前为351 v5.0人工候选。350候选结算、失手复盘与冻结原档另列于下。</p>\n<a class="back" href="../zodiac_trend.html">← 返回走势图</a>\n</header>\n'''
 text=text[:h0]+header+text[m0:];first=text.index('<section class="card">',text.index('<main>'));marker=text.index('<section class="card">\n<h2>347历史候选',first)
 s=candidate['selection'];codes=code_str(s['display_codes_sorted']);universe=code_str(s['universe_codes_sorted'])
 cards=f'''<section class="card">\n<h2>351人工候选（v5.0；非官方条件展示）</h2>\n<p><strong>候选：</strong>六肖馬、龍、狗、鷄、牛、鼠；Top馬；二龍＋狗；三龍＋鷄＋牛；展示馬、龍、狗、鷄、牛，鼠替补。coverage结构，共享A=龍。</p>\n<p><strong>展示21码：</strong><code>{codes}</code>；<strong>Universe25码：</strong><code>{universe}</code>。</p>\n<ul><li><a href="2026351-index.html">351说明页</a> · <a href="2026351-analysis.md">失败复盘与完整分析</a> · <a href="2026351-manual-decisions.json">十二肖审计</a> · <a href="../pre-registration/2026351.json">预注册</a> · <a href="2026351.sha256">SHA-256</a></li></ul>\n</section>\n<section class="card">\n<h2>350已发布候选结算与失败复盘（原候选不回写）</h2>\n<p>结果：15龍、39龍、37馬、07鼠、23猴、20豬 + 17虎。原Top馬1/1；二牛＋狗0/2；三牛＋龍＋鷄1/3；六肖3/6、展示2/5、替补鼠1/1；展示21码3/21、Universe25码4/25。共享A牛缺席导致两栏同时不完整；窗口权重与路线风险在复盘报告展开。</p>\n<ul><li><a href="2026350-settlement.md">350结算说明</a> · <a href="2026350-settlement.json">机器结算</a> · <a href="2026351-analysis.md">失败复盘</a> · <a href="archive/2026350-release-snapshot/README.md">350原发布冻结快照</a></li></ul>\n</section>\n<section class="card">\n<h2>349已发布候选结算（原候选不回写）</h2>\n<p>47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊；原Top龍0/1、二牛＋狗2/2、三牛＋鷄＋馬2/3；六肖4/6、展示3/5、替补羊1/1，21码4/21、25码5/25。</p>\n<ul><li><a href="2026349-settlement.md">349结算说明</a> · <a href="2026349-settlement.json">机器结算</a> · <a href="archive/2026349-release-snapshot/README.md">349冻结快照</a></li><li><a href="2026349-index.html">349原候选说明</a></li></ul>\n</section>\n<section class="card">\n<h2>348已发布候选结算（原候选不回写）</h2>\n<p>43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴；原Top龍1/1、二虎＋豬1/2、三虎＋馬＋牛1/3；六肖2/6、展示2/5、替补鷄0/1；21码2/21。</p>\n<ul><li><a href="2026348-settlement.md">348结算说明</a> · <a href="2026348-settlement.json">机器结算</a> · <a href="archive/2026348-release-snapshot/README.md">348冻结快照</a></li></ul>\n</section>\n'''
 p.write_text(text[:first]+cards+text[marker:],encoding='utf-8')

def write_prereg(candidate,decisions,metrics):
 obj={'schema_version':'manual-forward-candidate-v5.0-v1','period':2026351,'target_period':2026351,
  'analysis_cutoff_period':2026350,'timezone':'Asia/Hong_Kong','input_commitment':candidate['input_commitment'],
  'source_note_path':'observations/2026351-source-note.json','method':candidate['method'],'previous_draw':candidate['previous_draw'],
  'window_observations_at_lock':{z:{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in WINDOWS} for z in ORDER},
  'manual_decision':{'universe_zodiacs':candidate['selection']['universe_zodiacs'],'top_zodiac':candidate['selection']['top_zodiac'],
   'A_zodiac':candidate['selection']['A_zodiac'],'B_zodiac':candidate['selection']['B_zodiac'],'C_zodiac':candidate['selection']['C_zodiac'],
   'D_zodiac':candidate['selection']['D_zodiac'],'pair_zodiacs':candidate['selection']['pair_zodiacs'],'triple_zodiacs':candidate['selection']['triple_zodiacs'],
   'top_overlap_mode':'coverage','display_zodiacs':candidate['selection']['display_zodiacs'],'reserve_zodiacs':candidate['selection']['reserve_zodiacs'],
   'rationale':decisions['slot_rationale'],'all_12_review_path':'observations/2026351-manual-decisions.json',
   'failure_review_path':'observations/2026351-analysis.md'},'candidate':candidate['selection'],
  'probability_audit':candidate['probability_audit'],'self_md5':''}
 obj['self_md5']=hashlib.md5(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2).encode()).hexdigest()
 writej(PRE/'2026351.json',obj)

def write_manifest():
 include=['README.md','zodiac_trend.html','observations/README.md','observations/index.html','pre-registration/README.md','pre-registration/2026351.json',
  'observations/2026350-settlement.json','observations/2026350-settlement.md','observations/2026350.sha256',
  'observations/2026350-analysis.md','observations/2026350-candidate.json','observations/2026350-manual-decisions.json','observations/2026350-metrics.json','observations/2026350-number-routes.csv','observations/2026350-index.html',
  'observations/2026351-all7-draws.csv','observations/2026351-analysis.md','observations/2026351-build.py','observations/2026351-candidate.json',
  'observations/2026351-frontend-qc.js','observations/2026351-frontend-qc.json','observations/2026351-index.html','observations/2026351-manual-decisions.json',
  'observations/2026351-metrics.json','observations/2026351-number-routes.csv','observations/2026351-source-note.json','observations/2026351-user-input-audit.csv',
  'observations/2026351-verify.py','observations/2026351-verify-report.json','observations/2026351-zodiac-ledger.csv',
  'observations/2026351-reforecast.py','observations/2026351-reforecast.md','observations/2026351-reforecast-evidence.json','pre-registration/2026351-reforecast.json',
  'observations/2026351-reforecast-v2.py','observations/2026351-reforecast-v2.md','observations/2026351-reforecast-v2.json','observations/2026351-candidate-v2.json','pre-registration/2026351-reforecast-v2.json',
  'observations/2026349-settlement.json','observations/2026349-settlement.md',
  'observations/archive/2026350-release-snapshot/README.md','observations/archive/2026350-release-snapshot/2026350-original.sha256','observations/archive/2026350-release-snapshot/snapshot-index.json',
  'observations/archive/2026351-initial-release/README.md','observations/archive/2026351-initial-release/snapshot-index.json','observations/archive/2026351-initial-release/snapshot-files.sha256',
  'observations/archive/2026351-reforecast-v2-release/README.md']
 paths=set(include)
 folders=[OBS/'archive/2026348-release-snapshot',OBS/'archive/2026349-release-snapshot',OBS/'archive/2026350-release-snapshot',OBS/'archive/2026351-sources',OBS/'archive/2026351-initial-release']
 for folder in folders:paths.update(x.relative_to(ROOT).as_posix() for x in folder.rglob('*') if x.is_file())
 missing=[x for x in paths if not (ROOT/x).is_file()]
 assert not missing,('missing manifest paths',missing)
 lines=[f'{sha_file(ROOT/x)}  {x}' for x in sorted(paths)]
 target=OBS/'2026351.sha256';target.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 return {'entries':len(lines),'manifest_sha256':sha_file(target)}

def build():
 validate_result();fields,rows=read_base()
 for r in rows:
  assert len(r['numbers'])==7 and len(r['zodiacs'])==7 and all(1<=n<=49 for n in r['numbers'])
  assert len(set(r['numbers']))==7 and all(z in ORDER for z in r['zodiacs'])
 rows.append({'period':RESULT['period'],'date':RESULT['date'],'source':RESULT['source'],'numbers':RESULT['numbers'],'zodiacs':RESULT['zodiacs']})
 assert len(rows)==1081 and rows[-1]['period']==2026350
 write_source();metrics,routes=compute_metrics(rows);write_input_and_ledgers(fields,rows,metrics,routes)
 writej(OBS/'2026351-metrics.json',metrics)
 source=readj(OBS/'2026351-source-note.json');assert source['period_350_result']['numbers_in_display_order']==RESULT['numbers']
 candidate=make_candidate(rows,metrics,routes);writej(OBS/'2026351-candidate.json',candidate)
 decisions=make_decisions(candidate,metrics);writej(OBS/'2026351-manual-decisions.json',decisions)
 settlement=settle_350(rows);write_settlement_files(settlement)
 previous_metrics=readj(OBS/'2026350-metrics.json')
 render_analysis(candidate,metrics,decisions,settlement,previous_metrics)
 render_index(candidate,settlement)
 frozen_prereg=OBS/'archive/2026351-initial-release/snapshot/pre-registration/2026351.json'
 live_prereg=PRE/'2026351.json'
 if frozen_prereg.exists():
  assert live_prereg.is_file() and live_prereg.read_bytes()==frozen_prereg.read_bytes(),'original 351 pre-registration differs from immutable initial-release snapshot'
 else:
  write_prereg(candidate,decisions,metrics)
 update_chart(candidate);update_readmes(candidate,settlement);update_observations_index(candidate)
 print(json.dumps({'status':'PASS_2026351_V5_BUILD','rows':len(rows),'latest_period':rows[-1]['period'],
  'result':RESULT,'selection':candidate['selection'],'screenshot_sha256':source['period_350_result']['screenshot_sha256']},ensure_ascii=False,indent=2))
 # Re-apply the historical source review, then the append-only local-data v2 revision.
 # The original pre-registration and initial candidate snapshot remain immutable.
 subprocess.run([sys.executable,str(OBS/'2026351-reforecast.py')],check=True,cwd=ROOT)
 subprocess.run([sys.executable,str(OBS/'2026351-reforecast-v2.py')],check=True,cwd=ROOT)

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--manifest-only',action='store_true')
 args=ap.parse_args()
 if args.manifest_only:print(json.dumps(write_manifest(),ensure_ascii=False,indent=2))
 else:build()
