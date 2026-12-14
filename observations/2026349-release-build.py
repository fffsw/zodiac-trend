#!/usr/bin/env python3
"""Finalize the 2026349 v5.0 archive-replay report, preregistration and Pages files."""
from __future__ import annotations
import argparse, csv, gzip, hashlib, html, json, math, re, shutil, subprocess
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations'; PRE=ROOT/'pre-registration'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP={
 '鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
 '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
 '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
API349='https://history.macaumarksix.com/history/macaujc2/expect/2026349'
ARCHIVE='https://kj.10260.net/kj/history/2033.html'
SCREENSHOT_347_SHA256='88ac6ff6708c16f5a4e7e9ee05db599f44f75c709d219607cc3231e1e52f92a9'


def readj(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def writej(p,x): Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(Path(p).read_bytes())
def now_hk(): return datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds')
def to_utc_stamp(iso_text):
    return datetime.fromisoformat(iso_text).astimezone(ZoneInfo('UTC')).isoformat(timespec='seconds').replace('+00:00','Z')
def md5_self(obj):
    x=dict(obj);x['self_md5']=''
    return hashlib.md5(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2).encode()).hexdigest()
def sgn(n): return f'{n:+g}'
def f2(n): return f'{n:+.2f}'
def pct(n): return f'{n*100:.6f}%'
def code_str(codes): return ' '.join(f'{n:02d}' for n in codes)


def verify_348_sources_strict():
    folder=OBS/'archive/2026349-sources'
    api_path=folder/'api-2026348.json';gz_path=folder/'kj-history-2033.html.gz'
    api_raw=api_path.read_bytes();page_raw=gzip.decompress(gz_path.read_bytes())
    meta=readj(folder/'2026348-source-verification.json')
    assert sha_bytes(api_raw)==meta['sources'][0]['sha256']
    assert sha_bytes(page_raw)==meta['sources'][1]['sha256_uncompressed']
    api=json.loads(api_raw);rec=api['data'][0]
    nums=[int(x) for x in rec['openCode'].split(',')]
    zods=rec['zodiac'].split(',')
    assert rec['expect']=='2026348' and rec['openTime']=='2026-12-14 21:32:32'
    assert nums==[43,12,15,31,17,26,23] and zods==['鼠','羊','龍','鼠','虎','蛇','猴']
    page=page_raw.decode('utf-8','replace');p=page.find('2026348')
    assert p>=0 and '2026年12月14日' in page[max(0,p-120):p+40]
    box=page.find('class="kj-box"',p);end=page.find('</ul>',box)
    assert box>=0 and end>box
    records=[]
    for li in re.findall(r'<li\b[^>]*>([\s\S]*?)</li>',page[box:end]):
        m=re.search(r'<dt\b[^>]*>\s*(\d{1,2})\s*</dt>',li)
        if not m: continue
        dds=re.findall(r'<dd\b[^>]*>([\s\S]*?)</dd>',li)
        assert dds
        txt=html.unescape(re.sub(r'<[^>]*>',' ',dds[0]));txt=' '.join(txt.split())
        z=re.match(r'([鼠牛虎兔龍蛇馬羊猴鷄鸡雞豬猪])',txt)
        assert z,txt
        label=z.group(1);label='鷄' if label in ('雞','鸡') else ('豬' if label=='猪' else label)
        records.append((int(m.group(1)),label))
    assert len(records)==7 and [x[0] for x in records]==nums and [x[1] for x in records]==zods
    meta['strict_archive_parse']={
      'period_heading':'2026348','archive_date':'2026-12-14',
      'ordered_numbers':[x[0] for x in records],'ordered_zodiacs':[x[1] for x in records],
      'matches_api_and_screenshot_transcription':True}
    meta['timeline_context']={
      'screenshot_issue_visible':False,'screenshot_date_visible':False,
      'issue_assignment_basis':'Repository sequence had the 2026348 candidate at the latest chart row; the submitted screenshot then matched both period-specific third-party records for 2026348.',
      'date_basis':'The matched records list 2026-12-14; the image itself does not show a date.',
      'independent_or_official_certification':False,
      'archive_replay_selected_by_user':True}
    writej(folder/'2026348-source-verification.json',meta)
    return meta,rec


def capture_349_freshness():
    outdir=OBS/'archive/2026349-sources';outdir.mkdir(parents=True,exist_ok=True)
    hdr={'User-Agent':'Mozilla/5.0 (compatible; zodiac-trend-archive-replay/1.0)'}
    with urlopen(Request(API349,headers=hdr),timeout=60) as r:
        api_raw=r.read();api_status=r.status
    with urlopen(Request(ARCHIVE,headers=hdr),timeout=60) as r:
        page_raw=r.read();page_status=r.status
    api=json.loads(api_raw);page=page_raw.decode('utf-8','replace')
    plain=html.unescape(re.sub(r'<[^>]*>',' ',page));plain=' '.join(plain.split())
    found_heading=bool(re.search(r'第\s*2026349\s*期',plain))
    # The archive may have headings with markup inserted around the issue number.
    period_text_present='2026349' in plain
    assert api_status==200 and api.get('result') is True and api.get('data')==[], '349 API result is no longer empty; do not lock the candidate'
    assert page_status==200 and not found_heading and not period_text_present, '349 appears in the archive; do not lock the candidate'
    stamp=now_hk()
    api_path=outdir/'api-2026349-before-lock.json';api_path.write_bytes(api_raw)
    gz=gzip.compress(page_raw,mtime=0);gz_path=outdir/'kj-history-2033-before-349.html.gz';gz_path.write_bytes(gz)
    check={
      'schema_version':'two-endpoint-forward-period-freshness-v1','target_period':2026349,
      'checked_at_hong_kong':stamp,'checked_at_utc':to_utc_stamp(stamp),'archive_replay':True,
      'api':{'url':API349,'http_status':api_status,'result':api.get('result'),'result_count':len(api.get('data',[])),
        'response_sha256':sha_bytes(api_raw),'saved_path':'observations/archive/2026349-sources/api-2026349-before-lock.json'},
      'archive':{'url':ARCHIVE,'http_status':page_status,'response_sha256_uncompressed':sha_bytes(page_raw),
        'response_sha256_gzip':sha_bytes(gz),'bytes_uncompressed':len(page_raw),'bytes_gzip':len(gz),
        'period_text_2026349_present':period_text_present,'period_heading_2026349_present':found_heading,
        'saved_path':'observations/archive/2026349-sources/kj-history-2033-before-349.html.gz'},
      'status':'PASS_BOTH_CAPTURED_ENDPOINTS_HAVE_NO_2026349_RESULT_AT_RETRIEVAL',
      'caveat':'Third-party endpoint state only; not official/regulatory draw-time proof, not an independent trusted timestamp, and sources may share upstream data. The user selected archive_replay; the stored Hong Kong timestamp is also expressed in UTC for timezone clarity. This is not a claim of contemporaneous real-time pre-draw registration.'}
    writej(OBS/'2026349-forward-period-check.json',check)
    return check


def enrich_decision(metrics,candidate,source_meta,check):
    p=OBS/'2026349-manual-decisions.json';d=readj(p)
    s=candidate['selection']
    d['universe_rationale']='六肖取龍、牛、狗、鷄、馬、羊。主窗与背景中，狗、牛、龍、鷄、馬各有不同程度的近期支持；羊仅作为短端脉冲且主窗转弱后的低置信替补。此为逐肖人工形态裁决，不是热度前六、总分或PREV配额。'
    d['slot_rationale']={
      'top':'龍：W10 +4/+4；W35 +1/0、W40 +5/+2、W45 +10/+5；W250 +26/+21，但W100 -5/-4。W45中03与15两路共19/28球（67.9%），有路线集中风险。选为覆盖型的单独Top，不称最高置信或胜率优势。',
      'A':'牛：W20 +8/+7、W35 +6/+7、W40 +2/+4、W45 +1/+4；W10 0/-1，W100 +4/+1、W250 -2/+4。近20条较强，主窗仍偏正；前二路线占W45的60.9%。让牛承担共同A，同时明确缺牛会令二、三肖一起不完整。',
      'B':'狗：W35/W40/W45分别 +12/+9、+14/+9、+13/+8，W60/W100/W250也为正；但W10 -4/-4、W20 -2/0，显示最近端减速。与牛搭配是不同时间形态的人工选择，不声称生肖间有统计相关。',
      'C':'鷄：W10 -3/0、W20 -3/-2；W35 +2/+2、W40 +11/+7、W45 +7/+4，并有W100 +11/+10、W250 +23/+15支持。属于短端偏弱、中窗恢复，且W45路线46较突出；作为三肖第三位，低端反转风险仍在。',
      'D':'馬：此肖有5码，按4码等效校准后W35 0/+1.70、W40 +0.80/+2.55、W45 +4.80/+5.11；W10 +2/+1、W20 -1/+1，W100 -6/-1与W250 +36/+24背离。W45前二路线只占48.6%，但校准结果仍属低置信延续，不因5码而自动入选。'}
    d['reserve_rationale']={'羊':'W10 +3/+3、W20 +1/+1、W35 +4/+5，转为W40 -3/-1、W45 -5/-4，W250 -34/-15。虽为PREV且短端有脉冲，只留在六肖作唯一非展示替补；不占Top或组合位。'}
    d['nonselected_zodiac_rationale']={
      '鼠':'PREV上期有两球但仅一个身份。W35/W40/W45球差 +3/+7/+5，出镜差 0/0/-1；W10/W20偏软，W100双负。W45的31、43两路占19/30球（63.3%），是集中脉冲而非出镜面扩张；不因348重复鼠而晋升。',
      '牛':'入选A，见逐槽说明。',
      '虎':'PREV上期单球；W35/W40/W45为 -4/-1、-14/-10、-16/-12，W60仍为 -13/-10。W45的29号已间隔14期；最近一球不抵主窗回落，拒绝。',
      '兔':'非PREV。W10/W20 +1/0、+3/+3，但W35/W40/W45仍为 -11/-7、-9/-6、-4/-4；W100双负、W250球数持平而出镜略正。短端转强未跟上主窗，拒绝。',
      '龍':'入选Top，见逐槽说明；W100转负与03/15路线集中为反向风险。',
      '蛇':'PREV上期单球；W35/W40/W45持续负，W60/W100为正而W250为 -32/-26，窗口背离。路线不算集中，但多窗方向不足以入六肖。',
      '馬':'入选D，见5码校准后的逐槽说明。',
      '羊':'保留为唯一非展示替补，见替补说明。',
      '猴':'PREV上期单球；W35/W40/W45及W60/W100/W250均负。W45的23、47两路占13/17球（76.5%），11与35号间隔分别11、16期；近期供球集中且背景偏弱，拒绝。',
      '鷄':'入选C，见逐槽说明；W10/W20仍为反向风险，46号路线需披露。',
      '狗':'入选B，见逐槽说明；W10减速是主要反向证据。',
      '豬':'非PREV。W35/W40/W45为 -7/-8、-5/-6、-7/-6，W60仍双负；虽W100转正，W250又为 -9/-4，近期弱势未被背景抵消。'}
    role={s['top_zodiac']:'top',s['A_zodiac']:'A',s['B_zodiac']:'B',s['C_zodiac']:'C',s['D_zodiac']:'D'}
    display=set(s['display_zodiacs']);universe=set(s['universe_zodiacs']);prev=s['previous_draw_identities'] if 'previous_draw_identities' in s else candidate['previous_draw']['distinct_identities']
    prev_set=set(prev)
    latest=readj(OBS/'2026349-candidate.json')['previous_draw']
    prevball={z:latest['zodiacs'].count(z) for z in ORDER}
    nonselected=d.get('nonselected_zodiac_rationale',{})
    slot=d.get('slot_rationale',{})
    reserve=d.get('reserve_rationale',{})
    reviews={}
    for z in ORDER:
        if z in role: reason=slot.get(role[z],nonselected.get(z,''))
        elif z in universe: reason=reserve.get(z,nonselected.get(z,''))
        else: reason=nonselected.get(z,'')
        status='displayed' if z in display else ('universe_reserve' if z in universe else 'not_selected')
        reviews[z]={
          'status':status,'slot_role':role.get(z),'previous_draw_identity':z in prev_set,
          'previous_draw_ball_count':prevball[z],
          'window_deltas':{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in [10,20,35,40,45,60,100,250]},
          'age_blocks_last_45':metrics['last_45_age_blocks'][z],
          'route_summary_last_45':metrics['routes'][z],
          'manual_reason':reason}
    prev_reason={
      '鼠':'上期两球但仅一个身份；W35/40/45球差为+3/+7/+5，出镜差为0/0/-1，近10/20偏软；W100双负且W45由31、43两条路线贡献约63%。不把重复球位当成两个PREV身份，最终拒绝。',
      '羊':'上期单球身份保留进六肖，但W35双正转为W40/W45双负，W250亦双负；只作非展示替补，不占top或组合槽。',
      '龍':'上期单球身份保留并承担top；W10、W40、W45及W250方向支持，W100与单路集中是反向风险，属低置信人工取舍。',
      '虎':'上期单球身份；W35/40/45为-4/-1、-14/-10、-16/-12，W60仍负，最近出现不足以覆盖主窗下行，拒绝。',
      '蛇':'上期单球身份；W35/40/45持续负，W60/100转正但W250大幅负，明确窗口背离；不入六肖。',
      '猴':'上期单球身份；W35/40/45与60/100/250均负，W45还由两条路线占约77%且两路间隔≥10，拒绝。'}
    pool=[]
    for z in [s['A_zodiac'],s['B_zodiac'],s['C_zodiac'],s['D_zodiac'],*s['reserve_zodiacs']]:
        if z not in pool:pool.append(z)
    display_codes=sorted(n for z in s['display_zodiacs'] for n in MAP[z])
    pool_codes=sorted(n for z in pool for n in MAP[z])
    union_codes=sorted(set(display_codes)|set(pool_codes))
    total=math.comb(49,7);ways_no_display=math.comb(49-len(display_codes),7);ways_no_universe=math.comb(49-len(union_codes),7)
    d.update({
      'schema_version':'manual-site-decision-v5.0-349','target_period':2026349,'analysis_cutoff_period':2026348,
      'archive_replay_context':{'user_selected':'archive_replay',
        'repository_base_commit':'d2a4f17','repository_commit_time_utc':'2026-12-14T11:55:05Z',
        'freshness_capture_time_hong_kong':check['checked_at_hong_kong'],
        'freshness_capture_time_utc':check['checked_at_utc'],
        'timezone_interpretation':'A timestamp written as 2026-12-15 in Asia/Hong_Kong (+08:00) converts to 2026-12-14 UTC; this states the timezone conversion only and is not a trusted timestamp or proof of contemporaneous pre-draw registration.',
        'meaning':'The user explicitly selected archive_replay. This package reconstructs the saved project state and must not be backdated or described as authenticated contemporaneous live pre-draw registration. Git time, file hashes and third-party endpoint snapshots are provenance/integrity records, not an independent trusted clock. The chart keeps its existing style without a new source/date banner.'},
      'source_report':'observations/2026349-analysis.md','source_note':'observations/2026349-source-note.json',
      'pre_registration_path':'pre-registration/2026349.json','freshness_check_path':'observations/2026349-forward-period-check.json',
      'authorization_scope':'User requested settlement of published 2026348 candidate, full v5.0 manual review for 2026349, synchronized page/preregistration, audit and publication; archive-replay timeline explicitly selected.',
      'target':2026349,'universe_zodiac':s['universe_zodiacs'],
      'top_zodiac':s['top_zodiac'],'a_zodiac':s['A_zodiac'],'b_zodiac':s['B_zodiac'],'c_zodiac':s['C_zodiac'],'d_zodiac':s['D_zodiac'],
      'top_overlap_mode':'coverage','source_kind':'manual_review_no_composite_score_no_random_selection',
      'universe_rationale':d.get('universe_rationale',''),
      'slot_rationale':slot,'reserve_rationale':reserve,
      'nonselected_zodiac_rationale':nonselected,
      'previous_draw_review':{'distinct_identities':prev,'ball_counts':prevball,'identity_count':len(prev),
        'no_fixed_carryover_quota':True,'zodiac_by_zodiac':prev_reason},
      'zodiac_review':reviews,
      'derived_v5_groups':{'cands_display':s['display_zodiacs'],'pool_A_to_D_then_reserve':pool,
        'display_codes_sorted':display_codes,'pool_codes_sorted':pool_codes,'union_zodiacs':s['universe_zodiacs'],
        'union_codes_sorted':union_codes,'union_equals_universe':set(s['display_zodiacs'])|set(pool)==universe},
      'substitute_opportunity_cost':{'reserve':s['reserve_zodiacs'],'reserve_codes':MAP[s['reserve_zodiacs'][0]],
        'display_codes':len(display_codes),'universe_codes':len(union_codes),'uniform_7_of_49_denominator':total,
        'at_least_one_display_code_probability':1-ways_no_display/total,
        'at_least_one_universe_code_probability':1-ways_no_universe/total,
        'incremental_outcomes_covered_only_by_reserve':ways_no_display-ways_no_universe,
        'incremental_probability_from_reserve':(ways_no_display-ways_no_universe)/total,
        'caveat':'Structural code coverage under a uniform 7-of-49 model; not a forecast or edge.'},
      'manual_audit_status':'PASS: 12 zodiac review, all six PREV identities individually adjudicated; five displayed, one reserve; no fixed PREV quota, aggregate rank or LCG.'})
    writej(p,d)
    candidate['manual_decision_path']='observations/2026349-manual-decisions.json'
    candidate['analysis_report_path']='observations/2026349-analysis.md'
    candidate['archive_replay_context']=d['archive_replay_context']
    candidate['source_verification_path']='observations/archive/2026349-sources/2026348-source-verification.json'
    candidate['freshness_check_path']='observations/2026349-forward-period-check.json'
    candidate['probability_audit']['reserve_opportunity_cost']={
      'denominator':total,'reserve_codes':MAP[s['reserve_zodiacs'][0]],'display_code_count':len(display_codes),'universe_code_count':len(union_codes),
      'uniform_7_of_49_display_coverage_probability':1-ways_no_display/total,
      'uniform_7_of_49_universe_coverage_probability':1-ways_no_universe/total,
      'extra_ways_covered_only_when_reserve_is_added':ways_no_display-ways_no_universe,
      'incremental_probability':(ways_no_display-ways_no_universe)/total}
    candidate['probability_audit']['shared_A_absence_risk']={
      'A_zodiac':s['A_zodiac'],'ways_absent':math.comb(49-len(MAP[s['A_zodiac']]),7),
      'denominator':total,'probability_absent':math.comb(49-len(MAP[s['A_zodiac']]),7)/total,
      'interpretation':'If the common A identity is absent, both pair and triple columns are incomplete.'}
    writej(OBS/'2026349-candidate.json',candidate)
    return d,candidate


def age_cell(x): return f"{x['balls']}/{x['appearance_periods']}"

def render_analysis(metrics,candidate,decision,srcmeta,check,pre):
    s=candidate['selection'];probs=candidate['probability_audit'];prev=candidate['previous_draw']['distinct_identities']
    sections=[]
    windows=[10,20,35,40,45,60,100,250]
    period_rows='\n'.join(f"|{n}|{metrics['windows'][str(n)]['previous_periods'][0]}–{metrics['windows'][str(n)]['previous_periods'][1]}|{metrics['windows'][str(n)]['current_periods'][0]}–{metrics['windows'][str(n)]['current_periods'][1]}|" for n in windows)
    hk_capture=check['checked_at_hong_kong'];utc_capture=check['checked_at_utc']
    prereg_hk=pre['created'];prereg_utc=pre['created_utc']
    timing_note=(f'> **时序性质：归档回放（用户明确选择；不倒签）。**本档案复现保存的项目状态，不宣称为经认证的实时赛前登记。\n'
      f'> 仓库基线提交时间记为`2026-12-14T11:55:05Z`；前瞻抓取时间`{hk_capture}`（香港时间）换算为`{utc_capture}`，预注册文件时间`{prereg_hk}`换算为`{prereg_utc}`。UTC+08时区下，香港日期2026-12-15对应UTC日期2026-12-14。此处仅说明时区换算，不构成独立可信时间戳或真实实时赛前行为的证明。图表保持既有样式，不新增来源/日期提示横幅。')
    head='''# 2026349 v5.0人工选肖、348赛后结算与发布档案\n\n'''+timing_note+'''\n\n## 1. 数据、来源与v5.0口径\n\n- 目标期：2026349；分析截点：2026348。底表从2024001到2026348，共1079条七球记录；由原1077条截至2026346的冻结底表，另加347、348两行构成。输入SHA-256：`'''+candidate['input_commitment']['sha256']+'''`。期号按存档行序比较；跨年时不假设期号数字连续。\n- 2026347由前一张用户截图转录；截图可见期号2026347，但不显示开奖日期，来源与日期仍非官方认证。2026348截图显示`43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴`；截图也不显示期号/日期。项目最新图表原本展示348候选，且期号专属API与第三方历史档案均返回同序七球与生肖；两个第三方记录日期为2026-12-14。该日期来自端点，不是截图可见内容。端点字段`verify:false`，第三方交叉一致不等于官方/监管认证，也不排除共用上游。证据见[截图来源记录](2026349-source-note.json)、[348逐源核验与原文快照](archive/2026349-sources/2026348-source-verification.json)。\n- 历史来源边界：原1077条中1067条是混合来源本地记录，未逐条独立核验；337–340用户记录未核验；341–346与两个网页端点交叉一致但非官方认证；347为用户截图转录、日期未知。不得把描述性账本说成官方认证数据。\n- 按网站人工挑选策略v5.0：每期7球同权计球数；同肖出镜期在单期内去重；PREV取上期7球出现过的不同生肖，特码只参与身份标记；当前N条对照紧邻前一组互不重叠N条。W35/W40/W45为主窗，W10/W20看短端，W60/W100/W250作背景；逐看45条年龄块、号码路线宽度与遗漏；不合成分数、不排序前N、不用LCG。\n- 4码标准化：球差乘`4/k`；出镜期差乘`q(4)/q(k)`，`q(k)=1−C(49−k,7)/C(49,7)`。k=5的馬作对应校准，其余4码肖原始差即校准差。校准仅修正2026映射码数差异，是描述量，不是预测概率。\n\n### 窗口记录端点（按底表行序，含首尾记录）\n\n|N|前一段|当前段|\n|---:|---|---|\n'''+period_rows+'''\n\n窗口重叠且来自同一历史序列，差值并不独立，不能把多窗叠加成显著性。\n\n## 2. 348已发布候选结算（原候选不回写）\n\n348原候选文件`2026348-candidate.json`与原SHA清单保持原样；本结算是新增的事后账，不把短窗候选冒充v5.0赛前候选。347→348共享生肖身份为龍、虎、蛇；同号交集为15。348本期鼠出现两球，故7球对应6个不同身份、1个额外重复球。\n\n|原348项目|原选|命中|结果|\n|---|---|---|---:|\n|Top|龍|龍（15）|1/1|\n|二肖|虎＋豬|虎|1/2身份，组合未完整|\n|三肖|虎＋馬＋牛|虎|1/3身份，组合未完整|\n|六肖全集|龍、虎、豬、馬、牛、鷄|龍、虎|2/6|\n|展示五肖|龍、虎、豬、馬、牛|龍、虎|2/5|\n|未展示替补|鷄|无|0/1|\n|展示21码|原21码|15、17|2/21（七球口径）|\n\n二肖与三肖共用A=虎；虎虽命中，豬/馬/牛未齐，两个组合栏都不完整。七球列表与逐项结算见[348 settlement JSON](2026348-settlement.json)和[结算说明](2026348-settlement.md)。348原发布页及走势图等11项旧文件在`archive/2026348-release-snapshot/`逐项按旧SHA冻结；没有改写旧候选、旧SHA或旧报告。\n\n## 3. 多窗波动账本（12生肖全量）\n\n表中每格`球差/出镜期差`，均为当前N条减前一组N条；“校准”格为4码等效差。\n\n|生肖|W10|W20|W35原始|W35校准|W40原始|W40校准|W45原始|W45校准|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|'''
    for z in ORDER:
        vals=[]
        for n in [10,20,35,40,45]:
            x=metrics['windows'][str(n)]['zodiacs'][z]
            raw=f"{sgn(x['delta_balls'])}/{sgn(x['delta_appearance_periods'])}"
            if n>=35:
                cal=f"{f2(x['four_code_equivalent_delta_balls'])}/{f2(x['four_code_equivalent_delta_appearance_periods'])}"
                vals.append((raw,cal))
            else: vals.append((raw,''))
        sections.append('|'+z+'|'+'|'.join([vals[0][0],vals[1][0],vals[2][0],vals[2][1],vals[3][0],vals[3][1],vals[4][0],vals[4][1]])+'|')
    head+='\n'+'\n'.join(sections)+'\n\n### 主窗原始水平（当前段/前一段）\n\n下表补列W35/W40/W45当前与紧邻前段的原始球数、出现期数；上表为差值与4码等效校准。\n\n|生肖|W35球 当前/前|W35出镜 当前/前|W40球 当前/前|W40出镜 当前/前|W45球 当前/前|W45出镜 当前/前|\n|---|---:|---:|---:|---:|---:|---:|'
    sections=[]
    for z in ORDER:
        row=[]
        for n in [35,40,45]:
            x=metrics['windows'][str(n)]['zodiacs'][z]
            row.extend([f"{x['current_balls']}/{x['previous_balls']}",f"{x['current_appearance_periods']}/{x['previous_appearance_periods']}"])
        sections.append('|'+z+'|'+'|'.join(row)+'|')
    head+='\n'+'\n'.join(sections)+'\n\n**W60/W100/W250背景差（球/出镜期）：**\n\n|生肖|W60|W100|W250|\n|---|---:|---:|---:|'
    sections=[]
    for z in ORDER:
        vals=[]
        for n in [60,100,250]:
            x=metrics['windows'][str(n)]['zodiacs'][z];vals.append(f"{sgn(x['delta_balls'])}/{sgn(x['delta_appearance_periods'])}")
        sections.append('|'+z+'|'+'|'.join(vals)+'|')
    head+='\n'+'\n'.join(sections)+'\n\n### 最近45条内部年龄块\n\n每格为`球数/出现期数`；区块从最近10条向更早处倒排。\n\n|生肖|0–9|10–19|20–29|30–34|35–39|40–44|\n|---|---:|---:|---:|---:|---:|---:|'
    sections=[]
    for z in ORDER:
        vals=[age_cell(metrics['last_45_age_blocks'][z][label]) for label,_ in [('0–9',10),('10–19',10),('20–29',10),('30–34',5),('35–39',5),('40–44',5)]]
        sections.append('|'+z+'|'+'|'.join(vals)+'|')
    head+='\n'+'\n'.join(sections)+'\n\n### 号码路线（W45球数、前二占比与间隔）\n\nW45各路线球数按号码列出；间隔为截至348的最近命中距今多少期。完整逐号码W10/W20/W35/W40/W45/W60/W100/W250球数、最近命中期号与间隔见[49条路线CSV](2026349-number-routes.csv)。\n\n|生肖|W45各号码球数|前二路线占比|间隔≥10的路线数|\n|---|---|---:|---:|'
    sections=[]
    for z in ORDER:
        r=metrics['routes'][z];counts=r['window_45_ball_counts_by_number'];route='，'.join(f"{n:02d}:{counts[str(n)]}" for n in MAP[z])
        sections.append(f"|{z}|{route}|{r['top_two_route_share']*100:.1f}%|{r['routes_gap_at_least_10']}|")
    head+='\n'+'\n'.join(sections)+'\n\n### 十二肖逐一裁决\n\n'
    for z in ORDER:
        if decision['zodiac_review'][z]['status']=='displayed': status='展示·'+decision['zodiac_review'][z]['slot_role']
        elif z in candidate['selection']['universe_zodiacs']: status='六肖替补'
        else: status='拒绝入选'
        tags=[status]+(['PREV身份'] if z in prev else [])
        head+=f"- **{z}（{'；'.join(tags)}）** {decision['zodiac_review'][z]['manual_reason']}\n"
    head+='''\n### PREV逐身份复核\n\n348的不同身份为`'''+ '、'.join(prev)+'''`（鼠两球仍只算一个PREV身份）；v5.0不设重肖配额。\n\n|PREV身份|348球位数|349处理|逐身份裁决|\n|---|---:|---|---|'''
    for z in prev:
        disposition='展示·'+decision['zodiac_review'][z]['slot_role'] if z in decision['zodiac_review'] and decision['zodiac_review'][z]['slot_role'] else ('仅入池替补' if z in candidate['selection']['universe_zodiacs'] else '拒绝')
        head+=f"\n|{z}|{candidate['previous_draw']['zodiacs'].count(z)}|{disposition}|{decision['previous_draw_review']['zodiac_by_zodiac'][z]}|"
    sel=candidate['selection']
    head+='''\n\n## 4. 349人工定案与网站结构\n\n- **六肖Universe：**'''+ '、'.join(sel['universe_zodiacs'])+'''。**Top：**'''+sel['top_zodiac']+'''。**二中二：**'''+ '＋'.join(sel['pair_zodiacs'])+'''。**三中三：**'''+ '＋'.join(sel['triple_zodiacs'])+'''。共同A为'''+sel['A_zodiac']+'''。\n- **Top架构：覆盖型（coverage）**，Top龙与A–D不同；展示5肖`'''+ '、'.join(sel['display_zodiacs'])+'''`，羊为唯一非展示替补。展示21码：`'''+code_str(sel['display_codes_sorted'])+'''`。六肖Universe 25码：`'''+code_str(sel['universe_codes_sorted'])+'''`。\n- v5.0派生组：`cands`（展示）=`'''+ '、'.join(sel['display_zodiacs'])+'''`；`pool`（A–D后接非展示替补）=`'''+ '、'.join(sel['pool_zodiacs_v5'])+'''`；两组并集恰为上述六肖。站点无自动摇号。\n- **Top龙：**W10 `+4/+4`，W35 `+1/0`、W40 `+5/+2`、W45 `+10/+5`，W250 `+26/+21`；W100 `-5/-4`，且W45中03与15合计19/28球，路线集中。选作top是覆盖结构下的低置信波动选择，不称“最高置信”。\n- **A牛：**W20 `+8/+7`、W35 `+6/+7`、W40 `+2/+4`、W45 `+1/+4`；W10 `0/-1`，W100 `+4/+1`、W250 `-2/+4`。路线覆盖比鼠/龙等稍宽，但仍有前二路线约61%的集中；作为共享A，缺牛会同时令二/三肖不完整。\n- **B狗：**W35/W40/W45为`+12/+9`、`+14/+9`、`+13/+8`，W60/W100/W250也偏正；但W10 `-4/-4`、W20 `-2/0`显示近端放慢。与牛的走势描述为不同节奏，不声称生肖相关。\n- **C鸡：**W10/W20分别`-3/0`、`-3/-2`，W35 `+2/+2`、W40 `+11/+7`、W45 `+7/+4`，W100/W250双正；更像短端走弱、中长窗恢复，号码路线中46贡献明显。\n- **D马：**5码肖须校准；W35校准`0/+1.70`、W40 `+0.80/+2.55`、W45 `+4.80/+5.11`，W10 `+2/+1`、W20 `-1/+1`；W100 `-6/-1`与W250 `+36/+24`背离。路线前二占比约49%，不因其多一个号码而自动入选。\n- **替补羊：**W10 `+3/+3`、W20 `+1/+1`、W35 `+4/+5`，但W40 `-3/-1`、W45 `-5/-4`，W250 `-34/-15`；作为未展示备用，不占槽。若加入这4码，均匀49选7基线下“至少触及任一列出号码”的覆盖率只增加0.975472个百分点（见概率审计）；这是结构性机会成本，不代表预测优势。\n\n## 5. 精确组合结构概率与机会成本审计\n\n均匀随机从49码不放回取7码，组合总数`C(49,7)=85,900,584`。栏位完整定义：top栏至少出现该肖1球；二栏A和B都出现；三栏A、C、D都出现。**此模型不证明实际开奖机制公平，不是历史命中率、赔率优势或投注建议。**\n\n|Top架构|完整栏数|组合数|概率|\n|---|---:|---:|---:|'''
    for mode,label in [('selected_coverage_architecture','本次覆盖型：Top龍；二牛+狗；三牛+鷄+馬'),('concentrated_alternative','集中对照：Top牛（与A重叠）；二牛+狗；三牛+鷄+馬')]:
        dist=probs[mode]['distribution_complete_columns_0_1_2_3']
        for k in range(4):
            x=dist[str(k)];head+=f"\n|{label if k==0 else ''}|{k}|{x['ways']:,}|{x['percent']:.6f}%|"
    head+='''\n\n|架构|至少完整1栏|至少完整2栏|三栏全完整|\n|---|---:|---:|---:|'''
    for mode,label in [('selected_coverage_architecture','覆盖型'),('concentrated_alternative','集中型')]:
        d=probs[mode]['distribution_complete_columns_0_1_2_3']
        ge1=sum(d[str(i)]['probability'] for i in range(1,4));ge2=sum(d[str(i)]['probability'] for i in range(2,4))
        head+=f"\n|{label}|{ge1*100:.6f}%|{ge2*100:.6f}%|{d['3']['percent']:.6f}%|"
    indiv=probs['selected_coverage_architecture']['individual_column_completion']
    head+='''\n\n单栏边际概率（两种结构完全相同，因为生肖码数相同）：Top `'''+pct(indiv['top']['probability'])+'''`；二栏 `'''+pct(indiv['pair']['probability'])+'''`；三栏 `'''+pct(indiv['triple']['probability'])+'''`。共享A=牛未出现的概率为`'''+pct(candidate['probability_audit']['shared_A_absence_risk']['probability_absent'])+'''`；在这种情况下，二栏与三栏同时不完整。覆盖/集中仅重排栏位重叠：覆盖结构下至少中一栏概率较高，集中结构下同时完整两栏或三栏的概率较高，不能概括成整体胜率更优。\n\n展示5肖共21码、Universe 6肖共25码。任一显示码至少出现一次的基线概率`'''+pct(s['display_code_count'] and probs['display_any_number_probability'])+'''`；纳入羊后Universe码覆盖`'''+pct(probs['universe_any_number_probability'])+'''`；羊码使覆盖增加`'''+pct(probs['reserve_opportunity_cost']['incremental_probability'])+'''`（837,936个组合）。羊本身至少出现一球的边际概率为`'''+pct(1-math.comb(45,7)/math.comb(49,7))+'''`，但其中绝大多数组合会同时触及已展示的21码；不要把“命中池码”与完整栏概率混淆。\n\n## 6. 预注册、前端与发布核验\n\n- 349 API与归档页在记录的抓取时点均未出现349结果；逐响应SHA、HTTP状态和空记录证明保存在[349新鲜度检查](2026349-forward-period-check.json)及[原文快照](archive/2026349-sources/)。这不是官方开奖时间证明，也不是可信时间戳。\n- 预注册：[pre-registration/2026349.json](../pre-registration/2026349.json)，self-MD5为`'''+pre['self_md5']+'''`。MD5/SHA与Git记录用于内容一致性核对，不是数字签名或独立可信时钟。\n- **分析与角色由人工显式定案；Python/页面JS仅复算结构与渲染。**前端smoke、独立Python校验、SHA manifest和上线下载检查见本目录`2026349-frontend-qc.json`、`2026349-verify-report.json`、`2026349-online-verification.json`（发布完成后）。\n- 不将349条件候选称作开奖结果预测优势；不主张未来出现某肖的概率因历史窗口上升。\n\n## 文件索引\n\n- [完整12肖指标](2026349-metrics.json) · [肖别账本CSV](2026349-zodiac-ledger.csv) · [49码路线CSV](2026349-number-routes.csv) · [原始1079行底表](2026349-all7-draws.csv)\n- [人工定案与逐肖审计](2026349-manual-decisions.json) · [349候选结构](2026349-candidate.json) · [来源说明](2026349-source-note.json) · [用户输入审计CSV](2026349-user-input-audit.csv)\n- [348发布候选结算](2026348-settlement.md) · [347/348来源快照目录](archive/2026349-sources/) · [348原发布冻结快照](archive/2026348-release-snapshot/README.md)\n- [349说明页](2026349-index.html) · [走势图](../zodiac_trend.html) · [SHA-256清单](2026349.sha256)\n'''
    (OBS/'2026349-analysis.md').write_text(head,encoding='utf-8')


def render_index(candidate,probs,check):
    s=candidate['selection'];display=code_str(s['display_codes_sorted']);universe=code_str(s['universe_codes_sorted'])
    d=probs['selected_coverage_architecture']['distribution_complete_columns_0_1_2_3']
    h='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="2026349 v5.0 manual selection archive review and 2026348 settlement."><title>2026349人工候选 · 非官方观察</title><style>:root{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#202735;background:#f4f6f9}*{box-sizing:border-box}body{max-width:980px;margin:0 auto;padding:28px 18px 54px}header{background:linear-gradient(135deg,#132b55,#2164a5);color:#fff;padding:26px 24px;border-radius:14px}h1{margin:0 0 8px;font-size:clamp(26px,4vw,38px);line-height:1.2}h2{font-size:20px;margin:0 0 12px}h3{font-size:16px;margin:18px 0 8px}p{line-height:1.65;margin:8px 0}.subtitle{color:#dbeafe}.card{background:#fff;border:1px solid #dfe5ee;border-radius:12px;padding:20px;margin:15px 0;box-shadow:0 2px 8px #273a5b0a}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}.item{border:1px solid #e1e6ee;border-radius:9px;padding:12px;background:#fbfcfe}.item b{display:block;font-size:13px;color:#5a6575}.item strong{font-size:18px}.codes{font:600 15px/1.8 ui-monospace,monospace;padding:12px;background:#f5f7fa;border-radius:9px;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:8px;border-bottom:1px solid #e1e6ee}th{background:#f4f6fa}.muted{font-size:13px;color:#657184}.links{display:flex;flex-wrap:wrap;gap:8px 18px}a{color:#1457a6;text-decoration:none}a:hover{text-decoration:underline}.back{display:inline-block;margin-top:12px;color:#fff;font-weight:600}@media(max-width:600px){body{padding:12px}.card{padding:15px}header{padding:22px 17px}}</style></head><body>'''
    h+='<header><p>非官方观察 · v5.0人工候选</p><h1>2026349 六肖与展示结构</h1><p class="subtitle">分析截点：2026348；按用户明确选择作归档回放整理</p><a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>'
    h+='<section class="card"><h2>349条件候选</h2><div class="grid">'
    for label,val in [('六肖Universe',' · '.join(s['universe_zodiacs'])),('Top',s['top_zodiac']),('二中二',' ＋ '.join(s['pair_zodiacs'])),('三中三',' ＋ '.join(s['triple_zodiacs'])),('展示五肖',' · '.join(s['display_zodiacs'])),('未展示替补',' · '.join(s['reserve_zodiacs']))]:
        h+=f'<div class="item"><b>{html.escape(label)}</b><strong>{html.escape(val)}</strong></div>'
    h+='</div><h3>展示21码</h3><div class="codes">'+display+'</div><h3>六肖Universe 25码</h3><div class="codes">'+universe+'</div>'
    h+='<p class="muted">Top采用coverage：Top龍与A–D不同，展示5肖。二/三肖共享A=牛；缺牛时两组合栏同时不完整。无自动摇号、无合成分数。</p></section>'
    h+='<section class="card"><h2>精确结构概率（均匀49选7基线）</h2><p>分母85,900,584；栏位完整定义与方法限制见完整报告。此模型不是开奖认证、预测优势或投注建议。</p><table><thead><tr><th>完整栏数</th><th>组合数</th><th>概率</th></tr></thead><tbody>'
    for k in range(4):h+=f"<tr><td>{k}</td><td>{d[str(k)]['ways']:,}</td><td>{d[str(k)]['percent']:.6f}%</td></tr>"
    h+='</tbody></table><p>展示21码覆盖至少一球：'+pct(probs['display_any_number_probability'])+'；六肖25码覆盖至少一球：'+pct(probs['universe_any_number_probability'])+'。号码覆盖不是完整栏命中。</p></section>'
    h+='<section class="card"><h2>348已发布候选结算</h2><p>Top龍 1/1；二肖虎＋豬 1/2（不完整）；三肖虎＋馬＋牛 1/3（不完整）；六肖池2/6；展示五肖2/5；未展示鷄0/1；21码命中15、17，共2/21。原348候选与原发布SHA未改写。</p><div class="links"><a href="2026348-settlement.md">348结算说明</a><a href="2026348-settlement.json">348机器结算</a><a href="archive/2026348-release-snapshot/README.md">348原发布冻结快照</a></div></section>'
    h+='<section class="card"><h2>资料、来源与时间边界</h2><p>348结果与用户截图及两个第三方端点一致；截图本身不显示期号或日期，端点给出的日期为2026-12-14。第三方一致不等于官方/监管认证，来源可能共用上游。349前瞻状态是抓取时两个端点均无349记录。</p><p>本档案按用户明确选择作archive_replay处理。仓库及抓取时间均保留原时区；香港时间2026-12-15对应UTC日期2026-12-14。时区换算不是独立可信时间戳，也不证明实时赛前登记；不倒签。来源细节保存在复盘记录，不向走势图首页增设来源/日期提示横幅。</p><div class="links"><a href="2026349-analysis.md">完整12生肖分析</a><a href="2026349-candidate.json">候选JSON</a><a href="2026349-manual-decisions.json">人工决定审计</a><a href="../pre-registration/2026349.json">预注册</a><a href="2026349-metrics.json">多窗账本JSON</a><a href="2026349-number-routes.csv">号码路线</a><a href="2026349-source-note.json">截图来源说明</a><a href="2026349-forward-period-check.json">349前瞻状态核验</a><a href="2026349.sha256">SHA-256</a></div></section></body></html>'
    (OBS/'2026349-index.html').write_text(h,encoding='utf-8')


def create_prereg(candidate,metrics,decision,source_meta,check):
    input_path=OBS/'2026349-all7-draws.csv';source_note=OBS/'2026349-source-note.json'
    created=now_hk()
    obs={}
    for z in ORDER:
        obs[z]={}
        for n in [10,20,35,40,45,60,100,250]:
            x=metrics['windows'][str(n)]['zodiacs'][z]
            d={'delta_balls':x['delta_balls'],'delta_appearance_periods':x['delta_appearance_periods']}
            if n in (35,40,45):
                d.update({'four_code_equivalent_delta_balls':x['four_code_equivalent_delta_balls'],
                  'four_code_equivalent_delta_appearance_periods':x['four_code_equivalent_delta_appearance_periods']})
            obs[z][str(n)]=d
    obj={
      'schema_version':'manual-forward-prereg-archive-replay-v1','period':2026349,'target_period':2026349,'analysis_cutoff_period':2026348,
      'created':created,'created_utc':to_utc_stamp(created),'timezone':'Asia/Hong_Kong','status':'candidate_frozen_while_both_captured_endpoints_show_no_349_result; nonofficial and archive replay',
      'archive_replay_context':decision['archive_replay_context'],
      'authorization_scope':decision['authorization_scope'],
      'input_commitment':{'path':'observations/2026349-all7-draws.csv','rows':1079,'latest_period':2026348,'sha256':sha_file(input_path),
        'screenshot_and_result_source_note_path':'observations/2026349-source-note.json','source_note_sha256':sha_file(source_note),
        '348_source_verification_path':'observations/archive/2026349-sources/2026348-source-verification.json',
        '348_source_verification_sha256':sha_file(OBS/'archive/2026349-sources/2026348-source-verification.json')},
      'pre_draw_freshness_check':{'path':'observations/2026349-forward-period-check.json','sha256':sha_file(OBS/'2026349-forward-period-check.json'),
        'checked_at_hong_kong':check['checked_at_hong_kong'],'checked_at_utc':check['checked_at_utc'],'api_result_count':check['api']['result_count'],
        'archive_period_349_absent':not check['archive']['period_text_2026349_present'],
        'api_response_sha256':check['api']['response_sha256'],'archive_response_sha256':check['archive']['response_sha256_uncompressed']},
      'source_evidence_status':'Screenshot transcription for 348 matches the period-specific API and one third-party historical archive for ordered seven numbers and zodiac labels. These sources are not official certification and may share upstream data; screenshot has no visible issue/date.',
      'method':{'policy':'Website manual-selection v5.0; six-member Universe and all roles decided manually after full twelve-zodiac review.',
        'ball_count':7,'repeat_handling':'each ball counts; zodiac appearance is deduplicated within each draw',
        'previous_draw_identity_rule':'PREV is distinct identities across all seven balls, including special; marker only, no quota.',
        'windows':[10,20,35,40,45,60,100,250],
        'comparison':'current N draw rows versus immediately preceding non-overlapping N rows; chronological row order, not integer issue-code distance.',
        'selection_rule':'W35/W40/W45 primary; W10/W20 near-term; W60/W100/W250 background; inspect age blocks and each number route. No total score, no automatic ranking, no random selection.',
        'calibration':'ball delta*4/k; appearance delta*q(4)/q(k); q(k)=1-C(49-k,7)/C(49,7), k=number count in 2026 zodiac map.',
        'probability_model':'uniform 7-number subset from 49; exact combinatorial structure only, not official draw-mechanism certification.'},
      'previous_draw':candidate['previous_draw'],
      'window_observations_at_lock':obs,
      'age_blocks_last_45':metrics['last_45_age_blocks'],'number_route_summary':metrics['routes'],
      'manual_decision':{'universe_zodiacs':candidate['selection']['universe_zodiacs'],'top_zodiac':candidate['selection']['top_zodiac'],
        'A_zodiac':candidate['selection']['A_zodiac'],'B_zodiac':candidate['selection']['B_zodiac'],
        'C_zodiac':candidate['selection']['C_zodiac'],'D_zodiac':candidate['selection']['D_zodiac'],
        'pair_zodiacs':candidate['selection']['pair_zodiacs'],'triple_zodiacs':candidate['selection']['triple_zodiacs'],
        'top_overlap_mode':'coverage','display_zodiacs':candidate['selection']['display_zodiacs'],
        'reserve_zodiacs':candidate['selection']['reserve_zodiacs'],'universe_rationale':decision['universe_rationale'],
        'slot_rationale':decision['slot_rationale'],'reserve_rationale':decision['reserve_rationale'],
        'previous_draw_review':decision['previous_draw_review'],'nonselected_zodiac_rationale':decision['nonselected_zodiac_rationale'],
        'all_12_zodiac_review_path':'observations/2026349-manual-decisions.json'},
      'candidate':candidate['selection'],'probability_audit':candidate['probability_audit'],
      'report_path':'observations/2026349-analysis.md',
      'limitations':['Self-MD5 and SHA-256 are integrity checks, not a digital signature or trusted timestamp.',
        'The archive replay is user-selected and is not a claim of authenticated contemporaneous live pre-draw registration; do not backdate it.',
        'Historical observations do not change the per-number probability in a fair independent model; no edge or profit is claimed.'],
      'self_md5':''}
    obj['self_md5']=md5_self(obj)
    writej(PRE/'2026349.json',obj)
    return obj


def update_chart(candidate):
    p=ROOT/'zodiac_trend.html';text=p.read_text(encoding='utf-8')
    frozen=OBS/'archive/2026348-release-snapshot/snapshot/zodiac_trend.html'
    if not text.endswith('\n'): pass
    data_match=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;',text,re.S)
    assert data_match,'DATA object not found in chart'
    data=json.loads(data_match.group(1));rows=data['rows']
    if rows[-1][0]==2026347:
        rows.append([2026348,'12/14',[43,12,15,31,17,26],[0,7,4,0,2,5],23,8])
    else:
        assert rows[-1]==[2026348,'12/14',[43,12,15,31,17,26],[0,7,4,0,2,5],23,8]
    assert len(rows)==253 and rows[-1][0]==2026348
    replacement='const DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+', ZN=DATA.order, ALL=DATA.rows;'
    text=text[:data_match.start()]+replacement+text[data_match.end():]
    text=text.replace('新澳门 2026096–2026347 · 252期数据','新澳门 2026096–2026348 · 253期数据')
    old='<a href="observations/2026348-index.html" class="review-link">348条件候选</a>\n  <a href="observations/2026347-amendment-01-index.html" class="review-link">347历史修订</a>'
    new='<a href="observations/2026349-index.html" class="review-link">349人工候选</a>\n  <a href="observations/2026348-settlement.md" class="review-link">348结算</a>\n  <a href="observations/2026347-amendment-01-index.html" class="review-link">347历史修订</a>'
    if old in text: text=text.replace(old,new)
    else: assert new in text, 'chart review links are neither the frozen 348 block nor the 349 release block'
    text=text.replace('人工方案展示 · 348条件候选·六肖含替补·无摇号','人工方案展示 · 349条件候选·六肖含替补·无摇号')
    manual_match=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS=',text,re.S)
    assert manual_match,'v5.0 manual config not found'
    decisions=json.loads(manual_match.group(1))
    expected={'U':[4,1,10,9,6,7],'top':4,'A':1,'B':10,'C':9,'D':6,'top_overlap_mode':'coverage'}
    if '2026348' in decisions: assert decisions['2026348']==expected
    else: decisions['2026348']=expected
    text=text[:manual_match.start()]+('const MANUAL_SITE_DECISIONS_V50='+json.dumps(decisions,ensure_ascii=False,separators=(',',':'))+'; let COLS=')+text[manual_match.end():]
    comment='// 2026348键：按v5.0人工审阅后锁定349，Top龍与A-D分离，羊为未展示替补；报告及预注册保存在observations/2026349-analysis.md与pre-registration/2026349.json。\n'
    anchor='function _manualDecisionV50(){'
    if comment.strip() not in text: text=text.replace(anchor,comment+anchor)
    assert 'sourceWarning' not in text and '来源/日期提示' not in text
    p.write_text(text,encoding='utf-8')


def write_user_audit(srcmeta):
    out=OBS/'2026349-user-input-audit.csv'
    fields=['period','screenshot_sha256','screenshot_issue_visible','screenshot_date_visible','transcription','period_mapping_basis','date_basis','independent_crosscheck','certification_status']
    rows=[
      {'period':2026347,'screenshot_sha256':SCREENSHOT_347_SHA256,'screenshot_issue_visible':'yes','screenshot_date_visible':'no',
       'transcription':'46鷄(紅),15龍(藍),49馬(綠),04兔(藍),41虎(藍),32豬(綠) + 02蛇(紅)',
       'period_mapping_basis':'The earlier user screenshot visibly labels issue 2026347; only the draw date is absent.',
       'date_basis':'Not assigned from screenshot; blank in analysis input.',
       'independent_crosscheck':'No independent period/date verification in this snapshot.',
       'certification_status':'user screenshot transcription; unverified; not official'},
      {'period':2026348,'screenshot_sha256':srcmeta['screenshot_sha256'],'screenshot_issue_visible':'no','screenshot_date_visible':'no',
       'transcription':'43鼠,12羊,15龍,31鼠,17虎,26蛇 + 23猴',
       'period_mapping_basis':'Repository latest candidate was 2026348 and screenshot result matches both period-specific third-party endpoint records.',
       'date_basis':'2026-12-14 from matching external records only; image itself has no date.',
       'independent_crosscheck':'Period-specific API and separate historical archive exact ordered results; endpoints may share upstream.',
       'certification_status':'third-party cross-check; not official/regulatory certification'}]
    with out.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)


def enrich_settlement(source_meta):
    p=OBS/'2026348-settlement.json';x=readj(p)
    x['candidate_integrity']={'candidate_path':'observations/2026348-candidate.json',
      'candidate_sha256':sha_file(OBS/'2026348-candidate.json'),
      'candidate_release_commit':'ccfb58a','chart_banner_removal_commit':'d2a4f17',
      'original_candidate_and_original_2026348_manifest_modified':False,
      'original_release_snapshot':'observations/archive/2026348-release-snapshot/'}
    x['source_crosscheck']={'verification_path':'observations/archive/2026349-sources/2026348-source-verification.json',
      'verification_sha256':sha_file(OBS/'archive/2026349-sources/2026348-source-verification.json'),
      'screenshot_sha256':source_meta['screenshot_sha256'],'screenshot_issue_and_date_visible':False,
      'date_from_matching_external_records':'2026-12-14','official_or_regulatory_certification':False}
    x['settlement_scope']='Settle exactly the 2026348 candidate published in the preserved chart/observations record; do not retroactively substitute 2026349 v5.0 choices or treat the short-term candidate as an official forecast.'
    writej(p,x)
    # Cleanly restate counts while preserving original candidate details.
    md='''# 2026348已发布候选结算（事后）\n\n> 原348候选、页面、预注册口径与旧SHA均保持原样；此报告新增赛后结算。截图未显示期号/日期，348映射由仓库序列及两个第三方端点交叉确认；端点标示日期2026-12-14。第三方记录不是官方或监管认证，也可能共用上游。\n\n## 结果\n\n`43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴`。前六顺序与第七特别号顺序照录；7个号码涉及6个不同生肖身份。鼠出现两球，产生1个额外重复球。\n\n## 原始已发布候选结算\n\n|项目|赛前发布选择|本期命中|结算|\n|---|---|---|---:|\n|Top|龍|龍（15）|1/1|\n|二肖|虎＋豬|虎|1/2身份；组合未完整|\n|三肖|虎＋馬＋牛|虎|1/3身份；组合未完整|\n|六肖全集|龍、虎、豬、馬、牛、鷄|龍、虎|2/6|\n|展示五肖|龍、虎、豬、馬、牛|龍、虎|2/5|\n|未展示替补|鷄|无|0/1|\n|展示21码|原发布21码|15、17|2/21（七球）|\n|六肖25码|原发布25码|15、17|2/25（七球）|\n\n二肖与三肖共用A=虎；虎虽然出现，二肖缺豬、三肖缺馬和牛，两个组合均未完整。347→348共享身份为龍、虎、蛇；当期重复球身份为鼠；相邻期开奖同号为15。\n\n此结果是对冻结候选的描述性回顾，不证明赛前判断有优势、不会改变后续概率，也不是投注建议。原候选SHA与发布页面保存在[348原发布快照](archive/2026348-release-snapshot/README.md)。机器可读逐项结果见[JSON](2026348-settlement.json)。\n'''
    (OBS/'2026348-settlement.md').write_text(md,encoding='utf-8')


def rewrite_readmes(candidate,decision,check):
    s=candidate['selection'];codes=code_str(s['display_codes_sorted']);pool=code_str(s['universe_codes_sorted'])
    root=ROOT/'README.md';old=root.read_text(encoding='utf-8');marker='## 346历史发布'
    tail=old[old.index(marker):] if marker in old else ''
    tail=tail.replace('按本轮权威参考日期2026-12-14 UTC','在该后期历史工作记录中曾按2026-12-14 UTC参考日期')
    tail=tail.rstrip()+'\n' if tail else ''
    prefix=f'''# 生肖开奖走势与非官方观察档案\n\n这是 GitHub Pages 静态站点仓库。**当前图表入口**：[走势图（349条件候选）](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [349 v5.0分析与审计](https://fffsw.github.io/zodiac-trend/observations/2026349-index.html)。349资料按用户明确选择作归档回放；截图可见性、来源、保存时区和时间戳限制均记录在审计材料中。香港时间戳与UTC时间的换算只作时区说明，不等于独立可信时间戳或实时赛前登记证明；不倒签。走势图保留既有样式，不新增来源/日期/未核验提示横幅。历史页面及原始预注册另存，不覆写。本地预览不等于上线；仅普通推送、Pages部署完成并通过线上核验后，才可称正式发布。\n\n## 当前349条件候选（v5.0人工审阅；非官方观察）\n\n- **数据截点：**2026348；目标期：2026349。六肖Universe：龍、牛、狗、鷄、馬、羊。Top龍；二肖牛＋狗；三肖牛＋鷄＋馬；展示五肖龍、牛、狗、鷄、馬；羊为未展示替补。Top与A–D分离，采用coverage结构；二/三肖共享A=牛。展示21码：`{codes}`；六肖25码：`{pool}`。v5.0人工选择，不用合成总分、自动排名或LCG。\n- **报告与审计：**[349说明页](observations/2026349-index.html) · [完整12肖分析](observations/2026349-analysis.md) · [候选JSON](observations/2026349-candidate.json) · [人工决定/逐肖及PREV复核](observations/2026349-manual-decisions.json) · [多窗账本](observations/2026349-zodiac-ledger.csv) · [49码路线](observations/2026349-number-routes.csv) · [预注册](pre-registration/2026349.json) · [SHA-256清单](observations/2026349.sha256)。\n- 349目标端点在保存的新鲜度抓取中未出现结果；该网页/API状态非官方开奖时间证明，不是可信时间戳。归档回放的时区换算、来源与时间限制见报告；不得把历史频率描述说成预测优势、中奖或收益保证。\n\n## 348已发布候选的赛后结算（原候选不回写）\n\n- 结果记录为`43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴`；原发布候选Top龍1/1、二虎＋豬1/2未完整、三虎＋馬＋牛1/3未完整、六肖池2/6、展示五肖2/5、替补鷄0/1、21码命中15和17共2/21。\n- 用户截图本身不显示期号/日期；映射为348依据项目序列及两个第三方端点记录。端点给出的日期为2026-12-14，未宣称官方/监管认证。旧候选与原SHA保持不变；[结算说明](observations/2026348-settlement.md) · [机器结算](observations/2026348-settlement.json) · [348原发布冻结快照](observations/archive/2026348-release-snapshot/README.md)。\n\n## 348历史候选（原版保留；赛后结算另列）\n\n- **原348候选（非官方、低置信）：**六肖龍、虎、豬、馬、牛、鷄；Top龍；二肖虎＋豬；三肖虎＋馬＋牛；展示五肖龍、虎、豬、馬、牛；鷄为未展示替补。展示21码：`01 03 05 06 08 13 15 17 18 20 25 27 29 30 32 37 39 41 42 44 49`；六肖池25码：`01 03 05 06 08 10 13 15 17 18 20 22 25 27 29 30 32 34 37 39 41 42 44 46 49`。原候选、预注册和SHA不回写。\n- 348候选时的来源脉络来自用户提供的347截图序列；347截图可见期号但未见日期，且未独立核验。348结果另据用户截图及项目序列映射，并由两个第三方端点逐球交叉核对；截图本身无期号/日期，端点日期不是官方/监管认证。\n- [348原说明页](observations/2026348-index.html) · [短期分析](observations/2026348-short-term-analysis.md) · [统计JSON](observations/2026348-short-term-analysis.json) · [候选JSON](observations/2026348-candidate.json) · [来源说明](observations/2026348-source-note.json) · [短期生肖矩阵](observations/2026348-short-term-zodiac-matrix.csv) · [前端Smoke](observations/2026348-frontend-qc.json) · [原SHA](observations/2026348.sha256) · [赛后结算](observations/2026348-settlement.md)。\n\n## 347历史版本（开奖前修订01；原始预注册保留）\n\n- **347开奖前历史候选（非官方、条件性）：**六肖狗、牛、鷄、龍、馬、羊；top狗；二肖牛＋鷄；三肖牛＋龍＋馬；展示狗、牛、鷄、龍、馬，羊为替补。展示21码：`01 03 06 09 10 13 15 18 21 22 25 27 30 33 34 37 39 42 45 46 49`。\n- 347结果后来由用户截图转录为`46鷄、15龍、49馬、04兔、41虎、32豬＋02蛇`；截图可见期号2026347但未显示开奖日期，结果未独立核验。该截图不回写或覆盖347开奖前原始预注册及修订01。\n- 修订01于347结果出现前记录；原始[`pre-registration/2026347.json`](pre-registration/2026347.json)不改写，另存[`修订预注册`](pre-registration/2026347-amendment-01.json)。完整理由见[修订复盘页](observations/2026347-amendment-01-index.html)、[分析全文](observations/2026347-amendment-01-analysis.md)和[分数JSON](observations/2026347-amendment-01-score.json)。\n- 修订使用明示的标准化多窗口排名；权重/规则是在查看346截点数据后按当时需求设定，属于探索性分析，不是查看数据前预注册的模型，也未做样本外验证。三种权重下六肖池集合相同，但馬/羊的展示与替补次序敏感；历史频率不改变未来开奖结果概率。\n- 346原候选结算保持原样：top狗0/1、二肖鷄/牛1/2、三肖鷄/龍/鼠1/3、六肖池2/6、展示2/5、替补馬0/1；展示20码中15、30及特码18共3/20。该结算对应原始v0，不回改为修订候选。\n- 341–346与两网页端点交叉一致不等于官方/监管认证；337–340及1067条本地混合记录仍未独立核验；347截图结果的日期未显示，不由348日期反推。原始页面：[初版347页面](observations/2026347-index.html) · [初版分析](observations/2026347-analysis.md) · [初版发布快照](observations/archive/2026347-revision0/README.md)。\n- [走势图](https://fffsw.github.io/zodiac-trend/) · [当前观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [发布前347状态核验](observations/2026347-prepublish-status-check.json) · [来源核验](observations/2026347-source-verification.json) · [12肖账本](observations/2026347-zodiac-ledger.csv) · [SHA清单](observations/2026347.sha256) · [验证器](observations/2026347-verify.py) · [前端smoke](observations/2026347-frontend-qc.js)。\n\n'''
    root.write_text(prefix+tail,encoding='utf-8')
    op=OBS/'README.md'
    base_commit=decision['archive_replay_context']['repository_base_commit']
    otail=subprocess.check_output(['git','show',f'{base_commit}:observations/README.md'],cwd=ROOT).decode('utf-8')
    otail=otail.lstrip().rstrip()+'\n'
    oprefix=f'''# 观察、结算与复盘档案\n\n## 349 v5.0人工候选（归档回放）\n\n- **六肖：**龍、牛、狗、鷄、馬、羊；Top龍；二牛＋狗；三牛＋鷄＋馬；展示龍、牛、狗、鷄、馬；羊为替补。coverage模式，显示21码、全集25码；共同A=牛。\n- [349完整分析](2026349-analysis.md) · [说明页](2026349-index.html) · [人工决定与12肖/PREV审计](2026349-manual-decisions.json) · [候选JSON](2026349-candidate.json) · [底表](2026349-all7-draws.csv) · [逐肖账本](2026349-zodiac-ledger.csv) · [49码路线](2026349-number-routes.csv) · [预注册](../pre-registration/2026349.json) · [349端点新鲜度](2026349-forward-period-check.json) · [来源记录](2026349-source-note.json) · [发布SHA](2026349.sha256)。\n- 用户明确选择archive_replay；仓库提交与来源抓取的时间戳按原时区记录，香港时间2026-12-15对应UTC日期2026-12-14。换算只澄清时区，不是独立可信时间戳或实时赛前登记证明；不倒签。走势图不加来源/日期横幅，证据边界在详细档案保留。\n\n## 348原候选的赛后结算（冻结原方案）\n\nTop龍1/1；二虎＋豬1/2未完整；三虎＋馬＋牛1/3未完整；六肖池2/6；展示五肖2/5；替补鷄0/1；展示21码中15、17共2/21。\n\n- [348结算说明](2026348-settlement.md) · [机器结算JSON](2026348-settlement.json) · [原348说明页](2026348-index.html) · [原候选JSON](2026348-candidate.json) · [原发布SHA](2026348.sha256) · [原发布冻结快照](archive/2026348-release-snapshot/README.md)。原始候选并非349 v5.0决定，不回写。\n- 348截图未显示期号/日期；端点日期来自两个非官方第三方记录，彼此一致不等于认证。原文快照和哈希保存在`archive/2026349-sources/`。\n\n'''
    oprefix=oprefix.rstrip()
    op.write_text(oprefix+'\n\n'+otail,encoding='utf-8')
    # Upsert the 349 section on every rebuild; never leave stale chronology wording in the README.
    pr=PRE/'README.md';prtext=pr.read_text(encoding='utf-8')
    start_marker='## 2026349 v5.0归档回放候选'
    end_marker='## 2026347：原始锁定与修订01'
    insert='''## 2026349 v5.0归档回放候选\n\n- [2026349人工预注册](2026349.json) · [分析全文](../observations/2026349-analysis.md) · [人工决定JSON](../observations/2026349-manual-decisions.json) · [候选结构JSON](../observations/2026349-candidate.json) · [348来源核验](../observations/archive/2026349-sources/2026348-source-verification.json) · [349前瞻状态检查](../observations/2026349-forward-period-check.json)。\n- 目标349，截点348；六肖龍、牛、狗、鷄、馬、羊；Top龍，二牛狗，三牛鷄馬，展示五肖，羊替补。分析执行v5.0，不摇号、不合成分数；旧348方案另行结算，不覆盖。\n- 用户明确选择archive_replay。香港时间2026-12-15对应UTC日期2026-12-14；此换算只说明时区，不是可信时间戳。self-MD5、SHA、Git提交和第三方端点空记录均不能证明实时赛前登记；不倒签。来源不是官方/监管认证。\n\n'''
    if start_marker in prtext:
        start=prtext.index(start_marker);end=prtext.index(end_marker,start)
        prtext=prtext[:start]+insert+prtext[end:]
    else:
        assert end_marker in prtext
        prtext=prtext.replace(end_marker,insert+end_marker,1)
    pr.write_text(prtext,encoding='utf-8')


def update_observations_index(candidate,check):
    p=OBS/'index.html';text=p.read_text(encoding='utf-8')
    start=text.index('<header>');main=text.index('<main>')
    newheader='''<header>\n<div class="tag">资料与复盘</div>\n<h1>逐期记录与核验</h1>\n<p>当前图表已录入2026348结果，展示349 v5.0人工条件候选；348结算、来源核验与逐肖账本另列于下。该资料按用户明确选择作归档回放；时区换算与时间边界见349分析报告。</p>\n<a class="back" href="../zodiac_trend.html">← 返回走势图</a>\n</header>\n'''
    text=text[:start]+newheader+text[main:]
    first_start=text.index('<section class="card">',text.index('<main>'))
    first_end=text.index('</section>',first_start)+len('</section>')
    first_section=text[first_start:first_end]
    if '349人工候选' in first_section:
        second_start=text.index('<section class="card">',first_end)
        second_end=text.index('</section>',second_start)+len('</section>')
        if '348已发布候选结算' in text[second_start:second_end]: first_end=second_end
    newcard=f'''<section class="card">\n<h2>349人工候选（v5.0；非官方条件展示）</h2>\n<p><strong>候选：</strong>六肖龍、牛、狗、鷄、馬、羊；top龍；二牛＋狗；三牛＋鷄＋馬；展示龍、牛、狗、鷄、馬，羊为未展示替补。Top与A–D分离，为coverage结构；二、三肖共用A=牛。</p>\n<p><strong>展示21码：</strong><code>{code_str(candidate['selection']['display_codes_sorted'])}</code>；<strong>Universe 25码：</strong><code>{code_str(candidate['selection']['universe_codes_sorted'])}</code>。</p>\n<p><strong>分析边界：</strong>数据截点348。此条按用户明确选择作archive_replay，不倒签为经认证的实时赛前登记。完整来源、十二肖裁决、PREV复核和精确结构概率见报告；无自动摇号或合成分数。</p>\n<ul><li><a href="2026349-index.html">349说明页</a> · <a href="2026349-analysis.md">完整分析</a> · <a href="2026349-manual-decisions.json">人工决定</a> · <a href="../pre-registration/2026349.json">预注册</a> · <a href="2026349-candidate.json">候选JSON</a></li><li><a href="2026349-metrics.json">多窗账本</a> · <a href="2026349-number-routes.csv">号码路线</a> · <a href="2026349-forward-period-check.json">349状态核验</a> · <a href="2026349.sha256">SHA-256</a></li></ul>\n</section>\n<section class="card">\n<h2>348已发布候选结算（原候选不回写）</h2>\n<p>结果为43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴。原发布Top龍1/1；二虎＋豬1/2、三虎＋馬＋牛1/3均未完整；六肖池2/6、展示五肖2/5、未展示鷄0/1；21码命中15、17共2/21。</p>\n<p>截图不显示期号/日期；通过项目序列及两个第三方端点映射为348，端点日期为2026-12-14，不等于官方认证。</p>\n<ul><li><a href="2026348-settlement.md">348结算说明</a> · <a href="2026348-settlement.json">机器结算</a> · <a href="archive/2026348-release-snapshot/README.md">348原发布冻结快照</a></li><li><a href="2026348-index.html">348原候选页</a> · <a href="2026348-candidate.json">原候选JSON</a> · <a href="2026348.sha256">原SHA</a></li></ul>\n</section>'''
    text=text[:first_start]+newcard+text[first_end:]
    p.write_text(text,encoding='utf-8')



def write_release_manifest():
    explicit=[
      'README.md','observations/README.md','observations/index.html','pre-registration/README.md','zodiac_trend.html',
      'observations/2026348-settlement.json','observations/2026348-settlement.md',
      'observations/2026349-all7-draws.csv','observations/2026349-analysis.md','observations/2026349-build.py',
      'observations/2026349-candidate.json','observations/2026349-forward-period-check.json',
      'observations/2026349-frontend-qc.js','observations/2026349-frontend-qc.json','observations/2026349-index.html',
      'observations/2026349-manual-decisions.json','observations/2026349-metrics.json','observations/2026349-number-routes.csv',
      'observations/2026349-release-build.py','observations/2026349-source-note.json','observations/2026349-user-input-audit.csv',
      'observations/2026349-zodiac-ledger.csv','observations/2026349-verify.py','observations/2026349-verify-report.json',
      'observations/archive/2026348-release-snapshot/2026348-original.sha256',
      'observations/archive/2026348-release-snapshot/README.md',
      'observations/archive/2026348-release-snapshot/snapshot-index.json',
      'pre-registration/2026349.json']
    paths={x for x in explicit if (ROOT/x).is_file()}
    for folder in [OBS/'archive/2026348-release-snapshot',OBS/'archive/2026349-sources']:
        paths.update(p.relative_to(ROOT).as_posix() for p in folder.rglob('*') if p.is_file())
    online=OBS/'2026349-online-verification.json'
    if online.is_file():paths.add(online.relative_to(ROOT).as_posix())
    missing=[x for x in explicit if not (ROOT/x).is_file()]
    assert not missing,('cannot write release manifest; required files missing',missing)
    lines=[f"{sha_file(ROOT/rel)}  {rel}" for rel in sorted(paths)]
    p=OBS/'2026349.sha256';p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return {'path':'observations/2026349.sha256','entries':len(lines),'sha256':sha_file(p)}


def run_local_quality():
    node=subprocess.run(['node',str(OBS/'2026349-frontend-qc.js')],cwd=ROOT,text=True,capture_output=True,check=True)
    qc=json.loads(node.stdout);assert qc['status']=='FRONTEND_RUNTIME_SMOKE_PASS'
    writej(OBS/'2026349-frontend-qc.json',qc)
    verify=subprocess.run(['python3',str(OBS/'2026349-verify.py'),'--write-report'],cwd=ROOT,text=True,capture_output=True,check=True)
    offline=json.loads(verify.stdout);assert offline['status']=='PASS_2026349_INDEPENDENT_ARCHIVE_REPLAY_VALIDATION'
    manifest=write_release_manifest()
    final=subprocess.run(['python3',str(OBS/'2026349-verify.py')],cwd=ROOT,text=True,capture_output=True,check=True)
    final_report=json.loads(final.stdout);assert final_report['sha_manifest']['status']=='PASS'
    return {'frontend_qc':qc['status'],'offline_verification':offline['status'],
      'sha_manifest':manifest,'manifest_validation':final_report['sha_manifest']}

def build(rebuild=False):
    if (PRE/'2026349.json').exists() and not rebuild:
        raise RuntimeError('2026349 preregistration already exists; use --rebuild only for an explicitly authorized archive-replay refresh before publication.')
    source_meta,api_rec=verify_348_sources_strict()
    # Freshness check must immediately precede lock; if either source now shows 349, abort.
    check=capture_349_freshness()
    metrics=readj(OBS/'2026349-metrics.json');candidate=readj(OBS/'2026349-candidate.json')
    source_note=readj(OBS/'2026349-source-note.json')
    decision,candidate=enrich_decision(metrics,candidate,source_meta,check)
    # Re-read after enrichment to make the preregistration commit the final frozen candidate.
    decision=readj(OBS/'2026349-manual-decisions.json');candidate=readj(OBS/'2026349-candidate.json')
    write_user_audit(source_meta)
    enrich_settlement(source_meta)
    source_note['user_screenshot_path']='conversation_attachment:image-8.png'
    source_note['screenshot_file_embedded_in_repository']=False
    source_note['previous_period_347_screenshot']={
      'path':'conversation_attachment:image-7.png','sha256':SCREENSHOT_347_SHA256,
      'issue_2026347_visible':True,'draw_date_visible':False,'independent_crosscheck':False,
      'file_embedded_in_repository':False,
      'transcribed_result':{'main_six':[{'number':46,'zodiac':'鷄','wave_as_seen':'紅'},
        {'number':15,'zodiac':'龍','wave_as_seen':'藍'},{'number':49,'zodiac':'馬','wave_as_seen':'綠'},
        {'number':4,'zodiac':'兔','wave_as_seen':'藍'},{'number':41,'zodiac':'虎','wave_as_seen':'藍'},
        {'number':32,'zodiac':'豬','wave_as_seen':'綠'}],
        'special':{'number':2,'zodiac':'蛇','wave_as_seen':'紅'}}}
    source_note['archive_replay_context']=decision['archive_replay_context']
    source_note['crosscheck_record_path']='observations/archive/2026349-sources/2026348-source-verification.json'
    source_note['freshness_check_path']='observations/2026349-forward-period-check.json'
    source_note['source_certification_status']='third-party cross-check only; not official/regulatory certification'
    writej(OBS/'2026349-source-note.json',source_note)
    pre=create_prereg(candidate,metrics,decision,source_meta,check)
    render_analysis(metrics,candidate,decision,source_meta,check,pre)
    render_index(candidate,candidate['probability_audit'],check)
    update_chart(candidate)
    rewrite_readmes(candidate,decision,check)
    update_observations_index(candidate,check)
    qa=run_local_quality()
    print(json.dumps({'status':'349_ARCHIVE_REPLAY_BUILD_PASS','created_hk':pre['created'],
      'freshness_status':check['status'],'pre_registration_md5':pre['self_md5'],
      'input_sha256':candidate['input_commitment']['sha256'],'selection':candidate['selection'],
      'quality':qa,
      'files':['observations/2026349-analysis.md','observations/2026349-index.html','observations/2026349-manual-decisions.json','pre-registration/2026349.json','zodiac_trend.html','observations/2026349.sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--rebuild',action='store_true',help='refresh an existing unpublished 2026349 archive-replay bundle after rechecking 349 endpoints')
    args=parser.parse_args();build(rebuild=args.rebuild)
