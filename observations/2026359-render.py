#!/usr/bin/env python3
"""Render the 2026359 release: append 2026358 to the chart, write the 358
settlement / K=4 aftermath / rev4 correction / 359 candidate docs, and patch
the index pages and READMEs.

Inputs:
  observations/2026359-candidate.json         next-candidate record (target 2026359)
  observations/2026359-analysis-audit.json    states/ranking at 359, track record (44
                                              lists), failure audit, layout baselines,
                                              k4_aftermath_analysis
  observations/2026358-settlement.json        2026358 settlement
  observations/2026358-strategy-correction.json  rev4 (K4 contingency)

Outputs:
  observations/2026358-settlement.md          358复盘 + K=4走势 + 修订4 + 359条件候选
  zodiac_trend.html                           patched (2026358 row + 2026358 decision key)
  observations/2026359-index.html
  observations/index.html, observations/README.md, README.md,
  pre-registration/README.md                  patched (current sections)
  observations/archive/2026359-release/README.md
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

sel = _norm(rd('2026359-candidate.json')['selection'])
s = rd('2026358-settlement.json')
audit = rd('2026359-analysis-audit.json')
corr = rd('2026358-strategy-correction.json')

tr = audit['track_record_published_lists']
ct = audit['class_table_era_corrected']
fivep = audit['five_code_pooled']
wlk = audit['walk_forward']
stt = audit['state_after_2026358']
rng = audit['ranking_at_2026359']
lay = audit['layout_baselines']
exc = audit['expected_identities_hit_2026358']
fa = audit['failure_audit_multi_period']
k4 = audit['k4_aftermath_analysis']

# =============================================================== chart patch
def rep(tag, old, new):
    global html
    n = html.count(old)
    assert n == 1, f'{tag}: expected 1 match of {old[:80]!r}, got {n}'
    html = html.replace(old, new, 1)
    print(f'patched {tag}')

html = CHART.read_text(encoding='utf-8')
if '[2026358,' not in html:
    old_row = '[2026357,"12/23",[2,24,25,27,14,44],[5,7,6,4,5,11],45,10]'
    new_row = (old_row +
               ',[2026358,"12/24",[23,47,46,20,2,44],[8,8,9,11,5,11],11,8]')
    rep('chart row', old_row, new_row)
    rep('chart header',
        '新澳门 2026096–2026357 · 262期数据',
        '新澳门 2026096–2026358 · 263期数据')
    rep('chart banner',
        '人工方案展示 · 358条件候选（依据357）·六肖含替补·无摇号',
        '人工方案展示 · 359条件候选（依据358）·六肖含替补·无摇号')
    old_dec = ('"2026357":{"U":[6,4,7,10,2,3],"top":6,"A":4,"B":7,"C":10,"D":2,'
               '"pair":[6,4],"triple":[6,7,10],"top_overlap_mode":"coverage"}};')
    new_dec = ('"2026357":{"U":[6,4,7,10,2,3],"top":6,"A":4,"B":7,"C":10,"D":2,'
               '"pair":[6,4],"triple":[6,7,10],"top_overlap_mode":"coverage"},\n'
               '  "2026358":{"U":[6,1,2,3,4,5],"top":6,"A":1,"B":2,"C":3,"D":4,'
               '"pair":[6,1],"triple":[6,2,3],"top_overlap_mode":"coverage"}};')
    rep('site decision 2026358', old_dec, new_dec)
    old_c = ('// 2026357键：358条件候选（2026-12-24），修订3（并列档只按页面顺序取位；'
             '二三肖改为 Top 共因布局 pair=Top+A、triple=Top+B+C，D 位只在展示五肖里）。'
             'Top馬，A龍，B羊，C狗，D虎，兔替补；二肖馬＋龍，三肖馬＋羊＋狗；'
             '依据见observations/2026357-settlement.md（357复盘、多期失利总结、修订3与358分析同文）。'
             '357结果由用户截图提供、第三方年度接口同源相符，非官方认证。')
    new_c = (old_c + '\n'
             '// 2026358键：359条件候选（2026-12-25），修订4（上期K=4触发条件分支：'
             '非Top按页面顺序取位填满五码、T5缺席≥4期仍最后、Top仍为单肖四码；'
             '并列档与档位表仅非K4期使用，pair=Top+A、triple=Top+B+C 布局不变）。'
             'Top馬，A牛，B虎，C兔，D龍，蛇替补；二肖馬＋牛，三肖馬＋虎＋兔；'
             '依据见observations/2026358-settlement.md（358复盘、K=4走势分析、修订4与359分析同文）。'
             '358结果由用户截图转录、第三方年度接口相符，非官方认证。')
    rep('decision ledger comment', old_c, new_c)
    rep('userProvidedManual',
        '|| r[0]===2026357;',
        '|| r[0]===2026357 || r[0]===2026358;')
    rep('rowDateShown',
        "|| r[0]===2026357) ? '手工未核验'",
        "|| r[0]===2026357 || r[0]===2026358) ? '手工未核验'")
    print('chart patched: 263 rows')
else:
    print('chart already patched (263 rows)')

CHART.write_text(html, encoding='utf-8')
print('wrote zodiac_trend.html (263 rows)')

# ================================================================== tables
tiers = {}
for z, sv in stt.items():
    tiers.setdefault(sv['tier'], []).append(z)

def slot(z):
    s = stt[z]
    t = s['tier']
    if t == 0:
        return 'T1 五码肖'
    if t == 1:
        return f'T2 连≥2·单球（连{s["streak"]}期）'
    if t == 2:
        return 'T3 并列档'
    if t == 3:
        return f'T4 缺席{s["gap"]}期'
    return 'T5 缺席≥4期'

rows_slot = ''.join(
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026358"]}</td>'
    f'<td>{"中" if stt[z]["in_2026358"] else "未中"}</td></tr>'
    for z in sel['pool_zodiacs'])

rows_tier = ''.join(
    f'<tr><td>{z}</td><td>{stt[z]["tier_name"]}</td>'
    f'<td>{stt[z]["class"]}</td><td>{stt[z]["class_rate"]*100:.2f}%</td>'
    f'<td>{stt[z]["code_count_2026"]}码</td>'
    f'<td>{"上期开出" if stt[z]["streak"] else "上期缺席"}</td>'
    f'<td>{"连"+str(stt[z]["streak"])+"期" if stt[z]["streak"] else "距上"+str(stt[z]["gap"])+"期"}</td>'
    f'<td>{stt[z]["balls_in_2026358"]}球</td></tr>'
    for z in [x['zodiac'] for x in rng])

rows_rank = ''.join(
    f'<tr><td>{x["rank"]}</td><td>{x["zodiac"]}</td><td>{x["tier"]}</td>'
    f'<td>{x["tier_name"]}</td><td>{x["class"]}</td><td>{x["class_rate"]*100:.2f}%</td>'
    f'<td>{x["own_4code_base_rate"]*100:.2f}%</td><td>{x["code_count_2026"]}码</td></tr>'
    for x in rng)

rows_blk = ''.join(
    f'<tr><td>{b["from"]}–{b["to"]}</td><td>{b["n"]}</td><td>{b["published_display_hits_mean"]:.3f}</td>'
    f'<td>{b["uniform_null_mean"]:.3f}</td></tr>'
    for b in tr['blocks'])

rows_stat = ''.join(
    f'<tr><td>{k}</td><td>{v["hits"]} / {v["present"]}</td><td>{v["rate"]*100:.1f}%</td></tr>'
    for k, v in fa['tier_slots_of_published_columns'].items())

# per-column slot audit for 358 (identity vs ball, per column)
rows_col = ''.join(
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026358"]}</td>'
    f'<td>{"中" if stt[z]["in_2026358"] else "未中"}</td></tr>'
    for z in ['馬', '龍', '羊', '狗', '虎', '兔'])

rows_excl = ''.join(
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026358"]}</td>'
    f'<td>{"中" if stt[z]["in_2026358"] else "未中"}</td></tr>'
    for z in ['蛇', '猴', '豬', '牛', '鼠', '鷄'])

k4_cls_rows = ''.join(
    f'<tr><td>{k}</td><td>{v["hits"]}/{v["trials"]} ({v["rate"]*100:.1f}%)</td>'
    f'<td>{k4["class_rates_after_K4_early_half"].get(k, {}).get("rate", 0)*100:.1f}%</td>'
    f'<td>{k4["class_rates_after_K4_late_half"].get(k, {}).get("rate", 0)*100:.1f}%</td></tr>'
    for k, v in k4['class_rates_after_K4'].items())

# changes vs 358
d358 = _norm(json.loads((OBS / '2026358-candidate.json').read_text(encoding='utf-8'))['selection'])
kept = [z for z in sel['pool_zodiacs'] if z in d358['pool_zodiacs']]
dropped = [z for z in d358['pool_zodiacs'] if z not in sel['pool_zodiacs']]
added = [z for z in sel['pool_zodiacs'] if z not in d358['pool_zodiacs']]

# expected identity hits (uniform 7/49, exact by code count; taken from audit exc.
# Do NOT recompute from a static number->zodiac map: the era-6 (2026) map differs
# (e.g. in 2026358 number 2 is 蛇, 11 is 猴); a stale map produced 1.71/6.840 here.
exp_disp = exc['display_uniform_7_of_49_by_code_count']
exp_pool = exc['pool_uniform_7_of_49_by_code_count']

# 358 settlement facts
setl = s['settlement']

# K4 analysis numbers (for prose)
k4_events = k4['events']
k4_share = k4['share_of_history']
k4_h1 = k4['next_draw_h1']
k4_base = k4['baseline_h1_all_draws']
k4_p4 = k4['P_next_is_K4_after_K4']
k4_p4_all = k4['P_next_is_K4_overall']
k4_pres = k4['presence_after_K4']
k4_rule = k4['rule_replay_after_K4']
k4_rule_e = k4['rule_replay_after_K4_early_half']
k4_rule_l = k4['rule_replay_after_K4_late_half']
k4_rule_all = k4['rule_replay_all_same_era']
k4_l2 = k4['L2_completed_columns_after_K4']
d_records = fa['d_slot_revision2']['record']
d_misses = sum(1 for r in d_records if not r['D_in_next'])
dist_txt = '、'.join(f'{k}命中:{v}期' for k, v in sorted(tr['distribution_display_hits'].items()))

# layout baselines labels for 359
lay0, lay1 = lay[0], lay[1]

# ============================================================ settlement md
md = f"""# 2026358复盘与 K=4 走势分析 · 2026359条件候选（修订4 首期）

## 1. 2026358开奖

`23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴`（期号 2026358、时间 2026-12-24 21:32:32）

- 顺序即网站列顺序；`+` 后为特码。
- 生肖（按仓库码表）：猴×3、豬×2、鷄×1、蛇×1 → **K=4**（不同身份数 4；上期 357 为 K=6）。
- 与357已开身份（蛇、羊、馬、龍、豬、狗）重复 蛇、豬 2 个；新面孔 猴、鷄。
- 来源与边界：号码+生肖转录自用户 2026-12-25 的截图（图上只有号码与生肖，没有期号与开奖时间）；期号与时间来自第三方年度历史接口，号码与生肖与截图一致，与仓库历史文件同源。**非官方或监管认证。**

## 2. 358候选逐项结算（机器档 `2026358-settlement.json`）

| 栏位 | 候选 | 身份命中 | 球命中 |
|---|---|---|---|
| Top 单肖 | {setl["top_zodiac"]} | {"1/1" if setl["top_hit"] else "0/1"} | {setl["top_number_hits"] or "—"} |
| 二肖（pair=Top+A） | {'＋'.join(setl["pair_zodiacs"])} | {setl["pair_identity_hit_count"]}/2 | {setl["pair_ball_hits"]} |
| 三肖（triple=Top+B+C） | {'＋'.join(setl["triple_zodiacs"])} | {setl["triple_identity_hit_count"]}/3 | {setl["triple_ball_hits"]} |
| 展示五肖 | {'、'.join(setl["display_zodiacs"])} | **{setl["display_identity_hit_count"]}/5** | 0/{setl["display_code_count"]}（均匀期望 {setl["display_number_hit_expectation_uniform"]:.2f}） |
| 六肖池（五肖＋替补） | {'、'.join(setl["pool_zodiacs"])} | **{setl["pool_identity_hit_count"]}/6** | 0/{setl["pool_code_count"]}（均匀期望 {setl["pool_number_hit_expectation_uniform"]:.2f}） |
| 替补 | {setl["reserve_zodiacs"][0]} | {"命中" if setl["reserve_identity_hits"] else "未中"} | {setl["reserve_number_hits"] or "—"} |

**结果：全灭。** 开出的 4 个身份 {'、'.join(setl["missed_identities"])} 全部落在六肖池之外（池外即未选的 馬、龍、羊、狗、虎、兔——上一版候选的 6 个池员一个都没开）。均匀基线（7/49、按码数精确）下 21 码期望中 3.00、25 码期望中 3.57，实际为 0；这是基线下的尾部事件，但不是不可能事件（均匀 7/49 下 21 码全空概率 = C(28,7)/C(49,7) ≈ 1.38%，是尾部事件但并非不可能）。

## 3. 358为什么全灭（槽位归因）

358 是修订3规则（档位排序＋并列档页面顺序＋Top共因布局）的第 2 期，槽位逐个对账：

**进池的 6 个身份（全部未中）：**

| 身份 | 选时槽位 | 上期球数 | 358 |
|---|---|---|---|
{rows_col}

**未进池的 6 个身份（开了 4 个）：**

| 身份 | 选时槽位 | 上期球数 | 358 |
|---|---|---|---|
{rows_excl}

要点：

1. **T3 并列档的取舍被反杀**：并列档内 页面顺序取了 虎（D）与 兔（替补），被排除的 蛇、猴、豬 三个身份全部开出（3/3）。并列档命中率本来就低（44期 16/39），但这次是"排进去的全不中、踢出去的全中"。
2. **T2 连≥2·单球（龍、羊、狗）0/3**：该类 44 期命中 33/55（60%），单期 0/3 概率约 0.064，属正常波动上沿，但与并列档一起把整池拖空。
3. **T1 五码肖 馬 未中**：五码肖 44 期 25/38（65.8%），单次未中正常。
4. **池外的 T4/T5 反而开了**：猴（T4）、鷄（T5）开出，加上 T3 被排除的 蛇、豬——4 个开出身份里 4 个都在池外。
5. **K=4 背景**：358 自身是 K=4。对"K=4 之后怎么走"的系统分析见 §4——它直接引出了修订4。

## 4. 历史走势：只出现 4 个生肖（K=4）之后

口径：仓库 2408 行（2020130–2026358）中可判定的相邻期对；K=上期不同身份数。K=4 事件 **{k4_events} 次，占历史 {k4_share*100:.2f}%**（末次事件无下期，回放样本 {k4_h1['n']}）。

### 4.1 下一期整体分布

| 指标 | K=4 之后 | 全体基线 |
|---|---|---|
| 样本 | {k4_h1['n']} | {k4_base['n']} |
| 下期 K 均值 | {k4_h1['next_K_mean']:.4f} | {k4_base['next_K_mean']:.4f} |
| 与上期已开集合重叠均值 | {k4_h1['overlap_with_K4_set_mean']:.4f} | {k4_base['overlap_with_K4_set_mean']:.4f} |
| 新面孔均值 | {k4_h1['new_faces_mean']:.4f} | {k4_base['new_faces_mean']:.4f} |
| 下期仍为 K=4 的比例 | **{k4_p4*100:.2f}%** | {k4_p4_all*100:.2f}% |
| 上期已开身份·次期再现 | {k4_pres['drawn_identities_next']['rate']*100:.2f}% | {k4_pres['baseline_drawn_next']['rate']*100:.2f}% |
| 上期缺席身份·次期开出 | {k4_pres['absent_identities_next']['rate']*100:.2f}% | {k4_pres['baseline_absent_next']['rate']*100:.2f}% |

- **机械项警告**：上期只有 4 个身份可供重叠，所以下期重叠均值 {k4_h1['overlap_with_K4_set_mean']:.2f}（基线 {k4_base['overlap_with_K4_set_mean']:.2f}）与新面孔均值 {k4_h1['new_faces_mean']:.2f}（基线 {k4_base['new_faces_mean']:.2f}）是**算术必然**（缺席身份池变大），不是"K4 之后更冷/更热"的证据。再现率 {k4_pres['drawn_identities_next']['rate']*100:.2f}% vs {k4_pres['baseline_drawn_next']['rate']*100:.2f}% 方向相反的微小差异同样不足为凭。
- 非机械的唯一显著差异：**K=4 本身更易连续出现（{k4_p4*100:.2f}% vs 基线 {k4_p4_all*100:.2f}%）**。样本 144/2408、未经多重比较校正，只作样本内观察记录，不作预测承诺。

### 4.2 K=4 之后的档位命中率（全体 / 前半 / 后半）

| 档位类 | K4后全体 | 前半 | 后半 |
|---|---|---|---|
{k4_cls_rows}

读法：五码缺席（five_absent）在 K4 后仍是最高档 {k4['class_rates_after_K4']['five_absent']['rate']*100:.1f}%，缺席≥4期仍最差 {k4['class_rates_after_K4']['4absent_gap4p']['rate']*100:.1f}%；但前后半在 five_present（{k4['class_rates_after_K4_early_half']['five_present']['rate']*100:.1f}% → {k4['class_rates_after_K4_late_half']['five_present']['rate']*100:.1f}%）等档上**符号翻转**，K4 子样本（每半约 70 事件）不足以分辨档位差异。

### 4.3 K=4 之后跑现行档位规则（回放，与 §6 同口径）

| 口径 | 规则命中均值 | 均匀基线 | 差 |
|---|---|---|---|
| 全体 {k4_rule_all['transitions']} 期对 | {k4_rule_all['rule_display_hits_mean']:.4f} | {k4_rule_all['uniform_null_mean']:.4f} | +{k4_rule_all['rule_display_hits_mean']-k4_rule_all['uniform_null_mean']:.4f} |
| K=4 之后 {k4_rule['transitions']} 期对 | **{k4_rule['rule_display_hits_mean']:.4f}** | **{k4_rule['uniform_null_mean']:.4f}** | **{k4_rule['rule_display_hits_mean']-k4_rule['uniform_null_mean']:+.4f}** |
| K4后前半 {k4_rule_e['transitions']} 期对 | {k4_rule_e['rule_display_hits_mean']:.4f} | {k4_rule_e['uniform_null_mean']:.4f} | {k4_rule_e['rule_display_hits_mean']-k4_rule_e['uniform_null_mean']:+.4f} |
| K4后后半 {k4_rule_l['transitions']} 期对 | {k4_rule_l['rule_display_hits_mean']:.4f} | {k4_rule_l['uniform_null_mean']:.4f} | {k4_rule_l['rule_display_hits_mean']-k4_rule_l['uniform_null_mean']:+.4f} |

**结论：K=4 之后档位排序规则不优于均匀基线**（−0.018 身份/期），前后半还符号相反（−0.105 / +0.072）；全体的 +0.124 增益全部来自非 K4 样本，且本身量级就小（见 §6 走前向）。修订3 布局在 K4 后 143 期的完整栏分布：0 栏 {k4_l2['0']} 期、1 栏 {k4_l2['1']} 期、2 栏 {k4_l2['2']} 期、3 栏 {k4_l2['3']} 期。

## 5. 策略纠正：修订4（K=4 条件分支）

依据 = §4 的 K4 回放（排序无优势）＋ §3 的槽位归因（并列档取舍被反杀）。机器档 `2026358-strategy-correction.json`。

**改什么：**

1. **新增 K4 条件分支**：上期 K=4 时，非 Top 位不做档位＋并列排序，直接按**页面顺序**取位填满五码（缺席≥4期的 T5 仍放最后），Top 仍取五码肖单肖四码。
2. 本版（359）即该分支首期：358 是 K=4 → 展示 = Top馬 ＋ 页面顺序前四（牛、虎、兔、龍），替补 蛇。

**不动什么（以及为什么）：**

- Top 仍取五码肖：五码缺席档 K4 后仍 {k4['class_rates_after_K4']['five_absent']['rate']*100:.1f}%（全体 {ct['five_absent']['rate']*100:.1f}%）为最高档。
- 组合布局 pair=Top+A、triple=Top+B+C 不改：44 期反事实 完整栏 {lay0['label'] and fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}（全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}），新布局完整栏更多；两者零栏差只归因于共因集中，不据此声称优势。
- 非 K4 期继续按修订3（并列档页面顺序取位）；状态类命中率、走前向回放原样保留。

**性质**：事后修正、探索性、无样本外地位；修订4 明确**不声称预测优势**——§4.3 恰好证明 K4 后排序无优势，所以干脆不排。状态类与走前向数字照旧披露（见 §6/§7），不复活任何已否决的论证（近30%速率、按肖独立零假设等一律不用）。

## 6. 多期失利总结更新（44 期，{tr['periods'][0]}–{tr['periods'][1]}）

| 区间 | 期数 | 展示均值 | 均匀均值 |
|---|---|---|---|
{rows_blk}

**分布**：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}；Top 命中率 {tr['top_hit_rate']*100:.1f}%；二肖完整 {tr['pair_full_rate']*100:.1f}%；三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差：44 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、最近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}）。

**槽位拆解（44 期已发布名单，逐栏）：**

| 槽位类 | 命中/在位 | 命中率 |
|---|---|---|
{rows_stat}

- D 位（修订2的四码共因位）：{len(d_records)} 期中漏 {d_misses}（355/356/357/358 连漏 4 期）。
- 全空列表 {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']} → 修订3布局 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']}；完整栏 {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']} → {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']}。
- 本版结论（机器档原话）：{fa['conclusion']}

**走前向回放（{wlk['transitions']} 期对）**：页面顺序 {wlk['rule_mean_page_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}（+{wlk['rule_mean_page_tiebreak']-wlk['uniform_null_mean']:.4f} 身份/期）。**排序增益不稳定、量级小，不构成预测优势。**

## 7. 2026359条件候选（修订4 首期；探索性、事后、非预注册）

**名单**：Top {sel["top_zodiac"]}；A {sel["A"]}、B {sel["B"]}、C {sel["C"]}、D {sel["D"]}；替补 {sel["reserve_zodiac"]}；二肖 {sel["pair_zodiacs"][0]}＋{sel["pair_zodiacs"][1]}；三肖 {sel["triple_zodiacs"][0]}＋{sel["triple_zodiacs"][1]}＋{sel["triple_zodiacs"][2]}；展示 {'、'.join(sel["display_zodiacs"])}；六肖池 {'、'.join(sel["pool_zodiacs"])}。

**展示 21 码**：`{codes(sel['display_codes_sorted'])}`

**六肖池 25 码**：`{codes(sel['pool_codes_sorted'])}`

**与358相比**：保留 {'、'.join(kept) or '（无）'}；去掉 {'、'.join(dropped) or '（无）'}；新增 {'、'.join(added) or '（无）'}；替补 {d358['reserve_zodiac']}→{sel['reserve_zodiac']}；二肖 {d358['pair_zodiacs'][0]}＋{d358['pair_zodiacs'][1]}→{sel['pair_zodiacs'][0]}＋{sel['pair_zodiacs'][1]}；三肖 {'＋'.join(d358['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}；与358开奖重合：展示 0 个、池 {'、'.join(set(sel['pool_zodiacs']) & set(s['distinct_identities'])) or '0个'}。

**触发路径**：358 是 K=4 → 修订4 K4 分支生效：非 Top 按页面顺序（牛、虎、兔、龍、蛇…，鼠 T5 最后），Top 馬（五码肖、缺席1期）不变。

**状态表（截至 2026358）：**

| 生肖 | 档 | 类别 | 类别率 | 年内码数 | 上期 | 距上期 | 上期球数 |
|---|---|---|---|---|---|---|---|
{rows_tier}

**分位（ranking_at_2026359，供参考）：**

| # | 肖 | 档 | 档名 | 类别 | 类别率 | 自身四码基线 | 码数 |
|---|---|---|---|---|---|---|---|
{rows_rank}

**期望命中（均匀 7/49，按码数精确；仅作基线对照，不是预测）**：展示五肖命中身份数期望 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示 21 码期望球数 {7*21/49:.4f}、池 25 码 {7*25/49:.4f}。

**结构风险（明示）**：二三肖共因全是 Top {sel['top_zodiac']}；{sel['top_zodiac']} 不开则二三肖同空。K4 分支不排序，展示成员由页面顺序决定——这是**故意放弃排序**（§4.3），不是新排序法。本版展示五肖与358开奖重合 0、池内仅 蛇 一个358已开身份，连续多期池外开出的尾部风险仍在。

## 8. 边界与不声称

- 号码与生肖来自用户截图转录、第三方年度接口交叉核对；**不是官方或监管认证**。
- 本候选是 358 结果公布后的**事后探索性候选，非预注册**，无样本外地位；修订4 同样是事后修正。
- 展示"五肖中含旧身份数"是版式约束，不是预测；§4.3/§6 的回放差值不构成预测优势；不复活任何已否决的论证口径。
- 不承诺命中；下一期结算将按同一机器口径逐栏给出身份命中与球命中，并在下一份复盘中披露。
"""

(OBS / '2026358-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2026358-settlement.md')

# ============================================================ 359 index page
page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>2026358复盘与 K=4 走势 · 2026359条件候选</title>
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
<h1>2026358复盘：全灭 + K=4 走势分析 + 修订4 → 2026359条件候选</h1>
<p class="note">2026358 开奖（2026-12-24）：23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴，K=4。358 候选<b>全灭</b>：展示 0/5、六肖池 0/6、四个组合栏全 0，21 码 0 个（均匀期望 3.00）。号码+生肖转录自用户 2026-12-25 截图、第三方年度接口同源相符，非官方认证。按你的要求，本轮给出：① 358 失败逐项归因；② <b>历史 K=4（只出现4个生肖）之后的走势分析</b>；③ 策略纠正 <b>修订4</b>；④ 2026359 候选（修订4 首期）。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a>
</header>

<h2>① 2026358 逐项结算（全灭）</h2>
<div class="card">
<table>
<tr><th>栏位</th><th>候选</th><th>身份命中</th><th>球命中</th></tr>
<tr><td>Top 单肖</td><td>{setl["top_zodiac"]}</td><td>{"1/1" if setl["top_hit"] else "<b class='hot'>0/1</b>"}</td><td>—</td></tr>
<tr><td>二肖（pair=Top+A）</td><td>{'＋'.join(setl["pair_zodiacs"])}</td><td><b class="hot">{setl["pair_identity_hit_count"]}/2</b></td><td>{setl["pair_ball_hits"]}</td></tr>
<tr><td>三肖（triple=Top+B+C）</td><td>{'＋'.join(setl["triple_zodiacs"])}</td><td><b class="hot">{setl["triple_identity_hit_count"]}/3</b></td><td>{setl["triple_ball_hits"]}</td></tr>
<tr><td>展示五肖</td><td>{'、'.join(setl["display_zodiacs"])}</td><td><b class="hot">{setl["display_identity_hit_count"]}/5</b></td><td>0/{setl["display_code_count"]}（期望 {setl["display_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>六肖池</td><td>{'、'.join(setl["pool_zodiacs"])}</td><td><b class="hot">{setl["pool_identity_hit_count"]}/6</b></td><td>0/{setl["pool_code_count"]}（期望 {setl["pool_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>替补</td><td>{setl["reserve_zodiacs"][0]}</td><td>未中</td><td>—</td></tr>
</table>
<p>开出的 4 个身份 <b>{'、'.join(setl["missed_identities"])}</b> 全部落在池外——上一版候选的 6 个池员（馬、龍、羊、狗、虎、兔）一个都没开。</p>
<h3>槽位归因：进池 6 个全不中 / 池外开了 4 个</h3>
<table>
<tr><th>身份</th><th>选时槽位</th><th>上期球</th><th>358</th></tr>
{rows_col}
<tr><td colspan="4" style="background:#eef2f7"><b>池外（开了4个）</b></td></tr>
{rows_excl}
</table>
<ul class="note">
<li><b>T3 并列档反杀</b>：页面顺序取了 虎(D)、兔(替补)，被排除的 蛇、猴、豬 全开（3/3）；并列档 44 期本就只有 16/39。</li>
<li><b>T2 连≥2·单球 龍羊狗 0/3</b>：该类 44 期 33/55，单期 0/3 概率约 0.064，波动上沿。</li>
<li>T1 五码肖 馬 未中（该档 44 期 25/38）；池外 T4 猴、T5 鷄 开出。</li>
</ul>
</div>

<h2>② 历史走势：只出现 4 个生肖（K=4）之后</h2>
<div class="card">
<p class="note">口径：2408 个可判定期对（2020130–2026358），K=上期不同身份数。K=4 事件 <b>{k4_events} 次（{k4_share*100:.2f}%）</b>，回放样本 {k4_h1['n']}。</p>
<h3>下一期整体分布</h3>
<table>
<tr><th>指标</th><th>K=4 之后</th><th>全体基线</th></tr>
<tr><td>下期 K 均值</td><td>{k4_h1['next_K_mean']:.4f}</td><td>{k4_base['next_K_mean']:.4f}</td></tr>
<tr><td>与上期已开集合重叠均值</td><td>{k4_h1['overlap_with_K4_set_mean']:.4f}</td><td>{k4_base['overlap_with_K4_set_mean']:.4f}</td></tr>
<tr><td>新面孔均值</td><td>{k4_h1['new_faces_mean']:.4f}</td><td>{k4_base['new_faces_mean']:.4f}</td></tr>
<tr><td><b>下期仍为 K=4</b></td><td><b class="hot">{k4_p4*100:.2f}%</b></td><td>{k4_p4_all*100:.2f}%</td></tr>
<tr><td>上期已开身份·次期再现</td><td>{k4_pres['drawn_identities_next']['rate']*100:.2f}%</td><td>{k4_pres['baseline_drawn_next']['rate']*100:.2f}%</td></tr>
<tr><td>上期缺席身份·次期开出</td><td>{k4_pres['absent_identities_next']['rate']*100:.2f}%</td><td>{k4_pres['baseline_absent_next']['rate']*100:.2f}%</td></tr>
</table>
<ul class="note">
<li><b>机械项警告</b>：上期只有 4 个身份可重叠 → 重叠 {k4_h1['overlap_with_K4_set_mean']:.2f} vs {k4_base['overlap_with_K4_set_mean']:.2f}、新面孔 {k4_h1['new_faces_mean']:.2f} vs {k4_base['new_faces_mean']:.2f} 是<b>算术必然</b>，不是"K4 后更冷/更热"的证据。</li>
<li>唯一非机械差异：<b>K=4 更易连续出现（{k4_p4*100:.2f}% vs 基线 {k4_p4_all*100:.2f}%）</b>；144/2408、未做多重比较校正，只作样本内记录，不作预测承诺。</li>
</ul>
<h3>K4 之后的档位命中率</h3>
<table>
<tr><th>档位类</th><th>K4后全体</th><th>前半</th><th>后半</th></tr>
{k4_cls_rows}
</table>
<p class="note">五码缺席仍是最高档 {k4['class_rates_after_K4']['five_absent']['rate']*100:.1f}%、缺席≥4期仍最差 {k4['class_rates_after_K4']['4absent_gap4p']['rate']*100:.1f}%；但前后半多档符号翻转（如 five_present {k4['class_rates_after_K4_early_half']['five_present']['rate']*100:.1f}% → {k4['class_rates_after_K4_late_half']['five_present']['rate']*100:.1f}%），K4 子样本每半约 70 事件，不足以分辨档位差异。</p>
<h3>K4 之后跑现行档位规则（回放）</h3>
<table>
<tr><th>口径</th><th>规则</th><th>均匀基线</th><th>差</th></tr>
<tr><td>全体 {k4_rule_all['transitions']} 期对</td><td>{k4_rule_all['rule_display_hits_mean']:.4f}</td><td>{k4_rule_all['uniform_null_mean']:.4f}</td><td>+{k4_rule_all['rule_display_hits_mean']-k4_rule_all['uniform_null_mean']:.4f}</td></tr>
<tr><td><b>K4后 {k4_rule['transitions']} 期对</b></td><td><b>{k4_rule['rule_display_hits_mean']:.4f}</b></td><td><b>{k4_rule['uniform_null_mean']:.4f}</b></td><td><b class="hot">{k4_rule['rule_display_hits_mean']-k4_rule['uniform_null_mean']:+.4f}</b></td></tr>
<tr><td>K4后前半 {k4_rule_e['transitions']}</td><td>{k4_rule_e['rule_display_hits_mean']:.4f}</td><td>{k4_rule_e['uniform_null_mean']:.4f}</td><td>{k4_rule_e['rule_display_hits_mean']-k4_rule_e['uniform_null_mean']:+.4f}</td></tr>
<tr><td>K4后后半 {k4_rule_l['transitions']}</td><td>{k4_rule_l['rule_display_hits_mean']:.4f}</td><td>{k4_rule_l['uniform_null_mean']:.4f}</td><td>{k4_rule_l['rule_display_hits_mean']-k4_rule_l['uniform_null_mean']:+.4f}</td></tr>
</table>
<p><b>结论</b>：K=4 之后排序规则不优于均匀（−0.018 身份/期），前后半符号相反（−0.105 / +0.072）；全体 +0.124 的增益全部来自非 K4 样本，量级本身也小。→ 这就是修订4 的直接依据。</p>
</div>

<h2>③ 策略纠正：修订4（K=4 条件分支）</h2>
<div class="card">
<ul>
<li><b>改</b>：上期 K=4 时，非 Top 位不再档位＋并列排序，按<b>页面顺序</b>填满五码（T5 缺席≥4期仍最后）；Top 仍为五码肖单肖。依据：§② K4 后排序无优势 + §① 并列档取舍被反杀。</li>
<li><b>不动</b>：Top 取五码肖（K4 后 five_absent 仍最高档 {k4['class_rates_after_K4']['five_absent']['rate']*100:.1f}%）；组合布局 pair=Top+A、triple=Top+B+C（44 期反事实完整栏 {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}、全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}）；非 K4 期继续修订3。</li>
<li><b>性质</b>：事后、探索性、无样本外地位，<b>不声称预测优势</b>；机器档 <code>2026358-strategy-correction.json</code>。</li>
</ul>
</div>

<h2>④ 44 期多期失利总结（{tr['periods'][0]}–{tr['periods'][1]}）</h2>
<div class="card">
<table>
<tr><th>区间</th><th>期数</th><th>展示均值</th><th>均匀均值</th></tr>
{rows_blk}
</table>
<p>分布：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs {tr['uniform_null_mean']:.3f}；Top {tr['top_hit_rate']*100:.1f}%、二肖完整 {tr['pair_full_rate']*100:.1f}%、三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差 44 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}）。</p>
<h3>槽位拆解</h3>
<table>
<tr><th>槽位类</th><th>命中/在位</th><th>命中率</th></tr>
{rows_stat}
</table>
<p class="note">D 位（修订2四码共因）{len(d_records)} 期漏 {d_misses}（355–358 连漏 4 期）；全空列表 {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']} → 修订3布局 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']}；完整栏 {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']} → {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']}。走前向 {wlk['transitions']} 期对：页面顺序 {wlk['rule_mean_page_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}——<b>排序增益不稳定、量级小，不构成预测优势</b>。</p>
</div>

<h2>⑤ 2026359 条件候选（修订4 首期；探索性、事后、非预注册）</h2>
<div class="card">
<p><b>Top {sel['top_zodiac']}</b>（五码肖、缺席1期）；A {sel['A']}、B {sel['B']}、C {sel['C']}、D {sel['D']}；替补 <b>{sel['reserve_zodiac']}</b>；二肖 <b>{'＋'.join(sel['pair_zodiacs'])}</b>；三肖 <b>{'＋'.join(sel['triple_zodiacs'])}</b>；展示五肖 <b>{'、'.join(sel['display_zodiacs'])}</b>；六肖池 {'、'.join(sel['pool_zodiacs'])}。</p>
<p><b>展示 21 码：</b><code>{codes(sel['display_codes_sorted'])}</code></p>
<p><b>六肖池 25 码：</b><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="note"><b>触发路径</b>：358 是 K=4 → 修订4 K4 分支：非 Top 按页面顺序 牛、虎、兔、龍（蛇替补，鼠 T5 最后），Top 馬不变。<b>与358相比</b>：保留 {'、'.join(kept)}；去掉 {'、'.join(dropped)}；新增 {'、'.join(added)}；替补 {d358['reserve_zodiac']}→{sel['reserve_zodiac']}；二肖 {d358['pair_zodiacs'][0]}＋{d358['pair_zodiacs'][1]}→{'＋'.join(sel['pair_zodiacs'])}；三肖 {'＋'.join(d358['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}。与358开奖重合：展示 0、池 {'、'.join(set(sel['pool_zodiacs']) & set(s['distinct_identities']))}。</p>
<h3>状态表（截至 2026358）</h3>
<table>
<tr><th>生肖</th><th>档</th><th>类别</th><th>类别率</th><th>年内码数</th><th>上期</th><th>距上期</th><th>上期球数</th></tr>
{rows_tier}
</table>
<p class="note">期望（均匀 7/49 按码数精确，仅基线对照）：展示五肖命中身份数 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示21码期望球数 {7*21/49:.4f}、池25码 {7*25/49:.4f}。</p>
<p class="note"><b>结构风险</b>：二三肖共因全是 Top {sel['top_zodiac']}，{sel['top_zodiac']} 不开则二三肖同空；K4 分支不排序（故意放弃排序，见 §②）；展示与358开奖重合 0、池内仅 蛇 一个已开身份，连续池外开出的尾部风险仍在。</p>
</div>

<h2>⑥ 边界与不声称</h2>
<div class="card">
<ul class="note">
<li>号码与生肖来自用户截图转录、第三方年度接口交叉核对，<b>非官方或监管认证</b>。</li>
<li>359 候选与修订4 均为 358 公布后的事后探索，<b>非预注册</b>，无样本外地位。</li>
<li>回放差值（+0.124 全体 / −0.018 K4后）不构成预测优势；不复活已否决论证口径；不承诺命中。</li>
<li>完整机器档：<a href="2026359-candidate.json">候选JSON</a> · <a href="2026359-analysis-audit.json">审计</a> · <a href="2026358-strategy-correction.json">修订4</a> · <a href="2026358-settlement.json">358结算</a> · <a href="2026358-settlement.md">完整分析(md)</a> · <a href="2026359-freeze-record.json">冻结记录</a></li>
</ul>
</div>
</body>
</html>
"""
(OBS / '2026359-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026359-index.html')

# ==================================================== patch observations index
def repf(path, tag, old, new):
    p = Path(path)
    h = p.read_text(encoding='utf-8')
    n = h.count(old)
    assert n == 1, f'{tag}: expected 1 match, got {n} in {p}'
    p.write_text(h.replace(old, new, 1), encoding='utf-8')
    print(f'patched {tag}')

# observations/index.html: header line + replace current card with (359 card + 358 settlement card)
p = OBS / 'index.html'
html = p.read_text(encoding='utf-8')

old_head = html[html.find('<p>走势图已更新至2026357'):]
old_head = old_head[:old_head.find('</p>') + 4]
new_head = ('<p>走势图已更新至2026358；该期号码与生肖转录自用户2026-12-25的截图（图上只有号码与生肖，'
            '没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026358、时间 '
            '2026-12-24 21:32:32，号码与生肖一致，但这不是官方或监管认证。2026358候选全灭（展示0/5、'
            '六肖池0/6），复盘、K=4走势分析与修订4见下；2026359现展示为2026-12-25的条件候选（探索性、'
            '事后、非预注册），首用修订4（上期K=4时非Top按页面顺序取位，记录于 2026358-strategy-correction.json）。'
            '358及更早的候选、结算与SHA清单分别留存，未回写。</p>')
n = html.count(old_head)
assert n == 1, f'obs index head: {n}'
html = html.replace(old_head, new_head, 1)

s_i = html.find('<h2>2026358条件候选（探索性人工方案；非官方；修订3 首期）</h2>')
assert s_i != -1, 'obs index current card'
sec_start = html.rfind('<section class="card">', 0, s_i)
sec_end = html.find('</section>', s_i) + len('</section>')
new_cards = f'''<section class="card">
<h2>2026359条件候选（探索性人工方案；非官方；修订4 首期）</h2>
<p><strong>当前候选：</strong>六肖池馬、牛、虎、兔、龍、蛇；Top馬；A牛、B虎、C兔、D龍；二肖馬＋牛；三肖馬＋虎＋兔；展示馬、牛、虎、兔、龍；蛇替补。与358相比 龍、羊、狗 退出、牛、兔 进入，替补 兔→蛇；<b>规则换为修订4</b>：上期K=4触发，非Top按页面顺序取位填满五码（T5仍最后），Top仍单肖，pair=Top+A、triple=Top+B+C 布局不变。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="muted">触发：358 K=4（23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴）→ K4分支：非Top页面顺序 牛、虎、兔、龍（蛇替补，鼠 T5 最后）。44期失利总结：并列位 16/39、缺席≥4位 0/10、D位 21/38——修订4 对症改为 K4 后不排序（K4回放 2.2727 vs 均匀 2.2902，排序无优势）。走前向回放 2402个期对：页面顺序2.4879 vs 均匀2.3638，不构成预测优势。</p>
<ul><li><a href="2026359-index.html">359说明页</a> · <a href="2026358-settlement.md">358复盘与359完整分析</a> · <a href="2026359-candidate.json">候选JSON</a> · <a href="2026359-analysis-audit.json">机器审计</a> · <a href="2026358-strategy-correction.json">修订4纠正记录</a> · <a href="2026359-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026358结果与结算（全灭）</h2>
<p>用户截图：23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴（猴×3、豬×2，<b>K=4</b>；与357重复 蛇、豬 2个，新面孔 猴、鷄）。358候选：<b>全灭</b>——Top馬未中；二肖馬＋龍 0/2；三肖馬＋羊＋狗 0/3；展示 <b>0/5</b>、21码0个（期望3.00）；六肖池 0/6、25码0个（期望3.57）；替补兔未中。开出的 猴、鷄、豬、蛇 全在池外；并列档踢出的 蛇、猴、豬 全部开出（3/3），进池的龍羊狗 T2 位 0/3。</p>
<p class="muted">44期已发布名单：展示均值2.682（均匀2.453，配对t=+1.70），Top 61.4%，二肖完整27.3%、三肖完整4.5%；K=4走势分析与修订4依据见 2026359-index.html 与 2026358-strategy-correction.json。</p>
<ul><li><a href="2026358-settlement.md">358复盘与359分析</a> · <a href="2026358-settlement.json">机器结算</a> · <a href="2026359-source-358.json">358来源记录</a> · <a href="2026359-source-crosscheck.json">第三方核对</a> · <a href="2026358-candidate.json">358候选（保留）</a></li></ul>
</section>'''
html = html[:sec_start] + new_cards + html[sec_end:]
p.write_text(html, encoding='utf-8')
print('patched observations/index.html')

# ==================================================== observations/README.md
old_h = '## 2026358条件候选（当前展示；非预注册；修订3 首期）'
new_block = f'''## 2026359条件候选（当前展示；非预注册；修订4 首期）

- 六肖池馬、牛、虎、兔、龍、蛇；Top馬；A=牛、B=虎、C=兔、D=龍；二肖馬＋牛；三肖馬＋虎＋兔；展示馬、牛、虎、兔、龍；蛇替补。展示21码／池25码。
- **修订4（记录于 2026358-strategy-correction.json）**：上期K=4时非Top不做档位＋并列排序、按页面顺序取位填满五码（T5缺席≥4期仍最后），Top仍取五码肖；pair=Top+A、triple=Top+B+C 布局不变；非K4期继续修订3。依据：K4后回放 2.2727 vs 均匀 2.2902（排序无优势、前后半符号相反）+ 358并列档取舍被反杀（踢出的蛇猴豬全开）。事后、探索性、不声称预测优势。
- 触发：358 K=4 → 非Top页面顺序 牛、虎、兔、龍（蛇替补，鼠 T5 最后）。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2402个期对：页面顺序2.4879 vs 均匀2.3638，**不构成预测优势**。共因全是 Top：馬不开则二三肖同空（K4分支布局 P全空 0.0331）。
- [说明页](2026359-index.html) · [358复盘与359完整分析](2026358-settlement.md) · [候选JSON](2026359-candidate.json) · [机器审计](2026359-analysis-audit.json) · [修订4纠正记录](2026358-strategy-correction.json) · [冻结记录（非预注册）](2026359-freeze-record.json)。

## 2026358条件候选（已按358结算：全灭；修订3 首期，历史记录）'''
repf(OBS / 'README.md', 'obs readme current section', old_h, new_block)

# insert a 358-settlement summary right before the (now historical) 358 section's body? Keep simple:
# prepend settlement block after the demoted heading's first bullet — instead add a dedicated section above.
repf(OBS / 'README.md', 'obs readme 358 settlement note',
     '## 2026358条件候选（已按358结算：全灭；修订3 首期，历史记录）\n',
     '''## 2026358已按358结算（全灭；K=4 走势分析见 2026358-settlement.md）

- 结果 `23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴`（K=4；用户截图，第三方年度接口同源，非官方认证）。358候选全灭：Top 0/1、二肖 0/2、三肖 0/3、展示 **0/5**（21码0/21，期望3.00）、六肖池 **0/6**（25码0/25，期望3.57）、替补兔未中；开出的 猴、鷄、豬、蛇 全在池外，并列档踢出的 蛇猴豬 3/3 全开。
- 失利归因与 K=4 之后的历史走势（144次事件：K4再现 10.49% vs 5.98%、K4后排序 2.2727 vs 2.2902 无优势、机械项警告）→ [2026358-settlement.md](2026358-settlement.md) / [2026359-index.html](2026359-index.html)。据此出修订4。
- 44期（2026309–2026358）失利量化：展示均值2.682 vs 均匀2.453（配对t=+1.70）；槽位——五码位 25/38、连≥2单球位 33/55 撑住，并列位 16/39、缺席≥4位 0/10、D位 21/38（355–358连漏）；44期反事实 旧布局完整栏41/全空12 → 新布局51/17。

## 2026358条件候选（历史记录；修订3 首期）
''')

# ==================================================== root README.md
old_lead = html_root_old = None
p = ROOT / 'README.md'
h = p.read_text(encoding='utf-8')
old_lead = h[h.find('这是GitHub Pages静态站点。'):]
old_lead = old_lead[:old_lead.find('\n\n')]
new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
            '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
            '[2026359候选与358复盘](https://fffsw.github.io/zodiac-trend/observations/2026359-index.html)。'
            '走势图已追加用户截图提供的358结果（23猴、47猴、46鷄、20豬、02蛇、44豬 + 11猴；猴×3豬×2 → K=4；'
            '第三方年度历史接口在期号、顺序、生肖与时间上一致，与2409期历史文件同源，非官方认证），日期标作手工未核验；'
            '原始CSV不覆盖。358候选全灭（展示0/5、六肖池0/6），已出修订4：上期K=4时非Top按页面顺序取位'
            '（2026359为修订4首期，2026-12-25），不保证命中，也不是可信赛前时间戳。')
assert h.count(old_lead) == 1, 'root lead'
h = h.replace(old_lead, new_lead, 1)

old_hist = '## 历史数据（2408期，2020130–2026357）'
new_hist = '## 历史数据（2409期，2020130–2026358）'
assert h.count(old_hist) == 1, 'root hist head'
h = h.replace(old_hist, new_hist, 1)
old_csv = ('- [observations/macaujc2-history-2020130-2026357.csv](observations/macaujc2-history-2020130-2026357.csv)：'
           '**2408 期**（2020130–2026357，含357追加行；357来自用户截图）；此前 2407 期版本 '
           '[macaujc2-history-2020130-2026356.csv](observations/macaujc2-history-2020130-2026356.csv) 及更早版本保留不覆盖。')
new_csv = ('- [observations/macaujc2-history-2020130-2026358.csv](observations/macaujc2-history-2020130-2026358.csv)：'
           '**2409 期**（2020130–2026358，含358追加行；358来自用户截图）；此前 2408 期版本 '
           '[macaujc2-history-2020130-2026357.csv](observations/macaujc2-history-2020130-2026357.csv) 及更早版本保留不覆盖。')
assert h.count(old_csv) == 1, 'root csv bullet'
h = h.replace(old_csv, new_csv, 1)
old_stat = '- 统计口径（2408 期）：每期不同生肖均值 5.68（K=7 占 13.6%）；相邻期重肖均值 2.74；四码肖上一期出现→次期再现约 46~47%、缺席→出现约 45~47%，五码肖出现约 57%。'
new_stat = ('- 统计口径（2409 期）：每期不同生肖均值 5.67；相邻期重肖均值 2.75；四码肖上一期出现→次期再现约 46~47%、'
            '缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 5.98%，其后 K=4 连锁概率 10.49%（样本内观察，见复盘）。')
assert h.count(old_stat) == 1, 'root stat bullet'
h = h.replace(old_stat, new_stat, 1)

old_sec = '## 2026358条件候选（当前展示；修订3 首期）'
new_sec = f'''## 2026359条件候选（当前展示；修订4 首期）

- 六肖池**馬、牛、虎、兔、龍、蛇**；Top**馬**；A牛/B虎/C兔/D龍；二肖**馬＋牛**；三肖**馬＋虎＋兔**；展示五肖**馬、牛、虎、兔、龍**；**蛇**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['pool_codes_sorted'])}`。
- **修订4（本版换规则，记录于 2026358-strategy-correction.json）**：① 上期K=4时，非Top不做档位＋并列排序、按页面顺序取位填满五码（T5缺席≥4期仍最后），Top仍取五码肖——依据是K=4后回放 2.2727 vs 均匀 2.2902（排序无优势、前后半符号相反）与358并列档取舍被反杀（踢出的蛇猴豬3/3全开）；② pair=Top+A、triple=Top+B+C 布局不变（44期反事实完整栏51 vs 41、全空17 vs 12）；③ 非K4期继续修订3。事后、探索性、不声称预测优势。
- 与358相比：保留馬、虎；去掉龍、羊、狗；新增牛、兔、蛇；替补兔→蛇；二肖馬龍→馬牛；三肖馬羊狗→馬虎兔。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2402个期对：页面顺序2.4879 vs 均匀2.3638——**排序增益不稳定、量级小，不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开则二三肖同空；K4分支不排序是故意放弃排序；展示与358开奖重合0、池内仅蛇一个已开身份。
- [359说明页](observations/2026359-index.html) · [358复盘与359完整分析](observations/2026358-settlement.md) · [候选JSON](observations/2026359-candidate.json) · [机器审计](observations/2026359-analysis-audit.json) · [修订4纠正记录](observations/2026358-strategy-correction.json) · [冻结记录（非预注册）](observations/2026359-freeze-record.json) · [SHA清单](observations/2026359.sha256)。

## 2026358已按358结算（全灭；修订3 首期，历史记录）

- 用户截图结果：`23猴、47猴、46鷄、20豬、02蛇、44豬 + 11猴`（图上只有号码与生肖；第三方年度接口给出期号2026358与 2026-12-24 21:32:32，与仓库历史同源，非官方认证）。猴×3、豬×2 → **K=4**；与357重复 蛇、豬 2个身份，新面孔 猴、鷄。
- 358候选结算：Top馬 0/1；二肖馬＋龍 0/2；三肖馬＋羊＋狗 0/3；展示五肖 **0/5**、21码0个（期望3.00）；六肖池 **0/6**、25码0个（期望3.57）；替补兔未中——**全灭**，开出的 猴、鷄、豬、蛇 全在池外。
- 失利归因（并列档反杀、T2位0/3、T1未中）与 **K=4 之后的历史走势**（144次事件：K4再现 10.49% vs 基线5.98%；K4后排序 2.2727 vs 2.2902 无优势、前后半−0.105/+0.072 符号相反；重叠/新面孔差为机械项）见 [observations/2026358-settlement.md](observations/2026358-settlement.md)。据此出修订4。
- 44期（2026309–2026358）失利量化：展示均值 2.682 vs 均匀 2.453（配对t=+1.70，近8期 −0.198 t=−0.48）；槽位——五码位 25/38、连≥2单球位 33/55 撑住，并列位 16/39（41.0%）、缺席≥4位 **0/10**、D位 21/38（355–358连漏4期）；44期反事实：旧布局完整栏 41/全空 12，新布局 51/17。

## 2026358条件候选（历史记录；修订3 首期）'''
assert h.count(old_sec) == 1, 'root 358 sec'
h = h.replace(old_sec, new_sec, 1)
p.write_text(h, encoding='utf-8')
print('patched README.md')

# ==================================================== pre-registration README
p = ROOT / 'pre-registration' / 'README.md'
h = p.read_text(encoding='utf-8')
old_pr = '## 2026358条件候选登记（非预注册）'
new_pr = f'''## 2026359条件候选登记（非预注册）

- 截点2026358，目标2026359；六肖馬、牛、虎、兔、龍、蛇；Top馬；二馬＋牛；三馬＋虎＋兔；展示馬、牛、虎、兔、龍；蛇替补；展示21码／池25码。
- 未创建2026359方法预注册：本版换为**修订4**（上期K=4时非Top按页面顺序取位、Top仍单肖、pair=Top+A、triple=Top+B+C 不变；记录于 2026358-strategy-correction.json），属358结果公布后的事后修正，无样本外地位；K4后回放 2.2727 vs 均匀 2.2902 显示排序无优势，修订4 明确不声称预测优势。[候选](../observations/2026359-candidate.json) · [机器审计](../observations/2026359-analysis-audit.json) · [358复盘与359分析](../observations/2026358-settlement.md) · [修订4](../observations/2026358-strategy-correction.json)。
- 358及更早的候选、结算、冻结记录与SHA清单均未覆盖。

## 2026358条件候选登记（非预注册；已按358结算）'''
assert h.count(old_pr) == 1, 'pr 358 head'
h = h.replace(old_pr, new_pr, 1)
p.write_text(h, encoding='utf-8')
print('patched pre-registration/README.md')

# ==================================================== archive release README
arc_dir = OBS / 'archive' / '2026359-release'
arc_dir.mkdir(parents=True, exist_ok=True)
arc_readme = f'''# 2026359 发布快照（对应远端 d412681 / Actions #116 Success 时的线上文件）

本目录存放 **2026358 关闭时刻**（2026-12-24，2026358 发布后、2026359 未上线前）的线上关键文件副本，供回溯核对；文件未被 2026359 覆盖（2026359 是新的追加发布）。

## 快照内容

- `live-files-at-358-close/`：2026358 发布后的 zodiac_trend.html、observations/index.html、observations/README.md、README.md。
- 同目录 `SHA256SUMS`：快照文件的 sha256。

## 2026358 结果与 2026359 候选（本发布）

- 2026358：`23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴`（K=4；用户截图转录，第三方年度接口同源，非官方认证）。358候选全灭：Top 0/1、二肖 0/2、三肖 0/3、展示 0/5、六肖池 0/6、21码 0/21、25码 0/25。
- K=4 走势分析与修订4 → [../../2026358-settlement.md](../../2026358-settlement.md)；机器档 [../../2026358-strategy-correction.json](../../2026358-strategy-correction.json)。
- 2026359 候选：Top馬；展示 馬、牛、虎、兔、龍；蛇替补；二肖馬＋牛；三肖馬＋虎＋兔；六肖池 馬、牛、虎、兔、龍、蛇。详见 [../../2026359-index.html](../../2026359-index.html)。

## 边界

- 快照非官方认证；2026359 为事后探索性候选（非预注册），不声称预测优势。
'''
(arc_dir / 'README.md').write_text(arc_readme, encoding='utf-8')
print('wrote observations/archive/2026359-release/README.md')

# ================================================================== verify
h = CHART.read_text(encoding='utf-8')
assert h.count('[2026358,') >= 1
assert '新澳门 2026096–2026358 · 263期数据' in h
assert '359条件候选（依据358）' in h
assert '"2026358":{"U":[6,1,2,3,4,5]' in h
assert h.count('359条件候选（依据358）') >= 1
print('verified chart')

print('render ok')
