#!/usr/bin/env python3
"""Independent 2026350 checks; recomputes data, settlement, and combinatorial structure."""
from __future__ import annotations
import argparse,csv,hashlib,json,math,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations';PRE=ROOT/'pre-registration'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP={'鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
     '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
     '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
WINDOWS=[10,20,35,40,45,60,100,250]
AGES=[('0–9',10),('10–19',10),('20–29',10),('30–34',5),('35–39',5),('40–44',5)]
EXPECTED_NUMBERS=[47,49,33,18,21,31,48]
EXPECTED_ZODIACS=['猴','馬','狗','牛','狗','鼠','羊']
EXPECTED_DECISION={'U':[6,1,10,4,9,0],'top':6,'A':1,'B':10,'C':4,'D':9,'top_overlap_mode':'coverage'}

def readj(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def qhit(k):return 1-math.comb(49-k,7)/math.comb(49,7)
def close(a,b,tol=1e-10):return abs(a-b)<=tol

def read_rows():
    p=OBS/'2026350-all7-draws.csv'
    with p.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        assert r.fieldnames==['period','date','source']+[f'ball_{i}' for i in range(1,8)]+[f'zodiac_{i}' for i in range(1,8)]+['distinct_zodiacs','repeat_extra_balls']
        rows=[]
        for raw in r:
            nums=[int(raw[f'ball_{i}']) for i in range(1,8)]
            zods=[raw[f'zodiac_{i}'] for i in range(1,8)]
            rows.append({'period':int(raw['period']),'date':raw['date'],'source':raw['source'],'numbers':nums,'zodiacs':zods,
                         'distinct_zodiacs':int(raw['distinct_zodiacs']),'repeat_extra_balls':int(raw['repeat_extra_balls'])})
    assert len(rows)==1080 and rows[-1]['period']==2026349
    assert all(rows[i]['period']<rows[i+1]['period'] for i in range(len(rows)-1))
    for row in rows:
        assert len(row['numbers'])==7 and len(set(row['numbers']))==7 and all(1<=n<=49 for n in row['numbers'])
        assert len(row['zodiacs'])==7 and all(z in ORDER for z in row['zodiacs'])
        assert row['distinct_zodiacs']==len(set(row['zodiacs']))
        assert row['repeat_extra_balls']==7-len(set(row['zodiacs']))
    assert rows[-1]['numbers']==EXPECTED_NUMBERS and rows[-1]['zodiacs']==EXPECTED_ZODIACS
    return rows

def counts(part,z):
    return sum(r['zodiacs'].count(z) for r in part),sum(z in r['zodiacs'] for r in part)

def recompute_metrics(rows):
    windows={};q4=qhit(4)
    for n in WINDOWS:
        cur=rows[-n:];prev=rows[-2*n:-n]
        rec={'current_periods':[cur[0]['period'],cur[-1]['period']],
             'previous_periods':[prev[0]['period'],prev[-1]['period']],'zodiacs':{}}
        for z in ORDER:
            cb,ca=counts(cur,z);pb,pa=counts(prev,z);k=len(MAP[z])
            rec['zodiacs'][z]={'code_count_2026':k,'current_balls':cb,'previous_balls':pb,'delta_balls':cb-pb,
              'current_appearance_periods':ca,'previous_appearance_periods':pa,'delta_appearance_periods':ca-pa,
              'four_code_equivalent_delta_balls':round((cb-pb)*4/k,6),
              'four_code_equivalent_delta_appearance_periods':round((ca-pa)*q4/qhit(k),6)}
        windows[str(n)]=rec
    ages={};end=len(rows)
    for z in ORDER:
        curend=end;parts={}
        for label,size in AGES:
            part=rows[curend-size:curend];b,a=counts(part,z)
            parts[label]={'periods':[part[0]['period'],part[-1]['period']],'draws':size,'balls':b,'appearance_periods':a}
            curend-=size
        ages[z]=parts
    routes=[];route_summary={}
    for z in ORDER:
        numcounts={};gaps={}
        for num in MAP[z]:
            vals={f'w{n}_balls':sum(num in r['numbers'] for r in rows[-n:]) for n in WINDOWS}
            hit=[i for i,r in enumerate(rows) if num in r['numbers']]
            last=rows[hit[-1]]['period'] if hit else None;gap=len(rows)-1-hit[-1] if hit else None
            routes.append({'zodiac':z,'number':num,**vals,'last_hit_period':last,'gap_draws_as_of_349':gap})
            numcounts[num]=vals['w45_balls'];gaps[num]=gap
        total=sum(numcounts.values());top2=sum(sorted(numcounts.values(),reverse=True)[:2])
        route_summary[z]={'window_45_ball_counts_by_number':{str(n):numcounts[n] for n in MAP[z]},
          'window_45_total_balls':total,'top_two_route_share':round(top2/total,6) if total else 0,
          'routes_gap_at_least_10':sum(g is None or g>=10 for g in gaps.values()),
          'route_gaps_draws':{str(n):gaps[n] for n in MAP[z]}}
    return {'schema_version':'2026350-v5-fluctuation-ledger-v1','target_period':2026350,'analysis_cutoff_period':2026349,
      'input_rows':len(rows),'latest_period':rows[-1]['period'],
      'counting':'All seven balls; repeated balls count individually; zodiac appearance deduplicates within each draw.',
      'windows':windows,'last_45_age_blocks':ages,'routes':route_summary,
      'calibration':{'basis':'Normalize a 5-number zodiac to a four-number equivalent for the 2026 map.',
        'balls':'delta_balls * 4/k, where k is the zodiac number-count in the 2026 map.',
        'appearance_periods':'delta_appearance_periods * q(4)/q(k), q(k)=1-C(49-k,7)/C(49,7), using seven draws from 49.',
        'scope':'W35/W40/W45 are primary; calibration is descriptive, not predictive.'}},routes

def exact_distribution(top,A,B,C,D):
    # Independent enumeration across zodiac-bin draw counts, weighted by combinations of numbers.
    denom=math.comb(49,7);ways=[0,0,0,0];lineways={'top':0,'pair':0,'triple':0}
    caps=[len(MAP[z]) for z in ORDER]
    def visit(i,left,weight,selected):
        if i==len(ORDER):
            if left:return
            present={ORDER[j] for j,c in enumerate(selected) if c>0}
            hit=(top in present,A in present and B in present,A in present and C in present and D in present)
            ways[sum(hit)]+=weight
            for name,value in zip(('top','pair','triple'),hit):
                if value:lineways[name]+=weight
            return
        for x in range(min(caps[i],left)+1):
            visit(i+1,left-x,weight*math.comb(caps[i],x),selected+[x])
    visit(0,7,1,[])
    assert sum(ways)==denom
    return {'denominator':denom,
      'distribution_complete_columns_0_1_2_3':{str(i):{'ways':ways[i],'probability':ways[i]/denom,'percent':ways[i]/denom*100} for i in range(4)},
      'individual_column_completion':{name:{'ways':w,'probability':w/denom,'percent':w/denom*100} for name,w in lineways.items()}}

def check_snapshot(folder,manifest_name):
    mf=folder/manifest_name;root=folder/'snapshot';verified=0
    for line in mf.read_text(encoding='utf-8').splitlines():
        digest,rel=line.split('  ',1);p=root/rel
        assert p.is_file() and sha(p)==digest,f'snapshot mismatch: {rel}'
        verified+=1
    return verified

def verify():
    checks={};rows=read_rows();checks['input_rows_and_result']='PASS'
    metrics,routes=recompute_metrics(rows)
    assert metrics==readj(OBS/'2026350-metrics.json')
    # Cross-check both tabular exports against the independently recomputed ledgers.
    with (OBS/'2026350-zodiac-ledger.csv').open(encoding='utf-8',newline='') as f: ledger=list(csv.DictReader(f))
    assert len(ledger)==12
    for z,row in zip(ORDER,ledger):
        assert row['zodiac']==z
        for n in WINDOWS:
            x=metrics['windows'][str(n)]['zodiacs'][z]
            assert int(row[f'w{n}_delta_balls'])==x['delta_balls']
            assert int(row[f'w{n}_delta_periods'])==x['delta_appearance_periods']
    with (OBS/'2026350-number-routes.csv').open(encoding='utf-8',newline='') as f: routecsv=list(csv.DictReader(f))
    assert len(routecsv)==49
    for expected,actual in zip(routes,routecsv):
        assert int(actual['number'])==expected['number'] and actual['zodiac']==expected['zodiac']
        for n in WINDOWS:assert int(actual[f'w{n}_balls'])==expected[f'w{n}_balls']
        assert int(actual['gap_draws_as_of_349'])==expected['gap_draws_as_of_349']
    checks['12_zodiac_windows_age_blocks_and_49_routes_recomputed']='PASS'
    cand=readj(OBS/'2026350-candidate.json');s=cand['selection']
    assert cand['input_commitment']['sha256']==sha(OBS/'2026350-all7-draws.csv')
    assert cand['input_commitment']['rows']==1080 and cand['input_commitment']['latest_period']==2026349
    assert s['universe_zodiacs']==['馬','牛','狗','龍','鷄','鼠'] and len(set(s['universe_zodiacs']))==6
    assert (s['top_zodiac'],s['A_zodiac'],s['B_zodiac'],s['C_zodiac'],s['D_zodiac'])==('馬','牛','狗','龍','鷄')
    assert s['pair_zodiacs']==['牛','狗'] and s['triple_zodiacs']==['牛','龍','鷄']
    assert s['display_zodiacs']==['馬','牛','狗','龍','鷄'] and s['reserve_zodiacs']==['鼠']
    assert set(s['display_zodiacs'])|set(s['reserve_zodiacs'])==set(s['universe_zodiacs'])
    assert len(s['display_codes_sorted'])==21 and len(s['universe_codes_sorted'])==25
    assert s['display_codes_sorted']==[1,3,6,9,10,13,15,18,21,22,25,27,30,33,34,37,39,42,45,46,49]
    assert s['universe_codes_sorted']==[1,3,6,7,9,10,13,15,18,19,21,22,25,27,30,31,33,34,37,39,42,43,45,46,49]
    decisions=readj(OBS/'2026350-manual-decisions.json')
    assert len(decisions['zodiac_review'])==12 and decisions['previous_draw_review']['no_fixed_carryover_quota'] is True
    assert decisions['derived_v5_groups']['union_equals_universe'] is True
    checks['manual_v5_structure_and_12_zodiac_PREV_review']='PASS'
    selected=exact_distribution('馬','牛','狗','龍','鷄')
    concentrated=exact_distribution('狗','牛','狗','龍','鷄')
    comparison=cand['manual_architecture_comparison']
    def compare_distribution(saved,calc):
        assert saved['denominator']==calc['denominator']
        for section in ('distribution_complete_columns_0_1_2_3','individual_column_completion'):
            assert saved[section].keys()==calc[section].keys()
            for key,item in saved[section].items():
                other=calc[section][key]
                assert item['ways']==other['ways']
                assert close(item['probability'],other['probability'])
                assert close(item['percent'],other['percent'])
    compare_distribution(comparison['selected_coverage_top_馬'],selected)
    compare_distribution(comparison['concentrated_alternative_top_狗'],concentrated)
    checks['exact_49_choose_7_structure_recomputed']='PASS'
    # Recompute settlement for the old, immutable 349 candidate.
    old=readj(OBS/'2026349-candidate.json')['selection'];actual=rows[-1];ids=set(actual['zodiacs'])
    st=readj(OBS/'2026349-settlement.json');ss=st['settlement']
    assert st['result']['numbers']==EXPECTED_NUMBERS and st['result']['zodiacs']==EXPECTED_ZODIACS
    def hits(zs):return [z for z in zs if z in ids]
    assert hits([old['top_zodiac']])==[]
    assert hits(old['pair_zodiacs'])==['牛','狗']
    assert hits(old['triple_zodiacs'])==['牛','馬']
    assert hits(old['universe_zodiacs'])==['牛','狗','馬','羊']
    assert hits(old['display_zodiacs'])==['牛','狗','馬']
    assert hits(old['reserve_zodiacs'])==['羊']
    d=set(old['display_codes_sorted']);u=set(old['universe_codes_sorted'])
    dh=[n for n in actual['numbers'] if n in d];uh=[n for n in actual['numbers'] if n in u]
    assert dh==[49,33,18,21] and uh==[49,33,18,21,48]
    assert ss['display_number_hits']==dh and ss['universe_number_hits']==uh
    assert ss['display_number_hit_count']==4 and ss['display_number_count']==21
    assert ss['universe_number_hit_count']==5 and ss['universe_number_count']==25
    assert ss['pair']['complete_column'] and not ss['triple']['complete_column']
    checks['349_original_candidate_settlement_recomputed']='PASS'
    # Screenshot input commitment.
    source=readj(OBS/'2026350-source-note.json');image=ROOT/source['period_349_result']['archived_path']
    assert image.is_file() and sha(image)==source['period_349_result']['screenshot_sha256']
    assert source['period_349_result']['numbers_in_display_order']==EXPECTED_NUMBERS
    assert source['period_349_result']['zodiacs_in_display_order']==EXPECTED_ZODIACS
    checks['screenshot_source_hash_and_transcription']='PASS'
    # Chart row and runtime manual selector.
    chart=(ROOT/'zodiac_trend.html').read_text(encoding='utf-8')
    m=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;',chart,re.S);assert m
    data=json.loads(m.group(1));assert len(data['rows'])==254
    assert data['rows'][-1]==[2026349,'12/15',[47,49,33,18,21,31],[8,6,10,1,10,0],48,7]
    conf=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS=',chart,re.S);assert conf
    assert json.loads(conf.group(1))['2026349']==EXPECTED_DECISION
    assert '2026350-index.html' in chart and '2026349-settlement.md' in chart
    assert not re.search(r'sourceWarning|来源/日期提示横幅',chart)
    checks['chart_current_draw_and_next_period_candidate']='PASS'
    # Protected 348 and 349 releases and their older candidate records.
    n348=check_snapshot(OBS/'archive/2026348-release-snapshot','2026348-original.sha256')
    n349=check_snapshot(OBS/'archive/2026349-release-snapshot','2026349-original.sha256')
    assert readj(OBS/'archive/2026348-release-snapshot/snapshot/observations/2026348-candidate.json')['target_period']==2026348
    assert readj(OBS/'2026349-candidate.json')['target_period']==2026349
    assert readj(PRE/'2026349.json')['target_period']==2026349
    checks['immutable_release_snapshots']={'status':'PASS','348_manifest_entries':n348,'349_manifest_entries':n349}
    prereg=readj(PRE/'2026350.json');tmp=dict(prereg);given=tmp['self_md5'];tmp['self_md5']=''
    assert hashlib.md5(json.dumps(tmp,ensure_ascii=False,sort_keys=True,indent=2).encode()).hexdigest()==given
    assert prereg['target_period']==2026350 and prereg['analysis_cutoff_period']==2026349
    assert prereg['input_commitment']==cand['input_commitment'] and prereg['candidate']==s
    md=prereg['manual_decision']
    assert md['universe_zodiacs']==s['universe_zodiacs'] and md['top_zodiac']==s['top_zodiac']
    assert md['pair_zodiacs']==s['pair_zodiacs'] and md['triple_zodiacs']==s['triple_zodiacs']
    assert md['display_zodiacs']==s['display_zodiacs'] and md['reserve_zodiacs']==s['reserve_zodiacs']
    checks['350_candidate_record_integrity']='PASS'
    # SHA manifest is checked after its creation; saved report deliberately avoids self-reference.
    manifest=OBS/'2026350.sha256';manifest_status='NOT_YET_WRITTEN';manifest_entries=0;manifest_sha=None
    if manifest.is_file():
        for line in manifest.read_text(encoding='utf-8').splitlines():
            digest,rel=line.split('  ',1);p=ROOT/rel
            assert p.is_file() and sha(p)==digest,f'manifest mismatch: {rel}'
            manifest_entries+=1
        manifest_status='PASS';manifest_sha=sha(manifest)
    result={'status':'PASS_2026350_INDEPENDENT_V5_VALIDATION','checks':checks,
      'input_sha256':sha(OBS/'2026350-all7-draws.csv'),'screenshot_sha256':source['period_349_result']['screenshot_sha256'],
      'result_numbers':EXPECTED_NUMBERS,'selection':s,
      'manifest_validation':{'status':manifest_status,'entries':manifest_entries,'sha256':manifest_sha}}
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    result=verify()
    if args.write_report:
        saved=dict(result);saved.pop('manifest_validation',None)
        (OBS/'2026350-verify-report.json').write_text(json.dumps(saved,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
