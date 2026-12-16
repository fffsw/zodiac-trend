#!/usr/bin/env python3
"""Build reproducible 2026349 review artifacts from the frozen 2026347 input and 348 result."""
from __future__ import annotations
import csv, gzip, hashlib, json, math, re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE = OBS / '2026347-all7-draws.csv'
OUT = OBS / '2026349-all7-draws.csv'
ORDER = ['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP = {
    '鼠':[7,19,31,43], '牛':[6,18,30,42], '虎':[5,17,29,41], '兔':[4,16,28,40],
    '龍':[3,15,27,39], '蛇':[2,14,26,38], '馬':[1,13,25,37,49], '羊':[12,24,36,48],
    '猴':[11,23,35,47], '鷄':[10,22,34,46], '狗':[9,21,33,45], '豬':[8,20,32,44]
}
WINDOWS = [10,20,35,40,45,60,100,250]
AGE_BLOCKS = [('0–9',10),('10–19',10),('20–29',10),('30–34',5),('35–39',5),('40–44',5)]
# v5.0 manual decision. The site configuration is keyed by the current data tail (348),
# and this record is the next target (349); no score or random-number generator is used.
MANUAL = {
    'target_period':2026349,
    'analysis_cutoff_period':2026348,
    'universe_zodiacs':['龍','牛','狗','鷄','馬','羊'],
    'top_zodiac':'龍','A_zodiac':'牛','B_zodiac':'狗','C_zodiac':'鷄','D_zodiac':'馬',
    'top_overlap_mode':'coverage',
    'pair_zodiacs':['牛','狗'],
    'triple_zodiacs':['牛','鷄','馬'],
    'display_zodiacs':['龍','牛','狗','鷄','馬'],
    'reserve_zodiacs':['羊']
}


def sha_bytes(b:bytes)->str: return hashlib.sha256(b).hexdigest()
def sha_file(p:Path)->str: return sha_bytes(p.read_bytes())
def write_json(p:Path,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read_json(p:Path): return json.loads(p.read_text(encoding='utf-8'))
def draw_counts(part,z):
    balls=sum(r['zodiacs'].count(z) for r in part)
    appearances=sum(z in r['zodiacs'] for r in part)
    return balls,appearances

def q_hit(k:int)->float:
    return 1-math.comb(49-k,7)/math.comb(49,7)

def source_capture_check():
    meta=read_json(OBS/'archive/2026349-sources/2026348-source-verification.json')
    api_path=OBS/'archive/2026349-sources/api-2026348.json'
    gzip_path=OBS/'archive/2026349-sources/kj-history-2033.html.gz'
    api_bytes=api_path.read_bytes(); archive_bytes=gzip.decompress(gzip_path.read_bytes())
    assert sha_file(api_path)==meta['sources'][0]['sha256']
    assert sha_bytes(archive_bytes)==meta['sources'][1]['sha256_uncompressed']
    api=read_json(api_path); assert api.get('result') is True and len(api.get('data',[]))==1
    r=api['data'][0]
    assert r['expect']=='2026348' and r['openTime']=='2026-12-14 21:32:32'
    nums=[int(x) for x in r['openCode'].split(',')]
    zods=r['zodiac'].split(',')
    assert nums==[43,12,15,31,17,26,23]
    assert zods==['鼠','羊','龍','鼠','虎','蛇','猴']
    # Strictly parse the period heading and the seven ordered <li> records in the archive.
    page=archive_bytes.decode('utf-8','replace')
    heading=page.find('2026348')
    assert heading>=0 and '2026年12月14日' in page[max(0,heading-120):heading+30], 'archive lacks the matching period/date heading'
    box=page.find('class="kj-box"',heading)
    ul_end=page.find('</ul>',box)
    assert box>=0 and ul_end>box, 'archive result list not found'
    blocks=re.findall(r'<li\b[^>]*>([\s\S]*?)</li>',page[box:ul_end])
    parsed_nums=[]; parsed_zods=[]
    for li in blocks:
        nm=re.search(r'<dt\b[^>]*>\s*(\d{1,2})\s*</dt>',li)
        if not nm: continue  # archive markup contains one empty <li> placeholder
        dds=re.findall(r'<dd\b[^>]*>([\s\S]*?)</dd>',li)
        assert dds, 'archive ball record parse failed'
        ztxt=re.sub(r'<[^>]*>',' ',dds[0]); ztxt=re.sub(r'\s+',' ',ztxt).strip()
        zm=re.match(r'([鼠牛虎兔龍蛇馬羊猴鷄鸡雞豬猪])',ztxt)
        assert zm, f'archive zodiac parse failed: {ztxt}'
        parsed_nums.append(int(nm.group(1)))
        z=zm.group(1); parsed_zods.append('鷄' if z in ('雞','鸡') else ('豬' if z=='猪' else z))
    assert parsed_nums==nums and parsed_zods==zods, ('API/archive ordered result mismatch',parsed_nums,parsed_zods)
    meta['archive_record_strict_parse']={'heading_date':'2026-12-14','ordered_numbers':parsed_nums,'ordered_zodiacs':parsed_zods}
    return meta, r

def load_rows():
    cols=['period','date','source']+[f'ball_{i}' for i in range(1,8)]+[f'zodiac_{i}' for i in range(1,8)]+['distinct_zodiacs','repeat_extra_balls']
    with BASE.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames==cols
        rows=[]
        for raw in reader:
            item=dict(raw)
            item['period']=int(raw['period'])
            item['date']=raw['date'] or ''
            item['source']=raw['source']
            item['numbers']=[int(raw[f'ball_{i}']) for i in range(1,8)]
            item['zodiacs']=[raw[f'zodiac_{i}'] for i in range(1,8)]
            rows.append(item)
    assert len(rows)==1077 and rows[-1]['period']==2026346
    assert all(rows[i]['period']<rows[i+1]['period'] for i in range(len(rows)-1))
    rows += [
      {'period':2026347,'date':'','source':'user_screenshot_transcription_issue_visible_date_absent_not_independently_verified',
       'numbers':[46,15,49,4,41,32,2],'zodiacs':['鷄','龍','馬','兔','虎','豬','蛇']},
      {'period':2026348,'date':'2026-12-14','source':'user_screenshot_crosschecked_two_third_party_sources',
       'numbers':[43,12,15,31,17,26,23],'zodiacs':['鼠','羊','龍','鼠','虎','蛇','猴']}
    ]
    assert len(rows)==1079 and [r['period'] for r in rows[-2:]]==[2026347,2026348]
    for r in rows:
        assert len(r['numbers'])==7 and len(set(r['numbers']))==7 and all(1<=n<=49 for n in r['numbers'])
        assert len(r['zodiacs'])==7 and all(z in ORDER for z in r['zodiacs'])
    return cols,rows

def write_input(cols,rows):
    with OUT.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n')
        w.writeheader()
        for r in rows:
            row={'period':r['period'],'date':r['date'],'source':r['source']}
            for i,(n,z) in enumerate(zip(r['numbers'],r['zodiacs']),1):
                row[f'ball_{i}']=n; row[f'zodiac_{i}']=z
            row['distinct_zodiacs']=len(set(r['zodiacs']))
            row['repeat_extra_balls']=7-len(set(r['zodiacs']))
            w.writerow(row)

def get_metrics(rows):
    win={}
    q4=q_hit(4)
    for n in WINDOWS:
        cur=rows[-n:]; prev=rows[-2*n:-n]
        assert len(cur)==n and len(prev)==n
        rec={'current_periods':[cur[0]['period'],cur[-1]['period']],
             'previous_periods':[prev[0]['period'],prev[-1]['period']],
             'zodiacs':{}}
        for z in ORDER:
            cb,ca=draw_counts(cur,z); pb,pa=draw_counts(prev,z)
            k=len(MAP[z])
            cal_b=(cb-pb)*4/k
            cal_a=(ca-pa)*q4/q_hit(k)
            rec['zodiacs'][z]={
                'code_count_2026':k,
                'current_balls':cb,'previous_balls':pb,'delta_balls':cb-pb,
                'current_appearance_periods':ca,'previous_appearance_periods':pa,
                'delta_appearance_periods':ca-pa,
                'four_code_equivalent_delta_balls':round(cal_b,6),
                'four_code_equivalent_delta_appearance_periods':round(cal_a,6)
            }
        win[str(n)]=rec
    ages={}
    pos=len(rows)
    for z in ORDER:
        items={}; end=pos
        for label,size in AGE_BLOCKS:
            part=rows[end-size:end]
            b,a=draw_counts(part,z)
            items[label]={'periods':[part[0]['period'],part[-1]['period']],'draws':size,'balls':b,'appearance_periods':a}
            end-=size
        ages[z]=items
    route_rows=[]; route_summary={}
    for z in ORDER:
        route_counts={}; gaps=[]
        for number in MAP[z]:
            route={}
            for n in WINDOWS:
                route[f'w{n}_balls']=sum(number in r['numbers'] for r in rows[-n:])
            occ=[i for i,r in enumerate(rows) if number in r['numbers']]
            gap=len(rows)-1-occ[-1] if occ else None
            last_period=rows[occ[-1]]['period'] if occ else None
            route.update({'zodiac':z,'number':number,'last_hit_period':last_period,'gap_draws_as_of_348':gap})
            route_rows.append(route)
            route_counts[number]=route['w45_balls']; gaps.append(gap)
        total=sum(route_counts.values())
        top2=sum(sorted(route_counts.values(),reverse=True)[:2])
        route_summary[z]={
            'window_45_ball_counts_by_number':{str(n):route_counts[n] for n in MAP[z]},
            'window_45_total_balls':total,
            'top_two_route_share':round(top2/total,6) if total else 0,
            'routes_gap_at_least_10':sum(g is None or g>=10 for g in gaps),
            'route_gaps_draws':{str(n):next(x['gap_draws_as_of_348'] for x in route_rows if x['number']==n) for n in MAP[z]}
        }
    metrics={'schema_version':'2026349-v5-fluctuation-ledger-v1','target_period':2026349,'analysis_cutoff_period':2026348,
      'input_rows':len(rows),'latest_period':rows[-1]['period'],'counting':'All seven balls; repeated balls count individually; appearances deduplicate each zodiac within a draw.',
      'windows':win,'last_45_age_blocks':ages,'routes':route_summary,
      'calibration':{'basis':'Normalize a 5-number zodiac to a four-number equivalent for 2026 comparisons.',
        'balls':'delta_balls * 4/k, where k is the zodiac number-count in the 2026 map.',
        'appearance_periods':'delta_appearance_periods * q(4)/q(k), q(k)=1-C(49-k,7)/C(49,7), using seven draws from 49.',
        'scope':'Primary W35/W40/W45 deltas; calibration corrects map-size only and is descriptive, not predictive.'}}
    return metrics,route_rows

def exact_column_model(top,A,B,C,D):
    denom=math.comb(49,7); ways=[0,0,0,0]; lineways={'top':0,'pair':0,'triple':0}
    sizes=[len(MAP[z]) for z in ORDER]
    def rec(i,left,weight,counts):
        if i==len(ORDER):
            if left: return
            present={ORDER[j] for j,n in enumerate(counts) if n>0}
            a=top in present; b=(A in present and B in present); c=(A in present and C in present and D in present)
            ways[int(a)+int(b)+int(c)]+=weight
            lineways['top']+=weight if a else 0
            lineways['pair']+=weight if b else 0
            lineways['triple']+=weight if c else 0
            return
        for x in range(min(sizes[i],left)+1):
            rec(i+1,left-x,weight*math.comb(sizes[i],x),counts+[x])
    rec(0,7,1,[])
    assert sum(ways)==denom
    distribution={str(i):{'ways':ways[i],'probability':ways[i]/denom,'percent':100*ways[i]/denom} for i in range(4)}
    lines={name:{'ways':v,'probability':v/denom,'percent':100*v/denom} for name,v in lineways.items()}
    return {'denominator':denom,'distribution_complete_columns_0_1_2_3':distribution,'individual_column_completion':lines}

def build_probability():
    total=math.comb(49,7)
    coverage=exact_column_model(MANUAL['top_zodiac'],MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'])
    concentrated=exact_column_model(MANUAL['A_zodiac'],MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'])
    disp_codes=sorted(n for z in MANUAL['display_zodiacs'] for n in MAP[z])
    uni_codes=sorted(n for z in MANUAL['universe_zodiacs'] for n in MAP[z])
    pool_z=MANUAL['pair_zodiacs']+MANUAL['triple_zodiacs']
    # pool is the v5.0 combination identities A/B/C/D plus non-displayed reserve, deduplicated.
    pool_z=[]
    for z in [MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'],*MANUAL['reserve_zodiacs']]:
        if z not in pool_z: pool_z.append(z)
    pool_codes=sorted(n for z in pool_z for n in MAP[z])
    prob_any_display=1-math.comb(49-len(disp_codes),7)/total
    prob_any_universe=1-math.comb(49-len(uni_codes),7)/total
    return {'uniform_model':'A uniformly random 7-number subset drawn from 49; columns complete when every identity required by that column appears at least once among the seven.',
      'selected_coverage_architecture':coverage,'concentrated_alternative':concentrated,
      'display_codes':len(disp_codes),'display_any_number_probability':prob_any_display,
      'universe_codes':len(uni_codes),'universe_any_number_probability':prob_any_universe,
      'pool_zodiacs':pool_z,'pool_codes_sorted':pool_codes}

def settle_348(rows):
    cand=read_json(OBS/'2026348-candidate.json')
    sel=cand['selection'];actual=rows[-1]
    actual_set=set(actual['zodiacs']);actual_nums=set(actual['numbers'])
    U=sel['universe_zodiacs'];top=sel['top_zodiac'];pair=sel['pair_zodiacs'];triple=sel['triple_zodiacs'];display=sel['display_zodiacs'];reserve=[sel['reserve_zodiac']]
    display_codes=set(sel['display_codes_sorted']);uni_codes=set(sel['pool_codes_sorted'])
    def slot(name,selected):
        hit=[z for z in selected if z in actual_set]
        return {'selection':selected,'hits':hit,'missed':[z for z in selected if z not in actual_set],
          'hit_identity_count':len(hit),'identity_count':len(selected),'complete_column':len(hit)==len(selected)}
    display_num_hits=[n for n in actual['numbers'] if n in display_codes]
    result={
      'schema_version':'2026348-settlement-of-published-candidate-v1','target_period':2026348,
      'candidate_source':'observations/2026348-candidate.json; frozen prior to the 348 result; left unchanged.',
      'result':{'period':2026348,'date':'2026-12-14','date_visible_in_screenshot':False,
        'numbers':actual['numbers'],'main_six':actual['numbers'][:6],'special_number':actual['numbers'][6],
        'zodiacs':actual['zodiacs'],'distinct_zodiacs':sorted(actual_set,key=ORDER.index),'distinct_zodiac_count':len(actual_set),'repeat_extra_balls':7-len(actual_set),
        'source_status':'user screenshot matched period-specific API and third-party archive; no official/regulatory certification'},
      'settlement':{
        'top':slot('top',[top]),'pair':slot('pair',pair),'triple':slot('triple',triple),
        'universe':slot('universe',U),'display':slot('display',display),'reserve':slot('reserve',reserve),
        'display_number_hits':display_num_hits,'display_number_hit_count':len(display_num_hits),'display_number_count':len(display_codes),
        'universe_number_hits':[n for n in actual['numbers'] if n in uni_codes],'universe_number_count':len(uni_codes),
        'pair_complete':all(z in actual_set for z in pair),'triple_complete':all(z in actual_set for z in triple)
      },
      'transition_347_to_348':{
        'previous_zodiacs':sorted(set(rows[-2]['zodiacs']),key=ORDER.index),
        'current_zodiacs':sorted(actual_set,key=ORDER.index),
        'shared_identity_count':len(set(rows[-2]['zodiacs'])&actual_set),
        'shared_identities':sorted(set(rows[-2]['zodiacs'])&actual_set,key=ORDER.index),
        'repeated_destination_ball_positions':[z for z in actual['zodiacs'] if z in set(rows[-2]['zodiacs'])],
        'repeated_destination_ball_position_count':sum(z in set(rows[-2]['zodiacs']) for z in actual['zodiacs']),
        'same_number_overlap':sorted(set(rows[-2]['numbers'])&actual_nums)
      },
      'interpretation':'Retrospective settlement only. A hit is not evidence of an edge or improved future odds; no original 348 candidate or preregistration was altered.'
    }
    return result

def make_candidate(metrics,probs,input_sha,source_meta):
    disp=MANUAL['display_zodiacs'];univ=MANUAL['universe_zodiacs']
    disp_codes=sorted(n for z in disp for n in MAP[z]);univ_codes=sorted(n for z in univ for n in MAP[z])
    pool_z=[]
    for z in [MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac'],*MANUAL['reserve_zodiacs']]:
        if z not in pool_z: pool_z.append(z)
    pool_codes=sorted(n for z in pool_z for n in MAP[z])
    prev=['鼠','羊','龍','虎','蛇','猴']
    return {
      'schema_version':'2026349-v5-manual-candidate-v1','status':'conditional_pre_registered_nonofficial',
      'target_period':2026349,'analysis_cutoff_period':2026348,
      'input_commitment':{'path':'observations/2026349-all7-draws.csv','rows':1079,'latest_period':2026348,'sha256':input_sha},
      'source_status':{'period_348':'user screenshot crosschecked against two third-party web endpoints; screenshot date not visible, 2026-12-14 date taken from matching endpoint records; not official/regulatory certification.',
         'period_347':'user-provided screenshot transcription; date not visible and not independently verified.',
         'historical_provenance':'1067 mixed-source rows remain unverified; 337–340 are user-provided/unverified; 341–346 crosschecked to two web endpoints but not official.'},
      'method':{'policy':'website manual-selection v5.0; six-zodiac Universe and every role fixed manually after reviewing all twelve zodiacs.',
        'windows':WINDOWS,'comparison':'current N draws vs immediately preceding non-overlapping N draws; rows are ordered draw sequence, not arithmetic period-number distance.',
        'counting':'All seven balls; duplicate balls count individually; appearances deduplicate each zodiac within each draw.',
        'calibration':metrics['calibration'],'no_composite_score_or_lottery':True,
        'prev_definition':'Distinct zodiac identities in the previous draw including the special ball; used as a marker, not a quota.'},
      'previous_draw':{'period':2026348,'numbers':[43,12,15,31,17,26,23],'zodiacs':['鼠','羊','龍','鼠','虎','蛇','猴'],'distinct_identities':prev},
      'selection':{
        'universe_zodiacs':univ,'top_zodiac':MANUAL['top_zodiac'],'A_zodiac':MANUAL['A_zodiac'],'B_zodiac':MANUAL['B_zodiac'],'C_zodiac':MANUAL['C_zodiac'],'D_zodiac':MANUAL['D_zodiac'],
        'pair_zodiacs':MANUAL['pair_zodiacs'],'triple_zodiacs':MANUAL['triple_zodiacs'],
        'display_zodiacs':disp,'reserve_zodiacs':MANUAL['reserve_zodiacs'],
        'display_identity_count':len(disp),'display_previous_identity_count':len(set(disp)&set(prev)),
        'universe_previous_identity_count':len(set(univ)&set(prev)),
        'top_overlap_mode':MANUAL['top_overlap_mode'],'top_separate_from_A_to_D':MANUAL['top_zodiac'] not in [MANUAL['A_zodiac'],MANUAL['B_zodiac'],MANUAL['C_zodiac'],MANUAL['D_zodiac']],
        'shared_A_risk':'牛 is shared by pair and triple; if 牛 is absent, both combination columns are incomplete.',
        'display_codes_sorted':disp_codes,'display_code_count':len(disp_codes),
        'universe_codes_sorted':univ_codes,'universe_code_count':len(univ_codes),
        'pool_zodiacs_v5':pool_z,'pool_codes_sorted_v5':pool_codes,
        'number_codes_2026_map':{z:MAP[z] for z in univ}
      },
      'probability_audit':probs,
      'limits':['No historical pattern changes the fair-draw probability of a number.','The exact combinatorial table is only a uniform 7-of-49 structural model; it is not a forecast, expected profit, or betting advice.','Historical input has mixed provenance and no demonstrated out-of-sample predictive edge.']
    }

def build():
    source_meta,api_rec=source_capture_check()
    cols,rows=load_rows();write_input(cols,rows)
    input_sha=sha_file(OUT)
    metrics,routes=get_metrics(rows);write_json(OBS/'2026349-metrics.json',metrics)
    with (OBS/'2026349-zodiac-ledger.csv').open('w',encoding='utf-8',newline='') as f:
        field=['zodiac','code_count_2026']
        for n in WINDOWS:
            field += [f'w{n}_current_balls',f'w{n}_previous_balls',f'w{n}_delta_balls',f'w{n}_current_periods',f'w{n}_previous_periods',f'w{n}_delta_periods']
            if n in (35,40,45): field += [f'w{n}_cal4_ball_delta',f'w{n}_cal4_period_delta']
        field += ['w45_top2_route_share','w45_routes_gap_at_least_10']
        w=csv.DictWriter(f,fieldnames=field,lineterminator='\n');w.writeheader()
        for z in ORDER:
            r={'zodiac':z,'code_count_2026':len(MAP[z])}
            for n in WINDOWS:
                x=metrics['windows'][str(n)]['zodiacs'][z]
                r.update({f'w{n}_current_balls':x['current_balls'],f'w{n}_previous_balls':x['previous_balls'],f'w{n}_delta_balls':x['delta_balls'],
                  f'w{n}_current_periods':x['current_appearance_periods'],f'w{n}_previous_periods':x['previous_appearance_periods'],f'w{n}_delta_periods':x['delta_appearance_periods']})
                if n in (35,40,45):
                    r[f'w{n}_cal4_ball_delta']=x['four_code_equivalent_delta_balls'];r[f'w{n}_cal4_period_delta']=x['four_code_equivalent_delta_appearance_periods']
            r['w45_top2_route_share']=metrics['routes'][z]['top_two_route_share'];r['w45_routes_gap_at_least_10']=metrics['routes'][z]['routes_gap_at_least_10'];w.writerow(r)
    with (OBS/'2026349-number-routes.csv').open('w',encoding='utf-8',newline='') as f:
        fields=['zodiac','number']+[f'w{n}_balls' for n in WINDOWS]+['last_hit_period','gap_draws_as_of_348']
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(routes)
    probs=build_probability()
    candidate=make_candidate(metrics,probs,input_sha,source_meta);write_json(OBS/'2026349-candidate.json',candidate)
    # Snapshot the current screenshot input and source provenance for the new forecast.
    source_note={
      'target_period':2026349,'analysis_input_period':2026348,
      'input_kind':'user_provided_screenshot_transcription_crosschecked_two_third_party_sources',
      'user_screenshot_path':'/home/user/uploads/image-8.png',
      'user_screenshot_sha256':source_meta['screenshot_sha256'],
      'date_visible_in_image':False,'screenshot_issue_visible_in_image':False,
      'period_assigned_from':'The chart was displaying a 2026348 candidate and the user identified the submitted image as the latest draw; period 2026348 then matched both period-specific endpoints.',
      'draw_date':'2026-12-14','draw_date_basis':'Matched API and archive record, not inferred from the screenshot.',
      'transcribed_result':{'main_six':[{'number':43,'zodiac':'鼠','wave':'綠'},{'number':12,'zodiac':'羊','wave':'紅'},{'number':15,'zodiac':'龍','wave':'藍'},{'number':31,'zodiac':'鼠','wave':'藍'},{'number':17,'zodiac':'虎','wave':'綠'},{'number':26,'zodiac':'蛇','wave':'藍'}],
       'special':{'number':23,'zodiac':'猴','wave':'紅'}},
      'distinct_zodiac_count':6,'same_draw_repeat_identities':['鼠'],'repeat_extra_balls':1,
      'crosscheck_path':'observations/archive/2026349-sources/2026348-source-verification.json',
      'independent_or_official_certification':False,
      'presentation_preference':'No new warning/banner on the chart; this structured source note preserves provenance and the image-visible-date fact.'
    }
    write_json(OBS/'2026349-source-note.json',source_note)
    settlement=settle_348(rows);write_json(OBS/'2026348-settlement.json',settlement)
    # Machine-readable selection decision with the required v5.0 role rationales.
    decision={
      'schema_version':'manual-site-decision-v5.0','target_period':2026349,'analysis_cutoff_period':2026348,
      'created_at_hong_kong':datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds'),
      'source_report':'observations/2026349-analysis.md','top_overlap_mode':'coverage',
      'universe_zodiac':MANUAL['universe_zodiacs'],
      'top_zodiac':MANUAL['top_zodiac'],'a_zodiac':MANUAL['A_zodiac'],'b_zodiac':MANUAL['B_zodiac'],'c_zodiac':MANUAL['C_zodiac'],'d_zodiac':MANUAL['D_zodiac'],
      'universe_rationale':'No composite score or fixed PREV quota. The six are Dragon, Ox, Dog, Chicken, Horse and Sheep; the displayed five are Dragon, Ox, Dog, Chicken and Horse. Sheep is held as a non-displayed reserve because its positive W10/W20/W35 pulse reverses at W40/W45 and against the W250 background.',
      'slot_rationale':{
        'top':'龍: W10 +4/+4, W35 +1/0, W40 +5/+2, W45 +10/+5 and W250 +26/+21; W100 is -5/-4, and W45 hits are concentrated in 03/15 (68% of 28), so the top role is a low-confidence volatility choice, not an odds claim.',
        'A':'牛: W20 +8/+7, W35 +6/+7, W40 +2/+4 and W45 +1/+4; W10 is flat/slightly down, W100 +4/+1 and W250 -2/+4. It has a broader W45 route spread than several alternatives and is shared by pair and triple, creating disclosed common failure risk.',
        'B':'狗: W35/W40/W45 are +12/+9, +14/+9 and +13/+8, supported by W60/W100/W250; against this, W10 -4/-4 and W20 -2/0 show a near-end slowdown. It pairs with the more stable Ox as an intentionally different fluctuation shape.',
        'C':'鷄: W35 +2/+2, W40 +11/+7, W45 +7/+4, W100 +11/+10, W250 +23/+15; W10/W20 are negative. Its recent recovery is medium-window supported but includes a visible route contribution from 46.',
        'D':'馬: after 4-code calibration, W35 is 0/+1.70, W40 +0.80/+2.55 and W45 +4.80/+5.11; W10 +2/+1, W20 -1/+1, W100 -6/-1 and W250 +36/+24. The 5-code map is adjusted; it is a lower-confidence extension of the late-window rise, not selected merely for having five numbers.'
      },
      'reserve_rationale':{'羊':'W10 +3/+3, W20 +1/+1 and W35 +4/+5 turn down at W40 -3/-1 and W45 -5/-4; W250 -34/-15. Kept only as the one reserve for a near-term pulse not confirmed by the main comparison windows.'},
      'nonselected_zodiac_rationale':{
        '鼠':'W35/W40/W45 ball deltas are +3/+7/+5 but appearance deltas 0/0/-1; 31 and 43 account for 63% of W45 hits, and W10/W20 are soft. The 348 double-Mouse result is a description, not a reason to promote it.',
        '虎':'W35/W40/W45 are -4/-1, -14/-10 and -16/-12; 100 is mixed and one route has a 14-draw gap. Recent result appearance does not override the main-window decline.',
        '兔':'W10/W20 rise, but W35/W40/W45 are -11/-7, -9/-6, -4/-4; W100 is negative and W250 is flat-to-mixed.',
        '龍':'Selected as top; 100-period and route concentration are counter-signals already disclosed above.',
        '蛇':'W35/W40/W45 are -4/-4, -4/-3 and -3/-2; W60/W100 recover while W250 is strongly negative, a background-window divergence.',
        '馬':'Selected D; see calibrated slot note.',
        '羊':'Reserve; see reversal rationale above.',
        '猴':'W35/W40/W45 are -2/-2, -5/-4, -7/-6; W60/W100/W250 are also negative, while two W45 routes dominate 77% and two routes have gaps >=10.',
        '鷄':'Selected C; see slot note.',
        '狗':'Selected B; see slot note.',
        '豬':'W35/W40/W45 are -7/-8, -5/-6 and -7/-6; W100 is positive but does not offset the current-window weakness.'
      },
      'risk_notes':['A=牛 is shared between pair and triple; if absent, both combination columns fail.','Five displayed zodiacs cover 21 numbers; the six-member Universe covers 25.','Previous-draw identities are markers only; no repeat count was imposed.','The displayed group covers 1 of the 6 previous-draw identities; this is the manual outcome of v5.0 review, not an asserted repetition rate.']
    }
    write_json(OBS/'2026349-manual-decisions.json',decision)
    # Settlement Markdown is a retrospective addendum; the old 348 candidate remains frozen.
    s=settlement
    hits=s['settlement']
    md='''# 2026348已发布候选结算（事后）\n\n> 原348条件候选文件及发布页保持不变；本文件仅追加赛后结算。结果期号、日期和七球与用户截图及两个第三方端点记录相符；这不是官方或监管认证。\n\n## 结果\n\n2026348（2026-12-14）：`43鼠、12羊、15龍、31鼠、17虎、26蛇 ＋ 23猴`。当期6个不同生肖身份，鼠出现两球，额外重复球1。截图本身不显示期号/日期，日期来自匹配的数据记录。\n\n## 按原348条件候选结算\n\n|项目|赛前选择|结果命中|结算|\n|---|---|---|---:|\n|Top|龍|龍（15）|1/1|\n|二肖|虎＋豬|虎|1/2身份；组合未完整|\n|三肖|虎＋馬＋牛|虎|1/3身份；组合未完整|\n|六肖全集|龍、虎、豬、馬、牛、鷄|龍、虎|2/6|\n|展示五肖|龍、虎、豬、馬、牛|龍、虎|2/5|\n|未展示替补|鷄|无|0/1|\n|展示21码|旧候选21码|15、17|2/21（七球口径）|\n\n二肖与三肖均因共享A=虎而不完整；这项共同风险在原候选中已存在，未作赛后改写。历史命中不改变后续开奖概率，也不构成收益或投注建议。\n'''
    (OBS/'2026348-settlement.md').write_text(md,encoding='utf-8')
    print(json.dumps({'input_rows':len(rows),'input_sha256':input_sha,'metrics':str(OBS/'2026349-metrics.json'),'candidate':str(OBS/'2026349-candidate.json'),'source_note':str(OBS/'2026349-source-note.json'),'settlement':settlement['settlement']},ensure_ascii=False,indent=2))

if __name__=='__main__': build()
