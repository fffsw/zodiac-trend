#!/usr/bin/env python3
"""Render the 2026361 release: append 2026360 to the chart, write the 360
settlement / K=7 aftermath / multi-dim market audit (incl. folk partitions) /
rev6 correction / 361 candidate docs, and patch the index pages and READMEs.

Inputs:
  observations/2026361-candidate.json         next-candidate record (target 2026361)
  observations/2026361-analysis-audit.json    states/ranking at 361, track record (46
                                              lists), failure audit, layout baselines,
                                              k4/k7 aftermath, multi-dim market audit
  observations/2026360-settlement.json        2026360 settlement
  observations/2026360-strategy-correction.json  rev6 (retgap-split subklass refinement)

Outputs:
  observations/2026360-settlement.md          360复盘 + K=7走势 + 多维审计（folk分区） + 修订6 + 361条件候选
  zodiac_trend.html                           patched (2026360 row + 2026360 decision key)
  observations/2026361-index.html
  observations/index.html, observations/README.md, README.md,
  pre-registration/README.md                  patched (current sections)
  observations/archive/2026361-release/README.md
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

sel = _norm(rd('2026361-candidate.json')['selection'])
s = rd('2026360-settlement.json')
audit = rd('2026361-analysis-audit.json')
corr = rd('2026360-strategy-correction.json')

tr = audit['track_record_published_lists']
ct = audit['class_table_era_corrected']
fivep = audit['five_code_pooled']
wlk = audit['walk_forward']
stt = audit['state_after_2026360']
rng = audit['ranking_at_2026361']
lay = audit['layout_baselines']
exc = audit['expected_identities_hit_2026360']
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
if '[2026360,' not in html:
    old_row = '[2026359,"12/25",[11,12,46,19,25,30],[8,7,9,0,6,1],20,11]'
    new_row = (old_row +
               ',[2026360,"12/26",[7,13,27,14,18,11],[0,6,4,5,1,8],17,2]')
    rep('chart row', old_row, new_row)
    rep('chart header',
        '新澳门 2026096–2026359 · 264期数据',
        '新澳门 2026096–2026360 · 265期数据')
    rep('chart banner',
        '人工方案展示 · 360条件候选（依据359）·六肖含替补·无摇号',
        '人工方案展示 · 361条件候选（依据360）·六肖含替补·无摇号')
    old_dec = ('"2026359":{"U":[6,11,8,9,5,7],"top":6,"A":11,"B":8,"C":9,"D":5,'
               '"pair":[6,11],"triple":[6,8,9],"top_overlap_mode":"coverage"}};')
    new_dec = ('"2026359":{"U":[6,11,8,9,5,7],"top":6,"A":11,"B":8,"C":9,"D":5,'
               '"pair":[6,11],"triple":[6,8,9],"top_overlap_mode":"coverage"},\n'
               '  "2026360":{"U":[6,8,0,1,5,7],"top":6,"A":8,"B":0,"C":1,"D":5,'
               '"pair":[6,8],"triple":[6,0,1],"top_overlap_mode":"coverage"}};')
    rep('site decision 2026360', old_dec, new_dec)
    old_c = ('// 2026359键：360条件候选（2026-12-26），修订5（统一档位排序：档内按细分状态率、连期、'
             '上期球数、缺席长、页面顺序细排；K4页面填充分支退役；pair=Top+A、triple=Top+B+C 布局不变）。'
             'Top馬，A豬，B猴，C鷄，D蛇，羊替补；二肖馬＋豬，三肖馬＋猴＋鷄；'
             '依据见observations/2026359-settlement.md（359复盘、多维市面审计、K=7走势、修订5与360分析同文）。'
             '359结果由用户截图转录、第三方年度接口相符，非官方认证。')
    new_c = (old_c + '\n'
             '// 2026360键：361条件候选（2026-12-27），修订6（统一档位排序保留；档内首键把刚回归者按回归间隔拆为s1ret1/s1ret2p；'
             'K4页面填充分支维持退役；pair=Top+A、triple=Top+B+C 布局不变）。'
             'Top馬，A猴，B鼠，C牛，D蛇，羊替补；二肖馬＋猴，三肖馬＋鼠＋牛；'
             '依据见observations/2026360-settlement.md（360复盘、K=7走势、多维市面审计含folk分区实测、修订6与361分析同文）。'
             '360结果由用户截图转录、第三方年度接口相符，非官方认证。')
    rep('decision ledger comment', old_c, new_c)
    rep('userProvidedManual',
        '|| r[0]===2026359;',
        '|| r[0]===2026359 || r[0]===2026360;')
    rep('rowDateShown',
        "|| r[0]===2026359) ? '手工未核验'",
        "|| r[0]===2026359 || r[0]===2026360) ? '手工未核验'")
    print('chart patched: 265 rows')
else:
    print('chart already patched (265 rows)')

CHART.write_text(html, encoding='utf-8')
print('wrote zodiac_trend.html (265 rows)')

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
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026360"]}</td>'
    f'<td>{"中" if stt[z]["in_2026360"] else "未中"}</td></tr>'
    for z in sel['pool_zodiacs'])

rows_tier = ''.join(
    f'<tr><td>{z}</td><td>{stt[z]["tier_name"]}</td>'
    f'<td>{stt[z]["class"]}</td><td>{stt[z]["subklass"]}</td><td>{stt[z]["class_rate"]*100:.2f}%</td>'
    f'<td>{stt[z]["code_count_2026"]}码</td>'
    f'<td>{"上期开出" if stt[z]["streak"] else "上期缺席"}</td>'
    f'<td>{"连"+str(stt[z]["streak"])+"期" if stt[z]["streak"] else "距上"+str(stt[z]["gap"])+"期"}</td>'
    f'<td>{stt[z]["balls_in_2026360"]}球</td><td>{stt[z]["freq10"]}</td></tr>'
    for z in [x['zodiac'] for x in rng])

rows_rank = ''.join(
    f'<tr><td>{x["rank"]}</td><td>{x["zodiac"]}</td><td>{x["tier"]}</td>'
    f'<td>{x["tier_name"]}</td><td>{x["class"]}</td><td>{x["subklass"]}</td>'
    f'<td>{x["subklass_rate"]*100:.2f}%</td><td>{x["class_rate"]*100:.2f}%</td>'
    f'<td>{x["streak"]}</td><td>{x["absence_len"]}</td><td>{x["balls_in_2026360"]}</td>'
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

# per-column slot audit for 360: selection-time slot = tier at the 359 cutoff (360 candidate tier table);
# outcome = identity in the 360 draw
_c360 = rd('2026360-candidate.json')
_tt360 = _c360['tier_table_after_2026359']
_out360 = set(s['distinct_identities'])

def _slot360(z):
    _tt = _tt360[z]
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
    f'<tr><td>{z}</td><td>{_slot360(z)}</td><td>{_tt360[z]["balls_in_2026359"]}</td>'
    f'<td>{"中" if z in _out360 else "未中"}</td></tr>'
    for z in _c360['selection']['display_zodiacs'] + _c360['selection']['reserve_zodiacs'])

rows_excl = ''.join(
    f'<tr><td>{z}</td><td>{_slot360(z)}</td><td>{_tt360[z]["balls_in_2026359"]}</td>'
    f'<td>{"中" if z in _out360 else "未中"}</td></tr>'
    for z in ['鼠', '牛', '龍', '虎', '狗', '兔'])

def _cls_rows(src, ke, kl):
    return ''.join(
        f'<tr><td>{k}</td><td>{v["hits"]}/{v["trials"]} ({v["rate"]*100:.1f}%)</td>'
        f'<td>{src[ke].get(k, {}).get("rate", 0)*100:.1f}%</td>'
        f'<td>{src[kl].get(k, {}).get("rate", 0)*100:.1f}%</td></tr>'
        for k, v in src[ke.replace('_early_half', '')].items())

k7_cls_rows = _cls_rows(k7, 'class_rates_after_K7_early_half', 'class_rates_after_K7_late_half')
k4_cls_rows = _cls_rows(k4, 'class_rates_after_K4_early_half', 'class_rates_after_K4_late_half')

# changes vs prior candidate (360)
d359 = _norm(json.loads((OBS / '2026360-candidate.json').read_text(encoding='utf-8'))['selection'])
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
md = f"""# 2026360复盘与 多维走势审计（folk分区实测） · 2026361条件候选（修订6）

## 1. 2026360开奖

`07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎`（期号 2026360、时间 2026-12-26 21:32:32）

- 顺序即网站列顺序；`+` 后为特码。七个号码生肖互不相同 → **K=7**（与上期 359 同为 K=7，连续两期七身份全不同）。
- 与359已开身份（猴、羊、鷄、鼠、馬、牛、豬）重复 鼠、馬、牛、猴 4 个；新面孔 龍、蛇、虎 3 个。特码 17虎 本身也是本期第 7 个不同身份。
- 来源与边界：号码+生肖转录自用户 2026-12-27 的截图（图上只有号码与生肖，没有期号与开奖时间）；期号与时间来自第三方年度历史接口，号码与生肖与截图一致，与仓库历史文件同源。**非官方或监管认证。**

## 2. 360候选逐项结算（机器档 `2026360-settlement.json`；修订5 首期）

| 栏位 | 候选 | 身份命中 | 球命中 |
|---|---|---|---|
| Top 单肖 | {setl["top_zodiac"]} | {f"<b>{setl['pair_identity_hit_count']}/2</b>" if False else ("1/1" if setl["top_hit"] else "0/1")} | {setl["top_number_hits"] or "—"} |
| 二肖（pair=Top+A） | {'＋'.join(setl["pair_zodiacs"])} | {setl["pair_identity_hit_count"]}/2 | {setl["pair_ball_hits"]} |
| 三肖（triple=Top+B+C） | {'＋'.join(setl["triple_zodiacs"])} | {setl["triple_identity_hit_count"]}/3 | {setl["triple_ball_hits"]} |
| 展示五肖 | {'、'.join(setl["display_zodiacs"])} | **{setl["display_identity_hit_count"]}/5** | {setl["display_number_hit_count"]}/{setl["display_code_count"]}（均匀期望 {setl["display_number_hit_expectation_uniform"]:.2f}） |
| 六肖池（五肖＋替补） | {'、'.join(setl["pool_zodiacs"])} | **{setl["pool_identity_hit_count"]}/6** | {setl["pool_number_hit_count"]}/{setl["pool_code_count"]}（均匀期望 {setl["pool_number_hit_expectation_uniform"]:.2f}） |
| 替补 | {setl["reserve_zodiacs"][0]} | {"命中" if setl["reserve_identity_hits"] else "未中"} | {setl["reserve_number_hits"] or "—"} |

**结果：Top 命中，展示 3/5、六肖池 3/6。** 命中的是 Top 馬（特码 13，单码命中）、B 位猴（11）、D 位蛇（14，终结 354–359 的 D 槽六连未中）；A 位豬与 C 位鷄、替补羊全部缺席。均匀基线（7/49、按码数精确）下展示命中身份数期望 {exp_disp:.4f}、池 {exp_pool:.4f}，实际均为 3.0000（身份口径略高于期望；球口径显示 3/21 vs 期望 3.00 恰在均值）。注意 K=7 时展示五肖命中身份数的均匀期望按 K/12 粗略近似为 2.9167——身份期望本质上取决于本期 K，而不是选肖规则的优劣。

## 3. 360为什么中这3个（槽位归因）

360 是修订5（统一档位排序）的首期，槽位逐个对账（选时槽位为 359 截点状态）：

**进池的 6 个身份（中了 3 个）：**

| 身份 | 选时槽位 | 359球数 | 360 |
|---|---|---|---|
{rows_col}

**未进池的 6 个身份（开了 4 个）：**

| 身份 | 选时槽位 | 359球数 | 360 |
|---|---|---|---|
{rows_excl}

要点：

1. **A 位豬落空（连 3 期者未再现）**：豬在 357–359 连开三期后 360 缺席；修订5 档内以连期长短排 A，单期看是本轮最大落空槽。历史上连开 3 期的次期率（见 §5）高于连 2 期，但这只是样本内方向，单期落空不构成反证、单期命中也不构成证明。
2. **池外重复开出 2 个（鼠、牛）**：鼠在 359 截点属 T5 缺席≥4 期殿后、牛属 T4，360 双双开出；与 359 的「鼠、羊冷位反开」同类，波动而非规律翻转——§5 的连续遗漏表恰恰显示缺席越久次期率越低。
3. **D 位蛇命中、终结六连未中**：蛇在 359 截点为刚回归者（retgap1），修订5 以细分率把它排在并列档前列列 D，360 开出。D 槽 40 期累计仍为 22 未中 / 18 命中、最弱展示位（见 §6）；本期命中不改变该记录的解读。
4. **Top 馬继续命中**：五码肖在场档（该档全历史次期率 57.79%，见 §5）连续兑现，这是本期唯一结构性锚项；但注意五码优势本身约一半是码数结构（5/49 vs 4/49），见机器档口径。

事后反事实（仅作归因透明，不作规则证据）：360 若按修订5 在 360 截点的排序（即本版给 361 的顺序），展示将为 馬、猴、鼠、牛、蛇，360 当期会中其中 5 个身份（馬、猴、鼠、牛、蛇全中）——这是用当期结果回看排序的典型后视偏差，列出仅为说明截点状态变化如何改变名单，不证明任何规则。修订6 的依据是全历史条件率（§5），不是这一期。

## 4. 历史走势：七个生肖全不同（K=7）之后

口径：仓库 2411 行（2020130–2026360）中可判定的相邻期对；K=上期不同身份数。K=7 事件 **{k7_events} 次，占历史 {k7_share*100:.2f}%**（回放样本 {k7_h1['n']}，含最新 359→360 这期连续 K7）。本节与前两期的 K=4 分析同口径对照。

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
- 非机械观察：**K=7 本身略更易连续出现（{k7_p7*100:.2f}% vs 基线 {k7_p7_all*100:.2f}%）**，且下期 K 均值 {k7_h1['next_K_mean']:.4f} 高于全体 {k7_base['next_K_mean']:.4f}。最新一期（359→360）正是 K7 连发，与 18.54% 的历史连发率在同一量级。与上期 K=4 的"自身再现 10.42% vs 基线 5.98%"同向，属同一类弱持续性样本内观察，未经多重比较校正，不作预测承诺。
- 最近一次 K=4 是 358：K=4 之后下期为 K=7 的比例 {k4_p7after*100:.2f}%（144 次 K4 事件的分布，见机器档），与基线约 13.7% 无可辨差异；"K4 后跳到 K7"在历史上并不罕见，360 再次 K7 也不构成状态切换证据。

### 4.2 K=7 之后的档位命中率（全体 / 前半 / 后半）

| 档位类 | K7后全体 | 前半 | 后半 |
|---|---|---|---|
{k7_cls_rows}

读法：档位排序在 K7 之后**保持**——五码在场 {k7['class_rates_after_K7']['five_present']['rate']*100:.1f}% 居首、连≥2·单球 {k7['class_rates_after_K7']['4present_streak2p_single']['rate']*100:.1f}% 次之、缺席≥4期 {k7['class_rates_after_K7']['4absent_gap4p']['rate']*100:.1f}% 垫底，与全体排序一致，两个半程方向相同。这与 K=4 之后"前后半符号翻转"的图景恰好相反。

### 4.3 K=7 之后跑档位规则（回放，与 §6 同口径）

| 口径 | 规则命中均值 | 均匀基线 | 差 |
|---|---|---|---|
| 全体之后（K=7，{k7_rule['rev6']['all']['n']} 期对，修订6） | {k7_rule['rev6']['all']['mean']:.4f} | {k7_rule['rev6']['all']['null']:.4f} | {k7_rule['rev6']['all']['diff']:+.4f} |
| K=7 后前半（修订6） | {k7_rule['rev6']['early']['mean']:.4f} | {k7_rule['rev6']['early']['null']:.4f} | {k7_rule['rev6']['early']['diff']:+.4f} |
| K=7 后后半（修订6） | {k7_rule['rev6']['late']['mean']:.4f} | {k7_rule['rev6']['late']['null']:.4f} | {k7_rule['rev6']['late']['diff']:+.4f} |
| K=7 后全体（修订5，对照） | {k7_rule['rev5']['all']['mean']:.4f} | {k7_rule['rev5']['all']['null']:.4f} | {k7_rule['rev5']['all']['diff']:+.4f} |
| K=7 后全体（修订3 页面顺序，对照） | {k7_rule['rev3page']['all']['mean']:.4f} | {k7_rule['rev3page']['all']['null']:.4f} | {k7_rule['rev3page']['all']['diff']:+.4f} |
| K=7 后全体（修订4 页面填充，对照） | {k7_rule['pagefill']['all']['mean']:.4f} | {k7_rule['pagefill']['all']['null']:.4f} | {k7_rule['pagefill']['all']['diff']:+.4f} |

**结论：K=7 状态下档位排序的样本内增益保留**（修订6 +{k7_rule['rev6']['all']['diff']:.4f}，前后半 +{k7_rule['rev6']['early']['diff']:.4f} / +{k7_rule['rev6']['late']['diff']:.4f}，同正号；修订6 与修订5 在 K7 后差仅 {k7_rule['rev6']['all']['mean']-k7_rule['rev5']['all']['mean']:+.4f}）。注意这是同历史内样本回放（档位率由同一段历史估计），不是样本外证据；量级约 +0.16 身份/期，远低于逐期波动（见 §6）。

## 5. 多维度市面方法审计（本轮：市面常见方法 + folk 生肖分区逐项实测）

市面六合彩分析常见维度（本轮联网检索其公开方法清单后，逐项在本仓库 2404 个同纪元期对上实测）：冷热频次（近10/20/30期出现次数）、遗漏值与"饱和度"、家禽 vs 野兽、天肖/地肖、阴阳肖、单笔/双笔、红蓝绿肖、吉美/凶丑、黑中/白边、男女肖、季节组、三合/六合分区、五行、六冲、红绿蓝波色轮动、连开与重号、奇偶/大小/和值/跨度/区间/尾数/连号结构。市面资料本身亦多声明开奖独立、冷号不会到期必开。下表只列**在同一历史中实测过的维度口径**（非五码肖身份、次期开出率）。

### 5.1 真正有描述信号的细化状态变量（修订6 采用）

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

刚回归者的回归间隔（retgap）——修订6 档内第一键即由此拆分：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_retgap}

连≥2·单球档内再切分（档内排序依据）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_within}

读法：缺席越久率越低（gap1 {mdim['gap_continuous_nonfive']['1']['rate']*100:.2f}% → gap≥8 {mdim['gap_continuous_nonfive']['8']['rate']*100:.2f}%），**"追冷号/遗漏到期"与本历史直接相反**；上期球数越少次期率越高（1球 > 2球 > 3球）；连开 2–3 期者高于刚回归者；档内连 3 期（{mdim['within_streak2p_single']['streak3']['rate']*100:.2f}%）> 连 2 期（{mdim['within_streak2p_single']['streak2']['rate']*100:.2f}%）；刚回归者内部，回归间隔 1 期的次期率（{mdim['retgap_streak1_nonfive']['retgap1']['rate']*100:.2f}%）高于间隔 2 期（{mdim['retgap_streak1_nonfive']['retgap2']['rate']*100:.2f}%）与 ≥3 期（{mdim['retgap_streak1_nonfive']['retgap3']['rate']*100:.2f}% / {mdim['retgap_streak1_nonfive']['retgap4']['rate']*100:.2f}%）——这正是修订6 把 streak1_return 拆为 s1ret1/s1ret2p 的依据（条件率 .4695 / .4553）。这些方向均为样本内、未校正多重比较。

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

- 频次整体上升主要是在场/连开状态的影子：**档内切分（连≥2·单球内）后 freq10 各档平坦**（见 5.1 表），freq20 在该档内的小样本档位亦无单调方向，freq30 各档亦平坦。窗口频次不重复计票，不进修订6排序键。
- **家禽/野兽**：非五码次期率 家禽 {mdim['pet_vs_wild_nonfive_next']['家禽']['rate']*100:.2f}% vs 野兽 {mdim['pet_vs_wild_nonfive_next']['野兽']['rate']*100:.2f}%；家禽个数 persistence 斜率（下期均值 {petp['next_by_prev']['0']:.2f}→{petp['next_by_prev']['6']:.2f}，相关 {petp['corr']:+.4f}）在选择噪声内。分类标签不进排序（361 展示的 家禽3/野兽2 只是状态排序的副产品，不是按类配额）。
- **五行**：金 {mdim['wuxing_nonfive_next']['金']['rate']*100:.1f}%、木 {mdim['wuxing_nonfive_next']['木']['rate']*100:.1f}%、水 {mdim['wuxing_nonfive_next']['水']['rate']*100:.1f}%、火 {mdim['wuxing_nonfive_next']['火']['rate']*100:.1f}%、土 {mdim['wuxing_nonfive_next']['土']['rate']*100:.1f}%——极差约 2.4 个百分点，多重比较下属噪声，不用。
- **六冲**：六对冲肖同开率均值 {chong['both_present_rate_mean_chong']*100:.2f}%，全部 66 对均值 {chong['both_present_rate_mean_all66_pairs']*100:.2f}%，无回避亦无抱团；冲对另一半次期出现率 {chong['opposite_next_given_partner_in_prev']*100:.2f}% vs 全体 {chong['opposite_next_overall']*100:.2f}%，无"冲开抑制"。六冲不进排序。
- **上期号码结构 → 下期结构**：奇偶各数自相关 {struct['odd_count']['corr']:+.4f}、大小（≥25）{struct['big_count_ge25']['corr']:+.4f}、红波 {struct['red_wave_count']['corr']:+.4f}、蓝波 {struct['blue_wave_count']['corr']:+.4f}、K→K {struct['prev_K_to_next_K']['corr']:+.4f}——全部接近零。和值/跨度/区间/尾数/连号同理未见可利用的自相关，本轮不逐一列表（思路与奇偶/大小相同：号码级结构不预测下期号码级结构）。

### 5.3 Folk 生肖分区（本轮按市面定义实测：全部平坦，不进排序）

按市面属性表定义逐组实测（非五码肖、次期开出率）：天肖=牛兔龍馬猴豬／地肖=鼠虎蛇羊鷄狗；阴性=鼠龍蛇馬狗豬／阳性=牛虎兔羊猴鷄；单笔=鼠龍馬蛇鷄豬／双笔=牛虎兔羊猴狗；红肖=馬兔鼠鷄／蓝肖=蛇虎豬猴／绿肖=羊龍牛狗；吉美=兔龍蛇馬羊鷄／凶丑=鼠牛虎猴狗豬；黑中=兔龍蛇馬羊猴／白边=鼠牛虎鷄狗豬；男肖=鼠牛虎龍馬猴狗／女肖=兔蛇羊鷄豬；季节组 春=虎兔龍／夏=蛇馬羊／秋=猴鷄狗／冬=鼠牛豬；三合=鼠龍猴|牛蛇鷄|虎馬狗|兔羊豬；六合=鼠牛|龍鷄|虎豬|蛇猴|兔狗|馬羊。

| 分区·组 | 命中/试验 | 次期率 |
|---|---|---|
{folk_md_rows}

读法：两组分区组间差 天肖/地肖 {mdim['folk_partitions']['天肖地肖']['rate_spread_pp']*100:.1f}pp、阴阳 {mdim['folk_partitions']['阴阳肖']['rate_spread_pp']*100:.1f}pp、单笔/双笔 {mdim['folk_partitions']['单笔双笔']['rate_spread_pp']*100:.1f}pp、吉美/凶丑 {mdim['folk_partitions']['吉美凶丑']['rate_spread_pp']*100:.1f}pp、黑中/白边 {mdim['folk_partitions']['黑中白边']['rate_spread_pp']*100:.1f}pp、男女肖 {mdim['folk_partitions']['男女肖']['rate_spread_pp']*100:.1f}pp；多组分区极差 红蓝绿肖 {mdim['folk_partitions']['红蓝绿肖']['rate_spread_pp']*100:.1f}pp、季节组 {mdim['folk_partitions']['季节组']['rate_spread_pp']*100:.1f}pp、三合 {mdim['folk_partitions']['三合']['rate_spread_pp']*100:.1f}pp、六合 {mdim['folk_partitions']['六合']['rate_spread_pp']*100:.1f}pp（每组约 4,800 次试验）。在同时考察十种分区的条件下全部落在聚类噪声内，前期「无定义不采用」的保留本期正式关闭：**有定义、已实测、结论是不使用**。家禽/野兽（§5.2）与五行同理。

## 6. 多期失利总结更新（46 期，{tr['periods'][0]}–{tr['periods'][1]}）

| 区间 | 期数 | 展示均值 | 均匀均值 |
|---|---|---|---|
{rows_blk}

**分布**：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}；Top 命中率 {tr['top_hit_rate']*100:.1f}%；二肖完整 {tr['pair_full_rate']*100:.1f}%；三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差：46 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、最近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}）。

**槽位拆解（46 期已发布名单，逐栏）：**

| 槽位类 | 命中/在位 | 命中率 |
|---|---|---|
{rows_stat}

- D 位（修订2的四码共因位遗产）：{len(d_records)} 期中漏 {d_misses}（含 354–359 连漏 6 期，360 命中终结），仍是展示位中最弱的一档。
- 全空列表 {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']} → 修订3布局 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']}；完整栏 {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']} → {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']}（46 期反事实，本轮更新；两布局 Top 单肖列相同 29）。
- 本版结论（机器档原话）：{fa['conclusion']}

**细化状态类（全历史同纪元期对，修订6排序键的依据）：**

| 细分状态类 | 命中/试验 | 次期率 |
|---|---|---|
{rows_fin}

**走前向回放（{wlk['transitions']} 期对）**：修订6 {rp_all['rev6']['mean']:.4f} vs 修订5 {rp_all['rev5']['mean']:.4f} vs 修订3页面顺序 {wlk['rule_mean_page_tiebreak']:.4f} vs 修订2自身基线 {wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}。**各排序口径之间差异在噪声内，不构成预测优势；352–360 的已公布结算维持不变（358 全灭、359 展示 2/5、360 展示 3/5 均已如实入账）。**

## 7. 策略纠正：修订6（刚回归者按回归间隔拆分；统一排序与布局不变）

依据 = §5 的细化状态实测（含 retgap 单调方向与 folk 分区正式实测）+ §4.3/§6 的按上期 K 分层回放。机器档 `2026360-strategy-correction.json`。

**改什么：**

1. **档内第一键拆分 streak1_return → s1ret1 / s1ret2p**：修订5 在档内先按合并细分率排序，刚回归者（上期出现、非五码/非连≥2 档）共用一个 .4620 的合并率。按刚回归间隔拆开后，间隔 ≤1 期者 .4695（高于同档 gap1 的 .4688）、间隔 ≥2 期者 .4553（低于 gap1），单调方向与 §5.1 的 retgap 表一致。修订6 的档内排序改为 ①细分率（含拆分后子类）②连期（上限3）③上期球数（少者先）④缺席长（短者先）⑤页面顺序。本期直接后果：并列档内 蛇（s1ret1）升至 D 位，排在 gap1 的羊（替补）之前；龙、虎（s1ret2p）则排在 gap1 组之后。
2. **市面 folk 分区与 freq20 窗口正式测试、结论排除**（§5.3、§5.2）：十种 folk 分区按市面定义实测全平坦，freq20 窗口在档内无方向，全部只审计、不进排序键。上一版「folk 无可回放定义」的保留至此关闭。
3. **回测披露（不夸大）**：修订6 全样本回放 {rp_all['rev6']['mean']:.4f} vs 修订5 {rp_all['rev5']['mean']:.4f}（差 {rp_all['rev6']['mean']-rp_all['rev5']['mean']:+.4f}）；K=7 后 {rp_k7['rev6']['mean']:.4f} vs {rp_k7['rev5']['mean']:.4f}（差 {rp_k7['rev6']['diff']-rp_k7['rev5']['diff']:+.4f}）；K=4 后 {rp_k4['rev6']['mean']:.4f} vs 均匀 {rp_k4['rev6']['null']:.4f}，仍在零线。修订6 是条件率口径的细化，**不是已测得的回测增益**；360 单期 D 位蛇命中亦不作为依据。

**不动什么（以及为什么）：**

- 五档结构与跨 K 统一排序不变：K=4 后（n=144）所有排序仍压在均匀基线（修订6 差 {rp_k4['rev6']['diff']:+.4f}，前后半翻号），修订4 的页面填充分支维持退役、不因 360 结果复活。
- Top 仍取五码肖：五码在场 {fa['finer_class_splits']['five_present']['rate']*100:.2f}%、缺席 {fa['finer_class_splits']['five_absent']['rate']*100:.2f}% 仍是最高两档，且与码数优势（5码 vs 4码）同向。
- 组合布局 pair=Top+A、triple=Top+B+C 不改：46 期反事实 完整栏 {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}（全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}），完整栏与全空的取舍本轮未变，不据此声称优势。361 布局在均匀 7/49 下完整栏期望 {lay0['expected_complete_columns']:.4f}（P_top {lay0['P_top']*100:.2f}%、P_pair {lay0['P_pair']*100:.2f}%、P_triple {lay0['P_triple']*100:.2f}%；任意一注全中 {lay0['P_any_column']*100:.2f}%）。
- 状态类命中率、走前向回放原样保留在机器审计里；358（全灭）、359（2/5）、360（3/5）的已公布结算不回写。

**性质**：修订6 是 360 结果公布后的事后修正、探索性方案。按状态分层回放：非 K4 期排序增益约 +0.13 身份/期（修订6 全体 {rp_all['rev6']['mean']:.4f} vs 均匀 {rp_all['rev6']['null']:.4f}；K7 后 {rp_k7['rev6']['mean']:.4f} vs {rp_k7['rev6']['null']:.4f}），K4 后为零——**所有口径都明确不声称样本外预测优势**，增益的量级也远小于逐期方差；不复活任何已否决的论证（近30%速率、按肖独立零假设、市场维度排序、folk 分区排序等一律不用）。

## 8. 2026361条件候选（修订6 首期；探索性、事后、非预注册）

**名单**：Top {sel["top_zodiac"]}；A {sel["A"]}、B {sel["B"]}、C {sel["C"]}、D {sel["D"]}；替补 {sel["reserve_zodiac"]}；二肖 {sel["pair_zodiacs"][0]}＋{sel["pair_zodiacs"][1]}；三肖 {sel["triple_zodiacs"][0]}＋{sel["triple_zodiacs"][1]}＋{sel["triple_zodiacs"][2]}；展示 {'、'.join(sel["display_zodiacs"])}；六肖池 {'、'.join(sel["pool_zodiacs"])}。

**展示 21 码**：`{codes(sel['display_codes_sorted'])}`

**六肖池 25 码**：`{codes(sel['pool_codes_sorted'])}`

**与360相比**：保留 {'、'.join(kept) or '（无）'}；去掉 {'、'.join(dropped) or '（无）'}；新增 {'、'.join(added) or '（无）'}；替补 {d359['reserve_zodiac']}→{sel['reserve_zodiac']}（不变）；二肖 {d359['pair_zodiacs'][0]}＋{d359['pair_zodiacs'][1]}→{sel['pair_zodiacs'][0]}＋{sel['pair_zodiacs'][1]}；三肖 {'＋'.join(d359['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}；与360开奖重合：展示 {len(set(sel['display_zodiacs']) & set(s['distinct_identities']))} 个身份（{'、'.join(sorted(set(sel['display_zodiacs']) & set(s['distinct_identities']))) or '无'}）、池 {'、'.join(sorted(set(sel['pool_zodiacs']) & set(s['distinct_identities']))) or '0个'}。

**触发路径**：360 是 K=7 → 修订6 统一排序生效（无条件分支）：五码肖 馬 居首（T1）；連≥2·单球档内按连期与细分率，猴（连3期）列 A、鼠·牛（连2期）列 B/C；并列档内按拆分后子类率，蛇（s1ret1，刚回归间隔1）列 D、羊（gap1）替补，龍·虎（s1ret2p）排在其后；缺席档 狗（gap3）、兔（gap4）殿后。页面顺序只作最后决胜键。

**状态表（截至 2026360）：**

| 生肖 | 档 | 类别 | 细分 | 类别率 | 年内码数 | 上期 | 距上期/连期 | 上期球数 | 近10期频次 |
|---|---|---|---|---|---|---|---|---|---|
{rows_tier}

**分位（ranking_at_2026361，供参考）：**

| # | 肖 | 档 | 档名 | 类别 | 细分 | 细分率 | 类别率 | 连期 | 缺席长 | 上期球数 | 近10频次 | 码数 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
{rows_rank}

**期望命中（均匀 7/49，按码数精确；仅作基线对照，不是预测）**：展示五肖命中身份数期望 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示 21 码期望球数 {7*21/49:.4f}、池 25 码 {7*25/49:.4f}。实际命中身份数还受下期 K 的实际值决定（K=7 时期望升至约 2.92，K=4 时降至约 1.67），此波动是抽样结构而非规则优劣。

**结构风险（明示）**：二三肖共因全是 Top {sel['top_zodiac']}（布局结构，均匀下 Top 不开则二三肖必空，见 §7）。本版展示与360开奖重合 5 个身份（馬、猴、鼠、牛、蛇，即展示全部）——这是"连开/在场状态占优"排序的必然副产品（360 开出的 7 个身份里 5 个在场、2 个刚回归并进入前六，替补羊除外），**如实披露：它意味着 361 若延续 360 的身份集合将高命中，若大幅轮换则展示将大面积落空**；不把它包装成"重号优势"，历史上上期已开身份次期再现率（K7 后 {k7_pres['drawn_identities_next']['rate']*100:.2f}%）与缺席者进入率（{k7_pres['absent_identities_next']['rate']*100:.2f}%）只差约 2.5 个百分点。展示的家禽 3（馬牛蛇）/ 野兽 2（猴鼠）构成同样只是排序副产品，未按市面分类配额。

## 9. 边界与不声称

- 号码与生肖来自用户截图转录、第三方年度接口交叉核对；**不是官方或监管认证**。
- 本候选是 360 结果公布后的**事后探索性候选，非预注册**，无样本外地位；修订6 同样是事后修正。
- §4/§6 的回放差值是同历史样本内描述，不构成预测优势；§5 的市面维度结论（遗漏单调、频次混杂、家禽野兽/五行/六冲/号码结构/folk 分区平坦）只描述这段 2020–2026 历史，不外推。
- 不承诺命中；下一期结算将按同一机器口径逐栏给出身份命中与球命中，并在下一份复盘中披露。
"""

(OBS / '2026360-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2026360-settlement.md')

# ============================================================ 361 index page
page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>2026360复盘与 多维走势审计（含folk分区） · 2026361条件候选（修订6）</title>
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
<h1>2026360复盘：Top命中、展示3/5、D槽终结六连未中 + 多维走势审计（含folk分区实测） + 修订6 → 2026361条件候选</h1>
<p class="note">2026360 开奖（2026-12-26）：07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎，七个身份全不重复，<b>K=7</b>（上期 359 同为 K=7，连续两期）。360 候选（修订5 首期）：Top馬 中、二肖馬＋豬 1/2、三肖 2/3、展示 <b>3/5</b>（馬、猴、蛇）、六肖池 3/6、21 码中 3 个（期望 3.00）；豬、鷄、替补羊落空，池外开出 牛、虎、鼠、龍。号码+生肖转录自用户 2026-12-27 截图、第三方年度接口同源相符，非官方认证。按你的要求，本轮给出：① 360 失败逐项归因；② <b>历史 K=7（七个生肖全不同）之后的走势分析</b>；③ <b>多维度市面方法审计</b>（冷热/遗漏/家禽野兽/五行/六冲/波色结构 + folk 分区按市面定义逐项实测）；④ 策略纠正 <b>修订6</b>（刚回归者按回归间隔拆分，统一排序与布局不变）；⑤ 2026361 候选（修订6 首期）。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a>
</header>

<h2>① 2026360 逐项结算（展示3/5）</h2>
<div class="card">
<table>
<tr><th>栏位</th><th>候选</th><th>身份命中</th><th>球命中</th></tr>
<tr><td>Top 单肖</td><td>{setl["top_zodiac"]}</td><td>{"<b class='good'>1/1</b>" if setl["top_hit"] else "0/1"}</td><td>{setl["top_number_hits"] or "—"}</td></tr>
<tr><td>二肖（pair=Top+A）</td><td>{'＋'.join(setl["pair_zodiacs"])}</td><td>{setl["pair_identity_hit_count"]}/2</td><td>{setl["pair_ball_hits"]}</td></tr>
<tr><td>三肖（triple=Top+B+C）</td><td>{'＋'.join(setl["triple_zodiacs"])}</td><td>{setl["triple_identity_hit_count"]}/3</td><td>{setl["triple_ball_hits"]}</td></tr>
<tr><td>展示五肖</td><td>{'、'.join(setl["display_zodiacs"])}</td><td><b class="hot">{setl["display_identity_hit_count"]}/5</b></td><td>{setl["display_number_hit_count"]}/{setl["display_code_count"]}（期望 {setl["display_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>六肖池</td><td>{'、'.join(setl["pool_zodiacs"])}</td><td><b class="hot">{setl["pool_identity_hit_count"]}/6</b></td><td>{setl["pool_number_hit_count"]}/{setl["pool_code_count"]}（期望 {setl["pool_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>替补</td><td>{setl["reserve_zodiacs"][0]}</td><td>未中</td><td>—</td></tr>
</table>
<p>开出身份：<b>{'、'.join(setl["missed_identities"])}</b> 四个落在池外、馬、猴、蛇在池内。均匀基线（7/49 按码数精确）下展示命中身份数期望 {exp_disp:.4f}、池 {exp_pool:.4f}，实际均为 3——身份期望随本期 K=7 的实现值上升（2.9167 的 K/12 粗略口径亦低于实现值，因五码肖的码数权重），此差距是抽样口径项，不是规则优劣的证据。</p>
<h3>槽位归因：A位豬落空 / 池外重复开出鼠牛 / D位蛇命中终结连漏</h3>
<table>
<tr><th>身份</th><th>选时槽位（359截点）</th><th>359球数</th><th>360</th></tr>
{rows_col}
<tr><td colspan="4" style="background:#eef2f7"><b>池外（开了4个）</b></td></tr>
{rows_excl}
</table>
<ul class="note">
<li><b>A位豬落空</b>：豬连开三期（357–359）后缺席；修订5按连期排A，单期落空。历史方向（连3次期率&gt;连2，§③）不因单期翻转。</li>
<li><b>池外重复 2 个</b>：鼠（T5殿后）、牛（T4）再开，与359冷位反开同类；§③连续遗漏表显示缺席越久次期率越低，属波动。</li>
<li><b>D位蛇命中</b>：刚回归者（retgap1）在修订6拆分后正升至D位——但修订依据是全历史条件率（.4695 vs .4553），不是这一期；D槽40期仍22未中/18命中。</li>
</ul>
</div>

<h2>② 历史走势：七个生肖全不同（K=7）之后</h2>
<div class="card">
<p class="note">口径：2411 行（2020130–2026360）中 {k7_h1['n']} 个可判定期对，K=上期不同身份数。K=7 事件 <b>{k7_events} 次（{k7_share*100:.2f}%）</b>，含最新 359→360 连续 K7。</p>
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
<li>非机械观察：<b>K=7 略更易连发（{k7_p7*100:.2f}% vs {k7_p7_all*100:.2f}%）</b>，下期 K 均值 {k7_h1['next_K_mean']:.4f} 高于全体 {k7_base['next_K_mean']:.4f}；与 K=4 的"自身再现 {k4_p4*100:.2f}% vs {k4_p4_all*100:.2f}%"同为弱持续性的样本内观察，未校正多重比较，不作预测承诺。360 自身就是 359（K7）后的又一次 K=7。</li>
</ul>
<h3>K7 之后的档位命中率</h3>
<table>
<tr><th>档位类</th><th>K7后全体</th><th>前半</th><th>后半</th></tr>
{k7_cls_rows}
</table>
<p class="note">档位排序在 K7 之后<b>保持</b>：五码在场 {k7['class_rates_after_K7']['five_present']['rate']*100:.1f}% 居首、连≥2·单球 {k7['class_rates_after_K7']['4present_streak2p_single']['rate']*100:.1f}%、缺席≥4期 {k7['class_rates_after_K7']['4absent_gap4p']['rate']*100:.1f}% 垫底，前后半同向——与 K=4 之后前后半符号翻转的图景相反。</p>
<h3>K7 之后跑档位规则（回放）</h3>
<table>
<tr><th>口径</th><th>规则</th><th>均匀基线</th><th>差</th></tr>
<tr><td>K7后全体（修订6）</td><td>{k7_rule['rev6']['all']['mean']:.4f}</td><td>{k7_rule['rev6']['all']['null']:.4f}</td><td><b>{k7_rule['rev6']['all']['diff']:+.4f}</b></td></tr>
<tr><td>K7后前半（修订6）</td><td>{k7_rule['rev6']['early']['mean']:.4f}</td><td>{k7_rule['rev6']['early']['null']:.4f}</td><td>{k7_rule['rev6']['early']['diff']:+.4f}</td></tr>
<tr><td>K7后后半（修订6）</td><td>{k7_rule['rev6']['late']['mean']:.4f}</td><td>{k7_rule['rev6']['late']['null']:.4f}</td><td>{k7_rule['rev6']['late']['diff']:+.4f}</td></tr>
<tr><td>K7后全体（修订5）</td><td>{k7_rule['rev5']['all']['mean']:.4f}</td><td>{k7_rule['rev5']['all']['null']:.4f}</td><td>{k7_rule['rev5']['all']['diff']:+.4f}</td></tr>
<tr><td>K7后全体（修订4页面填充）</td><td>{k7_rule['pagefill']['all']['mean']:.4f}</td><td>{k7_rule['pagefill']['all']['null']:.4f}</td><td>{k7_rule['pagefill']['all']['diff']:+.4f}</td></tr>
</table>
<p><b>结论</b>：K=7 状态下档位排序的样本内增益完整保留（修订6 {k7_rule['rev6']['all']['diff']:+.4f}，前后半同正；与修订5差仅 {k7_rule['rev6']['all']['mean']-k7_rule['rev5']['all']['mean']:+.4f}）；这是同历史样本内回放，不是样本外证据，量级约 +0.16 身份/期，远低于逐期波动。K4 状态则无任何排序可用（见 §④）。</p>
</div>

<h2>③ 多维度市面方法审计（逐项实测，2404 个同纪元期对；含 folk 分区）</h2>
<div class="card">
<p class="note">市面常见维度：冷热频次（10/20/30期）、遗漏与饱和度、家禽野兽、天肖/地肖、阴阳/单笔双笔/红蓝绿肖/吉美凶丑/黑中白边/男女肖/季节组/三合/六合、六冲、波色轮动、五行、连开重号、奇偶大小和值跨度区间尾数连号。非五码肖、次期开出率口径；市面资料本身也多声明开奖独立、冷号不会到期必开。</p>
<h3>有信号的细化状态（→ 修订6 排序键）</h3>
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
<tr><th>刚回归间隔 retgap（修订6拆分依据）</th><th>命中/试验</th><th>次期率</th></tr>
{rows_retgap}
<tr><th>连≥2·单球档内：连期</th><th>命中/试验</th><th>次期率</th></tr>
{rows_within}
</table>
<p class="note">上期球越少次期率越高；连开 2–3 期 &gt; 刚回归；刚回归间隔1期 {mdim['retgap_streak1_nonfive']['retgap1']['rate']*100:.2f}% &gt; 间隔2期 {mdim['retgap_streak1_nonfive']['retgap2']['rate']*100:.2f}%——拆为 s1ret1(.4695)/s1ret2p(.4553) 进档内第一键。均为样本内方向，未校正多重比较。</p>
<h3>实测平坦或混杂（不进排序）</h3>
<table>
<tr><th>近10期频次 freq10</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f10}
<tr><th>近20期频次 freq20（新增窗口）</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f20}
<tr><th>近30期频次 freq30</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f30}
<tr><th>家禽/野兽</th><th>命中/试验</th><th>次期率</th></tr>
{rows_pet}
<tr><th>五行</th><th>命中/试验</th><th>次期率</th></tr>
{rows_wux}
</table>
<h3>Folk 分区（本轮按市面定义实测）</h3>
<table>
<tr><th>分区·组</th><th>命中/试验</th><th>次期率</th></tr>
{rows_folk}
</table>
<ul class="note">
<li><b>频次窗口</b>：freq10/freq20/freq30 整体上升是在场/连开的影子；档内切分后平坦。无方向则不进排序键（freq20 本轮新增，结论同 freq10/30）。</li>
<li><b>家禽/野兽</b>：家禽 {mdim['pet_vs_wild_nonfive_next']['家禽']['rate']*100:.2f}% vs 野兽 {mdim['pet_vs_wild_nonfive_next']['野兽']['rate']*100:.2f}%；个数 persistence 相关 {petp['corr']:+.4f}，噪声内。</li>
<li><b>五行</b>：极差约 2.4 个百分点，多重比较下属噪声。</li>
<li><b>六冲</b>：同开率均值 {chong['both_present_rate_mean_chong']*100:.2f}% vs 全部66对 {chong['both_present_rate_mean_all66_pairs']*100:.2f}%；冲对另一半次期 {chong['opposite_next_given_partner_in_prev']*100:.2f}% vs 全体 {chong['opposite_next_overall']*100:.2f}%——无回避无抱团。</li>
<li><b>号码结构自相关</b>：奇偶 {struct['odd_count']['corr']:+.4f}、大小 {struct['big_count_ge25']['corr']:+.4f}、红波 {struct['red_wave_count']['corr']:+.4f}、蓝波 {struct['blue_wave_count']['corr']:+.4f}、K→K {struct['prev_K_to_next_K']['corr']:+.4f}，全部近零。</li>
<li><b>Folk 分区</b>：十种分区（天肖/地肖、阴阳、单笔/双笔、红蓝绿肖、吉美/凶丑、黑中/白边、男女肖、季节组、三合、六合）按市面定义实测，组间差 0.3–3.4pp（六合极差最大，每组约4,800次试验，多重比较下属噪声）——<b>有定义、已实测、结论是不使用</b>，只审计不排序。</li>
</ul>
</div>

<h2>④ 策略纠正：修订6（retgap 拆分；统一排序与布局不变）</h2>
<div class="card">
<ul>
<li><b>档内第一键拆分 streak1_return</b>：按刚回归间隔拆为 s1ret1（间隔≤1，条件率 .4695，排 gap1 前）与 s1ret2p（间隔≥2，.4553，排 gap1 后）。本期后果：蛇（s1ret1）列D、羊（gap1）替补，龍虎（s1ret2p）其后。</li>
<li><b>统一排序不变（所有上期 K）</b>：档位 → 档内 细分率（含拆分）→ 连期（≤3）→ 上期球数（少先）→ 缺席长（短先）→ 页面顺序。K=4 后（n=144）修订6 {rp_k4['rev6']['mean']:.4f} vs 均匀 {rp_k4['rev6']['null']:.4f}（差 {rp_k4['rev6']['diff']:+.4f}），前后半翻号——页面填充分支维持退役，不因单期复活。</li>
<li><b>市面维度只审计不进键</b>：频次三窗口、遗漏追冷（与本史相反）、家禽野兽、五行、六冲、号码结构、folk 十分区——全部实测平坦或混杂，维持排除。</li>
<li><b>不动</b>：Top 取五码肖（在场 {fa['finer_class_splits']['five_present']['rate']*100:.2f}% / 缺席 {fa['finer_class_splits']['five_absent']['rate']*100:.2f}% 仍最高）；布局 pair=Top+A、triple=Top+B+C（46 期反事实完整栏 {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}、全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}）。</li>
<li><b>性质</b>：事后、探索性、无样本外地位，<b>不声称预测优势</b>（修订6 全体 {rp_all['rev6']['mean']:.4f} vs 修订5 {rp_all['rev5']['mean']:.4f}，差在噪声内；K4后为零）；机器档 <code>2026360-strategy-correction.json</code>。</li>
</ul>
</div>

<h2>⑤ 46 期多期失利总结（{tr['periods'][0]}–{tr['periods'][1]}）</h2>
<div class="card">
<table>
<tr><th>区间</th><th>期数</th><th>展示均值</th><th>均匀均值</th></tr>
{rows_blk}
</table>
<p>分布：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs {tr['uniform_null_mean']:.3f}；Top {tr['top_hit_rate']*100:.1f}%、二肖完整 {tr['pair_full_rate']*100:.1f}%、三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差 46 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}）。</p>
<h3>槽位拆解</h3>
<table>
<tr><th>槽位类</th><th>命中/在位</th><th>命中率</th></tr>
{rows_stat}
</table>
<h3>细化状态类（修订6 排序依据）</h3>
<table>
<tr><th>状态类</th><th>命中/试验</th><th>次期率</th></tr>
{rows_fin}
</table>
<p class="note">D 位（修订2四码共因）{len(d_records)} 期漏 {d_misses}（354–359 连漏 6 期，360 命中终结），展示位最弱。走前向 {wlk['transitions']} 期对：修订6 {rp_all['rev6']['mean']:.4f} vs 修订5 {rp_all['rev5']['mean']:.4f} vs 修订3 {wlk['rule_mean_page_tiebreak']:.4f} vs 修订2 {wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}——<b>各排序口径差异在噪声内，不构成预测优势</b>。358 全灭、359 展示 2/5、360 展示 3/5 均已如实入账，不回写。</p>
</div>

<h2>⑥ 2026361 条件候选（修订6 首期；探索性、事后、非预注册）</h2>
<div class="card">
<p><b>Top {sel['top_zodiac']}</b>（五码肖）；A {sel['A']}、B {sel['B']}、C {sel['C']}、D {sel['D']}；替补 <b>{sel['reserve_zodiac']}</b>；二肖 <b>{'＋'.join(sel['pair_zodiacs'])}</b>；三肖 <b>{'＋'.join(sel['triple_zodiacs'])}</b>；展示五肖 <b>{'、'.join(sel['display_zodiacs'])}</b>；六肖池 {'、'.join(sel['pool_zodiacs'])}。</p>
<p><b>展示 21 码：</b><code>{codes(sel['display_codes_sorted'])}</code></p>
<p><b>六肖池 25 码：</b><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="note"><b>触发路径</b>：360 是 K=7 → 修订6 统一排序（无分支）：馬 T1 居首；連≥2·单球档内猴（连3）A、鼠·牛（连2）B/C；并列档内 蛇（s1ret1）D、羊（gap1）替补、龍虎（s1ret2p）其后；狗（gap3）、兔（gap4）殿后。<b>与360相比</b>：保留 {'、'.join(kept)}；去掉 {'、'.join(dropped)}；新增 {'、'.join(added)}；替补 {d359['reserve_zodiac']}→{sel['reserve_zodiac']}（不变）；二肖 {d359['pair_zodiacs'][0]}＋{d359['pair_zodiacs'][1]}→{'＋'.join(sel['pair_zodiacs'])}；三肖 {'＋'.join(d359['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}。与360开奖重合：展示 5 个（馬猴鼠牛蛇）、池 {'、'.join(sorted(set(sel['pool_zodiacs']) & set(s['distinct_identities'])))}。</p>
<h3>状态表（截至 2026360）</h3>
<table>
<tr><th>生肖</th><th>档</th><th>类别</th><th>细分</th><th>类别率</th><th>年内码数</th><th>上期</th><th>距上期/连期</th><th>上期球数</th><th>近10频次</th></tr>
{rows_tier}
</table>
<p class="note">期望（均匀 7/49 按码数精确，仅基线对照）：展示五肖命中身份数 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示21码期望球数 {7*21/49:.4f}、池25码 {7*25/49:.4f}。</p>
<p class="note"><b>结构风险</b>：二三肖共因全是 Top {sel['top_zodiac']}，{sel['top_zodiac']} 不开则二三肖同空（统一布局下 P_top {lay0['P_top']*100:.2f}%、P_pair {lay0['P_pair']*100:.2f}%、P_triple {lay0['P_triple']*100:.2f}%、期望完整栏 {lay0['expected_complete_columns']:.4f}）；展示与360重合 5 个身份（全部展示）是连开/在场状态占优的副产品、如实披露——轮换期将大面积落空，不包装成"重号优势"（在场再现 {k7_pres['drawn_identities_next']['rate']*100:.2f}% vs 缺席进入 {k7_pres['absent_identities_next']['rate']*100:.2f}% 只差约 2.5pp）；家禽3/野兽2 构成未按市面分类配额。</p>
</div>

<h2>⑦ 边界与不声称</h2>
<div class="card">
<ul class="note">
<li>号码与生肖来自用户截图转录、第三方年度接口交叉核对，<b>非官方或监管认证</b>。</li>
<li>361 候选与修订6 均为 360 公布后的事后探索，<b>非预注册</b>，无样本外地位。</li>
<li>回放差值（全体修订6 {rp_all['rev6']['diff']:+.4f}、K7 后 {rp_k7['rev6']['diff']:+.4f}、K4 后 {rp_k4['rev6']['diff']:+.4f}）是样本内描述，不构成预测优势；市面维度结论只描述 2020–2026 这段历史；不复活已否决论证口径；不承诺命中。</li>
<li>完整机器档：<a href="2026361-candidate.json">候选JSON</a> · <a href="2026361-analysis-audit.json">审计</a> · <a href="2026360-strategy-correction.json">修订6</a> · <a href="2026360-settlement.json">360结算</a> · <a href="2026360-settlement.md">完整分析(md)</a> · <a href="2026361-freeze-record.json">冻结记录</a></li>
</ul>
</div>
</body>
</html>
"""
(OBS / '2026361-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026361-index.html')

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

old_head = html[html.find('<p>走势图已更新至2026359'):]
old_head = old_head[:old_head.find('</p>') + 4]
new_head = ('<p>走势图已更新至2026360；该期号码与生肖转录自用户2026-12-27的截图（图上只有号码与生肖，'
            '没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026360、时间 '
            '2026-12-26 21:32:32，号码与生肖一致，但这不是官方或监管认证。360候选（修订5首期）展示中3/5'
            '（Top馬命中、二肖馬＋豬 1/2、三肖 2/3，D蛇命中终结六连未中），复盘、多维度市面审计（含folk分区实测）、K=7走势与修订6见下；'
            '2026361现展示为2026-12-27的条件候选（探索性、事后、非预注册），首用修订6'
            '（统一排序保留，刚回归者按回归间隔拆分s1ret1/s1ret2p，布局不变，记录于 2026360-strategy-correction.json）。'
            '360及更早的候选、结算与SHA清单分别留存，未回写。</p>')
n = html.count(old_head)
assert n == 1, f'obs index head: {n}'
html = html.replace(old_head, new_head, 1)

s_i = html.find('<h2>2026360条件候选（探索性人工方案；非官方；修订5 首期）</h2>')
assert s_i != -1, 'obs index current card'
sec_start = html.rfind('<section class="card">', 0, s_i)
sec_end = html.find('</section>', s_i) + len('</section>')
new_cards = f'''<section class="card">
<h2>2026361条件候选（探索性人工方案；非官方；修订6 首期）</h2>
<p><strong>当前候选：</strong>六肖池馬、猴、鼠、牛、蛇、羊；Top馬；A猴、B鼠、C牛、D蛇；二肖馬＋猴；三肖馬＋鼠＋牛；展示馬、猴、鼠、牛、蛇；羊替补。与360相比 豬、鷄 退出、鼠、牛 进入，替补羊不变；<b>规则换为修订6</b>：统一档位排序保留，档内第一键把刚回归者按间隔拆为s1ret1（蛇，列D）/s1ret2p（龍虎其后），pair=Top+A、triple=Top+B+C 布局不变。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="muted">触发：360 K=7（07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎，再现K7）→ K7后档位排序样本内增益完整保留（修订6 2.5675 vs 均匀 2.4080，前后半同正）；360 结算 Top中、展示3/5（A豬、C鷄、替补羊落空，池外重复开鼠、牛）。多维审计：遗漏单调下降（追冷与本史相反）、连期/球数/回归间隔细化有方向，频次三窗口/家禽野兽/五行/六冲/号码结构与folk十分区（天肖地肖、阴阳、单笔双笔、红蓝绿、吉美凶丑、黑中白边、男女、季节、三合六合，按市面定义实测）全部平坦、不进排序。与360开奖重合展示5个身份（全部展示）已披露，系在场状态占优的副产品。走前向回放 2404 个期对：修订6 2.4929 vs 均匀 2.3643（与修订5差-0.0034，噪声内），<b>不构成预测优势</b>。</p>
<ul><li><a href="2026361-index.html">361说明页</a> · <a href="2026360-settlement.md">360复盘与361完整分析</a> · <a href="2026361-candidate.json">候选JSON</a> · <a href="2026361-analysis-audit.json">机器审计</a> · <a href="2026360-strategy-correction.json">修订6纠正记录</a> · <a href="2026361-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026360结果与结算（Top中，展示3/5）</h2>
<p>用户截图：07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎（七身份全不同，<b>K=7</b>，与359连续两期K7；与359重复 鼠、馬、牛、猴 4个，新面孔 龍、蛇、虎 3个）。360候选（修订5首期）：Top馬 <b>命中</b>（特码13）；二肖馬＋豬 1/2（豬缺席）；三肖馬＋猴＋鷄 2/3（鷄缺席）；展示 <b>3/5</b>（馬、猴、蛇）、21码中3个（期望3.00）；六肖池 3/6、25码中3个（期望3.57）；替补羊未中；D位蛇命中终结354–359六连未中。开出的鼠、牛、龍、虎 4个全在池外。</p>
<p class="muted">46期已发布名单：展示均值{tr['display_identity_hits_mean']:.3f}（均匀{tr['uniform_null_mean']:.3f}），Top {tr['top_hit_rate']*100:.1f}%，二肖完整{tr['pair_full_rate']*100:.1f}%、三肖完整{tr['triple_full_rate']*100:.1f}%；槽位——五码位{fa['tier_slots_of_published_columns']['five_code']['hits']}/{fa['tier_slots_of_published_columns']['five_code']['present']}、连≥2单球位{fa['tier_slots_of_published_columns']['streak2p_single']['hits']}/{fa['tier_slots_of_published_columns']['streak2p_single']['present']}撑住，并列位{fa['tier_slots_of_published_columns']['tie_present']['hits']}/{fa['tier_slots_of_published_columns']['tie_present']['present']}、缺席≥4位{fa['tier_slots_of_published_columns']['gap4p']['hits']}/{fa['tier_slots_of_published_columns']['gap4p']['present']}、D位{len(d_records)-d_misses}/{len(d_records)}（354–359连漏6期后360命中）；46期反事实 完整栏{fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}/全空{fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']} → 新布局{fa['layout_counterfactual']['L2_revision3']['completed_columns_total']}/{fa['layout_counterfactual']['L2_revision3']['zero_column_lists']}。K=7走势、多维市面审计（含folk分区实测）与修订6依据见 2026361-index.html 与 2026360-strategy-correction.json。</p>
<ul><li><a href="2026360-settlement.md">360复盘与361分析</a> · <a href="2026360-settlement.json">机器结算</a> · <a href="2026361-source-360.json">360来源记录</a> · <a href="2026361-source-crosscheck.json">第三方核对</a> · <a href="2026360-candidate.json">360候选（保留）</a></li></ul>
</section>'''
html = html[:sec_start] + new_cards + html[sec_end:]
p.write_text(html, encoding='utf-8')
print('patched observations/index.html')

# ==================================================== observations/README.md
old_h = '## 2026360条件候选（当前展示；非预注册；修订5 首期）'
new_block = f'''## 2026361条件候选（当前展示；非预注册；修订6 首期）

- 六肖池馬、猴、鼠、牛、蛇、羊；Top馬；A=猴、B=鼠、C=牛、D=蛇；二肖馬＋猴；三肖馬＋鼠＋牛；展示馬、猴、鼠、牛、蛇；羊替补。展示21码／池25码。
- **修订6（记录于 2026360-strategy-correction.json）**：统一档位排序与布局保留；档内第一键把刚回归者按回归间隔拆为 s1ret1（间隔≤1期，条件率.4695，排gap1前）/ s1ret2p（≥2期，.4553，排gap1后）。依据：retgap 条件率单调（间隔1 .4697 > 间隔2 .4629 > 间隔3+ .4489）+ 按上期K分层回放（K7后增益保留、K4后归零）。市面维度（频次10/20/30期窗口、家禽野兽、五行、六冲、号码结构、folk十分区：天肖/地肖、阴阳、单笔双笔、红蓝绿、吉美凶丑、黑中白边、男女肖、季节、三合、六合，均按市面定义实测）全部平坦、只审计不进键。事后、探索性、不声称预测优势；回测与修订5差-0.0034，属条件率细化而非已测增益。
- 触发：360 K=7（再现）→ 非Top按细化状态：猴（连3）A、鼠牛（连2）B/C、蛇（s1ret1）D、羊（gap1）替补；龍虎（s1ret2p）、狗（gap3）、兔（gap4）殿后。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2404个期对：修订6 2.4929 vs 均匀2.3643（修订5 2.4963；K7后 2.5675 vs 2.4080、K4后 2.2708 vs 2.2946），**不构成预测优势**。共因全是 Top：馬不开则二三肖同空（统一布局 P全空 {1-lay0['P_any_column']:.4f}）。
- [说明页](2026361-index.html) · [360复盘与361完整分析](2026360-settlement.md) · [候选JSON](2026361-candidate.json) · [机器审计](2026361-analysis-audit.json) · [修订6纠正记录](2026360-strategy-correction.json) · [冻结记录（非预注册）](2026361-freeze-record.json)。

## 2026360条件候选（已按360结算：展示3/5；修订5 首期，历史记录）'''
repf(OBS / 'README.md', 'obs readme current section', old_h, new_block)

repf(OBS / 'README.md', 'obs readme 360 settlement note',
     '## 2026360条件候选（已按360结算：展示3/5；修订5 首期，历史记录）\n',
     '''## 2026360已按360结算（展示3/5；修订5 首期，历史记录）

- 结果 `07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎`（K=7，与359连续两期K7；用户截图，第三方年度接口同源，非官方认证）。360候选（修订5首期）：Top馬命中（特码13）、二肖馬＋豬 1/2、三肖馬＋猴＋鷄 2/3、展示 **3/5**（馬、猴、蛇；21码中3个，期望3.00）、六肖池 **3/6**（25码中3个，期望3.57）、替补羊未中；D位蛇命中终结354–359六连未中；池外开出 鼠、牛、龍、虎 4个。
- 失利归因（A位豬连3后落空、池外重复开鼠牛、冷位反开）与两块新分析 → [2026360-settlement.md](2026360-settlement.md) / [2026361-index.html](2026361-index.html)：K=7 之后的历史走势（K7再现 18.54% vs 13.65%、下期K均值5.7812 vs 5.6748、机械项警告）；多维市面审计（遗漏单调、连期/球数/回归间隔细化有方向，频次三窗口/家禽野兽/五行/六冲/号码结构/folk十分区按市面定义实测全部平坦拒绝进键）。据此出修订6。
- 46期（2026309–2026360）失利量化：展示均值2.674 vs 均匀2.473；槽位——五码位 27/40、连≥2单球位 34/58 撑住，并列位 16/39、缺席≥4位 0/10、D位 18/40（354–359连漏6期，360命中）；46期反事实 旧布局完整栏43/全空12 → 新布局54/17。

## 2026360条件候选（历史记录；修订5 首期）
''')

# ==================================================== root README.md
p = ROOT / 'README.md'
h = p.read_text(encoding='utf-8')
old_lead = h[h.find('这是GitHub Pages静态站点。'):]
old_lead = old_lead[:old_lead.find('\n\n')]
new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
            '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
            '[2026361候选与360复盘](https://fffsw.github.io/zodiac-trend/observations/2026361-index.html)。'
            '走势图已追加用户截图提供的360结果（07鼠、13馬、27龍、14蛇、18牛、11猴 + 17虎；七身份全不同 → K=7，再现359的K7；'
            '第三方年度历史接口在期号、顺序、生肖与时间上一致，与2411期历史文件同源，非官方认证），日期标作手工未核验；'
            '原始CSV不覆盖。360候选（修订5首期）展示中3/5（Top馬命中，豬鷄羊落空），多维审计后已出修订6：'
            '统一排序保留、刚回归者按回归间隔拆分（s1ret1/s1ret2p），folk分区与freq20正式实测排除（2026361为修订6首期，2026-12-27），不保证命中，也不是可信赛前时间戳。')
assert h.count(old_lead) == 1, 'root lead'
h = h.replace(old_lead, new_lead, 1)

old_hist = '## 历史数据（2410期，2020130–2026359）'
new_hist = '## 历史数据（2411期，2020130–2026360）'
assert h.count(old_hist) == 1, 'root hist head'
h = h.replace(old_hist, new_hist, 1)
old_csv = ('- [observations/macaujc2-history-2020130-2026359.csv](observations/macaujc2-history-2020130-2026359.csv)：'
           '**2410 期**（2020130–2026359，含359追加行；359来自用户截图）；此前 2409 期版本 '
           '[macaujc2-history-2020130-2026358.csv](observations/macaujc2-history-2020130-2026358.csv) 及更早版本保留不覆盖。')
new_csv = ('- [observations/macaujc2-history-2020130-2026360.csv](observations/macaujc2-history-2020130-2026360.csv)：'
           '**2411 期**（2020130–2026360，含360追加行；360来自用户截图）；此前 2410 期版本 '
           '[macaujc2-history-2020130-2026359.csv](observations/macaujc2-history-2020130-2026359.csv) 及更早版本保留不覆盖。')
assert h.count(old_csv) == 1, 'root csv bullet'
h = h.replace(old_csv, new_csv, 1)
old_stat = ('- 统计口径（2410 期）：每期不同生肖均值 5.6747；相邻期重肖均值 2.7534；四码肖上一期出现→次期再现约 46~47%、'
            '缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 5.98%、其后 K=4 连锁概率 10.42%，'
            '恰为7个身份（K=7）占 13.65%、其后 K=7 连锁概率 18.29%（均为样本内观察，见复盘）。')
new_stat = (f'- 统计口径（2411 期）：每期不同生肖均值 5.6752；相邻期重肖均值 2.7539；四码肖上一期出现→次期再现约 46~47%、'
            f'缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 5.97%、其后 K=4 连锁概率 {k4_p4*100:.2f}%，'
            f'恰为7个身份（K=7）占 13.69%、其后 K=7 连锁概率 {k7_p7*100:.2f}%（均为样本内观察，见复盘）。')
assert h.count(old_stat) == 1, 'root stat bullet'
h = h.replace(old_stat, new_stat, 1)

old_sec = '## 2026360条件候选（当前展示；修订5 首期）'
new_sec = f'''## 2026361条件候选（当前展示；修订6 首期）

- 六肖池**馬、猴、鼠、牛、蛇、羊**；Top**馬**；A猴/B鼠/C牛/D蛇；二肖**馬＋猴**；三肖**馬＋鼠＋牛**；展示五肖**馬、猴、鼠、牛、蛇**；**羊**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['pool_codes_sorted'])}`。
- **修订6（本版换规则，记录于 2026360-strategy-correction.json）**：① 保留修订5统一档位排序与 pair=Top+A、triple=Top+B+C 布局，K4页面填充分支维持退役；② 档内第一键把刚回归者按回归间隔拆分（s1ret1间隔≤1期条件率.4695排gap1前 / s1ret2p≥2期.4553排其后，依据retgap单调方向）；③ folk生肖分区（天肖/地肖、阴阳、单笔双笔、红蓝绿、吉美凶丑、黑中白边、男女、季节、三合六合）与freq20窗口本轮按市面定义正式实测，全部平坦、不进排序。事后、探索性、不声称预测优势（与修订5回放差-0.0034，噪声内）。
- 与360相比：保留馬、猴、蛇；去掉豬、鷄；新增鼠、牛；替补羊不变；二肖馬豬→馬猴；三肖馬猴鷄→馬鼠牛。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2404个期对：修订6 2.4929 vs 均匀2.3643（修订5 2.4963；K7后 2.5675 vs 2.4080、K4后 2.2708 vs 2.2946）——**不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开则二三肖同空；展示与360开奖重合 5 个身份（全部展示）系连开/在场状态占优的副产品，轮换期将大面积落空，不包装成重号优势。
- [361说明页](observations/2026361-index.html) · [360复盘与361完整分析](observations/2026360-settlement.md) · [候选JSON](observations/2026361-candidate.json) · [机器审计](observations/2026361-analysis-audit.json) · [修订6纠正记录](observations/2026360-strategy-correction.json) · [冻结记录（非预注册）](observations/2026361-freeze-record.json) · [SHA清单](observations/2026361.sha256)。

## 2026360已按360结算（展示3/5；修订5 首期，历史记录）

- 用户截图结果：`07鼠、13馬、27龍、14蛇、18牛、11猴 + 17虎`（图上只有号码与生肖；第三方年度接口给出期号2026360与 2026-12-26 21:32:32，与仓库历史同源，非官方认证）。七个身份全不同 → **K=7**（与359连续两期K7）；与359重复 鼠、馬、牛、猴 4个身份，新面孔 龍、蛇、虎。
- 360候选结算：Top馬 1/1（特码13）；二肖馬＋豬 1/2；三肖馬＋猴＋鷄 2/3；展示五肖 **3/5**（馬、猴、蛇）、21码中3个（期望3.00）；六肖池 **3/6**、25码中3个（期望3.57）；替补羊未中；D位蛇命中终结354–359六连未中——开出的 鼠、牛、龍、虎 全在池外。
- 失利归因（A位豬落空、池外重复开鼠牛、冷位反开）与两块新分析见 [observations/2026360-settlement.md](observations/2026360-settlement.md)：**K=7 之后走势**（329次事件：K7再现 18.54% vs 基线13.65%、下期K均值5.7812 vs 5.6748、K7后档位排序样本内增益完整保留 2.5675 vs 2.4080 前后半同正、重叠/新面孔差为机械项）；**多维市面审计**（遗漏单调↓、球数单调↓、连3>连2、retgap单调 有方向；频次三窗口/家禽野兽/五行/六冲/号码结构/folk十分区按市面定义实测平坦）。据此出修订6。
- 46期（2026309–2026360）失利量化：展示均值 2.674 vs 均匀 2.473；槽位——五码位 27/40、连≥2单球位 34/58 撑住，并列位 16/39（41.0%）、缺席≥4位 **0/10**、D位 18/40（354–359连漏6期，360命中）；46期反事实：旧布局完整栏 43/全空 12，新布局 54/17。

## 2026360条件候选（历史记录；修订5 首期）'''
assert h.count(old_sec) == 1, 'root 360 sec'
h = h.replace(old_sec, new_sec, 1)
p.write_text(h, encoding='utf-8')
print('patched README.md')

# ==================================================== pre-registration README
p = ROOT / 'pre-registration' / 'README.md'
h = p.read_text(encoding='utf-8')
old_pr = '## 2026360条件候选登记（非预注册）'
new_pr = f'''## 2026361条件候选登记（非预注册）

- 截点2026360，目标2026361；六肖馬、猴、鼠、牛、蛇、羊；Top馬；二馬＋猴；三馬＋鼠＋牛；展示馬、猴、鼠、牛、蛇；羊替补；展示21码／池25码。
- 未创建2026361方法预注册：本版换为**修订6**（统一档位排序保留，档内第一键把刚回归者按回归间隔拆分s1ret1/s1ret2p；pair=Top+A、triple=Top+B+C 不变；记录于 2026360-strategy-correction.json），属360结果公布后的事后修正，无样本外地位；K4后回放 2.2708 vs 均匀 2.2946 显示排序无优势、K7后 2.5675 vs 2.4080 样本内保留，与修订5差-0.0034噪声内，修订6明确不声称预测优势；市面维度（频次三窗口/遗漏追冷/家禽野兽/五行/六冲/号码结构/folk十分区）经审计平坦或与本史相反，不进排序。[候选](../observations/2026361-candidate.json) · [机器审计](../observations/2026361-analysis-audit.json) · [360复盘与361分析](../observations/2026360-settlement.md) · [修订6](../observations/2026360-strategy-correction.json)。
- 360及更早的候选、结算、冻结记录与SHA清单均未覆盖。

## 2026360条件候选登记（非预注册；已按360结算）'''
assert h.count(old_pr) == 1, 'pr 360 head'
h = h.replace(old_pr, new_pr, 1)
p.write_text(h, encoding='utf-8')
print('patched pre-registration/README.md')

# ==================================================== archive release README
arc_dir = OBS / 'archive' / '2026361-release'
arc_dir.mkdir(parents=True, exist_ok=True)
arc_readme = f'''# 2026361 发布快照（对应远端 bd3e0f6 / Actions #118 Success 时的线上文件）

本目录存放 **2026360 关闭时刻**（2026-12-26，2026360 发布后、2026361 未上线前）的线上关键文件副本，供回溯核对；文件未被 2026361 覆盖（2026361 是新的追加发布）。

## 快照内容

- `live-files-at-360-close/`：2026360 发布后的 zodiac_trend.html、observations/index.html、observations/README.md、README.md、pre-registration/README.md。
- `live-files-at-360-close.sha256`：快照文件的 sha256。

## 2026360 结果与 2026361 候选（本发布）

- 2026360：`07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎`（K=7，再现359的K7；用户截图转录，第三方年度接口同源，非官方认证）。360候选（修订5首期）：Top馬命中、二肖馬＋豬 1/2、三肖馬＋猴＋鷄 2/3、展示 3/5、六肖池 3/6、21码中3个、替补羊未中；D位蛇命中终结六连未中。
- K=7 走势、多维市面审计（含folk分区按市面定义实测：全部平坦不进排序）与修订6 → [../../2026360-settlement.md](../../2026360-settlement.md)；机器档 [../../2026360-strategy-correction.json](../../2026360-strategy-correction.json)。
- 2026361 候选：Top馬；展示 馬、猴、鼠、牛、蛇；羊替补；二肖馬＋猴；三肖馬＋鼠＋牛；六肖池 馬、猴、鼠、牛、蛇、羊。详见 [../../2026361-index.html](../../2026361-index.html)。

## 边界

- 快照非官方认证；2026361 为事后探索性候选（非预注册），不声称预测优势。
'''
(arc_dir / 'README.md').write_text(arc_readme, encoding='utf-8')
print('wrote observations/archive/2026361-release/README.md')

# ================================================================== verify
h = CHART.read_text(encoding='utf-8')
assert h.count('[2026360,') >= 1
assert '新澳门 2026096–2026360 · 265期数据' in h
assert '361条件候选（依据360）' in h
# 2026360 decision entry: pool indices 馬=6,猴=8,鼠=0,牛=1,蛇=5,羊=7
assert '"2026360":{"U":[6,8,0,1,5,7]' in h
assert h.count('361条件候选（依据360）') >= 1
print('verified chart')

print('render ok')
