#!/usr/bin/env python3
"""Render the 2026362 release: append 2026361 to the chart, write the 361
settlement / K=7 aftermath update / multi-dim market audit retest (incl. folk
partitions) / rev7 correction / 362 candidate docs, and patch index pages.

Inputs:
  observations/2026362-candidate.json         next-candidate record (target 2026362)
  observations/2026362-analysis-audit.json    states/ranking at 362, track record (47
                                              lists), failure audit, layout baselines,
                                              k4/k7 aftermath, multi-dim market audit
  observations/2026361-settlement.json        2026361 settlement
  observations/2026361-strategy-correction.json  rev7 (five_absent gap split)

Outputs:
  observations/2026361-settlement.md          361复盘 + K=7走势更新 + 多维审计复测（folk分区） + 修订7 + 362条件候选
  zodiac_trend.html                           patched (2026361 row + 2026361 decision key)
  observations/2026362-index.html
  observations/index.html, observations/README.md, README.md,
  pre-registration/README.md                  patched (current sections)
  observations/archive/2026362-release/README.md
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OBS = ROOT / 'observations'
CHART = ROOT / 'zodiac_trend.html'

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZI = {z: i for i, z in enumerate(Z)}
# (no static number->zodiac CODE map here: era maps are data-driven in the audit; see exc note below)

def rd(name):
    return json.loads((OBS / name).read_text(encoding='utf-8'))

def dumpj(name, obj):
    p = OBS / name
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'wrote {p.relative_to(ROOT)}')

def codes(cs):
    return ' '.join(f'{n:02d}' for n in cs)

def _norm(gs):
    return {
        'top_zodiac': gs['top_zodiac'],
        'A': gs['A_zodiac'], 'B': gs['B_zodiac'], 'C': gs['C_zodiac'], 'D': gs['D_zodiac'],
        'pair_zodiacs': gs['pair_zodiacs'], 'triple_zodiacs': gs['triple_zodiacs'],
        'display_zodiacs': gs['display_zodiacs'],
        'reserve_zodiac': gs['reserve_zodiacs'][0], 'reserve_zodiacs': gs['reserve_zodiacs'],
        'pool_zodiacs': gs['display_zodiacs'] + gs['reserve_zodiacs'],
        'display_codes_sorted': gs['display_codes_sorted'],
        'pool_codes_sorted': gs['universe_codes_sorted'],
    }

sel = _norm(rd('2026362-candidate.json')['selection'])
s = rd('2026361-settlement.json')
audit = rd('2026362-analysis-audit.json')
corr = rd('2026361-strategy-correction.json')

tr = audit['track_record_published_lists']
ct = audit['class_table_era_corrected']
fivep = audit['five_code_pooled']
wlk = audit['walk_forward']
stt = audit['state_after_2026361']
rng = audit['ranking_at_2026362']
lay = audit['layout_baselines']
exc = audit['expected_identities_hit_2026361']
fa = audit['failure_audit_multi_period']
k4 = audit['k4_aftermath_analysis']
k7 = audit['k7_aftermath_analysis']
mdim = audit['multi_dim_market_audit']
rp = audit['rule_replays_by_prevK']

# =============================================================== chart patch
def rep(tag, old, new):
    global html
    n = html.count(old)
    assert n == 1, f'{tag}: expected 1 match of {old[:80]!r}, got {n}'
    html = html.replace(old, new, 1)
    print(f'patched {tag}')

html = CHART.read_text(encoding='utf-8')
if '[2026361,' not in html:
    old_row = '[2026360,"12/26",[7,13,27,14,18,11],[0,6,4,5,1,8],17,2]'
    new_row = (old_row +
               ',[2026361,"12/27",[5,31,24,6,17,12],[2,0,7,1,2,7],30,1]')
    rep('chart row', old_row, new_row)
    rep('chart header',
        '新澳门 2026096–2026360 · 265期数据',
        '新澳门 2026096–2026361 · 266期数据')
    rep('chart banner',
        '人工方案展示 · 361条件候选（依据360）·六肖含替补·无摇号',
        '人工方案展示 · 362条件候选（依据361）·六肖含替补·无摇号')
    old_dec = ('"2026360":{"U":[6,8,0,1,5,7],"top":6,"A":8,"B":0,"C":1,"D":5,'
               '"pair":[6,8],"triple":[6,0,1],"top_overlap_mode":"coverage"}};')
    new_dec = ('"2026360":{"U":[6,8,0,1,5,7],"top":6,"A":8,"B":0,"C":1,"D":5,'
               '"pair":[6,8],"triple":[6,0,1],"top_overlap_mode":"coverage"},\n'
               '  "2026361":{"U":[6,0,1,2,7,4],"top":6,"A":0,"B":1,"C":2,"D":7,'
               '"pair":[6,0],"triple":[6,1,2],"top_overlap_mode":"coverage"}};')
    rep('site decision 2026361', old_dec, new_dec)
    old_c = ('// 2026360键：361条件候选（2026-12-27），修订6（统一档位排序保留；档内首键把刚回归者按回归间隔拆为s1ret1/s1ret2p；'
             'K4页面填充分支维持退役；pair=Top+A、triple=Top+B+C 布局不变）。'
             'Top馬，A猴，B鼠，C牛，D蛇，羊替补；二肖馬＋猴，三肖馬＋鼠＋牛；'
             '依据见observations/2026360-settlement.md（360复盘、K=7走势、多维市面审计含folk分区实测、修订6与361分析同文）。'
             '360结果由用户截图转录、第三方年度接口相符，非官方认证。')
    new_c = (old_c + '\n'
             '// 2026361键：362条件候选（2026-12-28），修订7（统一档位排序保留；档内首键对五码肖缺席者按缺席长拆分，gap≥3者降入并列档；'
             'K4页面填充分支维持退役；pair=Top+A、triple=Top+B+C 布局不变）。'
             'Top馬，A鼠，B牛，C虎，D羊，龍替补；二肖馬＋鼠，三肖馬＋牛＋虎；'
             '依据见observations/2026361-settlement.md（361复盘、K=7走势更新、多维市面审计复测含folk分区、修订7与362分析同文）。'
             '361结果由用户截图转录、第三方年度接口相符，非官方认证。')
    rep('decision ledger comment', old_c, new_c)
    rep('userProvidedManual',
        '|| r[0]===2026360;',
        '|| r[0]===2026360 || r[0]===2026361;')
    rep('rowDateShown',
        "|| r[0]===2026360) ? '手工未核验'",
        "|| r[0]===2026360 || r[0]===2026361) ? '手工未核验'")
    print('chart patched: 266 rows')
else:
    print('chart already patched (266 rows)')

CHART.write_text(html, encoding='utf-8')
print('wrote zodiac_trend.html (266 rows)')

# ================================================================== tables
tiers = {}
for z, sv in stt.items():
    tiers.setdefault(sv['tier'], []).append(z)

def slot(z):
    s_ = stt[z]
    t = s_['tier']
    if t == 0:
        return 'T1 五码肖'
    if t == 1:
        return f'T2 连≥2·单球（连{s_["streak"]}期）'
    if t == 2:
        return 'T3 并列档'
    if t == 3:
        return f'T4 缺席{s_["gap"]}期'
    return 'T5 缺席≥4期'

rows_slot = ''.join(
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026361"]}</td>'
    f'<td>{"中" if stt[z]["in_2026361"] else "未中"}</td></tr>'
    for z in sel['pool_zodiacs'])

rows_tier = ''.join(
    f'<tr><td>{z}</td><td>{stt[z]["tier_name"]}</td>'
    f'<td>{stt[z]["class"]}</td><td>{stt[z]["subklass"]}</td><td>{stt[z]["class_rate"]*100:.2f}%</td>'
    f'<td>{stt[z]["code_count_2026"]}码</td>'
    f'<td>{"上期开出" if stt[z]["streak"] else "上期缺席"}</td>'
    f'<td>{"连"+str(stt[z]["streak"])+"期" if stt[z]["streak"] else "距上"+str(stt[z]["gap"])+"期"}</td>'
    f'<td>{stt[z]["balls_in_2026361"]}球</td><td>{stt[z]["freq10"]}</td></tr>'
    for z in [x['zodiac'] for x in rng])

rows_rank = ''.join(
    f'<tr><td>{x["rank"]}</td><td>{x["zodiac"]}</td><td>{x["tier"]}</td>'
    f'<td>{x["tier_name"]}</td><td>{x["class"]}</td><td>{x["subklass3"]}</td>'
    f'<td>{x["subklass3_rate"]*100:.2f}%</td><td>{x["class_rate"]*100:.2f}%</td>'
    f'<td>{x["streak"]}</td><td>{x["absence_len"]}</td><td>{x["balls_in_2026361"]}</td>'
    f'<td>{x["freq10"]}</td><td>{x["code_count_2026"]}码</td></tr>'
    for x in rng)

rows_blk = ''.join(
    f'<tr><td>{b["from"]}–{b["to"]}</td><td>{b["n"]}</td><td>{b["published_display_hits_mean"]:.3f}</td>'
    f'<td>{b["uniform_null_mean"]:.3f}</td></tr>'
    for b in tr['blocks'])

rows_stat = ''.join(
    f'<tr><td>{k}</td><td>{v["hits"]} / {v["present"]}</td><td>{v["rate"]*100:.1f}%</td></tr>'
    for k, v in fa['tier_slots_of_published_columns'].items())

rows_fin = ''.join(
    f'<tr><td>{k}</td><td>{v["hits"]} / {v["present"]}</td><td>{v["rate"]*100:.2f}%</td></tr>'
    for k, v in fa['finer_class_splits'].items())

# per-column slot audit for 361: selection-time slot = tier at the 360 cutoff (361 candidate tier table);
# outcome = identity in the 361 draw
_c361 = rd('2026361-candidate.json')
_tt361 = _c361['tier_table_after_2026360']
_out361 = set(s['distinct_identities'])

def _slot361(z):
    _tt = _tt361[z]
    if _tt['tier'] == 0:
        return 'T1 五码肖'
    if _tt['tier'] == 1:
        return f'T2 连≥2·单球（连{_tt["streak"]}期）'
    if _tt['tier'] == 2:
        return 'T3 并列档'
    if _tt['tier'] == 3:
        return f'T4 缺席{_tt["absence_len"]}期'
    return 'T5 缺席≥4期'

rows_col = ''.join(
    f'<tr><td>{z}</td><td>{_slot361(z)}</td><td>{_tt361[z]["balls_in_2026360"]}</td>'
    f'<td>{"中" if z in _out361 else "未中"}</td></tr>'
    for z in _c361['selection']['display_zodiacs'] + _c361['selection']['reserve_zodiacs'])

rows_excl = ''.join(
    f'<tr><td>{z}</td><td>{_slot361(z)}</td><td>{_tt361[z]["balls_in_2026360"]}</td>'
    f'<td>{"中" if z in _out361 else "未中"}</td></tr>'
    for z in ['虎', '兔', '龍', '鷄', '狗', '豬'])

def _cls_rows(src, ke, kl):
    return ''.join(
        f'<tr><td>{k}</td><td>{v["hits"]}/{v["trials"]} ({v["rate"]*100:.1f}%)</td>'
        f'<td>{src[ke].get(k, {}).get("rate", 0)*100:.1f}%</td>'
        f'<td>{src[kl].get(k, {}).get("rate", 0)*100:.1f}%</td></tr>'
        for k, v in src[ke.replace('_early_half', '')].items())

k7_cls_rows = _cls_rows(k7, 'class_rates_after_K7_early_half', 'class_rates_after_K7_late_half')
k4_cls_rows = _cls_rows(k4, 'class_rates_after_K4_early_half', 'class_rates_after_K4_late_half')

# changes vs prior candidate (360)
d359 = _norm(json.loads((OBS / '2026361-candidate.json').read_text(encoding='utf-8'))['selection'])
kept = [z for z in sel['pool_zodiacs'] if z in d359['pool_zodiacs']]
dropped = [z for z in d359['pool_zodiacs'] if z not in sel['pool_zodiacs']]
added = [z for z in sel['pool_zodiacs'] if z not in d359['pool_zodiacs']]

# expected identity hits (uniform 7/49, exact by code count; taken from audit exc.
# Do NOT recompute from a static number->zodiac map: the era-6 (2026) map differs).
exp_disp = exc['display_uniform_7_of_49_by_code_count']
exp_pool = exc['pool_uniform_7_of_49_by_code_count']

# 359 settlement facts
setl = s['settlement']

# K7 analysis numbers (for prose)
k7_events = k7['events']
k7_share = k7['share_of_history']
k7_h1 = k7['next_draw_h1']
k7_base = k7['baseline_h1_all_draws']
k7_p7 = k7['P_next_is_K7_after_K7']
k7_p7_all = k7['P_next_is_K7_overall']
k7_pres = k7['presence_after_K7']
k7_rule = k7['rule_replays_after_K7']

# K4 analysis numbers (for prose)
k4_events = k4['events']
k4_h1 = k4['next_draw_h1']
k4_p4 = k4['P_next_is_K4_after_K4']
k4_p4_all = k4['P_next_is_K4_overall']
k4_p7after = k4['P_next_is_K7_after']
k4_pres = k4['presence_after_K4']
k4_rule = k4['rule_replays_after_K4']

# market-audit rows
def _brows(tbl, keys, labels=None):
    out = []
    for k in keys:
        v = tbl.get(k)
        if not v:
            continue
        out.append(f'<tr><td>{(labels or {}).get(k, k)}</td><td>{v["hits"]} / {v["trials"]}</td><td>{v["rate"]*100:.2f}%</td></tr>')
    return ''.join(out)

rows_gap = _brows(mdim['gap_continuous_nonfive'], ['present', '1', '2', '3', '4', '5', '6', '7', '8'])
rows_balls = _brows(mdim['balls_prev_nonfive_present'], ['balls1', 'balls2', 'balls3'],
                    {'balls1': '1球', 'balls2': '2球', 'balls3': '3球'})
rows_streak = _brows(mdim['streak_continuous_nonfive'], ['streak1', 'streak2', 'streak3', 'streak4', 'streak5', 'streak6'])
rows_retgap = _brows(mdim['retgap_streak1_nonfive'], ['retgap1', 'retgap2', 'retgap3', 'retgap4'])
rows_f10 = _brows(mdim['freq10_nonfive'], ['0', '1', '2', '3', '4', '5', '6'])
rows_f30 = _brows(mdim['freq30_nonfive'], ['0-4', '5-6', '7-8', '9-10', '11+'])
rows_f20 = _brows(mdim['freq20_nonfive'], [str(i) for i in range(0, 11)])
rows_folk = ''.join(f'<tr><td>{pn}·{gn}</td><td>{gv["hits"]} / {gv["trials"]}</td><td>{gv["rate"]*100:.2f}%</td></tr>'
                    for pn, pv in mdim['folk_partitions'].items() for gn, gv in pv['groups'].items())
folk_md_rows = '\n'.join(f'| {pn}·{gn} | {gv["hits"]} / {gv["trials"]} | {gv["rate"]*100:.2f}% |'
                         for pn, pv in mdim['folk_partitions'].items() for gn, gv in pv['groups'].items())
rows_within = _brows(mdim['within_streak2p_single'], ['streak2', 'streak3', 'freq10_2', 'freq10_3', 'freq10_4', 'freq10_5', 'freq10_6'])
rows_fabs = _brows(mdim['fiveabsent_gap'], ['fgap1', 'fgap2', 'fgap3', 'fgap4'],
                   {'fgap1': '缺席1期', 'fgap2': '缺席2期', 'fgap3': '缺席3期', 'fgap4': '缺席≥4期'})
rows_f5b = _brows(mdim['fivepresent_balls'], ['f5b1', 'f5b2'], {'f5b1': '上期1球', 'f5b2': '上期≥2球'})
rows_msplit = _brows(mdim['split_multi_balls'], ['mballs2', 'mballs3'], {'mballs2': '上期2球', 'mballs3': '上期≥3球'})
rows_g1pre = _brows(mdim['split_gap1_prevrun'], ['run1', 'run2', 'run3'], {'run1': '前段连1期', 'run2': '前段连2期', 'run3': '前段连≥3期'})
rows_s1retb = _brows(mdim['split_s1ret_balls'], ['s1ret1_b1', 's1ret1_b2', 's1ret2p_b1', 's1ret2p_b2'],
                     {'s1ret1_b1': 's1ret1·1球', 's1ret1_b2': 's1ret1·2球', 's1ret2p_b1': 's1ret2p·1球', 's1ret2p_b2': 's1ret2p·2球'})
rows_pet = _brows(mdim['pet_vs_wild_nonfive_next'], ['家禽', '野兽'])
rows_wux = _brows(mdim['wuxing_nonfive_next'], ['金', '木', '水', '火', '土'])
chong = mdim['chong_clash_pairs']
struct = mdim['previous_draw_number_structure']
petp = mdim['pet_count_persistence']

d_records = fa['d_slot_revision2']['record']
d_misses = sum(1 for r in d_records if not r['D_in_next'])
dist_txt = '、'.join(f'{k}命中:{v}期' for k, v in sorted(tr['distribution_display_hits'].items()))

# layout baselines labels for 360
lay0, lay1 = lay[0], lay[1]

# rule replays by previous-K (for prose)
rp_all = rp['all']
rp_k4 = rp['after_K4']
rp_k7 = rp['after_K7']

# ============================================================ settlement md
md = f"""# 2026361复盘与 多维走势审计复测（folk分区） · 2026362条件候选（修订7）

## 1. 2026361开奖

`05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛`（期号 2026361、时间 2026-12-27 21:32:32）

- 顺序即网站列顺序；`+` 后为特码。七个号码只有 4 个不同生肖（虎、鼠、羊、牛）→ **K=4**，是继 359、360 两期 K=7 之后的高度集中期；特码 30牛 为本期第 4 个身份。
- 与360已开身份（鼠、馬、龍、蛇、牛、猴、虎）重复 虎、鼠、牛 3 个；新面孔 羊 1 个。虎、羊、牛各开 2 球，鼠 1 球。
- 来源与边界：号码+生肖转录自用户 2026-12-28 的截图（图上只有号码与生肖，没有期号与开奖时间）；期号与时间来自第三方年度历史接口，号码与生肖与截图一致，与仓库历史文件同源。**非官方或监管认证。**

## 2. 361候选逐项结算（机器档 `2026361-settlement.json`；修订6 首期）

| 栏位 | 候选 | 身份命中 | 球命中 |
|---|---|---|---|
| Top 单肖 | {setl["top_zodiac"]} | {f"<b>{setl['pair_identity_hit_count']}/2</b>" if False else ("1/1" if setl["top_hit"] else "0/1")} | {setl["top_number_hits"] or "—"} |
| 二肖（pair=Top+A） | {'＋'.join(setl["pair_zodiacs"])} | {setl["pair_identity_hit_count"]}/2 | {setl["pair_ball_hits"]} |
| 三肖（triple=Top+B+C） | {'＋'.join(setl["triple_zodiacs"])} | {setl["triple_identity_hit_count"]}/3 | {setl["triple_ball_hits"]} |
| 展示五肖 | {'、'.join(setl["display_zodiacs"])} | **{setl["display_identity_hit_count"]}/5** | {setl["display_number_hit_count"]}/{setl["display_code_count"]}（均匀期望 {setl["display_number_hit_expectation_uniform"]:.2f}） |
| 六肖池（五肖＋替补） | {'、'.join(setl["pool_zodiacs"])} | **{setl["pool_identity_hit_count"]}/6** | {setl["pool_number_hit_count"]}/{setl["pool_code_count"]}（均匀期望 {setl["pool_number_hit_expectation_uniform"]:.2f}） |
| 替补 | {setl["reserve_zodiacs"][0]} | {"命中" if setl["reserve_identity_hits"] else "未中"} | {setl["reserve_number_hits"] or "—"} |

**结果：Top 未中，展示 2/5、六肖池 3/6；没有任何一栏完整（Top空、二肖0/2、三肖2/3）。** 命中的是 B 位鼠、C 位牛（与 Top 的三肖因此 2/3）、替补羊；A 位猴、D 位蛇与 Top 馬全部缺席，池外开出 虎（2 球）。均匀基线（7/49、按码数精确）下展示命中身份数期望 {exp_disp:.4f}、池 {exp_pool:.4f}，实际展示 2 低、池 3 高；但本期 K=4，按 K/12 粗略近似展示期望只有 1.6667，身份期望本质上取决于本期 K 的实现值，而不是选肖规则的优劣。另注意：361 是连续两期 K=7 之后的 K=4，大轮换后又急剧收敛，与任何"走势延续"的直觉都相反。

## 3. 361为什么中这2个（槽位归因）

361 是修订6（retgap 拆分）的首期，槽位逐个对账（选时槽位为 360 截点状态）：

**进池的 6 个身份（中了 3 个）：**

| 身份 | 选时槽位 | 360球数 | 361 |
|---|---|---|---|
{rows_col}

**未进池的 6 个身份（开了 1 个）：**

| 身份 | 选时槽位 | 360球数 | 361 |
|---|---|---|---|
{rows_excl}

要点：

1. **Top 馬落空（二三肖连带全空）**：馬在 360 截点为五码缺席 1 期，361 继续缺席（现已缺席 2 期）；Top 是整个布局的共因，Top 不开则二肖、三肖同空，本期三栏全灭中 Top 一栏独占其二。五码缺席者按缺席长拆分后，gap1 的历史次期率 .6017 是细分表最高一档（§5.1），但单期落空只是抽样结果——这正是修订7 要拆分该档、同时不把它说成预测优势的原因。
2. **A 位猴与 D 位蛇双双落空**：猴（360 截点连开 3 期）在 360、361 连续两期缺席；蛇（刚回归者，修订6 拆分后列 D）在两期大轮换中亦未再现，D 槽 354–359 的六连未中被 360 终结后，361 又错过一次（见 §6）。两期都是选时理由最充分的槽位落空，属单期波动，不据此翻转档位结构。
3. **替补羊命中、池外开出虎（2 球）**：羊（刚回归间隔 1 期，替补位）开出 2 球；虎在 360 截点属并列档靠后（未进池），361 开出 2 球，是本期唯一完全落在池外的身份。K=4 的高度集中使"赢家通吃"——开出的 4 个身份里 3 个在池内（含替补），但展示只中 2 个。
4. **K=4 紧随两期 K=7**：361 的身份集合是上期 7 个身份的 3 个重复 + 羊 1 个新面孔；对手盘的"延续/轮换"叙事在三期之间（K7→K7→K4）没有任何可用的一致性。更重要的是，362 的截点状态因此是 **K=4 之后**的状态，§4.3/§6 显示该状态下所有排序都压在均匀基线——362 名单照此统一排序给出，并如实披露该状态无排序优势。

事后反事实（仅作归因透明，不作规则证据）：361 若按修订7 在 361 截点的排序（即本版给 362 的顺序），展示将为 馬、鼠、牛、虎、羊，361 当期会中其中 4 个身份（鼠、牛、虎、羊，仅馬落空），卡在 Top 一栏上；替补龍未中，池中 4/6。这是修订7 与修订6 在 361 截点实际给出同一名单、且该名单对 361 有 4/5 展示命中的后视结果——列出仅为说明截点状态变化如何改变名单，不证明任何规则（两个截点名单相同纯属馬 gap1 的状态巧合，见 §7）。

## 4. 历史走势：七个生肖全不同（K=7）之后（含两期 K=7 之后的 K=4 更新）

口径：仓库 2412 行（2020130–2026361）中可判定的相邻期对；K=上期不同身份数。K=7 事件 **{k7_events} 次，占历史 {k7_share*100:.2f}%**（回放样本 {k7_h1['n']}，含最新 360→361 这期由 K=7 落到 K=4）。本节与前两期的 K=4 分析同口径对照。

### 4.1 下一期整体分布

| 指标 | K=7 之后 | 全体基线 |
|---|---|---|
| 样本 | {k7_h1['n']} | {k7_base['n']} |
| 下期 K 均值 | {k7_h1['next_K_mean']:.4f} | {k7_base['next_K_mean']:.4f} |
| 与上期已开集合重叠均值 | {k7_h1['overlap_with_prev_set_mean']:.4f} | {k7_base['overlap_with_prev_set_mean']:.4f} |
| 新面孔均值 | {k7_h1['new_faces_mean']:.4f} | {k7_base['new_faces_mean']:.4f} |
| 下期仍为 K=7 的比例 | **{k7_p7*100:.2f}%** | {k7_p7_all*100:.2f}% |
| 上期已开身份·次期再现 | {k7_pres['drawn_identities_next']['rate']*100:.2f}% | {k7_pres['baseline_drawn_next']['rate']*100:.2f}% |
| 上期缺席身份·次期开出 | {k7_pres['absent_identities_next']['rate']*100:.2f}% | {k7_pres['baseline_absent_next']['rate']*100:.2f}% |

- **机械项警告**：上期有 7 个身份可供重叠，所以重叠均值 {k7_h1['overlap_with_prev_set_mean']:.2f}（基线 {k7_base['overlap_with_prev_set_mean']:.2f}）与新面孔 {k7_h1['new_faces_mean']:.2f}（基线 {k7_base['new_faces_mean']:.2f}）大多是一碰即中的算术结果，不是"K7 后更热"的直接证据；身份层面的再现率 {k7_pres['drawn_identities_next']['rate']*100:.2f}% vs 缺席者进入率 {k7_pres['absent_identities_next']['rate']*100:.2f}% 才是可比口径，两者只差约 2.5 个百分点。
- 非机械观察：**K=7 本身略更易连续出现（{k7_p7*100:.2f}% vs 基线 {k7_p7_all*100:.2f}%）**，且下期 K 均值 {k7_h1['next_K_mean']:.4f} 高于全体 {k7_base['next_K_mean']:.4f}。但最新两期恰好演示了它的边界：359→360 是 K7 连发（第二期），360→361 则落到 K=4——连发率 18.48% 意味着约五次里有四次不会连发，361 是那次不连发。与上期 K=4 的"自身再现 10.42% vs 基线 5.98%"同向，属同一类弱持续性样本内观察，未经多重比较校正，不作预测承诺。
- 最近一次 K=4 现在就是 361 本身：K=4 之后下期为 K=7 的比例 {k4_p7after*100:.2f}%（145 次 K4 事件的分布，见机器档），与基线约 13.7% 无可辨差异；"K4 后跳到 K7"在历史上并不罕见，恰如 358（K4）之后 359 是 K7。

### 4.2 K=7 之后的档位命中率（全体 / 前半 / 后半）

| 档位类 | K7后全体 | 前半 | 后半 |
|---|---|---|---|
{k7_cls_rows}

读法：档位排序在 K7 之后**保持**——五码在场 {k7['class_rates_after_K7']['five_present']['rate']*100:.1f}% 居首、连≥2·单球 {k7['class_rates_after_K7']['4present_streak2p_single']['rate']*100:.1f}% 次之、缺席≥4期 {k7['class_rates_after_K7']['4absent_gap4p']['rate']*100:.1f}% 垫底，与全体排序一致，两个半程方向相同。这与 K=4 之后"前后半符号翻转"的图景恰好相反。需要强调：K7 之后的样本内保持是"在 K7 状态下估计的类率"，本期截点却是 K4 状态（361 落 K=4），该保持不自动迁移到 362（见 §8 的状态披露）。

### 4.3 K=7 之后跑档位规则（回放，与 §6 同口径）

| 口径 | 规则命中均值 | 均匀基线 | 差 |
|---|---|---|---|
| 全体之后（K=7，{k7_rule['rev7']['all']['n']} 期对，修订7） | {k7_rule['rev7']['all']['mean']:.4f} | {k7_rule['rev7']['all']['null']:.4f} | {k7_rule['rev7']['all']['diff']:+.4f} |
| K=7 后前半（修订7） | {k7_rule['rev7']['early']['mean']:.4f} | {k7_rule['rev7']['early']['null']:.4f} | {k7_rule['rev7']['early']['diff']:+.4f} |
| K=7 后后半（修订7） | {k7_rule['rev7']['late']['mean']:.4f} | {k7_rule['rev7']['late']['null']:.4f} | {k7_rule['rev7']['late']['diff']:+.4f} |
| K=7 后全体（修订6，对照） | {k7_rule['rev6']['all']['mean']:.4f} | {k7_rule['rev6']['all']['null']:.4f} | {k7_rule['rev6']['all']['diff']:+.4f} |
| K=7 后全体（修订5，对照） | {k7_rule['rev5']['all']['mean']:.4f} | {k7_rule['rev5']['all']['null']:.4f} | {k7_rule['rev5']['all']['diff']:+.4f} |
| K=7 后全体（修订3 页面顺序，对照） | {k7_rule['rev3page']['all']['mean']:.4f} | {k7_rule['rev3page']['all']['null']:.4f} | {k7_rule['rev3page']['all']['diff']:+.4f} |
| K=7 后全体（修订4 页面填充，对照） | {k7_rule['pagefill']['all']['mean']:.4f} | {k7_rule['pagefill']['all']['null']:.4f} | {k7_rule['pagefill']['all']['diff']:+.4f} |

**结论：K=7 状态下档位排序的样本内增益保留**（修订7 +{k7_rule['rev7']['all']['diff']:.4f}，前后半 +{k7_rule['rev7']['early']['diff']:.4f} / +{k7_rule['rev7']['late']['diff']:.4f}，同正号；修订7 与修订6 在 K7 后差仅 {k7_rule['rev7']['all']['mean']-k7_rule['rev6']['all']['mean']:+.4f}）。注意这是同历史内样本回放（档位率由同一段历史估计），不是样本外证据；量级约 +0.16 身份/期，远低于逐期波动（见 §6）。而 K=4 状态（362 的截点）该增益为零（§6）。

## 5. 多维度市面方法审计（本轮：市面常见方法 + folk 生肖分区逐项实测）

市面六合彩分析常见维度（本轮联网检索其公开方法清单后，逐项在本仓库 2405 个同纪元期对上实测（本轮在 2412 行历史上复测，结论不变））：冷热频次（近10/20/30期出现次数）、遗漏值与"饱和度"、家禽 vs 野兽、天肖/地肖、阴阳肖、单笔/双笔、红蓝绿肖、吉美/凶丑、黑中/白边、男女肖、季节组、三合/六合分区、五行、六冲、红绿蓝波色轮动、连开与重号、奇偶/大小/和值/跨度/区间/尾数/连号结构。市面资料本身亦多声明开奖独立、冷号不会到期必开。下表只列**在同一历史中实测过的维度口径**（非五码肖身份、次期开出率）。

### 5.1 真正有描述信号的细化状态变量（修订7 采用；含本轮新拆分）

连续遗漏（gap）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_gap}

上期球数（在场者）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_balls}

连续在场期数（连开长度）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_streak}

刚回归者的回归间隔（retgap）——修订6 档内第一键即由此拆分（本轮修订7 保留）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_retgap}

五码肖缺席者按缺席长拆分（fgap）——本轮修订7 档内第一键的新拆分依据：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_fabs}

连≥2·单球档内再切分（档内排序依据）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_within}

读法：缺席越久率越低（gap1 {mdim['gap_continuous_nonfive']['1']['rate']*100:.2f}% → gap≥8 {mdim['gap_continuous_nonfive']['8']['rate']*100:.2f}%），**"追冷号/遗漏到期"与本历史直接相反**；上期球数越少次期率越高（1球 > 2球 > 3球）；连开 2–3 期者高于刚回归者；档内连 3 期（{mdim['within_streak2p_single']['streak3']['rate']*100:.2f}%）> 连 2 期（{mdim['within_streak2p_single']['streak2']['rate']*100:.2f}%）；刚回归者内部，回归间隔 1 期的次期率（{mdim['retgap_streak1_nonfive']['retgap1']['rate']*100:.2f}%）高于间隔 2 期（{mdim['retgap_streak1_nonfive']['retgap2']['rate']*100:.2f}%）与 ≥3 期（{mdim['retgap_streak1_nonfive']['retgap3']['rate']*100:.2f}% / {mdim['retgap_streak1_nonfive']['retgap4']['rate']*100:.2f}%）——这正是修订6 把 streak1_return 拆为 s1ret1/s1ret2p 的依据（条件率 .4693 / .4554）。**本轮新增：五码缺席者内部按缺席长单调下降**（缺席1期 .6017 > 2期 .5584 > 3期 .4706 > ≥4期 .4355，前后半程各自单调），这正是修订7 把该档拆为 fgap1/fgap2/fgap3p 并把 gap≥3 者降入并列档的依据（§7）。方向均为样本内、未校正多重比较。

### 5.2 市面维度：实测平坦或被混杂解释（不进排序）

近10期频次（整体）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_f10}

近20期频次（本轮新增窗口）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_f20}

近30期频次：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_f30}

- 频次整体上升主要是在场/连开状态的影子：**档内切分（连≥2·单球内）后 freq10 各档平坦**（见 5.1 表），freq20 在该档内的小样本档位亦无单调方向，freq30 各档亦平坦。本轮在 2405 个期对上复测结论不变。窗口频次不重复计票，不进修订7排序键。
- **家禽/野兽**：非五码次期率 家禽 {mdim['pet_vs_wild_nonfive_next']['家禽']['rate']*100:.2f}% vs 野兽 {mdim['pet_vs_wild_nonfive_next']['野兽']['rate']*100:.2f}%；家禽个数 persistence 斜率（下期均值 {petp['next_by_prev']['0']:.2f}→{petp['next_by_prev']['6']:.2f}，相关 {petp['corr']:+.4f}）在选择噪声内。分类标签不进排序（362 展示的 家禽3：馬牛羊／野兽2：鼠虎 只是状态排序的副产品，不是按类配额）。
- **五行**：金 {mdim['wuxing_nonfive_next']['金']['rate']*100:.1f}%、木 {mdim['wuxing_nonfive_next']['木']['rate']*100:.1f}%、水 {mdim['wuxing_nonfive_next']['水']['rate']*100:.1f}%、火 {mdim['wuxing_nonfive_next']['火']['rate']*100:.1f}%、土 {mdim['wuxing_nonfive_next']['土']['rate']*100:.1f}%——极差约 2.4 个百分点，多重比较下属噪声，不用。
- **六冲**：六对冲肖同开率均值 {chong['both_present_rate_mean_chong']*100:.2f}%，全部 66 对均值 {chong['both_present_rate_mean_all66_pairs']*100:.2f}%，无回避亦无抱团；冲对另一半次期出现率 {chong['opposite_next_given_partner_in_prev']*100:.2f}% vs 全体 {chong['opposite_next_overall']*100:.2f}%，无"冲开抑制"。六冲不进排序。
- **上期号码结构 → 下期结构**：奇偶各数自相关 {struct['odd_count']['corr']:+.4f}、大小（≥25）{struct['big_count_ge25']['corr']:+.4f}、红波 {struct['red_wave_count']['corr']:+.4f}、蓝波 {struct['blue_wave_count']['corr']:+.4f}、K→K {struct['prev_K_to_next_K']['corr']:+.4f}——全部接近零。和值/跨度/区间/尾数/连号同理未见可利用的自相关，本轮不逐一列表（思路与奇偶/大小相同：号码级结构不预测下期号码级结构）。

### 5.3 Folk 生肖分区（本轮按市面定义实测：全部平坦，不进排序）

按市面属性表定义逐组实测（非五码肖、次期开出率）：天肖=牛兔龍馬猴豬／地肖=鼠虎蛇羊鷄狗；阴性=鼠龍蛇馬狗豬／阳性=牛虎兔羊猴鷄；单笔=鼠龍馬蛇鷄豬／双笔=牛虎兔羊猴狗；红肖=馬兔鼠鷄／蓝肖=蛇虎豬猴／绿肖=羊龍牛狗；吉美=兔龍蛇馬羊鷄／凶丑=鼠牛虎猴狗豬；黑中=兔龍蛇馬羊猴／白边=鼠牛虎鷄狗豬；男肖=鼠牛虎龍馬猴狗／女肖=兔蛇羊鷄豬；季节组 春=虎兔龍／夏=蛇馬羊／秋=猴鷄狗／冬=鼠牛豬；三合=鼠龍猴|牛蛇鷄|虎馬狗|兔羊豬；六合=鼠牛|龍鷄|虎豬|蛇猴|兔狗|馬羊。

| 分区·组 | 命中/试验 | 次期率 |
|---|---|---|
{folk_md_rows}

读法：两组分区组间差 天肖/地肖 {mdim['folk_partitions']['天肖地肖']['rate_spread_pp']*100:.1f}pp、阴阳 {mdim['folk_partitions']['阴阳肖']['rate_spread_pp']*100:.1f}pp、单笔/双笔 {mdim['folk_partitions']['单笔双笔']['rate_spread_pp']*100:.1f}pp、吉美/凶丑 {mdim['folk_partitions']['吉美凶丑']['rate_spread_pp']*100:.1f}pp、黑中/白边 {mdim['folk_partitions']['黑中白边']['rate_spread_pp']*100:.1f}pp、男女肖 {mdim['folk_partitions']['男女肖']['rate_spread_pp']*100:.1f}pp；多组分区极差 红蓝绿肖 {mdim['folk_partitions']['红蓝绿肖']['rate_spread_pp']*100:.1f}pp、季节组 {mdim['folk_partitions']['季节组']['rate_spread_pp']*100:.1f}pp、三合 {mdim['folk_partitions']['三合']['rate_spread_pp']*100:.1f}pp、六合 {mdim['folk_partitions']['六合']['rate_spread_pp']*100:.1f}pp（每组约 4,800 次试验）。在同时考察十种分区的条件下全部落在聚类噪声内，前期「无定义不采用」的保留本期正式关闭：**有定义、已实测、结论是不使用**。家禽/野兽（§5.2）与五行同理。

### 5.4 本轮试过并否决的更细切分（不进修订7）

修订7 只采纳了 §5.1 的 fgap 拆分（样本大、两半单调）。以下同批测试的切分全部**否决**，表格只作留痕（数据在机器档 `multi_dim_market_audit` 的 split_* 表）：

| 切分 | 命中/试验 | 次期率 |
|---|---|---|
{rows_msplit}
{rows_g1pre}
{rows_s1retb}

| 切分 | 命中/试验 | 次期率 |
|---|---|---|
{rows_f5b}

1. **连≥2·多球按球数再拆**：2 球者 .4745（1,218 次试验）> ≥3 球者 .4133——方向与球数维度一致，但 ≥3 球只有 75 次试验、且该身份已在并列档内按球数键排序，拆分无增量，否决。
2. **并列档内连 3 期优先**：与修订7 在全部回放中的输出逐点相同（试作规则与修订7 完全等价），无独立内容，否决。
3. **gap1 按前段连期拆**：三档 .4674 / .4787 / .4582 无单调方向，否决。
4. **刚回归者按球数再拆**（s1ret1/s1ret2p 内 × 上期球数）：组差 ≤1.2 个百分点，噪声内，否决。
5. **五码在场者按球数拆**：1 球 .5962 > ≥2 球 .5239，但五码在场者恒为档内唯一成员，拆分不改变任何排序，否决（仅记录）。

## 6. 多期失利总结更新（47 期，{tr['periods'][0]}–{tr['periods'][1]}）

| 区间 | 期数 | 展示均值 | 均匀均值 |
|---|---|---|---|
{rows_blk}

**分布**：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}；Top 命中率 {tr['top_hit_rate']*100:.1f}%；二肖完整 {tr['pair_full_rate']*100:.1f}%；三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差：47 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、最近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}）——最近 8 期为负，361 的 2/5 已入账。

**槽位拆解（47 期已发布名单，逐栏）：**

| 槽位类 | 命中/在位 | 命中率 |
|---|---|---|
{rows_stat}

- D 位（修订2的四码共因位遗产）：{len(d_records)} 期中漏 {d_misses}（含 354–359 连漏 6 期、360 命中、361 再漏），仍是展示位中最弱的一档。
- 全空列表 {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']} → 修订3布局 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']}；完整栏 {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']} → {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']}（47 期反事实，本轮更新：361 在两种布局下都是全空，两边各 +1；两布局 Top 单肖列相同 29）。
- 本版结论（机器档原话）：{fa['conclusion']}

**细化状态类（全历史同纪元期对，修订7排序键的依据）：**

| 细分状态类 | 命中/试验 | 次期率 |
|---|---|---|
{rows_fin}

**走前向回放（{wlk['transitions']} 期对）**：修订7 {rp_all['rev7']['mean']:.4f} vs 修订6 {rp_all['rev6']['mean']:.4f} vs 修订5 {rp_all['rev5']['mean']:.4f} vs 修订3页面顺序 {wlk['rule_mean_page_tiebreak']:.4f} vs 修订2自身基线 {wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}。**各排序口径之间差异在噪声内，不构成预测优势；352–361 的已公布结算维持不变（358 全灭、359 展示 2/5、360 展示 3/5、361 展示 2/5 均已如实入账）。**

## 7. 策略纠正：修订7（五码缺席者按缺席长拆分，降入并列档；其余不变）

依据 = §5 的细化状态实测（含 fgap 单调拆分、五项否决切分与 folk 分区复测）+ §4.3/§6 的按上期 K 分层回放。机器档 `2026361-strategy-correction.json`。

**改什么：**

1. **档内第一键拆分 five_absent → fgap1 / fgap2 / fgap3p**：修订6 把五码肖缺席者整档放在第一位、档内只按合并率 .5593 排序；按缺席长拆开后，缺席 1 期者 .6017（全表最高）、2 期 .5584、3 期 .4706、≥4 期 .4355，前后两个半程各自单调。修订7 把 **fgap3p（缺席≥3 期）降入并列档（第 3 档）**，其余不变；档内第一键改用拆分后的三级子类率（五码分三档 + 修订6 的 s1ret1/s1ret2p），其余键（连期→上期球数→缺席长→页面顺序）不变。本期直接后果：无——362 截点馬为五码缺席 1 期（fgap1），仍在第 1 档且细分率居首，修订7 与修订6 的 362 名单完全相同（脚本已断言：修订6 在 360 截点复现已发布的 361 名单、修订7 在 361 截点复现同一名单）。拆分只在五码肖缺席 ≥3 期时才改变名单。排序回放中修订7 与修订6 的逐期差异仅出现在五码肖缺席 ≥3 期的截点上。需要明说：这是一个条件率保真度的细化，361 单期 Top 落空不作为改规则的触发证据。
2. **同批试过的五项更细切分全部否决**（§5.4）：多球按球数、并列档连 3 优先、gap1 按前段连期、s1ret 按球数、五码在场按球数——小样本、非单调、与现行键重复或恒等，逐项留痕于机器档，不进排序，避免多重比较下的过拟合式拆分。
3. **市面维度复测、维持排除**（§5.2、§5.3）：十种 folk 分区与频次三窗口在本轮 2405 个期对上复测仍全平坦（folk 组间差最大六合 3.4pp，其余 ≤2.4pp），全部只审计、不进排序键。
4. **回测披露（不夸大）**：修订7 全样本回放 {rp_all['rev7']['mean']:.4f} vs 修订6 {rp_all['rev6']['mean']:.4f}（差 {rp_all['rev7']['mean']-rp_all['rev6']['mean']:+.4f}）；K=7 后 {rp_k7['rev7']['mean']:.4f} vs {rp_k7['rev6']['mean']:.4f}（差 {rp_k7['rev7']['mean']-rp_k7['rev6']['mean']:+.4f}）；K=4 后 {rp_k4['rev7']['mean']:.4f} vs 均匀 {rp_k4['rev7']['null']:.4f}，仍在零线下。修订7 是条件率口径的细化，**不是已测得的回测增益**。

**不动什么（以及为什么）：**

- 五档结构、档内键序与跨 K 统一排序不变：K=4 后（n=144）所有排序仍在均匀基线附近（修订7 差 {rp_k4['rev7']['diff']:+.4f}，前后半同负），修订4 的页面填充分支维持退役、不因 361 结果复活。**特别披露：362 的截点（361）正是 K=4 状态**，即本期名单是在"排序无已测优势"的状态下给出的——统一排序照常产出名单，但不以其为优势证据。
- Top 仍取五码肖：五码缺席 1 期 .6017、在场 .5775 仍是最高两档，且与码数优势（5码 vs 4码）同向；降档的只是缺席 ≥3 期的五码肖。
- 组合布局 pair=Top+A、triple=Top+B+C 不改：47 期反事实 完整栏 {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}（全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}），完整栏与全空的取舍本轮未变（361 在两布局下同为全空），不据此声称优势。362 布局在均匀 7/49 下完整栏期望 {lay0['expected_complete_columns']:.4f}（P_top {lay0['P_top']*100:.2f}%、P_pair {lay0['P_pair']*100:.2f}%、P_triple {lay0['P_triple']*100:.2f}%；任意一注全中 {lay0['P_any_column']*100:.2f}%）。
- 状态类命中率、走前向回放原样保留在机器审计里；358（全灭）、359（2/5）、360（3/5）、361（2/5）的已公布结算不回写。

**性质**：修订7 是 361 结果公布后的事后修正、探索性方案。按状态分层回放：非 K4 期排序增益约 +0.13 身份/期（修订7 全体 {rp_all['rev7']['mean']:.4f} vs 均匀 {rp_all['rev7']['null']:.4f}；K7 后 {rp_k7['rev7']['mean']:.4f} vs {rp_k7['rev7']['null']:.4f}，样本内），K4 后为零——**所有口径都明确不声称样本外预测优势**，增益的量级也远小于逐期方差；不复活任何已否决的论证（近30%速率、按肖独立零假设、市场维度排序、folk 分区排序等一律不用）。

## 8. 2026362条件候选（修订7；探索性、事后、非预注册；截点状态为 K=4 之后）

**名单**：Top {sel["top_zodiac"]}；A {sel["A"]}、B {sel["B"]}、C {sel["C"]}、D {sel["D"]}；替补 {sel["reserve_zodiac"]}；二肖 {sel["pair_zodiacs"][0]}＋{sel["pair_zodiacs"][1]}；三肖 {sel["triple_zodiacs"][0]}＋{sel["triple_zodiacs"][1]}＋{sel["triple_zodiacs"][2]}；展示 {'、'.join(sel["display_zodiacs"])}；六肖池 {'、'.join(sel["pool_zodiacs"])}。

**展示 21 码**：`{codes(sel['display_codes_sorted'])}`

**六肖池 25 码**：`{codes(sel['pool_codes_sorted'])}`

**与361相比**：保留 {'、'.join(kept) or '（无）'}；去掉 {'、'.join(dropped) or '（无）'}；新增 {'、'.join(added) or '（无）'}；替补 {d359['reserve_zodiac']}→{sel['reserve_zodiac']}；二肖 {d359['pair_zodiacs'][0]}＋{d359['pair_zodiacs'][1]}→{sel['pair_zodiacs'][0]}＋{sel['pair_zodiacs'][1]}；三肖 {'＋'.join(d359['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}；与361开奖重合：展示 {len(set(sel['display_zodiacs']) & set(s['distinct_identities']))} 个身份（{'、'.join(sorted(set(sel['display_zodiacs']) & set(s['distinct_identities']))) or '无'}）、池 {'、'.join(sorted(set(sel['pool_zodiacs']) & set(s['distinct_identities']))) or '0个'}。

**触发路径**：361 是 K=4 → 本期截点为 K4 之后状态，§4.3/§6 的分层回放显示该状态下无排序优势（修订7 {rp_k4['rev7']['mean']:.4f} vs 均匀 {rp_k4['rev7']['null']:.4f}），名单仍按统一排序产出并作此披露。排序本身：五码肖 馬 缺席 1 期（fgap1，细分率 .6017 居首）列 Top（第 1 档）；连≥2·单球档内仅鼠（连 3 期）列 A；并列档内按拆分后子类率与连期/球数键：牛（多球·连3）B、虎（多球·连2）C、羊（s1ret1）D、龍（gap1）替补，其后 蛇、猴（gap1）、鷄、豬（gap2）、狗（gap4）、兔（gap5）。页面顺序只作最后决胜键。修订7 与修订6 在本截点给出同一名单（馬 gap1 未触发降档，见 §7）。

**状态表（截至 2026361）：**

| 生肖 | 档 | 类别 | 细分 | 类别率 | 年内码数 | 上期 | 距上期/连期 | 上期球数 | 近10期频次 |
|---|---|---|---|---|---|---|---|---|---|
{rows_tier}

**分位（ranking_at_2026362，供参考；细分为修订7 三级子类）：**

| # | 肖 | 档 | 档名 | 类别 | 细分 | 细分率 | 类别率 | 连期 | 缺席长 | 上期球数 | 近10频次 | 码数 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
{rows_rank}

**期望命中（均匀 7/49，按码数精确；仅作基线对照，不是预测）**：展示五肖命中身份数期望 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示 21 码期望球数 {7*21/49:.4f}、池 25 码 {7*25/49:.4f}。实际命中身份数还受下期 K 的实际值决定（K=7 时期望升至约 2.92，K=4 时降至约 1.67），此波动是抽样结构而非规则优劣。

**结构风险（明示）**：二三肖共因全是 Top {sel['top_zodiac']}（布局结构，均匀下 Top 不开则二三肖必空，见 §7）。本版展示与361开奖重合 4 个身份（鼠、牛、虎、羊）——这是"K4 截点后在场者占优"排序的副产品（361 开出的 4 个身份里 3 个在场、羊刚回归，均进入前六，仅 Top 馬缺席在外），**如实披露：它意味着 362 若延续 361 的身份集合将高命中，若大幅轮换则展示将大面积落空**；不把它包装成"重号优势"，历史上上期已开身份次期再现率（K4 后 {k4_pres['drawn_identities_next']['rate']*100:.2f}%）与缺席者进入率（{k4_pres['absent_identities_next']['rate']*100:.2f}%）在该状态下无可辨差异。展示的家禽 3（馬牛羊）/ 野兽 2（鼠虎）构成同样只是排序副产品，未按市面分类配额。

## 9. 边界与不声称

- 号码与生肖来自用户截图转录、第三方年度接口交叉核对；**不是官方或监管认证**。
- 本候选是 361 结果公布后的**事后探索性候选，非预注册**，无样本外地位；修订7 同样是事后修正；且本期截点为 K=4 之后的状态，该状态下回放显示排序无优势，本名单不以排序为优势证据。
- §4/§6 的回放差值是同历史样本内描述，不构成预测优势；§5 的市面维度结论（遗漏单调、频次混杂、家禽野兽/五行/六冲/号码结构/folk 分区复测平坦）只描述这段 2020–2026 历史，不外推。
- 不承诺命中；下一期结算将按同一机器口径逐栏给出身份命中与球命中，并在下一份复盘中披露。
"""

(OBS / '2026361-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2026361-settlement.md')

# ============================================================ 362 index page
page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>2026361复盘与 多维走势审计复测（含folk分区） · 2026362条件候选（修订7）</title>
<style>
:root{{--font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#202735;background:#f4f6f9}}
*{{box-sizing:border-box}}body{{max-width:900px;margin:0 auto;padding:28px 18px 56px}}
header{{border-bottom:1px solid #dce2eb;padding-bottom:16px;margin-bottom:18px}}
h1{{font-size:25px;margin:0 0 8px}}h2{{font-size:19px;margin:26px 0 10px}}
h3{{font-size:16px;margin:18px 0 8px}}
p{{line-height:1.7;margin:8px 0;color:#38424f}}
a{{color:#1755a6;text-decoration:none}}a:hover{{text-decoration:underline}}
.back{{display:inline-block;margin-top:6px;font-weight:600}}
.card{{background:#fff;border:1px solid #e1e7ef;border-radius:10px;padding:16px 18px;margin:14px 0;box-shadow:0 2px 8px #273a5b0a}}
table{{border-collapse:collapse;width:100%;margin:8px 0;font-size:14px}}
th,td{{border:1px solid #dce2eb;padding:6px 8px;text-align:left}}
th{{background:#eef2f7}}
code{{font-family:ui-monospace,Menlo,Consolas,monospace;background:#eef2f7;padding:1px 5px;border-radius:4px;font-size:13px}}
ul{{margin:6px 0;padding-left:22px}}li{{margin:4px 0;line-height:1.6}}
.note{{color:#5b6779;font-size:13.5px}}
.hot{{color:#c92a2a}}.good{{color:#2b8a3e}}
</style>
</head>
<body>
<header>
<h1>2026361复盘：Top未中、展示2/5、无栏完整 + 多维走势审计复测（含folk分区） + 修订7 → 2026362条件候选</h1>
<p class="note">2026361 开奖（2026-12-27）：05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛，只有 4 个不同身份，<b>K=4</b>（继 359、360 两期 K=7 之后的高度集中期；重复上期 虎、鼠、牛 3 个，新面孔 羊）。361 候选（修订6 首期）：Top馬 未中、二肖馬＋猴 0/2、三肖 2/3、展示 <b>2/5</b>（鼠、牛）、六肖池 3/6、21 码中 3 个（期望 3.00）；猴、蛇、馬落空，替补羊命中，池外开出 虎。号码+生肖转录自用户 2026-12-28 截图、第三方年度接口同源相符，非官方认证。按你的要求，本轮给出：① 361 失败逐项归因；② <b>历史 K=7（七个生肖全不同）之后的走势更新</b>（含 360→361 落 K=4 的边界演示）；③ <b>多维度市面方法审计复测</b>（冷热/遗漏/家禽野兽/五行/六冲/波色结构 + folk 分区按市面定义逐项实测，并试五项更细切分否决）；④ 策略纠正 <b>修订7</b>（五码缺席者按缺席长拆分，gap≥3 降入并列档，其余不变）；⑤ 2026362 候选（修订7；截点为 K=4 之后状态，排序无已测优势已披露）。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a>
</header>

<h2>① 2026361 逐项结算（展示2/5）</h2>
<div class="card">
<table>
<tr><th>栏位</th><th>候选</th><th>身份命中</th><th>球命中</th></tr>
<tr><td>Top 单肖</td><td>{setl["top_zodiac"]}</td><td>{"<b class='good'>1/1</b>" if setl["top_hit"] else "0/1"}</td><td>{setl["top_number_hits"] or "—"}</td></tr>
<tr><td>二肖（pair=Top+A）</td><td>{'＋'.join(setl["pair_zodiacs"])}</td><td>{setl["pair_identity_hit_count"]}/2</td><td>{setl["pair_ball_hits"]}</td></tr>
<tr><td>三肖（triple=Top+B+C）</td><td>{'＋'.join(setl["triple_zodiacs"])}</td><td>{setl["triple_identity_hit_count"]}/3</td><td>{setl["triple_ball_hits"]}</td></tr>
<tr><td>展示五肖</td><td>{'、'.join(setl["display_zodiacs"])}</td><td><b class="hot">{setl["display_identity_hit_count"]}/5</b></td><td>{setl["display_number_hit_count"]}/{setl["display_code_count"]}（期望 {setl["display_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>六肖池</td><td>{'、'.join(setl["pool_zodiacs"])}</td><td><b class="hot">{setl["pool_identity_hit_count"]}/6</b></td><td>{setl["pool_number_hit_count"]}/{setl["pool_code_count"]}（期望 {setl["pool_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>替补</td><td>{setl["reserve_zodiacs"][0]}</td><td>{"命中" if setl["reserve_identity_hits"] else "未中"}</td><td>{setl["reserve_number_hits"] or "—"}</td></tr>
</table>
<p>开出身份：<b>{'、'.join(setl["missed_identities"])}</b> 在池外（虎，2球）、鼠、牛、羊在池内，馬、猴、蛇落空。均匀基线（7/49 按码数精确）下展示命中身份数期望 {exp_disp:.4f}、池 {exp_pool:.4f}，实际展示 2、池 3——身份期望随本期 K=4 的实现值下降（K/12 粗略口径约 1.6667），此差距是抽样口径项，不是规则优劣的证据。</p>
<h3>槽位归因：Top馬落空连带二三肖 / A猴D蛇双落 / 替补羊中与池外虎</h3>
<table>
<tr><th>身份</th><th>选时槽位（360截点）</th><th>360球数</th><th>361</th></tr>
{rows_col}
<tr><td colspan="4" style="background:#eef2f7"><b>池外（开了1个）</b></td></tr>
{rows_excl}
</table>
<ul class="note">
<li><b>Top馬落空</b>：五码缺席 1 期后再缺席（现缺席 2 期）；Top 是布局共因，二肖三肖连带同空。该档按缺席长拆分后 gap1-up 率 .6017 居首（§③），单期落空只是抽样，不翻转结构。</li>
<li><b>A位猴、D位蛇落空</b>：猴（连3期后）已连续两期缺席；蛇在两期大轮换中未再现。D槽 354–359 连漏 6 期、360 命中、361 再漏。</li>
<li><b>替补羊命中、池外虎 2 球</b>：K=4 的赢家通吃——4 个开出身份里 3 个在池内（含替补），展示仍只中鼠、牛 2 个。</li>
</ul>
</div>

<h2>② 历史走势：七个生肖全不同（K=7）之后</h2>
<div class="card">
<p class="note">口径：2412 行（2020130–2026361）中 {k7_h1['n']} 个可判定期对，K=上期不同身份数。K=7 事件 <b>{k7_events} 次（{k7_share*100:.2f}%）</b>，含最新 360→361 由 K=7 落 K=4。</p>
<h3>下一期整体分布</h3>
<table>
<tr><th>指标</th><th>K=7 之后</th><th>全体基线</th></tr>
<tr><td>下期 K 均值</td><td>{k7_h1['next_K_mean']:.4f}</td><td>{k7_base['next_K_mean']:.4f}</td></tr>
<tr><td>与上期已开集合重叠均值</td><td>{k7_h1['overlap_with_prev_set_mean']:.4f}</td><td>{k7_base['overlap_with_prev_set_mean']:.4f}</td></tr>
<tr><td>新面孔均值</td><td>{k7_h1['new_faces_mean']:.4f}</td><td>{k7_base['new_faces_mean']:.4f}</td></tr>
<tr><td><b>下期仍为 K=7</b></td><td><b class="hot">{k7_p7*100:.2f}%</b></td><td>{k7_p7_all*100:.2f}%</td></tr>
<tr><td>上期已开身份·次期再现</td><td>{k7_pres['drawn_identities_next']['rate']*100:.2f}%</td><td>{k7_pres['baseline_drawn_next']['rate']*100:.2f}%</td></tr>
<tr><td>上期缺席身份·次期开出</td><td>{k7_pres['absent_identities_next']['rate']*100:.2f}%</td><td>{k7_pres['baseline_absent_next']['rate']*100:.2f}%</td></tr>
</table>
<ul class="note">
<li><b>机械项警告</b>：7 个身份可重叠 → 重叠均值与新面孔大多是算术必然；身份层再现率（{k7_pres['drawn_identities_next']['rate']*100:.2f}%）与缺席者进入率（{k7_pres['absent_identities_next']['rate']*100:.2f}%）只差约 2.5 个百分点。</li>
<li>非机械观察：<b>K=7 略更易连发（{k7_p7*100:.2f}% vs {k7_p7_all*100:.2f}%）</b>，下期 K 均值 {k7_h1['next_K_mean']:.4f} 高于全体 {k7_base['next_K_mean']:.4f}；但 360→361 的落 K=4 正是"不连发"的五分之四常态（K7→K7→K4 三期演示）。未校正多重比较，不作预测承诺。</li>
</ul>
<h3>K7 之后的档位命中率</h3>
<table>
<tr><th>档位类</th><th>K7后全体</th><th>前半</th><th>后半</th></tr>
{k7_cls_rows}
</table>
<p class="note">档位排序在 K7 之后<b>保持</b>：五码在场 {k7['class_rates_after_K7']['five_present']['rate']*100:.1f}% 居首、连≥2·单球 {k7['class_rates_after_K7']['4present_streak2p_single']['rate']*100:.1f}%、缺席≥4期 {k7['class_rates_after_K7']['4absent_gap4p']['rate']*100:.1f}% 垫底，前后半同向——但 362 截点是 K=4 状态，该保持不迁移（见 §④披露）。</p>
<h3>K7 之后跑档位规则（回放）</h3>
<table>
<tr><th>口径</th><th>规则</th><th>均匀基线</th><th>差</th></tr>
<tr><td>K7后全体（修订7）</td><td>{k7_rule['rev7']['all']['mean']:.4f}</td><td>{k7_rule['rev7']['all']['null']:.4f}</td><td><b>{k7_rule['rev7']['all']['diff']:+.4f}</b></td></tr>
<tr><td>K7后前半（修订7）</td><td>{k7_rule['rev7']['early']['mean']:.4f}</td><td>{k7_rule['rev7']['early']['null']:.4f}</td><td>{k7_rule['rev7']['early']['diff']:+.4f}</td></tr>
<tr><td>K7后后半（修订7）</td><td>{k7_rule['rev7']['late']['mean']:.4f}</td><td>{k7_rule['rev7']['late']['null']:.4f}</td><td>{k7_rule['rev7']['late']['diff']:+.4f}</td></tr>
<tr><td>K7后全体（修订6）</td><td>{k7_rule['rev6']['all']['mean']:.4f}</td><td>{k7_rule['rev6']['all']['null']:.4f}</td><td>{k7_rule['rev6']['all']['diff']:+.4f}</td></tr>
<tr><td>K7后全体（修订4页面填充）</td><td>{k7_rule['pagefill']['all']['mean']:.4f}</td><td>{k7_rule['pagefill']['all']['null']:.4f}</td><td>{k7_rule['pagefill']['all']['diff']:+.4f}</td></tr>
</table>
<p><b>结论</b>：K=7 状态下档位排序的样本内增益完整保留（修订7 {k7_rule['rev7']['all']['diff']:+.4f}，前后半同正；与修订6差仅 {k7_rule['rev7']['all']['mean']-k7_rule['rev6']['all']['mean']:+.4f}）；这是同历史样本内回放，不是样本外证据，量级约 +0.16 身份/期，远低于逐期波动。K4 状态则无任何排序可用（见 §④），而 362 正处于 K4 之后。</p>
</div>

<h2>③ 多维度市面方法审计（复测，2405 个同纪元期对；含 folk 分区与五项否决切分）</h2>
<div class="card">
<p class="note">市面常见维度：冷热频次（10/20/30期）、遗漏与饱和度、家禽野兽、天肖/地肖、阴阳/单笔双笔/红蓝绿肖/吉美凶丑/黑中白边/男女肖/季节组/三合/六合、六冲、波色轮动、五行、连开重号、奇偶大小和值跨度区间尾数连号。非五码肖、次期开出率口径；市面资料本身也多声明开奖独立、冷号不会到期必开。本轮在 2412 行历史上复测，结论与首测一致。</p>
<h3>有信号的细化状态（→ 修订7 排序键）</h3>
<table>
<tr><th>维度</th><th>命中/试验</th><th>次期率</th></tr>
{rows_gap}
</table>
<p class="note">连续遗漏：gap1 {mdim['gap_continuous_nonfive']['1']['rate']*100:.2f}% → gap≥8 {mdim['gap_continuous_nonfive']['8']['rate']*100:.2f}% <b>单调下降——"追冷/遗漏到期"与本历史直接相反</b>。</p>
<table>
<tr><th>上期球数（在场者）</th><th>命中/试验</th><th>次期率</th></tr>
{rows_balls}
<tr><th>连开长度</th><th>命中/试验</th><th>次期率</th></tr>
{rows_streak}
<tr><th>刚回归间隔 retgap（修订6拆分依据，修订7保留）</th><th>命中/试验</th><th>次期率</th></tr>
{rows_retgap}
<tr><th>五码缺席者按缺席长 fgap（修订7拆分依据）</th><th>命中/试验</th><th>次期率</th></tr>
{rows_fabs}
<tr><th>连≥2·单球档内：连期</th><th>命中/试验</th><th>次期率</th></tr>
{rows_within}
</table>
<p class="note">fgap 单调：缺席1期 {mdim['fiveabsent_gap']['fgap1']['rate']*100:.2f}% &gt; 2期 {mdim['fiveabsent_gap']['fgap2']['rate']*100:.2f}% &gt; 3期 {mdim['fiveabsent_gap']['fgap3']['rate']*100:.2f}% &gt; ≥4期 {mdim['fiveabsent_gap']['fgap4']['rate']*100:.2f}%（前后半各自单调）——修订7 据此把 fgap3p 降入并列档。上期球越少次期率越高；连开 2–3 期 &gt; 刚回归；刚回归间隔1期 {mdim['retgap_streak1_nonfive']['retgap1']['rate']*100:.2f}% &gt; 间隔2期 {mdim['retgap_streak1_nonfive']['retgap2']['rate']*100:.2f}%。均为样本内方向，未校正多重比较。</p>
<h3>实测平坦或混杂（不进排序）</h3>
<table>
<tr><th>近10期频次 freq10</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f10}
<tr><th>近20期频次 freq20</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f20}
<tr><th>近30期频次 freq30</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f30}
<tr><th>家禽/野兽</th><th>命中/试验</th><th>次期率</th></tr>
{rows_pet}
<tr><th>五行</th><th>命中/试验</th><th>次期率</th></tr>
{rows_wux}
<tr><th>试测否决：多球按球数 / gap1前段连期 / s1ret按球数 / 五码在场按球数</th><th>命中/试验</th><th>次期率</th></tr>
{rows_msplit}{rows_g1pre}{rows_s1retb}{rows_f5b}
</table>
<h3>Folk 分区（按市面定义复测）</h3>
<table>
<tr><th>分区·组</th><th>命中/试验</th><th>次期率</th></tr>
{rows_folk}
</table>
<ul class="note">
<li><b>频次窗口</b>：freq10/freq20/freq30 整体上升是在场/连开的影子；档内切分后平坦，复测不变。无方向则不进排序键。</li>
<li><b>家禽/野兽</b>：家禽 {mdim['pet_vs_wild_nonfive_next']['家禽']['rate']*100:.2f}% vs 野兽 {mdim['pet_vs_wild_nonfive_next']['野兽']['rate']*100:.2f}%；个数 persistence 相关 {petp['corr']:+.4f}，噪声内。</li>
<li><b>五行</b>：极差约 2.4 个百分点，多重比较下属噪声。</li>
<li><b>六冲</b>：同开率均值 {chong['both_present_rate_mean_chong']*100:.2f}% vs 全部66对 {chong['both_present_rate_mean_all66_pairs']*100:.2f}%；冲对另一半次期 {chong['opposite_next_given_partner_in_prev']*100:.2f}% vs 全体 {chong['opposite_next_overall']*100:.2f}%——无回避无抱团。</li>
<li><b>号码结构自相关</b>：奇偶 {struct['odd_count']['corr']:+.4f}、大小 {struct['big_count_ge25']['corr']:+.4f}、红波 {struct['red_wave_count']['corr']:+.4f}、蓝波 {struct['blue_wave_count']['corr']:+.4f}、K→K {struct['prev_K_to_next_K']['corr']:+.4f}，全部近零。</li>
<li><b>Folk 分区</b>：十种分区复测，组间差 0.3–3.4pp（六合极差最大，每组约4,800次试验，多重比较下属噪声）——<b>有定义、已实测、结论是不使用</b>，只审计不排序。</li>
<li><b>五项更细切分否决</b>：多球按球数（≥3球仅75次试验）、并列档连3优先（与修订7恒等）、gap1 按前段连期（无单调）、s1ret 按球数（≤1.2pp）、五码在场按球数（唯一成员不改变排序）——全部不进修订7。</li>
</ul>
</div>

<h2>④ 策略纠正：修订7（fgap 拆分；统一排序与布局不变；K4 截点披露）</h2>
<div class="card">
<ul>
<li><b>档内第一键拆分 five_absent</b>：按缺席长拆为 fgap1（.6017）/ fgap2（.5584）/ fgap3p（3期 .4706、≥4期 .4355；并入并列档）。本期后果：无——馬 gap1 仍居第 1 档首位，362 名单与修订6 相同（只在馬缺席 ≥3 期时降档才生效）。</li>
<li><b>统一排序不变（所有上期 K）</b>：档位 → 档内 细分率（含三级子类）→ 连期（≤3）→ 上期球数（少先）→ 缺席长（短先）→ 页面顺序。K=4 后（n=144）修订7 {rp_k4['rev7']['mean']:.4f} vs 均匀 {rp_k4['rev7']['null']:.4f}（差 {rp_k4['rev7']['diff']:+.4f}），前后半均为负——页面填充分支维持退役。<b>362 截点正是 K4 之后，名单在此状态下产出并明示无已测优势。</b></li>
<li><b>市面维度只审计不进键</b>：频次三窗口、遗漏追冷（与本史相反）、家禽野兽、五行、六冲、号码结构、folk 十分区复测——全部实测平坦或混杂，维持排除；五项更细切分同批否决。</li>
<li><b>不动</b>：Top 取五码肖（缺席1期 {fa['finer_class_splits']['five_absent']['rate']*100:.2f}% 合并档内最高、拆分后 gap1 .6017 居首）；布局 pair=Top+A、triple=Top+B+C（47 期反事实完整栏 {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}、全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}，361 两布局同空）。</li>
<li><b>性质</b>：事后、探索性、无样本外地位，<b>不声称预测优势</b>（修订7 全体 {rp_all['rev7']['mean']:.4f} vs 修订6 {rp_all['rev6']['mean']:.4f}，差在噪声内；K4后为零）；机器档 <code>2026361-strategy-correction.json</code>。</li>
</ul>
</div>

<h2>⑤ 47 期多期失利总结（{tr['periods'][0]}–{tr['periods'][1]}）</h2>
<div class="card">
<table>
<tr><th>区间</th><th>期数</th><th>展示均值</th><th>均匀均值</th></tr>
{rows_blk}
</table>
<p>分布：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs {tr['uniform_null_mean']:.3f}；Top {tr['top_hit_rate']*100:.1f}%、二肖完整 {tr['pair_full_rate']*100:.1f}%、三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差 47 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}，为负）。</p>
<h3>槽位拆解</h3>
<table>
<tr><th>槽位类</th><th>命中/在位</th><th>命中率</th></tr>
{rows_stat}
</table>
<h3>细化状态类（修订7 排序依据）</h3>
<table>
<tr><th>状态类</th><th>命中/试验</th><th>次期率</th></tr>
{rows_fin}
</table>
<p class="note">D 位（修订2四码共因）{len(d_records)} 期漏 {d_misses}（354–359 连漏 6 期，360 命中，361 再漏），展示位最弱。走前向 {wlk['transitions']} 期对：修订7 {rp_all['rev7']['mean']:.4f} vs 修订6 {rp_all['rev6']['mean']:.4f} vs 修订5 {rp_all['rev5']['mean']:.4f} vs 修订3 {wlk['rule_mean_page_tiebreak']:.4f} vs 修订2 {wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}——<b>各排序口径差异在噪声内，不构成预测优势</b>。358 全灭、359 展示 2/5、360 展示 3/5、361 展示 2/5 均已如实入账，不回写。</p>
</div>

<h2>⑥ 2026362 条件候选（修订7；探索性、事后、非预注册；K4 截点）</h2>
<div class="card">
<p><b>Top {sel['top_zodiac']}</b>（五码肖，fgap1）；A {sel['A']}、B {sel['B']}、C {sel['C']}、D {sel['D']}；替补 <b>{sel['reserve_zodiac']}</b>；二肖 <b>{'＋'.join(sel['pair_zodiacs'])}</b>；三肖 <b>{'＋'.join(sel['triple_zodiacs'])}</b>；展示五肖 <b>{'、'.join(sel['display_zodiacs'])}</b>；六肖池 {'、'.join(sel['pool_zodiacs'])}。</p>
<p><b>展示 21 码：</b><code>{codes(sel['display_codes_sorted'])}</code></p>
<p><b>六肖池 25 码：</b><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="note"><b>触发路径</b>：361 是 K=4 → 截点为 K4 之后状态（排序回放无优势，明示于 §④），统一排序照常：馬（fgap1）T1 居首；鼠（连3·单球）A；并列档内 牛（多球·连3）B、虎（多球·连2）C、羊（s1ret1）D、龍（gap1）替补；其后蛇猴（gap1）、鷄豬（gap2）、狗（gap4）、兔（gap5）。<b>与361相比</b>：保留 {'、'.join(kept)}；去掉 {'、'.join(dropped)}；新增 {'、'.join(added)}；替补 {d359['reserve_zodiac']}→{sel['reserve_zodiac']}；二肖 {d359['pair_zodiacs'][0]}＋{d359['pair_zodiacs'][1]}→{'＋'.join(sel['pair_zodiacs'])}；三肖 {'＋'.join(d359['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}。与361开奖重合：展示 4 个（鼠、牛、虎、羊）、池 {'、'.join(sorted(set(sel['pool_zodiacs']) & set(s['distinct_identities'])))}。</p>
<h3>状态表（截至 2026361）</h3>
<table>
<tr><th>生肖</th><th>档</th><th>类别</th><th>细分</th><th>类别率</th><th>年内码数</th><th>上期</th><th>距上期/连期</th><th>上期球数</th><th>近10频次</th></tr>
{rows_tier}
</table>
<p class="note">期望（均匀 7/49 按码数精确，仅基线对照）：展示五肖命中身份数 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示21码期望球数 {7*21/49:.4f}、池25码 {7*25/49:.4f}。</p>
<p class="note"><b>结构风险</b>：二三肖共因全是 Top {sel['top_zodiac']}，{sel['top_zodiac']} 不开则二三肖同空（统一布局下 P_top {lay0['P_top']*100:.2f}%、P_pair {lay0['P_pair']*100:.2f}%、P_triple {lay0['P_triple']*100:.2f}%、期望完整栏 {lay0['expected_complete_columns']:.4f}）；展示与361重合 4 个身份是在场状态占优的副产品、如实披露——轮换期将大面积落空，不包装成"重号优势"（K4 后在场再现 {k4_pres['drawn_identities_next']['rate']*100:.2f}% vs 缺席进入 {k4_pres['absent_identities_next']['rate']*100:.2f}% 无可辨差异）；家禽3/野兽2 构成未按市面分类配额。</p>
</div>

<h2>⑦ 边界与不声称</h2>
<div class="card">
<ul class="note">
<li>号码与生肖来自用户截图转录、第三方年度接口交叉核对，<b>非官方或监管认证</b>。</li>
<li>362 候选与修订7 均为 361 公布后的事后探索，<b>非预注册</b>，无样本外地位；且截点为 K=4 之后状态，该状态回放无排序优势。</li>
<li>回放差值（全体修订7 {rp_all['rev7']['diff']:+.4f}、K7 后 {rp_k7['rev7']['diff']:+.4f}、K4 后 {rp_k4['rev7']['diff']:+.4f}）是样本内描述，不构成预测优势；市面维度结论只描述 2020–2026 这段历史；不复活已否决论证口径；不承诺命中。</li>
<li>完整机器档：<a href="2026362-candidate.json">候选JSON</a> · <a href="2026362-analysis-audit.json">审计</a> · <a href="2026361-strategy-correction.json">修订7</a> · <a href="2026361-settlement.json">361结算</a> · <a href="2026361-settlement.md">完整分析(md)</a> · <a href="2026362-freeze-record.json">冻结记录</a></li>
</ul>
</div>
</body>
</html>
"""

(OBS / '2026362-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026362-index.html')


# ==================================================== patch observations index
def repf(path, tag, old, new):
    p = Path(path)
    h = p.read_text(encoding='utf-8')
    n = h.count(old)
    assert n == 1, f'{tag}: expected 1 match, got {n} in {p}'
    p.write_text(h.replace(old, new, 1), encoding='utf-8')
    print(f'patched {tag}')

# observations/index.html: header line + replace current card with (361 card + 360 settlement card)
p = OBS / 'index.html'
html = p.read_text(encoding='utf-8')

old_head = html[html.find('<p>走势图已更新至2026360'):]
old_head = old_head[:old_head.find('</p>') + 4]
new_head = ('<p>走势图已更新至2026361；该期号码与生肖转录自用户2026-12-28的截图（图上只有号码与生肖，'
            '没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026361、时间 '
            '2026-12-27 21:32:32，号码与生肖一致，但这不是官方或监管认证。361候选（修订6首期）展示中2/5'
            '（Top馬未中、二肖馬＋猴 0/2、三肖 2/3，替补羊命中，无栏完整），复盘、多维度市面审计复测（含folk分区）、K=7走势更新与修订7见下；'
            '2026362现展示为2026-12-28的条件候选（探索性、事后、非预注册），首用修订7'
            '（统一排序保留，五码缺席者按缺席长拆分、gap≥3降入并列档，布局不变，记录于 2026361-strategy-correction.json），截点为 K=4 之后状态、排序无已测优势已披露。'
            '361及更早的候选、结算与SHA清单分别留存，未回写。</p>')
n = html.count(old_head)
assert n == 1, f'obs index head: {n}'
html = html.replace(old_head, new_head, 1)

s_i = html.find('<h2>2026361条件候选（探索性人工方案；非官方；修订6 首期）</h2>')
assert s_i != -1, 'obs index current card'
sec_start = html.rfind('<section class="card">', 0, s_i)
sec_end = html.find('</section>', s_i) + len('</section>')
new_cards = f'''<section class="card">
<h2>2026362条件候选（探索性人工方案；非官方；修订7 首期；K4 截点）</h2>
<p><strong>当前候选：</strong>六肖池馬、鼠、牛、虎、羊、龍；Top馬；A鼠、B牛、C虎、D羊；二肖馬＋鼠；三肖馬＋牛＋虎；展示馬、鼠、牛、虎、羊；龍替补。与361相比 猴、蛇 退出、虎、龍 进入，替补羊→龍；<b>规则换为修订7</b>：统一档位排序保留，档内第一键把五码缺席者按缺席长拆为fgap1/fgap2/fgap3p（gap≥3降入并列档），本截点馬gap1未触发、名单与修订6相同，pair=Top+A、triple=Top+B+C 布局不变。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="muted">触发：361 K=4（05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛，两期K7之后急收敛）→ 截点为K4之后状态，分层回放显示该状态排序无优势（修订7 2.2569 vs 均匀 2.2946），名单照统一排序给出并披露。361 结算 Top未中、展示2/5（鼠、牛）、替补羊命中、池外开虎，无栏完整。多维审计复测（2405期对）：folk十分区与频次三窗口仍全平坦；新拆分 fgap 单调（.6017/.5584/.4706/.4355）采纳入修订7，五项更细切分否决。与361开奖重合展示4个身份（鼠牛虎羊）已披露，系K4截点在场占优的副产品。走前向回放 2405 个期对：修订7 2.5002 vs 均匀 2.3640（与修订6差+0.0075，噪声内），<b>不构成预测优势</b>。</p>
<ul><li><a href="2026362-index.html">362说明页</a> · <a href="2026361-settlement.md">361复盘与362完整分析</a> · <a href="2026362-candidate.json">候选JSON</a> · <a href="2026362-analysis-audit.json">机器审计</a> · <a href="2026361-strategy-correction.json">修订7纠正记录</a> · <a href="2026362-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026361结果与结算（Top未中，展示2/5，无栏完整）</h2>
<p>用户截图：05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛（四身份 <b>K=4</b>，继359/360两期K7之后；与360重复 虎、鼠、牛 3个，新面孔 羊；虎、羊、牛各2球）。361候选（修订6首期）：Top馬 <b>未中</b>（連缺席）；二肖馬＋猴 0/2（猴连3后两期皆缺席）；三肖馬＋鼠＋牛 2/3；展示 <b>2/5</b>（鼠、牛）、21码中3个（期望3.00）；六肖池 3/6、25码中5个（期望3.57）；替补羊命中（2球）；D位蛇再漏。开出的虎在池外。</p>
<p class="muted">47期已发布名单：展示均值{tr['display_identity_hits_mean']:.3f}（均匀{tr['uniform_null_mean']:.3f}），Top {tr['top_hit_rate']*100:.1f}%，二肖完整{tr['pair_full_rate']*100:.1f}%、三肖完整{tr['triple_full_rate']*100:.1f}%；槽位——五码位{fa['tier_slots_of_published_columns']['five_code']['hits']}/{fa['tier_slots_of_published_columns']['five_code']['present']}、连≥2单球位{fa['tier_slots_of_published_columns']['streak2p_single']['hits']}/{fa['tier_slots_of_published_columns']['streak2p_single']['present']}撑住，并列位{fa['tier_slots_of_published_columns']['tie_present']['hits']}/{fa['tier_slots_of_published_columns']['tie_present']['present']}、缺席≥4位{fa['tier_slots_of_published_columns']['gap4p']['hits']}/{fa['tier_slots_of_published_columns']['gap4p']['present']}、D位{len(d_records)-d_misses}/{len(d_records)}（354–359连漏6期后360命中、361再漏）；47期反事实 完整栏{fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}/全空{fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']} → 新布局{fa['layout_counterfactual']['L2_revision3']['completed_columns_total']}/{fa['layout_counterfactual']['L2_revision3']['zero_column_lists']}。K=7走势更新、多维市面审计复测（含folk分区）与修订7依据见 2026362-index.html 与 2026361-strategy-correction.json。</p>
<ul><li><a href="2026361-settlement.md">361复盘与362分析</a> · <a href="2026361-settlement.json">机器结算</a> · <a href="2026362-source-361.json">361来源记录</a> · <a href="2026362-source-crosscheck.json">第三方核对</a> · <a href="2026361-candidate.json">361候选（保留）</a></li></ul>
</section>'''
html = html[:sec_start] + new_cards + html[sec_end:]
p.write_text(html, encoding='utf-8')
print('patched observations/index.html')

# ==================================================== observations/README.md
old_h = '## 2026361条件候选（当前展示；非预注册；修订6 首期）'
new_block = f'''## 2026362条件候选（当前展示；非预注册；修订7 首期；K4 截点）

- 六肖池馬、鼠、牛、虎、羊、龍；Top馬；A=鼠、B=牛、C=虎、D=羊；二肖馬＋鼠；三肖馬＋牛＋虎；展示馬、鼠、牛、虎、羊；龍替补。展示21码／池25码。
- **修订7（记录于 2026361-strategy-correction.json）**：统一档位排序与布局保留；档内第一键新增把五码缺席者按缺席长拆为 fgap1（缺席1期，条件率.6017）/ fgap2（.5584）/ fgap3p（≥3期，.4706/.4355，降入并列档）。依据：fgap 单调且前后半程各自单调；回放与修订6差+0.0075（噪声内），属条件率细化非已测增益。本截点馬 gap1 未触发降档，名单与修订6 相同。市面维度（频次三窗口、家禽野兽、五行、六冲、号码结构、folk十分区）复测全平坦、只审计不进键；五项更细切分同批否决。事后、探索性、不声称预测优势；**截点为 K=4 之后状态，该状态回放显示排序无优势（修订7 2.2569 vs 均匀 2.2946）**。
- 触发：361 K=4 → 馬（fgap1）Top、鼠（连3·单球）A、牛（多球·连3）B、虎（多球·连2）C、羊（s1ret1）D、龍（gap1）替补；蛇猴（gap1）、鷄豬（gap2）、狗（gap4）、兔（gap5）殿后。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2405个期对：修订7 2.5002 vs 均匀2.3640（修订6 2.4927；K7后 2.5627 vs 2.4057、K4后 2.2569 vs 2.2946），**不构成预测优势**。共因全是 Top：馬不开则二三肖同空（统一布局 P全空 {1-lay0['P_any_column']:.4f}）。
- [说明页](2026362-index.html) · [361复盘与362完整分析](2026361-settlement.md) · [候选JSON](2026362-candidate.json) · [机器审计](2026362-analysis-audit.json) · [修订7纠正记录](2026361-strategy-correction.json) · [冻结记录（非预注册）](2026362-freeze-record.json)。

## 2026361条件候选（已按361结算：展示2/5；修订6 首期，历史记录）'''
repf(OBS / 'README.md', 'obs readme current section', old_h, new_block)

repf(OBS / 'README.md', 'obs readme 361 settlement note',
     '## 2026361条件候选（已按361结算：展示2/5；修订6 首期，历史记录）\n',
     '''## 2026361已按361结算（展示2/5；修订6 首期，历史记录）

- 结果 `05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛`（K=4，继359/360两期K7之后急收敛；用户截图，第三方年度接口同源，非官方认证）。361候选（修订6首期）：Top馬未中（连缺席）、二肖馬＋猴 0/2、三肖馬＋鼠＋牛 2/3、展示 **2/5**（鼠、牛；21码中3个，期望3.00）、六肖池 **3/6**（25码中5个，期望3.57）、替补羊命中（2球）；D位蛇再漏；池外开出 虎（2球）；没有任何一栏完整。
- 失利归因（Top落空连带二三肖、A猴连3后两期皆空、替补羊中池外开虎）与两块分析 → [2026361-settlement.md](2026361-settlement.md) / [2026362-index.html](2026362-index.html)：K=7 走势更新（330次事件，K7再现 18.48%，360→361落K4演示不连发边界）；多维市面审计复测（2405期对：遗漏/连期/球数/回归间隔方向不变，fgap 新拆分单调采纳，频次三窗口/家禽野兽/五行/六冲/号码结构/folk十分区复测平坦；五项更细切分否决）。据此出修订7。
- 47期（2026309–2026361）失利量化：展示均值2.660 vs 均匀2.456；最近8期均值2.375 vs 均匀2.500（为负）；槽位——五码位 27/41、连≥2单球位 36/61 撑住，并列位 16/40、缺席≥4位 0/10、D位 18/41（354–359连漏6期，360命中，361再漏）；47期反事实 旧布局完整栏43/全空13 → 新布局54/18（361两布局同空）。

## 2026361条件候选（历史记录；修订6 首期）
''')

# ==================================================== root README.md
p = ROOT / 'README.md'
h = p.read_text(encoding='utf-8')
old_lead = h[h.find('这是GitHub Pages静态站点。'):]
old_lead = old_lead[:old_lead.find('\n\n')]
new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
            '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
            '[2026362候选与361复盘](https://fffsw.github.io/zodiac-trend/observations/2026362-index.html)。'
            '走势图已追加用户截图提供的361结果（05虎、31鼠、24羊、06牛、17虎、12羊 + 30牛；只有4个不同身份 → K=4，'
            '继359/360两期K7之后；第三方年度历史接口在期号、顺序、生肖与时间上一致，与2412期历史文件同源，非官方认证），日期标作手工未核验；'
            '原始CSV不覆盖。361候选（修订6首期）展示中2/5、无栏完整（Top馬未中），多维审计复测后已出修订7：'
            '统一排序保留、五码缺席者按缺席长拆分（fgap1/fgap2/fgap3p，gap≥3降入并列档），folk分区复测排除（2026362为修订7首期，2026-12-28；截点K=4之后、排序无已测优势已披露），不保证命中，也不是可信赛前时间戳。')
assert h.count(old_lead) == 1, 'root lead'
h = h.replace(old_lead, new_lead, 1)

old_hist = '## 历史数据（2411期，2020130–2026360）'
new_hist = '## 历史数据（2412期，2020130–2026361）'
assert h.count(old_hist) == 1, 'root hist head'
h = h.replace(old_hist, new_hist, 1)
old_csv = ('- [observations/macaujc2-history-2020130-2026360.csv](observations/macaujc2-history-2020130-2026360.csv)：'
           '**2411 期**（2020130–2026360，含360追加行；360来自用户截图）；此前 2410 期版本 '
           '[macaujc2-history-2020130-2026359.csv](observations/macaujc2-history-2020130-2026359.csv) 及更早版本保留不覆盖。')
new_csv = ('- [observations/macaujc2-history-2020130-2026361.csv](observations/macaujc2-history-2020130-2026361.csv)：'
           '**2412 期**（2020130–2026361，含361追加行；361来自用户截图）；此前 2411 期版本 '
           '[macaujc2-history-2020130-2026360.csv](observations/macaujc2-history-2020130-2026360.csv) 及更早版本保留不覆盖。')
assert h.count(old_csv) == 1, 'root csv bullet'
h = h.replace(old_csv, new_csv, 1)
old_stat = ('- 统计口径（2411 期）：每期不同生肖均值 5.6752；相邻期重肖均值 2.7539；四码肖上一期出现→次期再现约 46~47%、'
            '缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 5.97%、其后 K=4 连锁概率 10.42%，'
            '恰为7个身份（K=7）占 13.69%、其后 K=7 连锁概率 18.54%（均为样本内观察，见复盘）。')
new_stat = (f'- 统计口径（2412 期）：每期不同生肖均值 5.6745；相邻期重肖均值 2.7540；四码肖上一期出现→次期再现约 46~47%、'
            f'缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 6.01%、其后 K=4 连锁概率 {k4_p4*100:.2f}%，'
            f'恰为7个身份（K=7）占 13.68%、其后 K=7 连锁概率 {k7_p7*100:.2f}%（均为样本内观察，见复盘）。')
assert h.count(old_stat) == 1, 'root stat bullet'
h = h.replace(old_stat, new_stat, 1)

old_sec = '## 2026361条件候选（当前展示；修订6 首期）'
new_sec = f'''## 2026362条件候选（当前展示；修订7 首期；K4 截点）

- 六肖池**馬、鼠、牛、虎、羊、龍**；Top**馬**；A鼠/B牛/C虎/D羊；二肖**馬＋鼠**；三肖**馬＋牛＋虎**；展示五肖**馬、鼠、牛、虎、羊**；**龍**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['pool_codes_sorted'])}`。
- **修订7（本版换规则，记录于 2026361-strategy-correction.json）**：① 保留修订6统一档位排序与 pair=Top+A、triple=Top+B+C 布局，K4页面填充分支维持退役；② 档内第一键把五码缺席者按缺席长拆分（fgap1缺席1期条件率.6017 / fgap2 .5584 / fgap3p≥3期 .4706/.4355降入并列档，前后半单调）；③ folk生肖分区与频次三窗口复测仍全平坦，五项更细切分同批否决，不进排序。事后、探索性、不声称预测优势（与修订6回放差+0.0075，噪声内）；**截点为K=4之后状态，该状态排序无已测优势**，名单已经过脚本断言复现361名单（馬gap1未触发降档）。
- 与361相比：保留馬、鼠、牛；去掉猴、蛇；新增虎、龍；替补羊→龍；二肖馬猴→馬鼠；三肖馬鼠牛→馬牛虎。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2405个期对：修订7 2.5002 vs 均匀2.3640（修订6 2.4927；K7后 2.5627 vs 2.4057、K4后 2.2569 vs 2.2946）——**不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开则二三肖同空；展示与361开奖重合 4 个身份（鼠牛虎羊）系K4截点在场占优的副产品，轮换期将大面积落空，不包装成重号优势。
- [362说明页](observations/2026362-index.html) · [361复盘与362完整分析](observations/2026361-settlement.md) · [候选JSON](observations/2026362-candidate.json) · [机器审计](observations/2026362-analysis-audit.json) · [修订7纠正记录](observations/2026361-strategy-correction.json) · [冻结记录（非预注册）](observations/2026362-freeze-record.json) · [SHA清单](observations/2026362.sha256)。

## 2026361已按361结算（展示2/5；修订6 首期，历史记录）

- 用户截图结果：`05虎、31鼠、24羊、06牛、17虎、12羊 + 30牛`（图上只有号码与生肖；第三方年度接口给出期号2026361与 2026-12-27 21:32:32，与仓库历史同源，非官方认证）。只有4个不同身份 → **K=4**（继359/360两期K7之后）；与360重复 虎、鼠、牛 3个身份，新面孔 羊；虎、羊、牛各2球。
- 361候选结算：Top馬 0/1（连缺席）；二肖馬＋猴 0/2；三肖馬＋鼠＋牛 2/3；展示五肖 **2/5**（鼠、牛）、21码中3个（期望3.00）；六肖池 **3/6**、25码中5个（期望3.57）；替补羊命中（2球）；D位蛇再漏——开出的 虎 全在池外；没有任何一栏完整。
- 失利归因（Top落空连带二三肖、A猴两期皆空、替补羊中池外开虎）与两块分析见 [observations/2026361-settlement.md](observations/2026361-settlement.md)：**K=7 走势更新**（330次事件：K7再现 18.48% vs 基线13.68%、下期K均值5.7758 vs 5.6745、K7后档位排序样本内增益保留 修订7 2.5667 vs 2.4066 前后半同正、360→361落K4演示边界）；**多维市面审计复测**（fgap新拆分单调采纳，遗漏单调↓、球数单调↓、连3>连2、retgap单调 有方向；频次三窗口/家禽野兽/五行/六冲/号码结构/folk十分区复测平坦，五项更细切分否决）。据此出修订7。
- 47期（2026309–2026361）失利量化：展示均值 2.660 vs 均匀 2.456（最近8期 2.375 vs 2.500 为负）；槽位——五码位 27/41、连≥2单球位 36/61 撑住，并列位 16/40（40.0%）、缺席≥4位 **0/10**、D位 18/41（354–359连漏6期，360命中，361再漏）；47期反事实：旧布局完整栏 43/全空 13，新布局 54/18。

## 2026361条件候选（历史记录；修订6 首期）'''
assert h.count(old_sec) == 1, 'root 360 sec'
h = h.replace(old_sec, new_sec, 1)
p.write_text(h, encoding='utf-8')
print('patched README.md')

# ==================================================== pre-registration README
p = ROOT / 'pre-registration' / 'README.md'
h = p.read_text(encoding='utf-8')
old_pr = '## 2026361条件候选登记（非预注册）'
new_pr = f'''## 2026362条件候选登记（非预注册）

- 截点2026361，目标2026362；六肖馬、鼠、牛、虎、羊、龍；Top馬；二馬＋鼠；三馬＋牛＋虎；展示馬、鼠、牛、虎、羊；龍替补；展示21码／池25码。
- 未创建2026362方法预注册：本版换为**修订7**（统一档位排序保留，档内第一键把五码缺席者按缺席长拆分fgap1/fgap2/fgap3p、gap≥3降入并列档；pair=Top+A、triple=Top+B+C 不变；记录于 2026361-strategy-correction.json），属361结果公布后的事后修正，无样本外地位；截点为K=4之后状态，回放该状态下排序无优势（修订7 2.2569 vs 均匀 2.2946）、K7后样本内保留 2.5627 vs 2.4057，与修订6差+0.0075噪声内，修订7明确不声称预测优势；市面维度（频次三窗口/遗漏追冷/家禽野兽/五行/六冲/号码结构/folk十分区）复测平坦或与本史相反，不进排序。[候选](../observations/2026362-candidate.json) · [机器审计](../observations/2026362-analysis-audit.json) · [361复盘与362分析](../observations/2026361-settlement.md) · [修订7](../observations/2026361-strategy-correction.json)。
- 361及更早的候选、结算、冻结记录与SHA清单均未覆盖。

## 2026361条件候选登记（非预注册；已按361结算）'''
assert h.count(old_pr) == 1, 'pr 360 head'
h = h.replace(old_pr, new_pr, 1)
p.write_text(h, encoding='utf-8')
print('patched pre-registration/README.md')

# ==================================================== archive release README
arc_dir = OBS / 'archive' / '2026362-release'
arc_dir.mkdir(parents=True, exist_ok=True)
arc_readme = f'''# 2026362 发布快照（对应远端 8db9453 / Actions #119 Success 时的线上文件）

本目录存放 **2026361 关闭时刻**（2026-12-27，2026361 发布后、2026362 未上线前）的线上关键文件副本，供回溯核对；文件未被 2026362 覆盖（2026362 是新的追加发布）。

## 快照内容

- `live-files-at-361-close/`：2026361 发布后的 zodiac_trend.html、observations/index.html、observations/README.md、README.md、pre-registration/README.md。
- `live-files-at-361-close.sha256`：快照文件的 sha256。

## 2026361 结果与 2026362 候选（本发布）

- 2026361：`05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛`（K=4，继两期K7之后；用户截图转录，第三方年度接口同源，非官方认证）。361候选（修订6首期）：Top馬未中、二肖馬＋猴 0/2、三肖馬＋鼠＋牛 2/3、展示 2/5、六肖池 3/6、21码中3个、替补羊命中；无栏完整，池外开虎。
- K=7 走势更新、多维市面审计复测（含folk分区复测：全部平坦不进排序；fgap新拆分单调采纳；五项更细切分否决）与修订7 → [../../2026361-settlement.md](../../2026361-settlement.md)；机器档 [../../2026361-strategy-correction.json](../../2026361-strategy-correction.json)。
- 2026362 候选：Top馬；展示 馬、鼠、牛、虎、羊；龍替补；二肖馬＋鼠；三肖馬＋牛＋虎；六肖池 馬、鼠、牛、虎、羊、龍。详见 [../../2026362-index.html](../../2026362-index.html)。

## 边界

- 快照非官方认证；2026362 为事后探索性候选（非预注册），截点为 K=4 之后状态、排序无已测优势已披露，不声称预测优势。
'''
(arc_dir / 'README.md').write_text(arc_readme, encoding='utf-8')
print('wrote observations/archive/2026362-release/README.md')

# ================================================================== verify
h = CHART.read_text(encoding='utf-8')
assert h.count('[2026361,') >= 1
assert '新澳门 2026096–2026361 · 266期数据' in h
assert '362条件候选（依据361）' in h
# 2026361 decision entry: pool indices 馬=6,鼠=0,牛=1,虎=2,羊=7,龍=4
assert '"2026361":{"U":[6,0,1,2,7,4]' in h
assert h.count('362条件候选（依据361）') >= 1
print('verified chart')

print('render ok')
