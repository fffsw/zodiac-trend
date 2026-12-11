#!/usr/bin/env python3
"""Recompute 2026346 review data and update the static chart for publication.

Input is the frozen 2026345 published base plus the transcribed 2026345 user
screenshot. All seven balls are counted; the screenshot's source/date/mapping are
not independently authenticated. This builder does not perform Git or deploy
operations and does not overwrite any 2026345 historical artifact.
"""
from __future__ import annotations
import csv, json, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE = OBS / '2026345-all7-draws.csv'
BASE_AUDIT = OBS / '2026345-user-input-audit.csv'
FIELDS = ['period','date','source',*(f'ball_{i}' for i in range(1,8)),
          *(f'zodiac_{i}' for i in range(1,8)),'distinct_zodiacs','repeat_extra_balls']
Z = ['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
WINDOWS = (5,10,20,35,45,100,250)
NEW_BALLS = [1,37,23,39,21,30,46]
NEW_ZODIACS = ['馬','馬','猴','龍','狗','牛','鷄']
PLAN_345 = {
  'pool':['鼠','牛','龍','馬','鷄','狗'],
  'top':['狗'], 'pair':['牛','鼠'], 'triple':['牛','鷄','龍'],
  'display':['狗','鼠','牛','鷄','龍'], 'reserve':['馬'],
  'display_codes':[3,6,7,9,10,15,18,19,21,22,27,30,31,33,34,39,42,43,45,46],
}
CANDIDATE = {
  'universe_zodiacs':['狗','鷄','牛','龍','鼠','馬'],
  'top_zodiac':'狗', 'A_zodiac':'鷄', 'B_zodiac':'牛',
  'C_zodiac':'龍', 'D_zodiac':'鼠',
  'pair_zodiacs':['鷄','牛'], 'triple_zodiacs':['鷄','龍','鼠'],
  'shared_pair_triple_identity':'鷄',
  'display_zodiacs_in_chart_order':['狗','鷄','牛','龍','鼠'],
  'undisplayed_reserve_zodiacs':['馬'],
}
MAP_CODES = {
 '鼠':[7,19,31,43], '牛':[6,18,30,42], '虎':[5,17,29,41], '兔':[4,16,28,40],
 '龍':[3,15,27,39], '蛇':[2,14,26,38], '馬':[1,13,25,37,49], '羊':[12,24,36,48],
 '猴':[11,23,35,47], '鷄':[10,22,34,46], '狗':[9,21,33,45], '豬':[8,20,32,44],
}
AUTH_QUOTE = '选择好就上线，确保是按照以前历史的进行，查看skill流程'


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fields=None):
    if fields is None: fields = list(rows[0])
    with Path(path).open('w', encoding='utf-8-sig', newline='') as f:
        w=csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader(); w.writerows(rows)

def load_map(chart_html):
    m=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order', chart_html, re.S)
    if not m: raise SystemExit('cannot parse chart DATA object')
    data=json.loads(m.group(1))
    return {int(n):data['order'][int(i)] for n,i in data['n2z'].items()}, data, m

def zods(r):
    return [r[f'zodiac_{i}'] for i in range(1,8)]

def tally(part):
    b=Counter(); a=Counter()
    for r in part:
        zz=zods(r); b.update(zz); a.update(set(zz))
    return b,a

def settle(choices, actual):
    hit=[z for z in choices if z in actual]
    miss=[z for z in choices if z not in actual]
    return {'hits':hit,'missed':miss,'hit_count':len(hit),'slot_count':len(choices)}

def write_json(path, obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    base=read_csv(BASE)
    assert len(base)==1075 and int(base[-1]['period'])==2026344
    assert sum(r['source']=='local_csv_mixed_source_unverified' for r in base)==1067
    assert sum(r['source']=='user_provided_unverified' for r in base)==4
    assert sum(r['source']=='user_provided_screenshot_unverified' for r in base)==4

    chart_path=ROOT/'zodiac_trend.html'
    html=chart_path.read_text(encoding='utf-8')
    number_to_zodiac, chart_data, data_match=load_map(html)
    assert [number_to_zodiac[n] for n in NEW_BALLS]==NEW_ZODIACS
    assert len(set(NEW_ZODIACS))==6 and 7-len(set(NEW_ZODIACS))==1
    new={
      'period':'2026345','date':'','source':'user_provided_screenshot_unverified',
      **{f'ball_{i}':str(n) for i,n in enumerate(NEW_BALLS,1)},
      **{f'zodiac_{i}':z for i,z in enumerate(NEW_ZODIACS,1)},
      'distinct_zodiacs':'6','repeat_extra_balls':'1'
    }
    assert list(new)==list(base[0])
    rows=base+[new]
    assert len(rows)==1076 and int(rows[-1]['period'])==2026345
    by={int(r['period']):r for r in rows}
    assert len(by)==len(rows)

    # Full 337–345 user-input audit; preserve existing 337–344 lines, append 345.
    audit=read_csv(BASE_AUDIT)
    assert [int(r['period']) for r in audit]==list(range(2026337,2026345))
    a345={
      'period':'2026345','source_status':'user screenshot / unverified','date_shown':'not visible',
      'ball_1':'01','zodiac_1':'馬','ball_2':'37','zodiac_2':'馬','ball_3':'23','zodiac_3':'猴',
      'ball_4':'39','zodiac_4':'龍','ball_5':'21','zodiac_5':'狗','ball_6':'30','zodiac_6':'牛',
      'ball_7_special':'46','zodiac_7_special':'鷄','distinct_zodiac_count':'6',
      'unique_zodiacs':'馬、猴、龍、狗、牛、鷄','repeat_extra_balls':'1','repeated_zodiacs':'馬×2'
    }
    input_audit=audit+[a345]
    assert len(input_audit)==9
    write_csv(OBS/'2026346-all7-draws.csv',rows,FIELDS)
    write_csv(OBS/'2026346-user-input-audit.csv',input_audit,list(input_audit[0]))

    # Same-length, adjacent non-overlapping windows. Source-count columns refer
    # only to user/screenshot additions; local base rows are also unverified.
    ledger=[]
    for n in WINDOWS:
        cur=rows[-n:]; prev=rows[-2*n:-n]
        cb,ca=tally(cur); pb,pa=tally(prev)
        cur_user=sum(r['source']!='local_csv_mixed_source_unverified' for r in cur)
        prev_user=sum(r['source']!='local_csv_mixed_source_unverified' for r in prev)
        for z in Z:
            ledger.append({
              'window_draws':n,'current_start':cur[0]['period'],'current_end':cur[-1]['period'],
              'previous_start':prev[0]['period'],'previous_end':prev[-1]['period'],'zodiac':z,
              'current_ball_count':cb[z],'current_appearance_periods':ca[z],
              'previous_ball_count':pb[z],'previous_appearance_periods':pa[z],
              'delta_ball_count':cb[z]-pb[z],
              'delta_appearance_periods':ca[z]-pa[z],
              'current_user_or_screenshot_rows':cur_user,
              'previous_user_or_screenshot_rows':prev_user,
            })
    write_csv(OBS/'2026346-zodiac-ledger.csv',ledger,list(ledger[0]))

    # Preserve the earlier settlements and add a strict settlement of the
    # published 345 candidate. There is no 342–344 prediction score.
    old_settlements=read_csv(OBS/'2026345-plan-settlement.csv')
    assert len(old_settlements)==15
    actual345=set(NEW_ZODIACS)
    add=[]
    for key in ('top','pair','triple','pool','display','reserve'):
        choices=PLAN_345[key]; result=settle(choices,actual345)
        add.append({
          'target_period':'2026345','version':'345-published-predraw','slot':key,
          'chosen_zodiacs':'、'.join(choices),'actual_unique_zodiacs':'、'.join(z for z in Z if z in actual345),
          'hit_zodiacs':'、'.join(result['hits']),'missed_zodiacs':'、'.join(result['missed']),
          'hits':result['hit_count'],'slots':result['slot_count'],'settled':'True',
          'source':'user_provided_screenshot_unverified'
        })
    all_settlements=old_settlements+add
    write_csv(OBS/'2026346-plan-settlement.csv',all_settlements,list(all_settlements[0]))

    actual341={z for z in Z if z in set(zods(by[2026341]))}
    v1={'top':['狗'],'pair':['馬','羊'],'triple':['馬','蛇','龍'],
        'pool':['狗','馬','羊','蛇','龍','鷄'],'display':['狗','馬','羊','蛇','龍'],'reserve':['鷄']}
    v2={'top':['鼠'],'pair':['牛','虎'],'triple':['牛','猴','兔'],
        'pool':['鼠','牛','虎','兔','蛇','猴'],'display':['鼠','牛','虎','猴','兔'],'reserve':['蛇']}
    actual_unique_345=[z for z in Z if z in actual345]
    all_balls,all_appear=tally(rows)
    window_ranges={str(n):{
      'current':[rows[-n]['period'],rows[-1]['period']],
      'previous':[rows[-2*n]['period'],rows[-n-1]['period']],
      'current_user_or_screenshot_rows':sum(r['source']!='local_csv_mixed_source_unverified' for r in rows[-n:]),
      'previous_user_or_screenshot_rows':sum(r['source']!='local_csv_mixed_source_unverified' for r in rows[-2*n:-n]),
    } for n in WINDOWS}
    settlement_summary={
      'schema_version':'2026346-seven-ball-review-v1',
      'target_period':2026346,'analysis_cutoff_period':2026345,
      'input_rows':len(rows),
      'source_counts':dict(Counter(r['source'] for r in rows)),
      'counting_method':'all seven balls count; repeated balls affect ball count; appearance periods deduplicate within each draw',
      'periods':{
        '2026341':{
          'actual_unique_zodiacs':[z for z in Z if z in actual341],
          'source':'user screenshot / unverified',
          'plan_status':'v2 is last saved predraw; v1 retained as version audit',
          'v1':v1,'v2':v2,
          'settlement':{
            'v1':{k:settle(v1[k],actual341) for k in ('top','pair','triple','pool','display','reserve')},
            'v2':{k:settle(v2[k],actual341) for k in ('top','pair','triple','pool','display','reserve')},
          }
        },
        '2026342':{'actual_unique_zodiacs':[z for z in Z if z in set(zods(by[2026342]))],
                   'predraw_plan_found':False,'score':'not scored; no saved predraw plan found'},
        '2026343':{'actual_unique_zodiacs':[z for z in Z if z in set(zods(by[2026343]))],
                   'predraw_plan_found':False,'score':'not scored; no saved predraw plan found'},
        '2026344':{'actual_unique_zodiacs':[z for z in Z if z in set(zods(by[2026344]))],
                   'predraw_plan_found':False,'score':'not scored; no saved predraw plan found'},
        '2026345':{
          'balls':NEW_BALLS,'zodiacs':NEW_ZODIACS,'actual_unique_zodiacs':actual_unique_345,
          'distinct_zodiac_count':6,'repeat_extra_balls':1,'repeated_zodiacs':['馬×2'],
          'source':'user screenshot / unverified','date_shown':None,
          'candidate_source':'published 2026345-design.json','candidate':PLAN_345,
          'settlement':{k:settle(PLAN_345[k],actual345) for k in ('top','pair','triple','pool','display','reserve')},
          'actual_number_hits_in_display':[21,30,39,46],
          'actual_number_hits_in_reserve':[1,37],
          'actual_number_outside_pool':[23],
        }
      },
      'posthoc_stress_not_predraw_score':{
        'reference':'2026345-v2-fixed-list-stress.csv',
        '2026342_to_2026344_pool_hit_slots':[4,1,3],
        '2026342_to_2026344_display_hit_slots':[3,1,2],
        'caveat':'Fixed 341-v2 list applied after results were known; not a forecast score.'
      },
      'saved_plans_2026309_to_2026340':{
        'reference':'2026341-saved-plan-review.csv','count':29,'top_hits':'18/29',
        'pair_at_least_one':'25/29','pair_full':'9/29','triple_at_least_one':'29/29',
        'triple_full':'1/29','pool_hits':'93/172','mean_pool_hits':'3.21/6',
        'caveat':'Mixed sources; not a uniform prospective blind test.'
      },
      'window_ranges':window_ranges,
      'full_history_zodiacs':{z:{'balls':all_balls[z],'appearance_periods':all_appear[z]} for z in Z},
      'date_and_source_warning':'341–344 screenshots display 2026-12-07 through 2026-12-10, inconsistent with the session reference date 2026-10-13; 345 screenshot has no visible date. All source/date/mapping claims remain unverified.'
    }
    write_json(OBS/'2026346-plan-settlement.json',settlement_summary)

    display_codes=sorted(n for z in CANDIDATE['display_zodiacs_in_chart_order'] for n in MAP_CODES[z])
    universe_codes=sorted(n for z in CANDIDATE['universe_zodiacs'] for n in MAP_CODES[z])
    design={
      'schema_version':'2026346-user-authorized-manual-candidate-v1',
      'target_period':2026346,'analysis_cutoff_period':2026345,
      'publication_authorized':True,'authorization_quote':AUTH_QUOTE,
      'status':'user_authorized_nonofficial_conditional_candidate',
      'proposal':{
        **CANDIDATE,
        'current_2026_map_code_count_universe':len(universe_codes),
        'current_2026_map_code_count_display':len(display_codes),
        'number_codes_2026_map':{z:MAP_CODES[z] for z in CANDIDATE['universe_zodiacs']},
        'display_codes_sorted':display_codes,'universe_codes_sorted':universe_codes,
        'site_engine_format':'legacy v5.0 shared-A slots: top, A/B pair, A/C/D triple; one Universe identity is not displayed and is the reserve.',
        'shared_identity_risk':'鷄 is shared by pair and triple; if absent, both combination columns are incomplete.'
      },
      'analysis_method':{
        'counting':'All seven balls equally included; ball count includes repeats, appearance periods deduplicate within each draw.',
        'current_vs_previous_nonoverlapping_windows':list(WINDOWS),
        'selection_logic':'20/35/45-window direction is primary; 10-window is a short-term caution; 100/250 are background. Human heuristic only.',
        'limits':'Overlapping windows are correlated; dataset and recent screenshot results are unverified; counts do not alter odds or guarantee outcomes.'
      },
      'source_warnings':[
        '345 user screenshot visibly identifies period 2026345 and numbers/zodiac labels but no draw date.',
        '341–344 screenshots display 2026-12-07 through 2026-12-10; these dates conflict with the session reference date 2026-10-13 and are not independently authenticated.',
        'Official source and number-to-zodiac mapping are not independently verified.',
        'All 1076 rows are mixed-source and unverified: 1067 local mixed-source rows, 4 user-provided rows, 5 user screenshots.'
      ]
    }
    write_json(OBS/'2026346-design.json',design)

    metadata={
      'schema_version':'2026346-manual-release-metadata-v1',
      'target_period':2026346,'analysis_cutoff_period':2026345,
      'publication_authorized':True,'authorization_quote':AUTH_QUOTE,
      'user_instruction_scope':'Select the candidate, publish it following the historical process, and inspect the skill/process guide.',
      'skill_file_found':False,
      'process_reference':'No SKILL.md/AGENTS.md release guide was found. Follow root README.md: ordinary reviewed Git commit, fast-forward push, Pages deployment check and live SHA/content verification; do not run the destructive legacy deploy.sh.',
      'selected_candidate':CANDIDATE,
      'source_counts':dict(Counter(r['source'] for r in rows)),
      'screenshot_dates_shown':{'2026341':'2026-12-07','2026342':'2026-12-08','2026343':'2026-12-09','2026344':'2026-12-10','2026345':None},
      'session_reference_date':'2026-10-13','date_conflict':True,
      'official_source_date_mapping_independently_verified':False,
      'chart_dates_for_user_screenshot_rows':'blank and labelled user screenshot / unverified',
      'historical_plans':{'2026309_to_2026340':'29 saved plans retained in 2026341-saved-plan-review.csv; mixed source, not blind test',
                          '2026341':'v2 last predraw version settled; v1 preserved separately',
                          '2026342_to_2026344':'no saved predraw plan found; not scored',
                          '2026345':'published candidate settled strictly against user screenshot'},
      'previous_345_artifacts_overwritten':False,
      'prohibited_deploy_script_executed':False
    }
    write_json(OBS/'2026346-manual-audit-metadata.json',metadata)

    # Update chart's data tail, manual 346 candidate, and persistent source warning.
    data=chart_data
    current={r[0]:r for r in data['rows']}
    chart_row=[2026345,'--/--',NEW_BALLS[:6],[Z.index(z) for z in NEW_ZODIACS[:6]],NEW_BALLS[6],Z.index(NEW_ZODIACS[6])]
    if 2026345 in current:
        assert current[2026345]==chart_row,'existing 345 chart row differs from screenshot transcription'
    else:
        data['rows'].append(chart_row)
    data['rows'].sort(key=lambda r:r[0])
    data['rows']=data['rows'][-251:]
    assert len(data['rows'])==251 and data['rows'][0][0]==2026095 and data['rows'][-1][0]==2026345
    assert data['rows'][-1]==chart_row
    serialized=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    html=html[:data_match.start(1)]+serialized+html[data_match.end(1):]

    html=re.sub(r'(<small id="h1sub">).*?(</small>)',
      r'\g<1>新澳门 2026095–2026345 · 251期数据 · 横向滚动查看 · 用户截图记录未核验\g<2>',html,count=1)
    html=html.replace('id="sourceWarning345"','id="sourceWarning346"')
    html=re.sub(r'<div id="sourceWarning346"[^>]*>.*?</div>',
      '<div id="sourceWarning346" style="margin:10px 12px;padding:10px 14px;border-left:4px solid #b45309;background:#fff7e6;color:#5c4511;line-height:1.5;border-radius:6px"><b>来源/日期提示：</b>341–344来自用户截图，标注日期2026-12-07至12-10；与本版系统参考日期2026-10-13存在时点不一致，且未独立核验。345截图只显示期号、不显示日期；号码、生肖映射和官方来源均未独立认证。走势图日期留空；346候选仅是按用户提供序列形成的条件性人工方案，不代表开奖优势或保证。<a href="observations/2026346-index.html">346复盘与来源说明</a></div>',
      html,count=1,flags=re.S)
    html=html.replace('const userProvidedManual = r[0]>=2026334 && r[0]<=2026344;',
                      'const userProvidedManual = r[0]>=2026334 && r[0]<=2026345;')
    html=html.replace('// Rows 334–344 have no independently authenticated dates or official source; 341–344 are user screenshot records.',
                      '// Rows 334–345 have no independently authenticated dates or official source; 341–345 are user screenshot records.')
    html=html.replace('人工方案展示 · 345覆盖型·六肖含替补·无摇号',
                      '人工方案展示 · 346覆盖型·六肖含替补·无摇号')
    dm=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=',html,re.S)
    if not dm: raise SystemExit('manual decision map not found')
    decisions=json.loads(dm.group(1))
    desired={'U':[0,1,4,6,9,10],'top':10,'A':9,'B':1,'C':4,'D':0,'top_overlap_mode':'coverage'}
    if '2026345' in decisions:
        assert decisions['2026345']==desired,'existing 346 chart candidate conflicts'
    decisions['2026345']=desired
    decision_json=json.dumps(decisions,ensure_ascii=False,separators=(',',':'))
    html=html[:dm.start(1)]+decision_json+html[dm.end(1):]
    html=re.sub(r'// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。[^\n]*',
      '// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。2026340键对应341短期波动重析；2026344键对应345候选；2026345键对应346候选，top狗、A鷄/B牛/C龍/D鼠，馬为未展示替补。',
      html,count=1)
    chart_path.write_text(html,encoding='utf-8')

    print(json.dumps({
      'status':'BUILT_2026346_DATA_AND_CHART',
      'rows':len(rows),'source_counts':dict(Counter(r['source'] for r in rows)),
      'chart_range':[data['rows'][0][0],data['rows'][-1][0]],
      'candidate':CANDIDATE['display_zodiacs_in_chart_order'],
      'display_codes':display_codes,'universe_codes':universe_codes,
      'settlement_345':settlement_summary['periods']['2026345']['settlement']
    },ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
