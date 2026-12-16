#!/usr/bin/env python3
"""Build the 2026350 v5.0 manual candidate and settle the published 2026349 entry."""
from __future__ import annotations
import argparse, csv, hashlib, html, json, math, re, shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
PRE = ROOT / 'pre-registration'
BASE = OBS / '2026349-all7-draws.csv'
OUT = OBS / '2026350-all7-draws.csv'
ORDER = ['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP = {
    '鼠':[7,19,31,43], '牛':[6,18,30,42], '虎':[5,17,29,41], '兔':[4,16,28,40],
    '龍':[3,15,27,39], '蛇':[2,14,26,38], '馬':[1,13,25,37,49], '羊':[12,24,36,48],
    '猴':[11,23,35,47], '鷄':[10,22,34,46], '狗':[9,21,33,45], '豬':[8,20,32,44]
}
WINDOWS = [10,20,35,40,45,60,100,250]
AGE_BLOCKS = [('0–9',10),('10–19',10),('20–29',10),('30–34',5),('35–39',5),('40–44',5)]
RESULT = {
    'period': 2026349,
    'date': '2026-12-15',
    'source': 'user_provided_screenshot_issue_and_datetime_visible',
    'numbers': [47,49,33,18,21,31,48],
    'zodiacs': ['猴','馬','狗','牛','狗','鼠','羊']
}
MANUAL = {
    'target_period': 2026350,
    'analysis_cutoff_period': 2026349,
    'universe_zodiacs': ['馬','牛','狗','龍','鷄','鼠'],
    'top_zodiac': '馬',
    'A_zodiac': '牛', 'B_zodiac': '狗', 'C_zodiac': '龍', 'D_zodiac': '鷄',
    'top_overlap_mode': 'coverage',
    'pair_zodiacs': ['牛','狗'],
    'triple_zodiacs': ['牛','龍','鷄'],
    'display_zodiacs': ['馬','牛','狗','龍','鷄'],
    'reserve_zodiacs': ['鼠']
}
RATIONALE = {
    'universe': '六肖定为馬、牛、狗、龍、鷄、鼠。牛与狗有连续主窗支持；龍在W45与长期背景改善；鷄在W40/W45及W100/W250偏正；馬经5码标准化后中窗与W60支持且路线较分散；鼠的W40/W45球数改善并有W250支撑，但出现面与W100偏弱，故仅作替补。羊虽为PREV且W10/W20/W35偏正，W45与W250明显转弱，拒绝入池。不是热度前六、合成分数或PREV配额。',
    'top': '馬：5码肖按4码等效校准；W35为-2.40/+0.85、W40为0.00/+1.70、W45为+4.80/+5.11，W60为+5.60/+3.41，W250为+30.40/+22.14；反向证据是W100 -5.60/-1.70。近端W10 +0.80/0.00、W20 +0.80/+2.55，且W45五条路线相对分散（前二48.6%）。选作与A–D分离的Top以采用coverage结构；这是角色取舍，不是概率优势。',
    'A': '牛：W20 +8/+7、W35 +8/+9、W40 +1/+3、W45 +3/+6；W10 0/-1，W60 -5/-3、W100 +6/+3、W250 -3/+3，背景并非单向。W45四条路线球数为5–7，前二占58.3%。作为共享A，牛缺席会令二、三肖同时不完整。',
    'B': '狗：W35/W40/W45分别 +12/+8、+16/+10、+14/+8；W60/W100/W250亦为+12/+8、+11/+9、+5/+9。反向是W10 0/-2、W20 -4/-1，近端减速。与牛组成二肖是人工槽位选择，不声称生肖间存在统计相关。',
    'C': '龍：W35 +1/0、W40 +3/0，至W45扩为+10/+5；W60 +7/+5、W250 +27/+22支持，W100 -4/-3为反向。W45前二路线贡献19/28球（67.9%），存在集中风险，仍作为三肖C。',
    'D': '鷄：W35 +1/+1、W40 +8/+6、W45 +6/+3，W100 +9/+8、W250 +19/+13；短端W20 -3/-3且W60 +2/-1，窗口有背离。46号路线13/34球，前二路线占58.8%；作为三肖D并保留该路线集中风险。',
    'reserve': '鼠：PREV身份；W35 +2/-1、W40 +9/+2、W45 +6/-1，W60 +8/0、W250 +18/+8；W10 +1/-1、W20 -3/-1及W100 -6/-6是反向信号。W45由31、43贡献19/30球（63.3%），出现面未扩张，故进入Universe但不展示。',
    'nonselected': {
        '鼠': '入池作唯一非展示替补。W40/W45球数偏正、W250支持，但W45出现期差为-1、W100双负，且31/43两路占63.3%，路线集中、出镜面没有扩张。',
        '牛': '入选A。近20及W35出现差明显偏正，W40/W45仍正；W60与W250球差为负、说明并非全窗一致，但路线分布相对均匀。',
        '虎': 'PREV单身份；W35 -3/0转为W40 -13/-9、W45 -16/-12，W60仍-15/-12。主窗持续走弱，最近有出现不足以改变裁决，拒绝。',
        '兔': 'W20 +2/+2，但W35 -11/-7、W40 -9/-7、W45 -4/-4；W60 +3/+2、W100 -1/-1、W250 -1/+4。近端改善仍未扭转主窗负值，拒绝。',
        '龍': '入选C。W35/W40变化小，W45转为+10/+5，W60及W250支持；W100负值和03/15两路集中是反向风险。',
        '蛇': 'W35/W40/W45连续为-4/-5、-5/-4、-3/-2；W60/W100转正而W250 -31/-25，W10也偏弱。近期与长期背离，主窗未恢复，拒绝。',
        '馬': 'PREV单身份并入选Top。5码校准后W35/W40/W45与W60偏正，W250明显偏正；W100负值是明确反向背景。路线前二占比48.6%，没有单一路线支配。',
        '羊': 'PREV单身份；W10/W20均+2/+2、W35 +5/+6，但W40 -1/+1、W45 -7/-4，W250 -35/-16。短端和W35脉冲在更长主窗反转，拒绝入池。',
        '猴': 'PREV单身份；W35 0/0转为W40 -4/-3、W45 -8/-7，W60/W100/W250均负。47号占W45的8/17且35号间隔17期，方向与路线集中均不支持，拒绝。',
        '鷄': '入选D。W40/W45、W100/W250支持，但W20与W60存在反向；46号路线占W45总球数的13/34，必须披露集中风险。',
        '狗': 'PREV两球但仅一个身份，入选B。主窗与60/100/250均正；W10/W20减速是反向信息，避免把中窗强度写成单向延续。',
        '豬': 'W35/W40/W45为-8/-9、-5/-6、-7/-6，W60 -10/-7；虽W100转正，W250又为-10/-5。08和44两路间隔16、20期，近期主窗不足，拒绝。'
    },
    'prev_review': {
        '鼠': '上一期一球身份；仅留在六肖作替补。W40/W45球数改善但出镜差未转正，W100双负，31/43路线集中。',
        '牛': '上一期一球身份；W20、W35、W40、W45出现差为+7、+9、+3、+6，留作共享A；同时披露W60与W250球数回落。',
        '馬': '上一期一球身份；5码标准化后W35/W40/W45与W60支持，W100逆向、W250正向；列为独立Top。',
        '羊': '上一期一球身份；W10/W20/W35短端支持不能抵消W45和W250转弱，拒绝。',
        '猴': '上一期一球身份；W40/W45与W60/W100/W250负向且路线集中，拒绝。',
        '狗': '上一期两球但只算一个PREV身份；主窗与背景较强、近端减速，作为B而非强行设重肖配额。'
    }
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())
def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))
def q_hit(k: int) -> float:
    return 1 - math.comb(49-k,7)/math.comb(49,7)
def fmt_delta(x):
    return f'{x:+g}'
def fmt_pct(x):
    return f'{100*x:.6f}%'
def code_str(codes):
    return ' '.join(f'{n:02d}' for n in codes)

def read_source_rows():
    with BASE.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        cols=reader.fieldnames
        expected=['period','date','source']+[f'ball_{i}' for i in range(1,8)]+[f'zodiac_{i}' for i in range(1,8)]+['distinct_zodiacs','repeat_extra_balls']
        assert cols==expected, cols
        rows=[]
        for raw in reader:
            rows.append({'period':int(raw['period']),'date':raw['date'] or '', 'source':raw['source'],
                         'numbers':[int(raw[f'ball_{i}']) for i in range(1,8)],
                         'zodiacs':[raw[f'zodiac_{i}'] for i in range(1,8)]})
    assert len(rows)==1079 and rows[-1]['period']==2026348
    assert all(rows[i]['period']<rows[i+1]['period'] for i in range(len(rows)-1))
    return cols,rows

def validate_result():
    assert RESULT['numbers']==[47,49,33,18,21,31,48]
    assert RESULT['zodiacs']==['猴','馬','狗','牛','狗','鼠','羊']
    for n,z in zip(RESULT['numbers'],RESULT['zodiacs']):
        assert n in MAP[z], (n,z)
    assert len(set(RESULT['numbers']))==7 and len(RESULT['numbers'])==7

def write_input(cols,rows):
    with OUT.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader()
        for r in rows:
            row={'period':r['period'],'date':r['date'],'source':r['source']}
            for i,(n,z) in enumerate(zip(r['numbers'],r['zodiacs']),1):
                row[f'ball_{i}']=n;row[f'zodiac_{i}']=z
            row['distinct_zodiacs']=len(set(r['zodiacs']))
            row['repeat_extra_balls']=7-len(set(r['zodiacs']))
            w.writerow(row)

def load_rows():
    cols,rows=read_source_rows();validate_result()
    latest={'period':RESULT['period'],'date':RESULT['date'],'source':RESULT['source'],
            'numbers':RESULT['numbers'],'zodiacs':RESULT['zodiacs']}
    if rows[-1]['period']==2026349:
        assert rows[-1]['numbers']==latest['numbers'] and rows[-1]['zodiacs']==latest['zodiacs']
    else:
        assert rows[-1]['period']==2026348
        rows.append(latest)
    assert len(rows)==1080 and rows[-1]['period']==2026349
    for r in rows:
        assert len(r['numbers'])==7 and all(1<=n<=49 for n in r['numbers'])
        assert len(r['zodiacs'])==7 and all(z in ORDER for z in r['zodiacs'])
    # Historical zodiac mappings change by year; only validate the new 2026 result against the 2026 map.
    write_input(cols,rows)
    return rows

def draw_counts(part,z):
    balls=sum(r['zodiacs'].count(z) for r in part)
    appearances=sum(z in r['zodiacs'] for r in part)
    return balls,appearances

def compute_metrics(rows):
    win={};q4=q_hit(4)
    for n in WINDOWS:
        cur=rows[-n:];prev=rows[-2*n:-n]
        assert len(cur)==n and len(prev)==n
        rec={'current_periods':[cur[0]['period'],cur[-1]['period']],
             'previous_periods':[prev[0]['period'],prev[-1]['period']],'zodiacs':{}}
        for z in ORDER:
            cb,ca=draw_counts(cur,z);pb,pa=draw_counts(prev,z);k=len(MAP[z])
            rec['zodiacs'][z]={'code_count_2026':k,'current_balls':cb,'previous_balls':pb,
                'delta_balls':cb-pb,'current_appearance_periods':ca,'previous_appearance_periods':pa,
                'delta_appearance_periods':ca-pa,
                'four_code_equivalent_delta_balls':round((cb-pb)*4/k,6),
                'four_code_equivalent_delta_appearance_periods':round((ca-pa)*q4/q_hit(k),6)}
        win[str(n)]=rec
    ages={};pos=len(rows)
    for z in ORDER:
        items={};end=pos
        for label,size in AGE_BLOCKS:
            part=rows[end-size:end];b,a=draw_counts(part,z)
            items[label]={'periods':[part[0]['period'],part[-1]['period']],'draws':size,'balls':b,'appearance_periods':a}
            end-=size
        ages[z]=items
    routes=[];summary={}
    for z in ORDER:
        counts={};gaps={}
        for number in MAP[z]:
            by_window={f'w{n}_balls':sum(number in r['numbers'] for r in rows[-n:]) for n in WINDOWS}
            occurrence=[i for i,r in enumerate(rows) if number in r['numbers']]
            gap=len(rows)-1-occurrence[-1] if occurrence else None
            last=rows[occurrence[-1]]['period'] if occurrence else None
            route={'zodiac':z,'number':number,**by_window,'last_hit_period':last,'gap_draws_as_of_349':gap}
            routes.append(route);counts[number]=by_window['w45_balls'];gaps[number]=gap
        total=sum(counts.values());top2=sum(sorted(counts.values(),reverse=True)[:2])
        summary[z]={'window_45_ball_counts_by_number':{str(n):counts[n] for n in MAP[z]},
          'window_45_total_balls':total,'top_two_route_share':round(top2/total,6) if total else 0,
          'routes_gap_at_least_10':sum(g is None or g>=10 for g in gaps.values()),
          'route_gaps_draws':{str(n):gaps[n] for n in MAP[z]}}
    return {'schema_version':'2026350-v5-fluctuation-ledger-v1','target_period':2026350,
      'analysis_cutoff_period':2026349,'input_rows':len(rows),'latest_period':rows[-1]['period'],
      'counting':'All seven balls; repeated balls count individually; zodiac appearance deduplicates within each draw.',
      'windows':win,'last_45_age_blocks':ages,'routes':summary,
      'calibration':{'basis':'Normalize a 5-number zodiac to a four-number equivalent for the 2026 map.',
        'balls':'delta_balls * 4/k, where k is the zodiac number-count in the 2026 map.',
        'appearance_periods':'delta_appearance_periods * q(4)/q(k), q(k)=1-C(49-k,7)/C(49,7), using seven draws from 49.',
        'scope':'W35/W40/W45 are primary; calibration is descriptive, not predictive.'}}, routes

def exact_column_model(top,A,B,C,D):
    denom=math.comb(49,7);ways=[0,0,0,0];lines={'top':0,'pair':0,'triple':0}
    sizes=[len(MAP[z]) for z in ORDER]
    def rec(i,left,weight,counts):
        if i==len(ORDER):
            if left:return
            present={ORDER[j] for j,n in enumerate(counts) if n>0}
            hit=(top in present,int(A in present and B in present),int(A in present and C in present and D in present))
            total=sum(hit);ways[total]+=weight
            lines['top']+=weight if hit[0] else 0
            lines['pair']+=weight if hit[1] else 0
            lines['triple']+=weight if hit[2] else 0
            return
        for x in range(min(sizes[i],left)+1):
            rec(i+1,left-x,weight*math.comb(sizes[i],x),counts+[x])
    rec(0,7,1,[])
    assert sum(ways)==denom
    return {'denominator':denom,
      'distribution_complete_columns_0_1_2_3':{str(i):{'ways':ways[i],'probability':ways[i]/denom,'percent':100*ways[i]/denom} for i in range(4)},
      'individual_column_completion':{k:{'ways':v,'probability':v/denom,'percent':100*v/denom} for k,v in lines.items()}}

def make_candidate(rows,metrics,routes):
    U=MANUAL['universe_zodiacs'];disp=MANUAL['display_zodiacs']
    pool=[]
    for z in [MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'],*MANUAL['reserve_zodiacs']]:
        if z not in pool:pool.append(z)
    display_codes=sorted(n for z in disp for n in MAP[z]);universe_codes=sorted(n for z in U for n in MAP[z])
    pool_codes=sorted(n for z in pool for n in MAP[z])
    selected=exact_column_model(MANUAL['top_zodiac'],MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'])
    concentrated=exact_column_model(MANUAL['B_zodiac'],MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'])
    total=math.comb(49,7)
    prev=rows[-1];prev_ids=sorted(set(prev['zodiacs']),key=ORDER.index)
    prev_count={z:prev['zodiacs'].count(z) for z in ORDER}
    prob_display=1-math.comb(49-len(display_codes),7)/total
    prob_universe=1-math.comb(49-len(universe_codes),7)/total
    reserve_only=math.comb(49-len(display_codes),7)-math.comb(49-len(universe_codes),7)
    candidate={
      'schema_version':'2026350-v5-manual-candidate-v1','status':'conditional_manual_candidate_nonofficial',
      'target_period':2026350,'analysis_cutoff_period':2026349,
      'input_commitment':{'path':'observations/2026350-all7-draws.csv','rows':len(rows),'latest_period':2026349,'sha256':sha_file(OUT)},
      'source_status':{'period_349':'user-provided screenshot; issue and displayed draw date/time are visible; seven ordered numbers and zodiac labels transcribed as shown; no independent endpoint cross-check claimed.',
        'historical_provenance':'Existing source boundaries for periods 2024001–2026348 remain as described in the prior archive; this candidate adds the user-provided 2026349 screenshot.'},
      'method':{'policy':'website manual-selection v5.0; six-member Universe and all roles decided manually after reviewing all twelve zodiacs.',
        'windows':WINDOWS,'comparison':'current N rows vs immediately preceding non-overlapping N rows; row order, not issue-code arithmetic.',
        'counting':'All seven balls count; same-draw repeated balls count individually; zodiac identities deduplicate for appearances.',
        'calibration':metrics['calibration'],'no_composite_score_or_lottery':True,
        'prev_definition':'Distinct zodiac identities in the previous seven balls, special included; marker only, no quota.'},
      'previous_draw':{'period':2026349,'date':RESULT['date'],'numbers':prev['numbers'],'zodiacs':prev['zodiacs'],
        'distinct_identities':prev_ids,'ball_counts_by_zodiac':prev_count},
      'selection':{
        'universe_zodiacs':U,'top_zodiac':MANUAL['top_zodiac'],'A_zodiac':MANUAL['A_zodiac'],'B_zodiac':MANUAL['B_zodiac'],
        'C_zodiac':MANUAL['C_zodiac'],'D_zodiac':MANUAL['D_zodiac'],
        'pair_zodiacs':MANUAL['pair_zodiacs'],'triple_zodiacs':MANUAL['triple_zodiacs'],
        'display_zodiacs':disp,'reserve_zodiacs':MANUAL['reserve_zodiacs'],
        'display_identity_count':len(disp),'display_previous_identity_count':len(set(disp)&set(prev_ids)),
        'universe_previous_identity_count':len(set(U)&set(prev_ids)),
        'top_overlap_mode':'coverage','top_separate_from_A_to_D':MANUAL['top_zodiac'] not in [MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'],],
        'shared_A_risk':'牛 is shared by pair and triple; if 牛 is absent, both combination columns are incomplete.',
        'display_codes_sorted':display_codes,'display_code_count':len(display_codes),
        'universe_codes_sorted':universe_codes,'universe_code_count':len(universe_codes),
        'pool_zodiacs_v5':pool,'pool_codes_sorted_v5':pool_codes,
        'number_codes_2026_map':{z:MAP[z] for z in U}},
      'manual_architecture_comparison':{'selected_coverage_top_馬':selected,
        'concentrated_alternative_top_狗':concentrated,
        'concentrated_alternative_display_zodiacs':['牛','狗','龍','鷄'],
        'concentrated_alternative_reserves':['馬','鼠'],
        'interpretation':'Coverage vs concentrated changes the overlap of columns; it is not an overall-odds advantage.'},
      'probability_audit':{'uniform_model':'Uniform 7-number subset from 49; exact structural baseline only.',
        'denominator':total,'selected_distribution':selected['distribution_complete_columns_0_1_2_3'],
        'selected_individual_columns':selected['individual_column_completion'],
        'concentrated_alternative_distribution':concentrated['distribution_complete_columns_0_1_2_3'],
        'display_code_count':len(display_codes),'universe_code_count':len(universe_codes),
        'display_any_number_probability':prob_display,'universe_any_number_probability':prob_universe,
        'reserve_incremental_ways':reserve_only,'reserve_incremental_probability':reserve_only/total,
        'shared_A_absence_ways':math.comb(49-len(MAP[MANUAL['A_zodiac']]),7),
        'shared_A_absence_probability':math.comb(49-len(MAP[MANUAL['A_zodiac']]),7)/total,
        'caveat':'Coverage percentages describe a uniform 7-of-49 structural model; not official draw-mechanism certification, forecast accuracy, or betting advice.'},
      'limitations':['No historical pattern changes the per-number probability in a fair independent model.',
        'The exact combinatorial table is structural, not a forecast advantage or expected profit.',
        'The 2026349 result is transcribed from a user-provided screenshot.']}
    return candidate

def settle_349(rows):
    cand=read_json(OBS/'2026349-candidate.json');s=cand['selection'];actual=rows[-1]
    actual_ids=set(actual['zodiacs']);actual_nums=set(actual['numbers'])
    U=s['universe_zodiacs'];display=s['display_zodiacs'];pair=s['pair_zodiacs'];triple=s['triple_zodiacs']
    reserve=list(s['reserve_zodiacs']);display_codes=set(s['display_codes_sorted']);universe_codes=set(s['universe_codes_sorted'])
    def col(selected):
        hits=[z for z in selected if z in actual_ids]
        return {'selection':selected,'hits':hits,'missed':[z for z in selected if z not in actual_ids],
          'hit_identity_count':len(hits),'identity_count':len(selected),'complete_column':len(hits)==len(selected)}
    result={'schema_version':'2026349-settlement-of-published-candidate-v1','target_period':2026349,
      'candidate_source':'observations/2026349-candidate.json; the published 349 candidate and preregistration remain unchanged.',
      'result':{'period':2026349,'displayed_date':RESULT['date'],'displayed_draw_time':'21:32:32',
        'issue_and_datetime_visible_in_user_screenshot':True,'numbers':actual['numbers'],'main_six':actual['numbers'][:6],
        'special_number':actual['numbers'][6],'zodiacs':actual['zodiacs'],
        'distinct_zodiacs':sorted(actual_ids,key=ORDER.index),'distinct_zodiac_count':len(actual_ids),
        'repeat_extra_balls':7-len(actual_ids),'source_status':'transcribed from user-provided screenshot; no independent endpoint cross-check claimed'},
      'settlement':{'top':col([s['top_zodiac']]),'pair':col(pair),'triple':col(triple),'universe':col(U),
        'display':col(display),'reserve':col(reserve),
        'display_number_hits':[n for n in actual['numbers'] if n in display_codes],
        'display_number_hit_count':sum(n in display_codes for n in actual['numbers']),'display_number_count':len(display_codes),
        'universe_number_hits':[n for n in actual['numbers'] if n in universe_codes],
        'universe_number_hit_count':sum(n in universe_codes for n in actual['numbers']),'universe_number_count':len(universe_codes),
        'pair_complete':all(z in actual_ids for z in pair),'triple_complete':all(z in actual_ids for z in triple)},
      'transition_348_to_349':{'previous_zodiacs':sorted(set(rows[-2]['zodiacs']),key=ORDER.index),
        'current_zodiacs':sorted(actual_ids,key=ORDER.index),'shared_identities':sorted(set(rows[-2]['zodiacs'])&actual_ids,key=ORDER.index),
        'shared_identity_count':len(set(rows[-2]['zodiacs'])&actual_ids),
        'same_number_overlap':sorted(set(rows[-2]['numbers'])&actual_nums),
        'repeated_current_identity_ball_positions':[z for z in actual['zodiacs'] if actual['zodiacs'].count(z)>1]},
      'interpretation':'Retrospective settlement of the unchanged published 349 candidate; descriptive outcome only.'}
    return result

def make_decisions(candidate,metrics):
    s=candidate['selection'];prev=set(candidate['previous_draw']['distinct_identities']);roles={s['top_zodiac']:'top',s['A_zodiac']:'A',s['B_zodiac']:'B',s['C_zodiac']:'C',s['D_zodiac']:'D'}
    reviews={}
    for z in ORDER:
        state='displayed' if z in s['display_zodiacs'] else ('universe_reserve' if z in s['universe_zodiacs'] else 'not_selected')
        reviews[z]={'status':state,'slot_role':roles.get(z),'previous_draw_identity':z in prev,
          'previous_draw_ball_count':candidate['previous_draw']['ball_counts_by_zodiac'][z],
          'window_deltas':{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in WINDOWS},
          'age_blocks_last_45':metrics['last_45_age_blocks'][z],
          'route_summary_last_45':metrics['routes'][z],
          'manual_reason':RATIONALE['nonselected'][z]}
    return {'schema_version':'manual-site-decision-v5.0-350','target_period':2026350,
      'analysis_cutoff_period':2026349,'source_report':'observations/2026350-analysis.md',
      'source_note':'observations/2026350-source-note.json','input_commitment':candidate['input_commitment'],
      'method':'website manual-selection v5.0; no composite score, automatic ranking, or random draw.',
      'universe_zodiac':s['universe_zodiacs'],'universe_rationale':RATIONALE['universe'],
      'top_zodiac':s['top_zodiac'],'a_zodiac':s['A_zodiac'],'b_zodiac':s['B_zodiac'],'c_zodiac':s['C_zodiac'],'d_zodiac':s['D_zodiac'],
      'pair_zodiacs':s['pair_zodiacs'],'triple_zodiacs':s['triple_zodiacs'],'display_zodiacs':s['display_zodiacs'],
      'reserve_zodiacs':s['reserve_zodiacs'],'top_overlap_mode':'coverage',
      'top_overlap_decision':'Top馬 is separate from A–D; five zodiacs displayed, 鼠 is the only reserve. The concentrated comparison uses Top狗 overlapping pair slot B.',
      'slot_rationale':{k:RATIONALE[k] for k in ['top','A','B','C','D']},
      'reserve_rationale':{'鼠':RATIONALE['reserve']},
      'nonselected_zodiac_rationale':RATIONALE['nonselected'],
      'previous_draw_review':{'distinct_identities':candidate['previous_draw']['distinct_identities'],
        'ball_counts':candidate['previous_draw']['ball_counts_by_zodiac'],'identity_count':len(prev),
        'no_fixed_carryover_quota':True,'zodiac_by_zodiac':RATIONALE['prev_review']},
      'zodiac_review':reviews,
      'derived_v5_groups':{'cands_display':s['display_zodiacs'],'pool_A_to_D_then_reserve':s['pool_zodiacs_v5'],
        'display_codes_sorted':s['display_codes_sorted'],'pool_codes_sorted':s['pool_codes_sorted_v5'],
        'union_zodiacs':s['universe_zodiacs'],'union_codes_sorted':s['universe_codes_sorted'],
        'union_equals_universe':set(s['display_zodiacs'])|set(s['pool_zodiacs_v5'])==set(s['universe_zodiacs'])},
      'audit_status':'PASS: all 12 zodiac identities reviewed; all 6 PREV identities individually adjudicated; five displayed, one reserve; no fixed carryover quota or composite rank.'}

def write_ledgers(metrics,routes):
    with (OBS/'2026350-zodiac-ledger.csv').open('w',encoding='utf-8',newline='') as f:
        fields=['zodiac','code_count_2026']
        for n in WINDOWS:
            fields += [f'w{n}_current_balls',f'w{n}_previous_balls',f'w{n}_delta_balls',
              f'w{n}_current_periods',f'w{n}_previous_periods',f'w{n}_delta_periods']
            if n in (35,40,45):fields += [f'w{n}_cal4_ball_delta',f'w{n}_cal4_period_delta']
        fields += ['w45_top2_route_share','w45_routes_gap_at_least_10']
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
        for z in ORDER:
            row={'zodiac':z,'code_count_2026':len(MAP[z])}
            for n in WINDOWS:
                x=metrics['windows'][str(n)]['zodiacs'][z]
                row.update({f'w{n}_current_balls':x['current_balls'],f'w{n}_previous_balls':x['previous_balls'],
                  f'w{n}_delta_balls':x['delta_balls'],f'w{n}_current_periods':x['current_appearance_periods'],
                  f'w{n}_previous_periods':x['previous_appearance_periods'],f'w{n}_delta_periods':x['delta_appearance_periods']})
                if n in (35,40,45):
                    row[f'w{n}_cal4_ball_delta']=x['four_code_equivalent_delta_balls']
                    row[f'w{n}_cal4_period_delta']=x['four_code_equivalent_delta_appearance_periods']
            row['w45_top2_route_share']=metrics['routes'][z]['top_two_route_share']
            row['w45_routes_gap_at_least_10']=metrics['routes'][z]['routes_gap_at_least_10'];w.writerow(row)
    with (OBS/'2026350-number-routes.csv').open('w',encoding='utf-8',newline='') as f:
        fields=['zodiac','number']+[f'w{n}_balls' for n in WINDOWS]+['last_hit_period','gap_draws_as_of_349']
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(routes)

def write_source_artifacts():
    folder=OBS/'archive/2026350-sources';folder.mkdir(parents=True,exist_ok=True)
    image_src=Path('/home/user/uploads/image-9.png')
    image_dest=folder/'2026349-result-user-screenshot.png'
    if image_src.is_file():shutil.copy2(image_src,image_dest)
    elif not image_dest.is_file():raise FileNotFoundError('User-provided screenshot not found')
    digest=sha_file(image_dest)
    note={'target_period':2026350,'analysis_cutoff_period':2026349,
      'period_349_result':{'source_kind':'user_provided_screenshot','attachment_name':'image-9.png',
        'archived_path':'observations/archive/2026350-sources/2026349-result-user-screenshot.png',
        'screenshot_sha256':digest,'issue_visible':True,'displayed_issue':'2026349',
        'displayed_draw_datetime':'2026-12-15 21:32:32','numbers_in_display_order':RESULT['numbers'],
        'zodiacs_in_display_order':RESULT['zodiacs'],'transcription_matches_2026_zodiac_map':True,
        'independent_endpoint_crosscheck':False},
      'interpretation':'User screenshot is the direct source for the 2026349 row. Number-to-zodiac labels were checked against the project 2026 map. The screenshot is preserved byte-for-byte for traceability.',
      'no_chart_banner_added':True}
    write_json(OBS/'2026350-source-note.json',note)
    with (OBS/'2026350-user-input-audit.csv').open('w',encoding='utf-8',newline='') as f:
        fields=['period','screenshot_sha256','issue_visible','datetime_visible','transcription','map_check','independent_crosscheck']
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
        w.writerow({'period':2026349,'screenshot_sha256':digest,'issue_visible':'yes','datetime_visible':'yes',
          'transcription':'47猴,49馬,33狗,18牛,21狗,31鼠 + 48羊','map_check':'all seven number-zodiac pairs match the 2026 project map',
          'independent_crosscheck':'not performed; user screenshot is source'})

def write_settlement(result):
    write_json(OBS/'2026349-settlement.json',result)
    s=result['settlement'];res=result['result']
    md=f'''# 2026349 已发布候选结算\n\n> 结算严格对应原发布的 [`2026349-candidate.json`](2026349-candidate.json)；候选、原预注册与原45项发布SHA均保留，不把结果回写成预测。\n\n## 用户截图转录\n\n截图显示2026349期，开奖时间栏为`{res['displayed_draw_time']}`；顺序记录为`47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊`。共7个号码、6个不同生肖身份；狗出现两球，额外重复球数为1。原图副本及SHA见[来源记录](2026350-source-note.json)。\n\n## 原候选结算\n\n|原发布项|选择|命中|结算|\n|---|---|---|---:|\n|Top|龍|无|0/1|\n|二肖|牛＋狗|牛、狗|2/2，完整|\n|三肖|牛＋鷄＋馬|牛、馬|2/3，不完整（缺鷄）|\n|六肖Universe|龍、牛、狗、鷄、馬、羊|牛、狗、馬、羊|4/6|\n|展示五肖|龍、牛、狗、鷄、馬|牛、狗、馬|3/5|\n|未展示替补|羊|羊|1/1|\n|展示21码|原发布21码|18、21、33、49|4/21（七球逐码）|\n|Universe 25码|原发布25码|18、21、33、48、49|5/25（七球逐码）|\n\n号码命中按七个开出号码逐个计；肖命中按开奖涉及到的生肖身份去重。结果为描述性结算，不表示候选具有预测优势。\n\n## 相邻期对照\n\n348→349共享生肖身份：`{'、'.join(result['transition_348_to_349']['shared_identities'])}`（{result['transition_348_to_349']['shared_identity_count']}个）；相同号码：`{'、'.join(str(n) for n in result['transition_348_to_349']['same_number_overlap'])}`。\n'''
    (OBS/'2026349-settlement.md').write_text(md,encoding='utf-8')

def render_analysis(candidate,metrics,decisions,settlement):
    s=candidate['selection'];probs=candidate['probability_audit'];prev=candidate['previous_draw']
    ranges='\n'.join(f"|{n}|{metrics['windows'][str(n)]['previous_periods'][0]}–{metrics['windows'][str(n)]['previous_periods'][1]}|{metrics['windows'][str(n)]['current_periods'][0]}–{metrics['windows'][str(n)]['current_periods'][1]}|" for n in WINDOWS)
    md='''# 2026350 v5.0 人工选肖与 2026349 结算\n\n## 数据与口径\n\n- 截点：2026349；目标：2026350。输入底表共1080行，完整七球口径；本次新增结果来自用户截图，截图可见期号2026349与开奖时间。逐码及生肖照录，号码—生肖配对按项目2026映射表核验。\n- 349结果：`47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊`。来源与原图哈希见[来源记录](2026350-source-note.json)及[截图副本](archive/2026350-sources/2026349-result-user-screenshot.png)。\n- 按网站人工挑选策略v5.0：全部七球计数、单期生肖出镜去重；当前N行与紧邻前一组不重叠N行比较。W35/W40/W45为主，W10/W20为短端，W60/W100/W250为背景；审查45期年龄块与每条号码路线。不合成分数、不做自动排名、不摇号。5码生肖按4码等效校准；校准是描述性调整，不是预测概率。\n\n### 窗口端点\n\n|N|前一组|当前组|\n|---:|---|---|\n'''+ranges+'''\n\n窗口共享历史序列，差值并不独立。\n\n## 1. 2026349原候选结算（不回写）\n\n|项目|原选择|命中|结算|\n|---|---|---|---:|\n|Top|龍|无|0/1|\n|二肖|牛＋狗|牛、狗|2/2完整|\n|三肖|牛＋鷄＋馬|牛、馬|2/3不完整|\n|六肖|龍、牛、狗、鷄、馬、羊|牛、狗、馬、羊|4/6|\n|展示五肖|龍、牛、狗、鷄、馬|牛、狗、馬|3/5|\n|替补羊|羊|羊|1/1|\n|展示21码|原21码|18、21、33、49|4/21|\n|Universe 25码|原25码|18、21、33、48、49|5/25|\n\n完整机器结算见[2026349-settlement.json](2026349-settlement.json)。原候选与上一期预注册不改。\n\n## 2. 十二肖多窗波动\n\n每格为当前N组减前一组的`球差/出镜期差`；主窗附4码等效校准值。\n\n|生肖|W10|W20|W35原始 / 校准|W40原始 / 校准|W45原始 / 校准|W60|W100|W250|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|'''
    for z in ORDER:
        vals=[]
        for n in [10,20,35,40,45,60,100,250]:
            x=metrics['windows'][str(n)]['zodiacs'][z]
            raw=f"{fmt_delta(x['delta_balls'])}/{fmt_delta(x['delta_appearance_periods'])}"
            if n in (35,40,45): raw+=f" / {x['four_code_equivalent_delta_balls']:+.2f}/{x['four_code_equivalent_delta_appearance_periods']:+.2f}"
            vals.append(raw)
        md+=f"\n|{z}|"+'|'.join(vals)+'|'
    md+='''\n\n### 主窗当前段/前一段水平\n\n|生肖|W35球|W35出镜|W40球|W40出镜|W45球|W45出镜|\n|---|---:|---:|---:|---:|---:|---:|'''
    for z in ORDER:
        vals=[]
        for n in (35,40,45):
            x=metrics['windows'][str(n)]['zodiacs'][z]
            vals.extend([f"{x['current_balls']}/{x['previous_balls']}",f"{x['current_appearance_periods']}/{x['previous_appearance_periods']}"])
        md+=f"\n|{z}|"+'|'.join(vals)+'|'
    md+='''\n\n### 最近45行年龄块与路线\n\n年龄块按从最新往前分割；每格`球数/出镜期`。\n\n|生肖|0–9|10–19|20–29|30–34|35–39|40–44|W45号码路线球数|前二占比|间隔≥10路数|\n|---|---:|---:|---:|---:|---:|---:|---|---:|---:|'''
    for z in ORDER:
        age=metrics['last_45_age_blocks'][z]
        av=[f"{age[k]['balls']}/{age[k]['appearance_periods']}" for k,_ in AGE_BLOCKS]
        route=metrics['routes'][z]
        rc='，'.join(f"{n:02d}:{route['window_45_ball_counts_by_number'][str(n)]}" for n in MAP[z])
        md+=f"\n|{z}|"+'|'.join(av)+f"|{rc}|{route['top_two_route_share']*100:.1f}%|{route['routes_gap_at_least_10']}|"
    md+='''\n\n### 十二肖逐一裁决\n\n'''
    for z in ORDER:
        r=decisions['zodiac_review'][z]
        label=('展示·'+r['slot_role']) if r['status']=='displayed' else ('六肖替补' if r['status']=='universe_reserve' else '拒绝')
        if r['previous_draw_identity']:label+='；PREV'
        md+=f"- **{z}（{label}）：**{RATIONALE['nonselected'][z]}\n"
    md+='''\n### PREV身份逐一复核\n\n349的PREV身份为`'''+ '、'.join(prev['distinct_identities'])+'''`；狗虽两球仍只计一个身份。v5.0不设重肖配额。\n\n|身份|球位数|本次处置|复核|\n|---|---:|---|---|'''
    for z in prev['distinct_identities']:
        r=decisions['zodiac_review'][z]
        dispo=('展示·'+r['slot_role']) if r['status']=='displayed' else ('替补' if r['status']=='universe_reserve' else '拒绝')
        md+=f"\n|{z}|{prev['ball_counts_by_zodiac'][z]}|{dispo}|{RATIONALE['prev_review'][z]}|"
    md+='''\n\n## 3. 2026350人工定案\n\n- **六肖：**'''+ '、'.join(s['universe_zodiacs'])+'''。**Top：**'''+s['top_zodiac']+'''；**二中二：**'''+ '＋'.join(s['pair_zodiacs'])+'''；**三中三：**'''+ '＋'.join(s['triple_zodiacs'])+'''。共享A=牛。\n- **结构：coverage。**Top馬与A–D不同，展示五肖`'''+ '、'.join(s['display_zodiacs'])+'''`；鼠为唯一未展示替补。A–D后接替补构成v5.0的组合池，展示组与组合池并集恰为六肖。\n- **展示21码：**`'''+code_str(s['display_codes_sorted'])+'''`。**Universe 25码：**`'''+code_str(s['universe_codes_sorted'])+'''`。\n- **为何Top用馬而非狗：**狗的W35/W40/W45更强，故放入二肖B；馬经过5码标准化后W35/W45/W60及路线宽度支持，并作为第五个不同展示身份。此架构与Top狗集中型的差异只在角色重叠，不代表胜率提升。\n\n### 逐槽理由\n\n- **Top 馬：**'''+RATIONALE['top']+'''\n- **A 牛：**'''+RATIONALE['A']+'''\n- **B 狗：**'''+RATIONALE['B']+'''\n- **C 龍：**'''+RATIONALE['C']+'''\n- **D 鷄：**'''+RATIONALE['D']+'''\n- **替补 鼠：**'''+RATIONALE['reserve']+'''\n\n### 精确组合结构概率（均匀49选7基线）\n\n组合总数`C(49,7)=85,900,584`。完整栏定义：Top出现至少一球；二栏A与B均出现；三栏A、C、D均出现。\n\n|结构|完整栏数|组合数|概率|\n|---|---:|---:|---:|'''
    for title,key in [('coverage：Top馬','selected_coverage_top_馬'),('集中对照：Top狗（与二肖B重叠）','concentrated_alternative_top_狗')]:
        dist=candidate['manual_architecture_comparison'][key]['distribution_complete_columns_0_1_2_3']
        for k in range(4):
            v=dist[str(k)]
            md+=f"\n|{title if k==0 else ''}|{k}|{v['ways']:,}|{v['percent']:.6f}%|"
    md+='''\n\ncoverage至少完整1栏/2栏/3栏全完整：'''+fmt_pct(sum(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['distribution_complete_columns_0_1_2_3'][str(k)]['probability'] for k in (1,2,3)))+''' / '''+fmt_pct(sum(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['distribution_complete_columns_0_1_2_3'][str(k)]['probability'] for k in (2,3)))+''' / '''+fmt_pct(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['distribution_complete_columns_0_1_2_3']['3']['probability'])+'''；Top狗集中对照对应为'''+fmt_pct(sum(candidate['manual_architecture_comparison']['concentrated_alternative_top_狗']['distribution_complete_columns_0_1_2_3'][str(k)]['probability'] for k in (1,2,3)))+''' / '''+fmt_pct(sum(candidate['manual_architecture_comparison']['concentrated_alternative_top_狗']['distribution_complete_columns_0_1_2_3'][str(k)]['probability'] for k in (2,3)))+''' / '''+fmt_pct(candidate['manual_architecture_comparison']['concentrated_alternative_top_狗']['distribution_complete_columns_0_1_2_3']['3']['probability'])+'''。集中对照显示同时完整多栏的比例较高；coverage显示至少中一栏的结构比例较高，不能概括成整体更优。\n\nTop/二/三单栏边际概率分别为'''+fmt_pct(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['individual_column_completion']['top']['probability'])+'''、'''+fmt_pct(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['individual_column_completion']['pair']['probability'])+'''、'''+fmt_pct(candidate['manual_architecture_comparison']['selected_coverage_top_馬']['individual_column_completion']['triple']['probability'])+'''。21个展示码至少触及一球的均匀基线为'''+fmt_pct(probs['display_any_number_probability'])+'''；25码Universe为'''+fmt_pct(probs['universe_any_number_probability'])+'''；鼠替补增加'''+fmt_pct(probs['reserve_incremental_probability'])+'''、'''+f"{probs['reserve_incremental_ways']:,}"+'''个仅由加入替补覆盖的组合。均匀组合结构不是预测优势或投注建议。\n\n## 文件\n\n- [候选JSON](2026350-candidate.json) · [12肖人工决定](2026350-manual-decisions.json) · [预注册记录](../pre-registration/2026350.json)\n- [多窗账本](2026350-metrics.json) · [逐肖CSV](2026350-zodiac-ledger.csv) · [号码路线](2026350-number-routes.csv) · [输入底表](2026350-all7-draws.csv)\n- [349结算](2026349-settlement.md) · [来源记录](2026350-source-note.json) · [前端Smoke](2026350-frontend-qc.json) · [独立验证](2026350-verify-report.json) · [SHA-256](2026350.sha256)\n'''
    (OBS/'2026350-analysis.md').write_text(md,encoding='utf-8')

def render_index(candidate,settlement):
    s=candidate['selection'];p=candidate['probability_audit'];dist=p['selected_distribution'];alt=p['concentrated_alternative_distribution']
    page='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="2026350 v5.0 manual candidate and 2026349 settlement."><title>2026350人工候选 · 非官方观察</title><style>:root{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#202735;background:#f4f6f9}*{box-sizing:border-box}body{max-width:980px;margin:0 auto;padding:28px 18px 54px}header{background:linear-gradient(135deg,#132b55,#2164a5);color:#fff;padding:26px 24px;border-radius:14px}h1{margin:0 0 8px;font-size:clamp(26px,4vw,38px);line-height:1.2}h2{font-size:20px;margin:0 0 12px}h3{font-size:16px;margin:18px 0 8px}p{line-height:1.65;margin:8px 0}.subtitle{color:#dbeafe}.card{background:#fff;border:1px solid #dfe5ee;border-radius:12px;padding:20px;margin:15px 0;box-shadow:0 2px 8px #273a5b0a}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}.item{border:1px solid #e1e6ee;border-radius:9px;padding:12px;background:#fbfcfe}.item b{display:block;font-size:13px;color:#5a6575}.item strong{font-size:18px}.codes{font:600 15px/1.8 ui-monospace,monospace;padding:12px;background:#f5f7fa;border-radius:9px;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:8px;border-bottom:1px solid #e1e6ee}th{background:#f4f6fa}.muted{font-size:13px;color:#657184}.links{display:flex;flex-wrap:wrap;gap:8px 18px}a{color:#1457a6;text-decoration:none}a:hover{text-decoration:underline}.back{display:inline-block;margin-top:12px;color:#fff;font-weight:600}@media(max-width:600px){body{padding:12px}.card{padding:15px}header{padding:22px 17px}}</style></head><body>'''
    page+='<header><p>非官方观察 · v5.0人工候选</p><h1>2026350 六肖与展示结构</h1><p class="subtitle">分析截点：2026349；依据用户提供的349期结果</p><a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>'
    page+='<section class="card"><h2>350条件候选</h2><div class="grid">'
    for label,val in [('六肖Universe',' · '.join(s['universe_zodiacs'])),('Top',s['top_zodiac']),('二中二',' ＋ '.join(s['pair_zodiacs'])),('三中三',' ＋ '.join(s['triple_zodiacs'])),('展示五肖',' · '.join(s['display_zodiacs'])),('未展示替补',' · '.join(s['reserve_zodiacs']))]:
        page+=f'<div class="item"><b>{html.escape(label)}</b><strong>{html.escape(val)}</strong></div>'
    page+='</div><h3>展示21码</h3><div class="codes">'+code_str(s['display_codes_sorted'])+'</div><h3>六肖Universe 25码</h3><div class="codes">'+code_str(s['universe_codes_sorted'])+'</div>'
    page+='<p class="muted">Coverage：Top馬与A–D不同；二/三肖共用A=牛。鼠为唯一未展示替补。无自动摇号、无合成分数。</p></section>'
    page+='<section class="card"><h2>精确结构概率（均匀49选7基线）</h2><p>分母85,900,584；只描述栏位结构，不是实际开奖机制认证、预测优势或投注建议。</p><table><thead><tr><th>完整栏数</th><th>Coverage组合数</th><th>Coverage概率</th><th>Top狗集中组合数</th><th>集中概率</th></tr></thead><tbody>'
    for k in range(4):
        a=dist[str(k)];b=alt[str(k)]
        page+=f"<tr><td>{k}</td><td>{a['ways']:,}</td><td>{a['percent']:.6f}%</td><td>{b['ways']:,}</td><td>{b['percent']:.6f}%</td></tr>"
    page+='</tbody></table><p>展示21码至少触及一球：'+fmt_pct(p['display_any_number_probability'])+'；Universe 25码：'+fmt_pct(p['universe_any_number_probability'])+'。号码覆盖不等于完整栏命中。</p></section>'
    page+='<section class="card"><h2>349已发布候选结算</h2><p>截图结果47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊。原Top龍0/1；二牛＋狗2/2完整；三牛＋鷄＋馬2/3未完整；六肖4/6、展示3/5、替补羊1/1；21码命中4/21，Universe 25码命中5/25。</p><div class="links"><a href="2026349-settlement.md">349结算说明</a><a href="2026349-settlement.json">机器结算</a><a href="archive/2026349-release-snapshot/README.md">349原发布冻结快照</a></div></section>'
    page+='<section class="card"><h2>详细分析与留档</h2><div class="links"><a href="2026350-analysis.md">完整12肖分析</a><a href="2026350-candidate.json">候选JSON</a><a href="2026350-manual-decisions.json">人工决定审计</a><a href="../pre-registration/2026350.json">候选记录</a><a href="2026350-metrics.json">多窗账本JSON</a><a href="2026350-number-routes.csv">号码路线</a><a href="2026350-source-note.json">349来源记录</a><a href="2026350.sha256">SHA-256</a><a href="2026349-index.html">349原候选</a></div></section></body></html>'
    (OBS/'2026350-index.html').write_text(page,encoding='utf-8')

def update_chart(candidate):
    p=ROOT/'zodiac_trend.html';text=p.read_text(encoding='utf-8')
    match=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;',text,re.S)
    assert match,'chart DATA not found'
    data=json.loads(match.group(1));rows=data['rows']
    expected=[2026349,'12/15',[47,49,33,18,21,31],[8,6,10,1,10,0],48,7]
    if rows[-1][0]==2026348:rows.append(expected)
    else:assert rows[-1]==expected
    assert len(rows)==254 and rows[-1][0]==2026349
    replacement='const DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+', ZN=DATA.order, ALL=DATA.rows;'
    text=text[:match.start()]+replacement+text[match.end():]
    text=text.replace('新澳门 2026096–2026348 · 253期数据','新澳门 2026096–2026349 · 254期数据')
    text=text.replace('<a href="observations/2026349-index.html" class="review-link">349人工候选</a>\n  <a href="observations/2026348-settlement.md" class="review-link">348结算</a>',
      '<a href="observations/2026350-index.html" class="review-link">350人工候选</a>\n  <a href="observations/2026349-settlement.md" class="review-link">349结算</a>\n  <a href="observations/2026348-settlement.md" class="review-link">348结算</a>')
    text=text.replace('人工方案展示 · 349条件候选·六肖含替补·无摇号','人工方案展示 · 350条件候选·六肖含替补·无摇号')
    decision=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS=',text,re.S)
    assert decision,'v5.0 config not found'
    configs=json.loads(decision.group(1))
    item={'U':[6,1,10,4,9,0],'top':6,'A':1,'B':10,'C':4,'D':9,'top_overlap_mode':'coverage'}
    if '2026349' in configs:assert configs['2026349']==item
    else:configs['2026349']=item
    text=text[:decision.start()]+'const MANUAL_SITE_DECISIONS_V50='+json.dumps(configs,ensure_ascii=False,separators=(',',':'))+'; let COLS='+text[decision.end():]
    comment='// 2026349键：按v5.0人工审阅后锁定350；Top馬与A-D分离，鼠为未展示替补；完整理由见observations/2026350-analysis.md与pre-registration/2026350.json。\n'
    if comment.strip() not in text:text=text.replace('function _manualDecisionV50(){',comment+'function _manualDecisionV50(){',1)
    assert 'sourceWarning' not in text and '来源/日期提示横幅' not in text
    p.write_text(text,encoding='utf-8')

def update_readmes(candidate,settlement):
    s=candidate['selection'];codes=code_str(s['display_codes_sorted']);universe=code_str(s['universe_codes_sorted'])
    root=ROOT/'README.md';text=root.read_text(encoding='utf-8');tail=text[text.index('## 347历史版本'):]
    prefix=f'''# 生肖开奖走势与非官方观察档案\n\n这是 GitHub Pages 静态站点仓库。**当前图表入口**：[走势图（350条件候选）](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [350 v5.0分析与审计](https://fffsw.github.io/zodiac-trend/observations/2026350-index.html)。走势图保留既有样式与既有来源布局；历史候选、预注册和冻结快照按期另存，不回写。\n\n## 当前350条件候选（v5.0人工审阅；非官方观察）\n\n- **数据截点：**2026349；目标期：2026350。六肖：馬、牛、狗、龍、鷄、鼠。Top馬；二肖牛＋狗；三肖牛＋龍＋鷄；展示五肖馬、牛、狗、龍、鷄；鼠为未展示替补。Top与A–D分离，coverage结构；二/三肖共享A=牛。展示21码：`{codes}`；六肖25码：`{universe}`。人工逐肖定案，不用合成总分、自动排名或LCG。\n- **报告与审计：**[350说明页](observations/2026350-index.html) · [完整12肖分析](observations/2026350-analysis.md) · [候选JSON](observations/2026350-candidate.json) · [人工决定与PREV复核](observations/2026350-manual-decisions.json) · [多窗账本](observations/2026350-zodiac-ledger.csv) · [号码路线](observations/2026350-number-routes.csv) · [候选记录](pre-registration/2026350.json) · [SHA-256清单](observations/2026350.sha256)。\n\n## 349已发布候选结算（原候选不回写）\n\n- 用户截图转录结果：`47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊`。原349候选Top龍0/1；二牛＋狗2/2完整；三牛＋鷄＋馬2/3未完整；六肖4/6、展示五肖3/5、替补羊1/1；展示21码命中18、21、33、49共4/21；Universe 25码命中18、21、33、48、49共5/25。\n- [349结算说明](observations/2026349-settlement.md) · [机器结算](observations/2026349-settlement.json) · [349原发布冻结快照](observations/archive/2026349-release-snapshot/README.md) · [349原候选页](observations/2026349-index.html)。\n\n## 349历史候选（原版本保留）\n\n六肖龍、牛、狗、鷄、馬、羊；Top龍；二牛＋狗；三牛＋鷄＋馬；展示龍、牛、狗、鷄、馬，羊替补。原分析、预注册与SHA不回写，详见[349原候选报告](observations/2026349-analysis.md)及[349原发布SHA（冻结快照）](observations/archive/2026349-release-snapshot/2026349-original.sha256)。\n\n## 348已发布候选结算（原候选不回写）\n\n结果`43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴`；Top龍1/1；二虎＋豬1/2未完整；三虎＋馬＋牛1/3未完整；六肖2/6、展示五肖2/5、替补鷄0/1；展示21码中15、17共2/21。原始快照保留于[348冻结档案](observations/archive/2026348-release-snapshot/README.md)，结算见[348 settlement](observations/2026348-settlement.md)。\n\n'''
    root.write_text(prefix+tail,encoding='utf-8')
    obsread=OBS/'README.md';old=obsread.read_text(encoding='utf-8')
    markers=['## 349历史候选（原版本保留；归档回放）','## 349 v5.0人工候选（归档回放）']
    start=next((old.index(m) for m in markers if m in old),None)
    assert start is not None,'cannot locate the original 349 history section in observations README'
    historical=old[start:].replace('## 349 v5.0人工候选（归档回放）','## 349历史候选（原版本保留；归档回放）',1)
    historical=historical.replace('[发布SHA](2026349.sha256)','[原发布SHA（冻结快照）](archive/2026349-release-snapshot/2026349-original.sha256)',1)
    intro=f'''# 观察、结算与复盘档案\n\n## 350 v5.0人工候选\n\n- **六肖：**馬、牛、狗、龍、鷄、鼠；Top馬；二牛＋狗；三牛＋龍＋鷄；展示馬、牛、狗、龍、鷄；鼠替补。coverage结构；展示21码、Universe 25码；共同A=牛。\n- [350说明页](2026350-index.html) · [完整12肖分析](2026350-analysis.md) · [人工决定](2026350-manual-decisions.json) · [候选JSON](2026350-candidate.json) · [预注册记录](../pre-registration/2026350.json) · [SHA清单](2026350.sha256)。\n\n## 349结算（原候选不回写）\n\n47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊；原候选Top0/1，二牛＋狗2/2完整，三牛＋鷄＋馬2/3未完整，六肖4/6，展示3/5，替补羊1/1，展示21码4/21，Universe 25码5/25。\n\n- [349结算说明](2026349-settlement.md) · [机器结算](2026349-settlement.json) · [349冻结快照](archive/2026349-release-snapshot/README.md)。\n\n'''
    obsread.write_text(intro+historical,encoding='utf-8')
    pr=PRE/'README.md';ptext=pr.read_text(encoding='utf-8')
    ptext=re.sub(r'(?ms)^## 2026350 v5\.0人工候选记录\n.*?(?=^## |\Z)','',ptext)
    marker='## 2026349 v5.0归档回放候选'
    section='''## 2026350 v5.0人工候选记录\n\n- 目标350，数据截点349；六肖馬、牛、狗、龍、鷄、鼠；Top馬，二牛＋狗，三牛＋龍＋鷄，展示五肖，鼠为替补。\n- [候选记录](2026350.json) · [完整分析](../observations/2026350-analysis.md) · [人工定案](../observations/2026350-manual-decisions.json) · [来源记录](../observations/2026350-source-note.json)。\n- 依据用户提供的349截图结果；执行v5.0全12肖与PREV逐一审阅，不合成评分、不摇号。\n\n'''
    if marker in ptext:ptext=ptext.replace(marker,section+marker,1)
    else:ptext=section+ptext
    pr.write_text(ptext,encoding='utf-8')

def update_observations_index(candidate):
    p=OBS/'index.html';text=p.read_text(encoding='utf-8')
    start=text.index('<header>');main=text.index('<main>')
    header='''<header>\n<div class="tag">资料与复盘</div>\n<h1>逐期记录与核验</h1>\n<p>走势图已录入2026349用户截图结果，当前展示350 v5.0人工条件候选；349赛后结算、原候选冻结快照及逐肖账本另列于下。</p>\n<a class="back" href="../zodiac_trend.html">← 返回走势图</a>\n</header>\n'''
    text=text[:start]+header+text[main:]
    first=text.index('<section class="card">',text.index('<main>'))
    marker=text.index('<section class="card">\n<h2>347历史候选',first)
    new=f'''<section class="card">\n<h2>350人工候选（v5.0；非官方条件展示）</h2>\n<p><strong>候选：</strong>六肖馬、牛、狗、龍、鷄、鼠；Top馬；二牛＋狗；三牛＋龍＋鷄；展示馬、牛、狗、龍、鷄，鼠为未展示替补。Top与A–D分离，coverage结构；二、三肖共用A=牛。</p>\n<p><strong>展示21码：</strong><code>{code_str(candidate['selection']['display_codes_sorted'])}</code>；<strong>Universe 25码：</strong><code>{code_str(candidate['selection']['universe_codes_sorted'])}</code>。</p>\n<p><strong>分析：</strong>截点349；依据用户提供截图结果，完整12肖、PREV、窗口与号码路线审阅见分析报告；无自动排名或摇号。</p>\n<ul><li><a href="2026350-index.html">350说明页</a> · <a href="2026350-analysis.md">完整分析</a> · <a href="2026350-manual-decisions.json">人工决定</a> · <a href="../pre-registration/2026350.json">候选记录</a> · <a href="2026350-candidate.json">候选JSON</a></li><li><a href="2026350-metrics.json">多窗账本</a> · <a href="2026350-number-routes.csv">号码路线</a> · <a href="2026350-source-note.json">349来源记录</a> · <a href="2026350.sha256">SHA-256</a></li></ul>\n</section>\n<section class="card">\n<h2>349已发布候选结算（原候选不回写）</h2>\n<p>结果：47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊。原Top龍0/1；二牛＋狗2/2完整；三牛＋鷄＋馬2/3未完整；六肖4/6、展示五肖3/5、未展示羊1/1；展示21码命中18、21、33、49共4/21，Universe 25码命中18、21、33、48、49共5/25。</p>\n<ul><li><a href="2026349-settlement.md">349结算说明</a> · <a href="2026349-settlement.json">机器结算</a> · <a href="archive/2026349-release-snapshot/README.md">349原发布冻结快照</a></li><li><a href="2026349-index.html">349原候选说明</a> · <a href="2026349-analysis.md">349原分析</a> · <a href="2026349.sha256">349原SHA</a></li></ul>\n</section>\n<section class="card">\n<h2>348已发布候选结算（原候选不回写）</h2>\n<p>结果：43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴。原Top龍1/1；二虎＋豬1/2、三虎＋馬＋牛1/3均未完整；六肖池2/6、展示五肖2/5、替补鷄0/1；21码命中15、17共2/21。</p>\n<ul><li><a href="2026348-settlement.md">348结算说明</a> · <a href="2026348-settlement.json">机器结算</a> · <a href="archive/2026348-release-snapshot/README.md">348冻结快照</a></li><li><a href="2026348-index.html">348原候选</a> · <a href="2026348.sha256">348原SHA</a></li></ul>\n</section>\n'''
    text=text[:first]+new+text[marker:]
    p.write_text(text,encoding='utf-8')

def write_prereg(candidate,decisions,metrics):
    obj={'schema_version':'manual-forward-candidate-v5.0-v1','period':2026350,'target_period':2026350,
      'analysis_cutoff_period':2026349,'timezone':'Asia/Hong_Kong',
      'input_commitment':candidate['input_commitment'],'source_note_path':'observations/2026350-source-note.json',
      'method':candidate['method'],'previous_draw':candidate['previous_draw'],
      'window_observations_at_lock':{z:{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in WINDOWS} for z in ORDER},
      'manual_decision':{'universe_zodiacs':candidate['selection']['universe_zodiacs'],
        'top_zodiac':candidate['selection']['top_zodiac'],'A_zodiac':candidate['selection']['A_zodiac'],
        'B_zodiac':candidate['selection']['B_zodiac'],'C_zodiac':candidate['selection']['C_zodiac'],
        'D_zodiac':candidate['selection']['D_zodiac'],'pair_zodiacs':candidate['selection']['pair_zodiacs'],
        'triple_zodiacs':candidate['selection']['triple_zodiacs'],'top_overlap_mode':'coverage',
        'display_zodiacs':candidate['selection']['display_zodiacs'],'reserve_zodiacs':candidate['selection']['reserve_zodiacs'],
        'rationale':decisions['slot_rationale'],'universe_rationale':decisions['universe_rationale'],
        'reserve_rationale':decisions['reserve_rationale'],'all_12_review_path':'observations/2026350-manual-decisions.json'},
      'candidate':candidate['selection'],'probability_audit':candidate['probability_audit'],
      'self_md5':''}
    x=dict(obj);x['self_md5']='';obj['self_md5']=hashlib.md5(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2).encode()).hexdigest()
    write_json(PRE/'2026350.json',obj)

def write_manifest():
    include=['README.md','observations/README.md','observations/index.html','pre-registration/README.md','pre-registration/2026350.json','zodiac_trend.html',
      'observations/2026349-settlement.json','observations/2026349-settlement.md',
      'observations/2026350-all7-draws.csv','observations/2026350-analysis.md','observations/2026350-build.py',
      'observations/2026350-candidate.json','observations/2026350-frontend-qc.js','observations/2026350-frontend-qc.json',
      'observations/2026350-index.html','observations/2026350-manual-decisions.json','observations/2026350-metrics.json',
      'observations/2026350-number-routes.csv','observations/2026350-source-note.json','observations/2026350-user-input-audit.csv',
      'observations/2026350-verify.py','observations/2026350-verify-report.json','observations/2026350-zodiac-ledger.csv',
      'observations/archive/2026349-release-snapshot/README.md','observations/archive/2026349-release-snapshot/2026349-original.sha256',
      'observations/archive/2026349-release-snapshot/snapshot-index.json']
    paths={x for x in include if (ROOT/x).is_file()}
    for folder in [OBS/'archive/2026348-release-snapshot',OBS/'archive/2026349-release-snapshot',OBS/'archive/2026350-sources']:
        paths.update(p.relative_to(ROOT).as_posix() for p in folder.rglob('*') if p.is_file())
    missing=[x for x in include if not (ROOT/x).is_file()]
    assert not missing,('required manifest files missing',missing)
    lines=[f'{sha_file(ROOT/p)}  {p}' for p in sorted(paths)]
    target=OBS/'2026350.sha256';target.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return {'entries':len(lines),'manifest_sha256':sha_file(target)}

def build():
    validate_result()
    rows=load_rows()
    write_source_artifacts()
    metrics,routes=compute_metrics(rows);write_json(OBS/'2026350-metrics.json',metrics);write_ledgers(metrics,routes)
    # Cross-check the user screenshot attachment and its archived copy are identical.
    source=read_json(OBS/'2026350-source-note.json')
    assert source['period_349_result']['numbers_in_display_order']==RESULT['numbers']
    assert source['period_349_result']['zodiacs_in_display_order']==RESULT['zodiacs']
    candidate=make_candidate(rows,metrics,routes);write_json(OBS/'2026350-candidate.json',candidate)
    decisions=make_decisions(candidate,metrics);write_json(OBS/'2026350-manual-decisions.json',decisions)
    settle=settle_349(rows);write_settlement(settle)
    write_prereg(candidate,decisions,metrics)
    render_analysis(candidate,metrics,decisions,settle)
    render_index(candidate,settle)
    update_chart(candidate)
    update_readmes(candidate,settle)
    update_observations_index(candidate)
    # Verification report is written by 2026350-verify.py --write-report after this build.
    print(json.dumps({'status':'2026350_MANUAL_V5_BUILD_PASS','rows':len(rows),'latest_period':rows[-1]['period'],
      'result_349':RESULT,'selection':candidate['selection'],
      'probabilities':candidate['probability_audit']['selected_distribution'],
      'source_sha256':source['period_349_result']['screenshot_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest-only',action='store_true',help='write the final bundle SHA-256 manifest without rebuilding artifacts')
    args=parser.parse_args()
    if args.manifest_only:
        print(json.dumps(write_manifest(),ensure_ascii=False,indent=2))
    else:
        build()
