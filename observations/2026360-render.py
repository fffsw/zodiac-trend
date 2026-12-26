#!/usr/bin/env python3
"""Render the 2026360 release: append 2026359 to the chart, write the 359
settlement / K=7 aftermath / multi-dim market audit / rev5 correction /
360 candidate docs, and patch the index pages and READMEs.

Inputs:
  observations/2026360-candidate.json         next-candidate record (target 2026360)
  observations/2026360-analysis-audit.json    states/ranking at 360, track record (45
                                              lists), failure audit, layout baselines,
                                              k4/k7 aftermath, multi-dim market audit
  observations/2026359-settlement.json        2026359 settlement
  observations/2026359-strategy-correction.json  rev5 (unified finer-state ordering)

Outputs:
  observations/2026359-settlement.md          359复盘 + K=7走势 + 多维审计 + 修订5 + 360条件候选
  zodiac_trend.html                           patched (2026359 row + 2026359 decision key)
  observations/2026360-index.html
  observations/index.html, observations/README.md, README.md,
  pre-registration/README.md                  patched (current sections)
  observations/archive/2026360-release/README.md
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

sel = _norm(rd('2026360-candidate.json')['selection'])
s = rd('2026359-settlement.json')
audit = rd('2026360-analysis-audit.json')
corr = rd('2026359-strategy-correction.json')

tr = audit['track_record_published_lists']
ct = audit['class_table_era_corrected']
fivep = audit['five_code_pooled']
wlk = audit['walk_forward']
stt = audit['state_after_2026359']
rng = audit['ranking_at_2026360']
lay = audit['layout_baselines']
exc = audit['expected_identities_hit_2026359']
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
if '[2026359,' not in html:
    old_row = '[2026358,"12/24",[23,47,46,20,2,44],[8,8,9,11,5,11],11,8]'
    new_row = (old_row +
               ',[2026359,"12/25",[11,12,46,19,25,30],[8,7,9,0,6,1],20,11]')
    rep('chart row', old_row, new_row)
    rep('chart header',
        '新澳门 2026096–2026358 · 263期数据',
        '新澳门 2026096–2026359 · 264期数据')
    rep('chart banner',
        '人工方案展示 · 359条件候选（依据358）·六肖含替补·无摇号',
        '人工方案展示 · 360条件候选（依据359）·六肖含替补·无摇号')
    old_dec = ('"2026358":{"U":[6,1,2,3,4,5],"top":6,"A":1,"B":2,"C":3,"D":4,'
               '"pair":[6,1],"triple":[6,2,3],"top_overlap_mode":"coverage"}};')
    new_dec = ('"2026358":{"U":[6,1,2,3,4,5],"top":6,"A":1,"B":2,"C":3,"D":4,'
               '"pair":[6,1],"triple":[6,2,3],"top_overlap_mode":"coverage"},\n'
               '  "2026359":{"U":[6,11,8,9,5,7],"top":6,"A":11,"B":8,"C":9,"D":5,'
               '"pair":[6,11],"triple":[6,8,9],"top_overlap_mode":"coverage"}};')
    rep('site decision 2026359', old_dec, new_dec)
    old_c = ('// 2026358键：359条件候选（2026-12-25），修订4（上期K=4触发条件分支：'
             '非Top按页面顺序取位填满五码、T5缺席≥4期仍最后、Top仍为单肖四码；'
             '并列档与档位表仅非K4期使用，pair=Top+A、triple=Top+B+C 布局不变）。'
             'Top馬，A牛，B虎，C兔，D龍，蛇替补；二肖馬＋牛，三肖馬＋虎＋兔；'
             '依据见observations/2026358-settlement.md（358复盘、K=4走势分析、修订4与359分析同文）。'
             '358结果由用户截图转录、第三方年度接口相符，非官方认证。')
    new_c = (old_c + '\n'
             '// 2026359键：360条件候选（2026-12-26），修订5（统一档位排序：档内按细分状态率、连期、'
             '上期球数、缺席长、页面顺序细排；K4页面填充分支退役；pair=Top+A、triple=Top+B+C 布局不变）。'
             'Top馬，A豬，B猴，C鷄，D蛇，羊替补；二肖馬＋豬，三肖馬＋猴＋鷄；'
             '依据见observations/2026359-settlement.md（359复盘、多维市面审计、K=7走势、修订5与360分析同文）。'
             '359结果由用户截图转录、第三方年度接口相符，非官方认证。')
    rep('decision ledger comment', old_c, new_c)
    rep('userProvidedManual',
        '|| r[0]===2026358;',
        '|| r[0]===2026358 || r[0]===2026359;')
    rep('rowDateShown',
        "|| r[0]===2026358) ? '手工未核验'",
        "|| r[0]===2026358 || r[0]===2026359) ? '手工未核验'")
    print('chart patched: 264 rows')
else:
    print('chart already patched (264 rows)')

CHART.write_text(html, encoding='utf-8')
print('wrote zodiac_trend.html (264 rows)')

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
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026359"]}</td>'
    f'<td>{"中" if stt[z]["in_2026359"] else "未中"}</td></tr>'
    for z in sel['pool_zodiacs'])

rows_tier = ''.join(
    f'<tr><td>{z}</td><td>{stt[z]["tier_name"]}</td>'
    f'<td>{stt[z]["class"]}</td><td>{stt[z]["subklass"]}</td><td>{stt[z]["class_rate"]*100:.2f}%</td>'
    f'<td>{stt[z]["code_count_2026"]}码</td>'
    f'<td>{"上期开出" if stt[z]["streak"] else "上期缺席"}</td>'
    f'<td>{"连"+str(stt[z]["streak"])+"期" if stt[z]["streak"] else "距上"+str(stt[z]["gap"])+"期"}</td>'
    f'<td>{stt[z]["balls_in_2026359"]}球</td><td>{stt[z]["freq10"]}</td></tr>'
    for z in [x['zodiac'] for x in rng])

rows_rank = ''.join(
    f'<tr><td>{x["rank"]}</td><td>{x["zodiac"]}</td><td>{x["tier"]}</td>'
    f'<td>{x["tier_name"]}</td><td>{x["class"]}</td><td>{x["subklass"]}</td>'
    f'<td>{x["subklass_rate"]*100:.2f}%</td><td>{x["class_rate"]*100:.2f}%</td>'
    f'<td>{x["streak"]}</td><td>{x["absence_len"]}</td><td>{x["balls_in_2026359"]}</td>'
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

# per-column slot audit for 359 (identity labelled with 359 outcome)
rows_col = ''.join(
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026359"]}</td>'
    f'<td>{"中" if stt[z]["in_2026359"] else "未中"}</td></tr>'
    for z in ['馬', '牛', '虎', '兔', '龍', '蛇'])

rows_excl = ''.join(
    f'<tr><td>{z}</td><td>{slot(z)}</td><td>{stt[z]["balls_in_2026359"]}</td>'
    f'<td>{"中" if stt[z]["in_2026359"] else "未中"}</td></tr>'
    for z in ['鼠', '羊', '猴', '鷄', '狗', '豬'])

def _cls_rows(src, ke, kl):
    return ''.join(
        f'<tr><td>{k}</td><td>{v["hits"]}/{v["trials"]} ({v["rate"]*100:.1f}%)</td>'
        f'<td>{src[ke].get(k, {}).get("rate", 0)*100:.1f}%</td>'
        f'<td>{src[kl].get(k, {}).get("rate", 0)*100:.1f}%</td></tr>'
        for k, v in src[ke.replace('_early_half', '')].items())

k7_cls_rows = _cls_rows(k7, 'class_rates_after_K7_early_half', 'class_rates_after_K7_late_half')
k4_cls_rows = _cls_rows(k4, 'class_rates_after_K4_early_half', 'class_rates_after_K4_late_half')

# changes vs 359
d359 = _norm(json.loads((OBS / '2026359-candidate.json').read_text(encoding='utf-8'))['selection'])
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
md = f"""# 2026359复盘与 多维走势审计 · 2026360条件候选（修订5）

## 1. 2026359开奖

`11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬`（期号 2026359、时间 2026-12-25 21:32:32）

- 顺序即网站列顺序；`+` 后为特码。七个号码生肖互不相同 → **K=7**（不同身份数 7，为历年最分散的形态；上期 358 为 K=4）。
- 与358已开身份（猴、鷄、豬、蛇）重复 猴、鷄、豬 3 个；新面孔 羊、鼠、馬、牛 4 个。特码 20豬 本身也是本期第 7 个不同身份。
- 来源与边界：号码+生肖转录自用户 2026-12-26 的截图（图上只有号码与生肖，没有期号与开奖时间）；期号与时间来自第三方年度历史接口，号码与生肖与截图一致，与仓库历史文件同源。**非官方或监管认证。**

## 2. 359候选逐项结算（机器档 `2026359-settlement.json`）

| 栏位 | 候选 | 身份命中 | 球命中 |
|---|---|---|---|
| Top 单肖 | {setl["top_zodiac"]} | {"1/1" if setl["top_hit"] else "0/1"} | {setl["top_number_hits"] or "—"} |
| 二肖（pair=Top+A） | {'＋'.join(setl["pair_zodiacs"])} | {setl["pair_identity_hit_count"]}/2 | {setl["pair_ball_hits"]} |
| 三肖（triple=Top+B+C） | {'＋'.join(setl["triple_zodiacs"])} | {setl["triple_identity_hit_count"]}/3 | {setl["triple_ball_hits"]} |
| 展示五肖 | {'、'.join(setl["display_zodiacs"])} | **{setl["display_identity_hit_count"]}/5** | {setl["display_number_hit_count"]}/{setl["display_code_count"]}（均匀期望 {setl["display_number_hit_expectation_uniform"]:.2f}） |
| 六肖池（五肖＋替补） | {'、'.join(setl["pool_zodiacs"])} | **{setl["pool_identity_hit_count"]}/6** | {setl["pool_number_hit_count"]}/{setl["pool_code_count"]}（均匀期望 {setl["pool_number_hit_expectation_uniform"]:.2f}） |
| 替补 | {setl["reserve_zodiacs"][0]} | {"命中" if setl["reserve_identity_hits"] else "未中"} | {setl["reserve_number_hits"] or "—"} |

**结果：Top 与二肖完整，展示 2/5、六肖池 2/6（非全灭、也非好成绩）。** 命中的是 Top 馬（25，单码命中）与替补位之外的 A 位 牛（30），二肖 馬＋牛 完整、三肖 馬＋虎＋兔 只命中 馬 1/3；虎、兔、龍、蛇 全部未开。均匀基线（7/49、按码数精确）下展示命中身份数期望 {exp_disp:.4f}、池 {exp_pool:.4f}，实际均为 2.0000（身份口径略低于期望；球口径 2/21 vs 期望 3.00 亦低于均值）。注意 K=7 时展示五肖命中身份数的均匀期望按 K/12 粗略近似为 2.9167——身份期望本质上取决于本期 K，而不是选肖规则的优劣。

## 3. 359为什么只中这2个（槽位归因）

359 是修订4（K=4 条件页面填充分支）的首期，槽位逐个对账：

**进池的 6 个身份（中了 2 个）：**

| 身份 | 选时槽位 | 上期球数 | 359 |
|---|---|---|---|
{rows_col}

**未进池的 6 个身份（开了 5 个）：**

| 身份 | 选时槽位 | 上期球数 | 359 |
|---|---|---|---|
{rows_excl}

要点：

1. **页面填充分支的 B/C 位（虎 gap3、兔 gap3）双双落空**：358 是 K=4 → 修订4 分支按页面顺序取了 牛、虎、兔、龍，而正是这批"不排序"选入的身份里，牛中了、虎兔龍三个全灭，替补 蛇（连≥2·多球档，页面顺序居非Top末位）也未中。这是"故意放弃排序"的代价样本：§5 的回放将说明这也是它被修订5退役的原因之一（单期不足以定罪，但与历史回放同向）。
2. **池外重复开出 3 个**：猴、鷄、豬 都是 358 已开身份、359 再开——358 之后的历史上，"上期已开身份次期再现"在 K=4 后并无冷却证据（见 §4），把它们全部排除在池外没有历史依据，只是页面顺序的副产品。豬 甚至连开三期（357–359）。
3. **池外冷位反开**：鼠（选时缺席≥4期，T5 末位）与 羊（缺席1期）开出。单期结果不能支持"追冷"——§5 的连续遗漏表恰恰显示缺席越久次期率越低；这期是波动，不是规律翻转。
4. **Top 馬 稳定命中**：五码肖缺席档继续兑现（该档全历史 55.93%、上期在场 57.76%），是本期唯一命中栏位的锚。

事后反事实（仅作单期说明，不作规则证据）：若 359 按修订3档位排序，展示将为 馬、蛇、龍、羊、猴，其中 馬、羊、猴 三个会中（3/5，高于页面填充实际的 2/5）。一期反事实没有统计地位，列在这里只作归因透明——它不能证明修订3优于修订4，只能说明页面填充当期确实付出了排序信息的代价。

## 4. 历史走势：七个生肖全不同（K=7）之后

口径：仓库 2410 行（2020130–2026359）中可判定的相邻期对；K=上期不同身份数。K=7 事件 **{k7_events} 次，占历史 {k7_share*100:.2f}%**（末次事件即 359 自身，无下期，回放样本 {k7_h1['n']}）。本节与上一期的 K=4 分析同口径对照。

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

- **机械项警告**：上期有 7 个身份可供重叠，所以重叠均值 {k7_h1['overlap_with_prev_set_mean']:.2f}（基线 {k7_base['overlap_with_prev_set_mean']:.2f}）与新面孔 {k7_h1['new_faces_mean']:.2f}（基线 {k7_base['new_faces_mean']:.2f}）大多是一碰即中的算术结果，不是"K7 后更热"的直接证据；身份层面的再现率 {k7_pres['drawn_identities_next']['rate']*100:.2f}% vs 缺席者进入率 {k7_pres['absent_identities_next']['rate']*100:.2f}% 才是可比口径，两者只差 2.5 个百分点。
- 非机械观察：**K=7 本身略更易连续出现（{k7_p7*100:.2f}% vs 基线 {k7_p7_all*100:.2f}%）**，且下期 K 均值 {k7_h1['next_K_mean']:.4f} 高于全体 {k7_base['next_K_mean']:.4f}，分半结果见机器档（early/late 两半的档位排序方向一致）。与上期 K=4 的"自身再现 10.42% vs 基线 5.98%"同向，属同一类弱持续性样本内观察，未经多重比较校正，不作预测承诺。
- 359 自身即 358（K=4）之后的一期：K=4 之后下期为 K=7 的比例 {k4_p7after*100:.2f}%（144 次 K4 事件的分布，见机器档），与基线 13.62% 无可辨差异；"K4 后跳到 K7"在历史上并不罕见。

### 4.2 K=7 之后的档位命中率（全体 / 前半 / 后半）

| 档位类 | K7后全体 | 前半 | 后半 |
|---|---|---|---|
{k7_cls_rows}

读法：档位排序在 K7 之后**保持**——五码在场 {k7['class_rates_after_K7']['five_present']['rate']*100:.1f}% 居首、连≥2·单球 {k7['class_rates_after_K7']['4present_streak2p_single']['rate']*100:.1f}% 次之、缺席≥4期 {k7['class_rates_after_K7']['4absent_gap4p']['rate']*100:.1f}% 垫底，与全体排序一致，两个半程方向相同。这与 K=4 之后"前后半符号翻转"的图景恰好相反。

### 4.3 K=7 之后跑档位规则（回放，与 §6 同口径）

| 口径 | 规则命中均值 | 均匀基线 | 差 |
|---|---|---|---|
| 全体之后（K=7，{k7_rule['rev5']['all']['n']} 期对，修订5） | {k7_rule['rev5']['all']['mean']:.4f} | {k7_rule['rev5']['all']['null']:.4f} | {k7_rule['rev5']['all']['diff']:+.4f} |
| K=7 后前半（修订5） | {k7_rule['rev5']['early']['mean']:.4f} | {k7_rule['rev5']['early']['null']:.4f} | {k7_rule['rev5']['early']['diff']:+.4f} |
| K=7 后后半（修订5） | {k7_rule['rev5']['late']['mean']:.4f} | {k7_rule['rev5']['late']['null']:.4f} | {k7_rule['rev5']['late']['diff']:+.4f} |
| K=7 后全体（修订3 页面顺序，对照） | {k7_rule['rev3page']['all']['mean']:.4f} | {k7_rule['rev3page']['all']['null']:.4f} | {k7_rule['rev3page']['all']['diff']:+.4f} |
| K=7 后全体（修订4 页面填充，对照） | {k7_rule['pagefill']['all']['mean']:.4f} | {k7_rule['pagefill']['all']['null']:.4f} | {k7_rule['pagefill']['all']['diff']:+.4f} |

**结论：359 之后（K=7 状态）档位排序的样本内增益完整保留**（修订5 +{k7_rule['rev5']['all']['diff']:.4f}，前后半 +{k7_rule['rev5']['early']['diff']:.4f} / +{k7_rule['rev5']['late']['diff']:.4f}，同正号）。注意这是同历史内样本回放（档位率由同一段历史估计），不是样本外证据；量级约 +0.16 身份/期，远低于逐期波动（见 §6）。

## 5. 多维度市面方法审计（本轮按要求：市面常见方法逐项实测）

市面六合彩分析常见维度（本轮联网检索其公开方法清单后，逐项在本仓库 2403 个同纪元期对上实测）：冷热频次（近10/20/30/50期出现次数）、遗漏值与"饱和度"、家禽 vs 野兽、天肖/地肖、阴阳肖、男女肖、季节组、六冲、红绿蓝波色轮动、五行、连开与重号、奇偶/大小/和值/跨度/区间/尾数/连号结构。市面资料本身亦多声明开奖独立、冷号不会到期必开。下表只列**在同一历史中实测过的维度口径**（非五码肖身份、次期开出率）。

### 5.1 真正有描述信号的细化状态变量（修订5 采用）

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

刚回归者的回归间隔（retgap）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_retgap}

连≥2·单球档内再切分（修订5的档内排序依据）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_within}

读法：缺席越久率越低（gap1 {mdim['gap_continuous_nonfive']['1']['rate']*100:.2f}% → gap≥8 {mdim['gap_continuous_nonfive']['8']['rate']*100:.2f}%），**"追冷号/遗漏到期"与本历史直接相反**；上期球数越少次期率越高（1球 > 2球 > 3球）；连开 2–3 期者高于刚回归者；档内连 3 期（{mdim['within_streak2p_single']['streak3']['rate']*100:.2f}%）> 连 2 期（{mdim['within_streak2p_single']['streak2']['rate']*100:.2f}%）。这些是把原来粗档（gap1/gap2-3/gap4p 等）拆细后仍然单调的方向，样本内、未校正多重比较。

### 5.2 市面维度：实测平坦或被混杂解释（不进排序）

近10期频次（整体）：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_f10}

近30期频次：

| 维度 | 命中/试验 | 次期率 |
|---|---|---|
{rows_f30}

- 频次整体上升（freq10 0次 {mdim['freq10_nonfive']['0']['rate']*100:.2f}% → 6+次 {mdim['freq10_nonfive']['6']['rate']*100:.2f}%）主要是在场/连开状态的影子：**档内切分（连≥2·单球内）后 freq10 各档 48.8%–52.1% 平坦**（见 5.1 表），freq30 各档 45.7%–47.5% 亦平坦。窗口频次不重复计票，不进修订5排序键。
- **家禽/野兽**：非五码次期率 家禽 {mdim['pet_vs_wild_nonfive_next']['家禽']['rate']*100:.2f}% vs 野兽 {mdim['pet_vs_wild_nonfive_next']['野兽']['rate']*100:.2f}%；家禽个数 persistence 斜率（prev0→prev6 时下期均值 {petp['next_by_prev']['0']:.2f}→{petp['next_by_prev']['6']:.2f}，相关 {petp['corr']:+.4f}）在选择噪声内。分类标签不进排序（360 展示的 家禽3/野兽2 只是状态排序的副产品，不是按类配额）。
- **五行**：金 {mdim['wuxing_nonfive_next']['金']['rate']*100:.1f}%、木 {mdim['wuxing_nonfive_next']['木']['rate']*100:.1f}%、水 {mdim['wuxing_nonfive_next']['水']['rate']*100:.1f}%、火 {mdim['wuxing_nonfive_next']['火']['rate']*100:.1f}%、土 {mdim['wuxing_nonfive_next']['土']['rate']*100:.1f}%——极差 2.4 个百分点，多重比较下属噪声，不用。
- **六冲**：六对冲肖同开率均值 {chong['both_present_rate_mean_chong']*100:.2f}%，全部 66 对均值 {chong['both_present_rate_mean_all66_pairs']*100:.2f}%，无回避亦无抱团；冲对另一半次期出现率 {chong['opposite_next_given_partner_in_prev']*100:.2f}% vs 全体 {chong['opposite_next_overall']*100:.2f}%，无"冲开抑制"。六冲不进排序。
- **上期号码结构 → 下期结构**：奇偶各数自相关 {struct['odd_count']['corr']:+.4f}、大小（≥25）{struct['big_count_ge25']['corr']:+.4f}、红波 {struct['red_wave_count']['corr']:+.4f}、蓝波 {struct['blue_wave_count']['corr']:+.4f}、K→K {struct['prev_K_to_next_K']['corr']:+.4f}——全部接近零。和值/跨度/区间/尾数/连号同理未见可利用的自相关，本轮不逐一列表（思路与奇偶/大小相同：号码级结构不预测下期号码级结构）。
- **天肖/地肖、阴阳肖、男女肖、季节组**等民间分区：本轮未找到公开可回放的统一定义-胜率主张，**未在无回放验证的情况下采用**；若日后要试，须先在本仓库口径下回放胜过均匀基线才可进排序——目前一条都没有达到这个门槛。

## 6. 多期失利总结更新（45 期，{tr['periods'][0]}–{tr['periods'][1]}）

| 区间 | 期数 | 展示均值 | 均匀均值 |
|---|---|---|---|
{rows_blk}

**分布**：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}；Top 命中率 {tr['top_hit_rate']*100:.1f}%；二肖完整 {tr['pair_full_rate']*100:.1f}%；三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差：45 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、最近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}）。

**槽位拆解（45 期已发布名单，逐栏）：**

| 槽位类 | 命中/在位 | 命中率 |
|---|---|---|
{rows_stat}

- D 位（修订2的四码共因位遗产）：{len(d_records)} 期中漏 {d_misses}（含 354–359 连漏 6 期），仍是展示位中最弱的一档。
- 全空列表 {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']} → 修订3布局 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']}；完整栏 {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']} → {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']}（45 期反事实，本轮更新）。
- 本版结论（机器档原话）：{fa['conclusion']}

**细化状态类（全历史同纪元期对，修订5排序键的依据）：**

| 细分状态类 | 命中/试验 | 次期率 |
|---|---|---|
{rows_fin}

**走前向回放（{wlk['transitions']} 期对）**：修订5细化规则 {rp_all['rev5']['mean']:.4f} vs 修订3页面顺序 {wlk['rule_mean_page_tiebreak']:.4f} vs 修订2自身基线 {wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}。**各排序口径之间差异在噪声内，不构成预测优势；353–359 的已公布结算维持不变（358 全灭、359 展示 2/5 均已如实入账）。**

## 7. 策略纠正：修订5（统一细化排序，退役 K4 页面填充分支）

依据 = §5 的细化状态实测 + §4.3/§6 的按上期 K 分层回放。机器档 `2026359-strategy-correction.json`。

**改什么：**

1. **退役修订4 的 K=4 页面填充分支**：K=4 之后（n=144）四种排序全部压在均匀基线上（修订5 {rp_k4['rev5']['mean']:.4f} vs 均匀 {rp_k4['rev5']['null']:.4f}，差 {rp_k4['rev5']['diff']:+.4f}；修订3 {rp_k4['rev3page']['diff']:+.4f}、页面填充 {rp_k4['pagefill']['diff']:+.4f}、自身基线 {rp_k4['ownbase']['diff']:+.4f}），前后半符号翻转——K4 后没有任何排序可辩护，页面填充的"牛虎兔龍蛇"固定优先级只是把噪声写死。359（本分支唯一一期）展示 2/5、虎兔双灭，即其代价样本。
2. **所有上期 K 状态统一用同一排序**：档位（五码肖 / 连≥2·单球 / 并列档 / 缺席1–3 / 缺席≥4）→ 档内按 ①细分状态率 ②连期（上限3）③上期球数（少者先）④缺席长（短者先）⑤页面顺序 细排。五码肖仍居首；并列档内先取刚回归者中最短缺席者（羊 retgap1）。
3. **市面维度只审计、不进排序键**（§5.2）：频次窗口、家禽野兽、五行、六冲、号码结构、民间分区全部实测平坦或混杂，后续每期复测仍平坦则维持排除。

**不动什么（以及为什么）：**

- Top 仍取五码肖：五码在场 {fa['finer_class_splits']['five_present']['rate']*100:.2f}%、缺席 {fa['finer_class_splits']['five_absent']['rate']*100:.2f}% 仍是最高两档，且与码数优势（5码 vs 4码）同向。
- 组合布局 pair=Top+A、triple=Top+B+C 不改：45 期反事实 完整栏 {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}（全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}），新布局完整栏更多；两者零栏差只归因于共因集中，不据此声称优势。360 布局在均匀 7/49 下完整栏期望 {lay0['expected_complete_columns']:.4f}（P_top {lay0['P_top']*100:.2f}%、P_pair {lay0['P_pair']*100:.2f}%、P_triple {lay0['P_triple']*100:.2f}%；Top 不开则全空的概率 {1-lay0['P_any_column']:.4f}）。
- 状态类命中率、走前向回放原样保留在机器审计里；358（全灭）与 359（2/5）的已公布结算不回写。

**性质**：修订5 是 359 结果公布后的事后修正、探索性方案。按状态分层回放：非 K4 期排序增益约 +0.14 身份/期（修订5 全体 {rp_all['rev5']['mean']:.4f} vs 均匀 {rp_all['rev5']['null']:.4f}；K7 后 {rp_k7['rev5']['mean']:.4f} vs {rp_k7['rev5']['null']:.4f}），K4 后为零——**所有口径都明确不声称样本外预测优势**，增益的量级也远小于逐期方差；不复活任何已否决的论证（近30%速率、按肖独立零假设、市场维度排序等一律不用）。

## 8. 2026360条件候选（修订5 首期；探索性、事后、非预注册）

**名单**：Top {sel["top_zodiac"]}；A {sel["A"]}、B {sel["B"]}、C {sel["C"]}、D {sel["D"]}；替补 {sel["reserve_zodiac"]}；二肖 {sel["pair_zodiacs"][0]}＋{sel["pair_zodiacs"][1]}；三肖 {sel["triple_zodiacs"][0]}＋{sel["triple_zodiacs"][1]}＋{sel["triple_zodiacs"][2]}；展示 {'、'.join(sel["display_zodiacs"])}；六肖池 {'、'.join(sel["pool_zodiacs"])}。

**展示 21 码**：`{codes(sel['display_codes_sorted'])}`

**六肖池 25 码**：`{codes(sel['pool_codes_sorted'])}`

**与359相比**：保留 {'、'.join(kept) or '（无）'}；去掉 {'、'.join(dropped) or '（无）'}；新增 {'、'.join(added) or '（无）'}；替补 {d359['reserve_zodiac']}→{sel['reserve_zodiac']}；二肖 {d359['pair_zodiacs'][0]}＋{d359['pair_zodiacs'][1]}→{sel['pair_zodiacs'][0]}＋{sel['pair_zodiacs'][1]}；三肖 {'＋'.join(d359['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}；与359开奖重合：展示 {len(set(sel['display_zodiacs']) & set(s['distinct_identities']))} 个身份（{'、'.join(sorted(set(sel['display_zodiacs']) & set(s['distinct_identities']))) or '无'}）、池 {'、'.join(sorted(set(sel['pool_zodiacs']) & set(s['distinct_identities']))) or '0个'}。

**触发路径**：359 是 K=7 → 修订5 统一排序生效（无条件分支）：五码肖 馬 居首（T1）；連≥2·单球档内豬（连3期，细分率最高）列 A、猴·鷄（连2期）列 B/C；并列档取 蛇（连≥2·多球细分率高于缺席短期者）列 D、羊（刚回归、retgap1）替补；缺席档 虎、兔（gap3）与无缺席≥4期身份（本截点不存在该类）殿后。页面顺序只作最后决胜键。

**状态表（截至 2026359）：**

| 生肖 | 档 | 类别 | 细分 | 类别率 | 年内码数 | 上期 | 距上期/连期 | 上期球数 | 近10期频次 |
|---|---|---|---|---|---|---|---|---|---|
{rows_tier}

**分位（ranking_at_2026360，供参考）：**

| # | 肖 | 档 | 档名 | 类别 | 细分 | 细分率 | 类别率 | 连期 | 缺席长 | 上期球数 | 近10频次 | 码数 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
{rows_rank}

**期望命中（均匀 7/49，按码数精确；仅作基线对照，不是预测）**：展示五肖命中身份数期望 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示 21 码期望球数 {7*21/49:.4f}、池 25 码 {7*25/49:.4f}。实际命中身份数还受下期 K 的实际值决定（K=7 时期望升至约 2.92，K=4 时降至约 1.67），此波动是抽样结构而非规则优劣。

**结构风险（明示）**：二三肖共因全是 Top {sel['top_zodiac']}（布局结构，均匀下 Top 不开则二三肖必空，见 §7）。本版展示与359开奖重合 4 个身份（馬、豬、猴、鷄）——这是"连开/在场状态占优"的排序副产品，**如实披露：它意味着 360 若延续 359 的身份集合将高命中，若大幅轮换则展示将大面积落空**；不把它包装成"重号优势"，历史上上期已开身份次期再现率（K7 后 {k7_pres['drawn_identities_next']['rate']*100:.2f}%）与缺席者进入率（{k7_pres['absent_identities_next']['rate']*100:.2f}%）只差 2.5 个百分点。展示的家禽 3（馬豬鷄）/ 野兽 2（猴蛇）构成同样只是排序副产品，未按市面分类配额。

## 9. 边界与不声称

- 号码与生肖来自用户截图转录、第三方年度接口交叉核对；**不是官方或监管认证**。
- 本候选是 359 结果公布后的**事后探索性候选，非预注册**，无样本外地位；修订5 同样是事后修正。
- §4/§6 的回放差值是同历史样本内描述，不构成预测优势；§5 的市面维度结论（遗漏单调、频次混杂、家禽野兽/五行/六冲/结构平坦）只描述这段 2020–2026 历史，不外推。
- 不承诺命中；下一期结算将按同一机器口径逐栏给出身份命中与球命中，并在下一份复盘中披露。
"""

(OBS / '2026359-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2026359-settlement.md')

# ============================================================ 360 index page
page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>2026359复盘与 多维走势审计 · 2026360条件候选</title>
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
<h1>2026359复盘：Top+二肖命中、展示2/5 + 多维走势审计 + 修订5 → 2026360条件候选</h1>
<p class="note">2026359 开奖（2026-12-25）：11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬，七个身份全不重复，<b>K=7</b>（上期 358 为 K=4）。359 候选（修订4 首期）：Top馬 中、二肖馬＋牛 完整、三肖 1/3、展示 <b>2/5</b>、六肖池 2/6、21 码中 2 个（期望 3.00）；虎、兔、龍、蛇落空，池外开出 猴、羊、豬、鷄、鼠。号码+生肖转录自用户 2026-12-26 截图、第三方年度接口同源相符，非官方认证。按你的要求，本轮给出：① 359 失败逐项归因（抓住"页面填充双灭"）；② <b>历史 K=7（七个生肖全不同）之后的走势分析</b>，与上期 K=4 分析同口径对照；③ <b>多维度市面方法审计</b>（冷热/遗漏/家禽野兽/五行/六冲/波色结构等逐项实测）；④ 策略纠正 <b>修订5</b>（统一细化排序、退役 K4 页面填充分支）；⑤ 2026360 候选（修订5 首期）。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a>
</header>

<h2>① 2026359 逐项结算（展示2/5）</h2>
<div class="card">
<table>
<tr><th>栏位</th><th>候选</th><th>身份命中</th><th>球命中</th></tr>
<tr><td>Top 单肖</td><td>{setl["top_zodiac"]}</td><td>{"<b class='good'>1/1</b>" if setl["top_hit"] else "0/1"}</td><td>{setl["top_number_hits"] or "—"}</td></tr>
<tr><td>二肖（pair=Top+A）</td><td>{'＋'.join(setl["pair_zodiacs"])}</td><td><b class="good">{setl["pair_identity_hit_count"]}/2</b></td><td>{setl["pair_ball_hits"]}</td></tr>
<tr><td>三肖（triple=Top+B+C）</td><td>{'＋'.join(setl["triple_zodiacs"])}</td><td><b class="hot">{setl["triple_identity_hit_count"]}/3</b></td><td>{setl["triple_ball_hits"]}</td></tr>
<tr><td>展示五肖</td><td>{'、'.join(setl["display_zodiacs"])}</td><td><b class="hot">{setl["display_identity_hit_count"]}/5</b></td><td>{setl["display_number_hit_count"]}/{setl["display_code_count"]}（期望 {setl["display_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>六肖池</td><td>{'、'.join(setl["pool_zodiacs"])}</td><td><b class="hot">{setl["pool_identity_hit_count"]}/6</b></td><td>{setl["pool_number_hit_count"]}/{setl["pool_code_count"]}（期望 {setl["pool_number_hit_expectation_uniform"]:.2f}）</td></tr>
<tr><td>替补</td><td>{setl["reserve_zodiacs"][0]}</td><td>未中</td><td>—</td></tr>
</table>
<p>开出身份：<b>{'、'.join(setl["missed_identities"])}</b> 五个落在池外、馬 与 牛 在池内。均匀基线（7/49 按码数精确）下展示命中身份数期望 {exp_disp:.4f}、池 {exp_pool:.4f}，实际均为 2——身份期望随本期 K=7 的实现值上升（2.9167 的 K/12 粗略口径亦低于实现值，因五码肖的码数权重），此差距是抽样口径项，不是规则优劣的证据。</p>
<h3>槽位归因：页面填充 B/C 双灭 / 池外重复开出 3 个</h3>
<table>
<tr><th>身份</th><th>选时槽位</th><th>上期球</th><th>359</th></tr>
{rows_col}
<tr><td colspan="4" style="background:#eef2f7"><b>池外（开了5个）</b></td></tr>
{rows_excl}
</table>
<ul class="note">
<li><b>页面填充双灭</b>：358 K=4 → 修订4 按页面顺序取 牛、虎、兔、龍；牛中了，虎、兔、龍 与替补蛇全灭。单期反事实：按修订3档位排序展示 馬、蛇、龍、羊、猴 会中 3 个——归因透明用，不作规则证据。</li>
<li><b>池外重复 3 个</b>：猴、鷄、豬（358 已开）再开，豬连开 3 期（357–359）；K4 之后历史上已开身份并无冷却（§②），全排除只来自页面顺序的副产品。</li>
<li><b>冷位反开</b>：鼠（T5、缺席≥4期）、羊（缺席1期）开出；§③ 的连续遗漏表显示这属波动——缺席越久次期率越低，追冷与历史相反。</li>
</ul>
</div>

<h2>② 历史走势：七个生肖全不同（K=7）之后</h2>
<div class="card">
<p class="note">口径：2410 行（2020130–2026359）中 {k7_h1['n']} 个可判定期对，K=上期不同身份数。K=7 事件 <b>{k7_events} 次（{k7_share*100:.2f}%）</b>。</p>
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
<li><b>机械项警告</b>：7 个身份可重叠 → 重叠均值与新面孔大多是算术必然；身份层再现率（{k7_pres['drawn_identities_next']['rate']*100:.2f}%）与缺席者进入率（{k7_pres['absent_identities_next']['rate']*100:.2f}%）只差 2.5 个百分点。</li>
<li>非机械观察：<b>K=7 略更易连发（{k7_p7*100:.2f}% vs {k7_p7_all*100:.2f}%）</b>，下期 K 均值 {k7_h1['next_K_mean']:.4f} 高于全体 {k7_base['next_K_mean']:.4f}；与 K=4 的"自身再现 {k4_p4*100:.2f}% vs {k4_p4_all*100:.2f}%"同为弱持续性的样本内观察，未校正多重比较，不作预测承诺。359 自身就是 358（K4）后的 K=7（K4 后下期为 K7 的比例 {k4_p7after*100:.2f}%）。</li>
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
<tr><td>K7后全体（修订5）</td><td>{k7_rule['rev5']['all']['mean']:.4f}</td><td>{k7_rule['rev5']['all']['null']:.4f}</td><td><b>{k7_rule['rev5']['all']['diff']:+.4f}</b></td></tr>
<tr><td>K7后前半（修订5）</td><td>{k7_rule['rev5']['early']['mean']:.4f}</td><td>{k7_rule['rev5']['early']['null']:.4f}</td><td>{k7_rule['rev5']['early']['diff']:+.4f}</td></tr>
<tr><td>K7后后半（修订5）</td><td>{k7_rule['rev5']['late']['mean']:.4f}</td><td>{k7_rule['rev5']['late']['null']:.4f}</td><td>{k7_rule['rev5']['late']['diff']:+.4f}</td></tr>
<tr><td>K7后全体（修订3页面顺序）</td><td>{k7_rule['rev3page']['all']['mean']:.4f}</td><td>{k7_rule['rev3page']['all']['null']:.4f}</td><td>{k7_rule['rev3page']['all']['diff']:+.4f}</td></tr>
<tr><td>K7后全体（修订4页面填充）</td><td>{k7_rule['pagefill']['all']['mean']:.4f}</td><td>{k7_rule['pagefill']['all']['null']:.4f}</td><td>{k7_rule['pagefill']['all']['diff']:+.4f}</td></tr>
</table>
<p><b>结论</b>：K=7 状态下档位排序的样本内增益完整保留（修订5 {k7_rule['rev5']['all']['diff']:+.4f}，前后半同正）；这是同历史样本内回放，不是样本外证据，量级约 +0.16 身份/期，远低于逐期波动。→ 360 以 K7 状态用统一排序有据；K4 状态则无任何排序可用（见 §④）。</p>
</div>

<h2>③ 多维度市面方法审计（逐项实测，2403 个同纪元期对）</h2>
<div class="card">
<p class="note">市面常见维度：冷热频次（10/20/30/50期）、遗漏与饱和度、家禽野兽、天肖/地肖、阴阳/男女/季节组、六冲、波色轮动、五行、连开重号、奇偶大小和值跨度区间尾数连号。非五码肖、次期开出率口径；市面资料本身也多声明开奖独立、冷号不会到期必开。</p>
<h3>有信号的细化状态（→ 修订5 排序键）</h3>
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
<tr><th>刚回归间隔 retgap</th><th>命中/试验</th><th>次期率</th></tr>
{rows_retgap}
<tr><th>连≥2·单球档内：连期</th><th>命中/试验</th><th>次期率</th></tr>
{rows_within}
</table>
<p class="note">上期球越少次期率越高；连开 2–3 期 > 刚回归；档内连3（{mdim['within_streak2p_single']['streak3']['rate']*100:.2f}%）> 连2（{mdim['within_streak2p_single']['streak2']['rate']*100:.2f}%）。均为样本内方向，未校正多重比较。</p>
<h3>实测平坦或混杂（不进排序）</h3>
<table>
<tr><th>近10期频次 freq10</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f10}
<tr><th>近30期频次 freq30</th><th>命中/试验</th><th>次期率</th></tr>
{rows_f30}
<tr><th>家禽/野兽</th><th>命中/试验</th><th>次期率</th></tr>
{rows_pet}
<tr><th>五行</th><th>命中/试验</th><th>次期率</th></tr>
{rows_wux}
</table>
<ul class="note">
<li><b>频次窗口</b>：freq10 整体 0次 {mdim['freq10_nonfive']['0']['rate']*100:.2f}% → 6+次 {mdim['freq10_nonfive']['6']['rate']*100:.2f}% 是在场/连开的影子；档内切分后 freq10 各档 48.8%–52.1% 平坦，freq30 各档 45.7%–47.5% 平坦。不重复计票、不进排序。</li>
<li><b>家禽/野兽</b>：家禽 {mdim['pet_vs_wild_nonfive_next']['家禽']['rate']*100:.2f}% vs 野兽 {mdim['pet_vs_wild_nonfive_next']['野兽']['rate']*100:.2f}%；家禽个数 persistence 相关 {petp['corr']:+.4f}（prev0→6 时下期均值 {petp['next_by_prev']['0']:.2f}→{petp['next_by_prev']['6']:.2f}），噪声内。</li>
<li><b>五行</b>：金/木/水/火/土极差 2.4 个百分点，多重比较下属噪声。</li>
<li><b>六冲</b>：同开率均值 {chong['both_present_rate_mean_chong']*100:.2f}% vs 全部66对 {chong['both_present_rate_mean_all66_pairs']*100:.2f}%；冲对另一半次期 {chong['opposite_next_given_partner_in_prev']*100:.2f}% vs 全体 {chong['opposite_next_overall']*100:.2f}%——无回避无抱团。</li>
<li><b>号码结构自相关</b>：奇偶 {struct['odd_count']['corr']:+.4f}、大小 {struct['big_count_ge25']['corr']:+.4f}、红波 {struct['red_wave_count']['corr']:+.4f}、蓝波 {struct['blue_wave_count']['corr']:+.4f}、K→K {struct['prev_K_to_next_K']['corr']:+.4f}，全部近零；和值/跨度/区间/尾数/连号同理无信号。</li>
<li><b>天肖/地肖、阴阳肖、男女肖、季节组</b>：无公开可回放的统一定义与胜率主张，未经回放验证不采用；门槛是先在本仓库口径下胜过均匀基线，目前一条未过。</li>
</ul>
</div>

<h2>④ 策略纠正：修订5（统一细化排序）</h2>
<div class="card">
<ul>
<li><b>退役 K4 页面填充分支（修订4）</b>：K=4 后（n=144）四种排序全部压在均匀基线（修订5 {rp_k4['rev5']['mean']:.4f} vs {rp_k4['rev5']['null']:.4f}，差 {rp_k4['rev5']['diff']:+.4f}；修订3 {rp_k4['rev3page']['diff']:+.4f}、页面填充 {rp_k4['pagefill']['diff']:+.4f}），前后半翻号——K4 后没有可辩护的排序，359 的虎兔双灭即其代价样本。</li>
<li><b>统一排序（所有上期 K）</b>：档位 → 档内 细分状态率 → 连期（≤3）→ 上期球数（少先）→ 缺席长（短先）→ 页面顺序。依据 §③ 的细化状态单调方向。</li>
<li><b>不动</b>：Top 取五码肖（在场 {fa['finer_class_splits']['five_present']['rate']*100:.2f}% / 缺席 {fa['finer_class_splits']['five_absent']['rate']*100:.2f}% 仍最高）；布局 pair=Top+A、triple=Top+B+C（45 期反事实完整栏 {fa['layout_counterfactual']['L2_revision3']['completed_columns_total']} vs {fa['layout_counterfactual']['L0_prior_coverage']['completed_columns_total']}、全空 {fa['layout_counterfactual']['L2_revision3']['zero_column_lists']} vs {fa['layout_counterfactual']['L0_prior_coverage']['zero_column_lists']}）；市面维度只审计不进键。</li>
<li><b>性质</b>：事后、探索性、无样本外地位，<b>不声称预测优势</b>（非K4 期样本内 +0.14 身份/期、K4 后为零）；机器档 <code>2026359-strategy-correction.json</code>。</li>
</ul>
</div>

<h2>⑤ 45 期多期失利总结（{tr['periods'][0]}–{tr['periods'][1]}）</h2>
<div class="card">
<table>
<tr><th>区间</th><th>期数</th><th>展示均值</th><th>均匀均值</th></tr>
{rows_blk}
</table>
<p>分布：{dist_txt}；均值 {tr['display_identity_hits_mean']:.3f} vs {tr['uniform_null_mean']:.3f}；Top {tr['top_hit_rate']*100:.1f}%、二肖完整 {tr['pair_full_rate']*100:.1f}%、三肖完整 {tr['triple_full_rate']*100:.1f}%。配对差 45 期 {tr['paired_diff_vs_null_all']['diff']:+.3f}（t={tr['paired_diff_vs_null_all']['t']}）、近 8 期 {tr['paired_diff_vs_null_last8']['diff']:+.3f}（t={tr['paired_diff_vs_null_last8']['t']}）。</p>
<h3>槽位拆解</h3>
<table>
<tr><th>槽位类</th><th>命中/在位</th><th>命中率</th></tr>
{rows_stat}
</table>
<h3>细化状态类（修订5 排序依据）</h3>
<table>
<tr><th>状态类</th><th>命中/试验</th><th>次期率</th></tr>
{rows_fin}
</table>
<p class="note">D 位（修订2四码共因）{len(d_records)} 期漏 {d_misses}（354–359 连漏 6 期），展示位最弱。走前向 {wlk['transitions']} 期对：修订5 {rp_all['rev5']['mean']:.4f} vs 修订3 {wlk['rule_mean_page_tiebreak']:.4f} vs 修订2 {wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}——<b>各排序口径差异在噪声内，不构成预测优势</b>。358 全灭、359 展示 2/5 均已如实入账，不回写。</p>
</div>

<h2>⑥ 2026360 条件候选（修订5 首期；探索性、事后、非预注册）</h2>
<div class="card">
<p><b>Top {sel['top_zodiac']}</b>（五码肖）；A {sel['A']}、B {sel['B']}、C {sel['C']}、D {sel['D']}；替补 <b>{sel['reserve_zodiac']}</b>；二肖 <b>{'＋'.join(sel['pair_zodiacs'])}</b>；三肖 <b>{'＋'.join(sel['triple_zodiacs'])}</b>；展示五肖 <b>{'、'.join(sel['display_zodiacs'])}</b>；六肖池 {'、'.join(sel['pool_zodiacs'])}。</p>
<p><b>展示 21 码：</b><code>{codes(sel['display_codes_sorted'])}</code></p>
<p><b>六肖池 25 码：</b><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="note"><b>触发路径</b>：359 是 K=7 → 修订5 统一排序（无分支）：馬 T1 居首；豬（连3）A、猴·鷄（连2）B/C；蛇 D、羊（retgap1）替补；虎兔（gap3）殿后，本截点无缺席≥4期身份。<b>与359相比</b>：保留 {'、'.join(kept)}；去掉 {'、'.join(dropped)}；新增 {'、'.join(added)}；替补 {d359['reserve_zodiac']}→{sel['reserve_zodiac']}；二肖 {d359['pair_zodiacs'][0]}＋{d359['pair_zodiacs'][1]}→{'＋'.join(sel['pair_zodiacs'])}；三肖 {'＋'.join(d359['triple_zodiacs'])}→{'＋'.join(sel['triple_zodiacs'])}。与359开奖重合：展示 4 个、池 {'、'.join(sorted(set(sel['pool_zodiacs']) & set(s['distinct_identities'])))}。</p>
<h3>状态表（截至 2026359）</h3>
<table>
<tr><th>生肖</th><th>档</th><th>类别</th><th>细分</th><th>类别率</th><th>年内码数</th><th>上期</th><th>距上期/连期</th><th>上期球数</th><th>近10频次</th></tr>
{rows_tier}
</table>
<p class="note">期望（均匀 7/49 按码数精确，仅基线对照）：展示五肖命中身份数 {exp_disp:.4f}/5、六肖池 {exp_pool:.4f}/6；展示21码期望球数 {7*21/49:.4f}、池25码 {7*25/49:.4f}。</p>
<p class="note"><b>结构风险</b>：二三肖共因全是 Top {sel['top_zodiac']}，{sel['top_zodiac']} 不开则二三肖同空（统一布局下 P_top {lay0['P_top']*100:.2f}%、P_pair {lay0['P_pair']*100:.2f}%、P_triple {lay0['P_triple']*100:.2f}%、期望完整栏 {lay0['expected_complete_columns']:.4f}）；展示与359重合 4 个身份（馬豬猴鷄）是连开状态占优的副产品、如实披露——轮换期将大面积落空，不包装成"重号优势"（在场再现 {k7_pres['drawn_identities_next']['rate']*100:.2f}% vs 缺席进入 {k7_pres['absent_identities_next']['rate']*100:.2f}% 只差 2.5pp）；家禽3/野兽2 构成未按市面分类配额。</p>
</div>

<h2>⑦ 边界与不声称</h2>
<div class="card">
<ul class="note">
<li>号码与生肖来自用户截图转录、第三方年度接口交叉核对，<b>非官方或监管认证</b>。</li>
<li>360 候选与修订5 均为 359 公布后的事后探索，<b>非预注册</b>，无样本外地位。</li>
<li>回放差值（全体 +{rp_all['rev5']['diff']:.4f}、K7 后 {rp_k7['rev5']['diff']:+.4f}、K4 后 {rp_k4['rev5']['diff']:+.4f}）是样本内描述，不构成预测优势；市面维度结论只描述 2020–2026 这段历史；不复活已否决论证口径；不承诺命中。</li>
<li>完整机器档：<a href="2026360-candidate.json">候选JSON</a> · <a href="2026360-analysis-audit.json">审计</a> · <a href="2026359-strategy-correction.json">修订5</a> · <a href="2026359-settlement.json">359结算</a> · <a href="2026359-settlement.md">完整分析(md)</a> · <a href="2026360-freeze-record.json">冻结记录</a></li>
</ul>
</div>
</body>
</html>
"""
(OBS / '2026360-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026360-index.html')

# ==================================================== patch observations index
def repf(path, tag, old, new):
    p = Path(path)
    h = p.read_text(encoding='utf-8')
    n = h.count(old)
    assert n == 1, f'{tag}: expected 1 match, got {n} in {p}'
    p.write_text(h.replace(old, new, 1), encoding='utf-8')
    print(f'patched {tag}')

# observations/index.html: header line + replace current card with (360 card + 359 settlement card)
p = OBS / 'index.html'
html = p.read_text(encoding='utf-8')

old_head = html[html.find('<p>走势图已更新至2026358'):]
old_head = old_head[:old_head.find('</p>') + 4]
new_head = ('<p>走势图已更新至2026359；该期号码与生肖转录自用户2026-12-26的截图（图上只有号码与生肖，'
            '没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026359、时间 '
            '2026-12-25 21:32:32，号码与生肖一致，但这不是官方或监管认证。359候选（修订4首期）展示中2/5'
            '（Top馬、二肖馬＋牛命中，虎兔龍蛇未中），复盘、多维度市面审计、K=7走势与修订5见下；'
            '2026360现展示为2026-12-26的条件候选（探索性、事后、非预注册），首用修订5'
            '（统一档位＋档内细化排序，退役K4页面填充分支，记录于 2026359-strategy-correction.json）。'
            '359及更早的候选、结算与SHA清单分别留存，未回写。</p>')
n = html.count(old_head)
assert n == 1, f'obs index head: {n}'
html = html.replace(old_head, new_head, 1)

s_i = html.find('<h2>2026359条件候选（探索性人工方案；非官方；修订4 首期）</h2>')
assert s_i != -1, 'obs index current card'
sec_start = html.rfind('<section class="card">', 0, s_i)
sec_end = html.find('</section>', s_i) + len('</section>')
new_cards = f'''<section class="card">
<h2>2026360条件候选（探索性人工方案；非官方；修订5 首期）</h2>
<p><strong>当前候选：</strong>六肖池馬、豬、猴、鷄、蛇、羊；Top馬；A豬、B猴、C鷄、D蛇；二肖馬＋豬；三肖馬＋猴＋鷄；展示馬、豬、猴、鷄、蛇；羊替补。与359相比 牛、虎、兔、龍 退出、豬、猴、鷄、羊 进入，替补 蛇→羊；<b>规则换为修订5</b>：退役 K4 页面填充分支，所有状态统一按"档位→细分状态率→连期→上期球数→缺席长→页面顺序"细排，pair=Top+A、triple=Top+B+C 布局不变。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="muted">触发：359 K=7（11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬）→ K7后档位排序样本内增益完整保留（修订5 2.5640 vs 均匀 2.4073）；359 结算 Top+二肖中、展示2/5（虎兔双灭系页面填充代价）。多维审计：遗漏单调下降（gap1 46.87%→gap8+ 36.72%，追冷与本史相反）、球数/连期细化有方向，频次窗口/家禽野兽/五行/六冲/号码结构全部平坦、不进排序。与359开奖重合展示4个身份（馬豬猴鷄）已披露。走前向回放 2403 个期对：修订5 2.4960 vs 均匀 2.3641，<b>不构成预测优势</b>。</p>
<ul><li><a href="2026360-index.html">360说明页</a> · <a href="2026359-settlement.md">359复盘与360完整分析</a> · <a href="2026360-candidate.json">候选JSON</a> · <a href="2026360-analysis-audit.json">机器审计</a> · <a href="2026359-strategy-correction.json">修订5纠正记录</a> · <a href="2026360-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026359结果与结算（Top+二肖中，展示2/5）</h2>
<p>用户截图：11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬（七身份全不同，<b>K=7</b>；与358重复 猴、鷄、豬 3个，新面孔 羊、鼠、馬、牛 4个）。359候选（修订4页面填充）：Top馬 <b>命中</b>（25）；二肖馬＋牛 <b>完整</b>；三肖馬＋虎＋兔 1/3（仅馬）；展示 <b>2/5</b>（馬、牛）、21码中2个（期望3.00）；六肖池 2/6、25码中2个（期望3.57）；替补蛇未中。开出的猴、羊、豬、鷄、鼠 5个全在池外。</p>
<p class="muted">45期已发布名单：展示均值2.667（均匀2.463），Top 62.2%，二肖完整28.9%、三肖完整4.4%；槽位——五码位26/39、连≥2单球位33/55撑住，并列位16/39、缺席≥4位0/10、D位23/45（354–359连漏6期）；45期反事实 完整栏42/全空12 → 新布局53/17。K=7走势、多维市面审计与修订5依据见 2026360-index.html 与 2026359-strategy-correction.json。</p>
<ul><li><a href="2026359-settlement.md">359复盘与360分析</a> · <a href="2026359-settlement.json">机器结算</a> · <a href="2026360-source-359.json">359来源记录</a> · <a href="2026360-source-crosscheck.json">第三方核对</a> · <a href="2026359-candidate.json">359候选（保留）</a></li></ul>
</section>'''
html = html[:sec_start] + new_cards + html[sec_end:]
p.write_text(html, encoding='utf-8')
print('patched observations/index.html')

# ==================================================== observations/README.md
old_h = '## 2026359条件候选（当前展示；非预注册；修订4 首期）'
new_block = f'''## 2026360条件候选（当前展示；非预注册；修订5 首期）

- 六肖池馬、豬、猴、鷄、蛇、羊；Top馬；A=豬、B=猴、C=鷄、D=蛇；二肖馬＋豬；三肖馬＋猴＋鷄；展示馬、豬、猴、鷄、蛇；羊替补。展示21码／池25码。
- **修订5（记录于 2026359-strategy-correction.json）**：退役修订4的 K4 页面填充分支（K4后 n=144 四种排序全压均匀基线、前后半翻号，359 虎兔双灭即其代价），所有上期K状态统一排序：档位→档内按细分状态率→连期（上限3）→上期球数→缺席长→页面顺序。Top仍取五码肖；pair=Top+A、triple=Top+B+C 布局不变。依据：细化状态实测（遗漏单调、球数单调、连3>连2）+ 按上期K分层回放（K7后排序增益完整保留、K4后归零）。市面维度（频次窗口/家禽野兽/五行/六冲/号码结构）全实测平坦、只审计不进键。事后、探索性、不声称预测优势。
- 触发：359 K=7 → 非Top按细化状态：豬（连3）A、猴鷄（连2）B/C、蛇 D、羊（刚回归retgap1）替补；虎兔 gap3 殿后，本截点无缺席≥4期身份。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2403个期对：修订5 2.4960 vs 均匀2.3641（K7后 2.5640 vs 2.4073、K4后 2.2986 vs 2.2946），**不构成预测优势**。共因全是 Top：馬不开则二三肖同空（统一布局 P全空 0.4461）。
- [说明页](2026360-index.html) · [359复盘与360完整分析](2026359-settlement.md) · [候选JSON](2026360-candidate.json) · [机器审计](2026360-analysis-audit.json) · [修订5纠正记录](2026359-strategy-correction.json) · [冻结记录（非预注册）](2026360-freeze-record.json)。

## 2026359条件候选（已按359结算：展示2/5；修订4 首期，历史记录）'''
repf(OBS / 'README.md', 'obs readme current section', old_h, new_block)

repf(OBS / 'README.md', 'obs readme 359 settlement note',
     '## 2026359条件候选（已按359结算：展示2/5；修订4 首期，历史记录）\n',
     '''## 2026359已按359结算（Top+二肖中、展示2/5；多维审计与修订5见 2026359-settlement.md）

- 结果 `11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬`（K=7；用户截图，第三方年度接口同源，非官方认证）。359候选：Top馬命中、二肖馬＋牛完整、三肖1/3、展示 **2/5**（馬、牛；21码中2个，期望3.00）、六肖池 **2/6**（25码中2个，期望3.57）、替补蛇未中；池外开出 猴、羊、豬、鷄、鼠 5个。页面填充选入的 虎、兔 双灭，替补蛇（并列档靠后）亦灭。
- 失利归因（页面填充 B/C 双灭 + 池外重复开3个）与两块新分析 → [2026359-settlement.md](2026359-settlement.md) / [2026360-index.html](2026360-index.html)：K=7 之后的历史走势（K7再现 18.29% vs 13.62%、下期K均值5.78 vs 5.67、机械项警告）；多维市面审计（遗漏单调、连期/球数细化有方向，频次/家禽野兽/五行/六冲/号码结构平坦拒绝进键）。据此出修订5。
- 45期（2026309–2026359）失利量化：展示均值2.667 vs 均匀2.463；槽位——五码位 26/39、连≥2单球位 33/55 撑住，并列位 16/39、缺席≥4位 0/10、D位 23/45（354–359连漏6期）；45期反事实 旧布局完整栏42/全空12 → 新布局53/17。

## 2026359条件候选（历史记录；修订4 首期）
''')

# ==================================================== root README.md
p = ROOT / 'README.md'
h = p.read_text(encoding='utf-8')
old_lead = h[h.find('这是GitHub Pages静态站点。'):]
old_lead = old_lead[:old_lead.find('\n\n')]
new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
            '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
            '[2026360候选与359复盘](https://fffsw.github.io/zodiac-trend/observations/2026360-index.html)。'
            '走势图已追加用户截图提供的359结果（11猴、12羊、46鷄、19鼠、25馬、30牛 + 20豬；七身份全不同 → K=7；'
            '第三方年度历史接口在期号、顺序、生肖与时间上一致，与2410期历史文件同源，非官方认证），日期标作手工未核验；'
            '原始CSV不覆盖。359候选（修订4首期）展示中2/5（Top馬、二肖馬＋牛命中，虎兔龍蛇未中），多维审计后已出修订5：'
            '统一档位＋档内细化排序、退役K4页面填充分支（2026360为修订5首期，2026-12-26），不保证命中，也不是可信赛前时间戳。')
assert h.count(old_lead) == 1, 'root lead'
h = h.replace(old_lead, new_lead, 1)

old_hist = '## 历史数据（2409期，2020130–2026358）'
new_hist = '## 历史数据（2410期，2020130–2026359）'
assert h.count(old_hist) == 1, 'root hist head'
h = h.replace(old_hist, new_hist, 1)
old_csv = ('- [observations/macaujc2-history-2020130-2026358.csv](observations/macaujc2-history-2020130-2026358.csv)：'
           '**2409 期**（2020130–2026358，含358追加行；358来自用户截图）；此前 2408 期版本 '
           '[macaujc2-history-2020130-2026357.csv](observations/macaujc2-history-2020130-2026357.csv) 及更早版本保留不覆盖。')
new_csv = ('- [observations/macaujc2-history-2020130-2026359.csv](observations/macaujc2-history-2020130-2026359.csv)：'
           '**2410 期**（2020130–2026359，含359追加行；359来自用户截图）；此前 2409 期版本 '
           '[macaujc2-history-2020130-2026358.csv](observations/macaujc2-history-2020130-2026358.csv) 及更早版本保留不覆盖。')
assert h.count(old_csv) == 1, 'root csv bullet'
h = h.replace(old_csv, new_csv, 1)
old_stat = ('- 统计口径（2409 期）：每期不同生肖均值 5.67；相邻期重肖均值 2.75；四码肖上一期出现→次期再现约 46~47%、'
            '缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 5.98%，其后 K=4 连锁概率 10.49%（样本内观察，见复盘）。')
new_stat = ('- 统计口径（2410 期）：每期不同生肖均值 5.6747；相邻期重肖均值 2.7534；四码肖上一期出现→次期再现约 46~47%、'
            '缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 5.98%、其后 K=4 连锁概率 10.42%，'
            '恰为7个身份（K=7）占 13.65%、其后 K=7 连锁概率 18.29%（均为样本内观察，见复盘）。')
assert h.count(old_stat) == 1, 'root stat bullet'
h = h.replace(old_stat, new_stat, 1)

old_sec = '## 2026359条件候选（当前展示；修订4 首期）'
new_sec = f'''## 2026360条件候选（当前展示；修订5 首期）

- 六肖池**馬、豬、猴、鷄、蛇、羊**；Top**馬**；A豬/B猴/C鷄/D蛇；二肖**馬＋豬**；三肖**馬＋猴＋鷄**；展示五肖**馬、豬、猴、鷄、蛇**；**羊**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['pool_codes_sorted'])}`。
- **修订5（本版换规则，记录于 2026359-strategy-correction.json）**：① 退役修订4的 K4 页面填充分支（K4后 n=144 四种排序全压均匀基线 2.2946、前后半翻号；359 虎兔双灭即其代价）；② 所有上期K状态统一排序：档位→档内按细分状态率、连期（上限3）、上期球数、缺席长、页面顺序（依据：遗漏单调下降 gap1 46.87%→gap≥8 36.72%、上期球数与连升期数细化均单调）；③ pair=Top+A、triple=Top+B+C 布局不变（44→45期反事实完整栏53 vs 42、全空17 vs 12）。事后、探索性、不声称预测优势。
- 市面维度本轮逐项实测（频次10/30期、家禽野兽、五行、六冲、奇偶大小波色结构）全部平坦或被在场状态混杂，只作审计不进排序键；民间分区（天肖等）无回放验证不采用。
- 与359相比：保留馬、蛇；去掉牛、虎、兔、龍；新增豬、猴、鷄、羊；替补蛇→羊；二肖馬牛→馬豬；三肖馬虎兔→馬猴鷄。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2403个期对：修订5 2.4960 vs 均匀2.3641（K7后 2.5640 vs 2.4073、K4后 2.2986 vs 2.2946）——**不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开则二三肖同空；展示与359开奖重合 4 个身份（馬豬猴鷄）系连开状态占优的副产品，轮换期将大面积落空，不包装成重号优势。
- [360说明页](observations/2026360-index.html) · [359复盘与360完整分析](observations/2026359-settlement.md) · [候选JSON](observations/2026360-candidate.json) · [机器审计](observations/2026360-analysis-audit.json) · [修订5纠正记录](observations/2026359-strategy-correction.json) · [冻结记录（非预注册）](observations/2026360-freeze-record.json) · [SHA清单](observations/2026360.sha256)。

## 2026359已按359结算（展示2/5；修订4 首期，历史记录）

- 用户截图结果：`11猴、12羊、46鷄、19鼠、25馬、30牛 + 20豬`（图上只有号码与生肖；第三方年度接口给出期号2026359与 2026-12-25 21:32:32，与仓库历史同源，非官方认证）。七个身份全不同 → **K=7**；与358重复 猴、鷄、豬 3个身份，新面孔 羊、鼠、馬、牛。
- 359候选结算：Top馬 1/1；二肖馬＋牛 完整；三肖馬＋虎＋兔 1/3；展示五肖 **2/5**、21码中2个（期望3.00）；六肖池 **2/6**、25码中2个（期望3.57）；替补蛇未中——开出的 猴、羊、豬、鷄、鼠 全在池外。页面填充选入的 虎、兔 双灭。
- 失利归因（页面填充双灭、池外重复3个、冷位反开）与两块新分析见 [observations/2026359-settlement.md](observations/2026359-settlement.md)：**K=7 之后走势**（329次事件：K7再现 18.29% vs 基线13.62%、下期K均值5.7774 vs 5.6741、K7后档位排序样本内增益完整保留 2.5640 vs 2.4073 前后半同正、重叠/新面孔差为机械项）；**多维市面审计**（遗漏单调↓、球数单调↓、连3>连2 有方向；频次窗口/家禽野兽/五行/六冲/号码结构平坦）。据此出修订5。
- 45期（2026309–2026359）失利量化：展示均值 2.667 vs 均匀 2.463；槽位——五码位 26/39、连≥2单球位 33/55 撑住，并列位 16/39（41.0%）、缺席≥4位 **0/10**、D位 23/45（354–359连漏6期）；45期反事实：旧布局完整栏 42/全空 12，新布局 53/17。

## 2026359条件候选（历史记录；修订4 首期）'''
assert h.count(old_sec) == 1, 'root 359 sec'
h = h.replace(old_sec, new_sec, 1)
p.write_text(h, encoding='utf-8')
print('patched README.md')

# ==================================================== pre-registration README
p = ROOT / 'pre-registration' / 'README.md'
h = p.read_text(encoding='utf-8')
old_pr = '## 2026359条件候选登记（非预注册）'
new_pr = f'''## 2026360条件候选登记（非预注册）

- 截点2026359，目标2026360；六肖馬、豬、猴、鷄、蛇、羊；Top馬；二馬＋豬；三馬＋猴＋鷄；展示馬、豬、猴、鷄、蛇；羊替补；展示21码／池25码。
- 未创建2026360方法预注册：本版换为**修订5**（统一档位＋档内细化排序，退役K4页面填充分支；pair=Top+A、triple=Top+B+C 不变；记录于 2026359-strategy-correction.json），属359结果公布后的事后修正，无样本外地位；K4后回放 2.2986 vs 均匀 2.2946 显示排序无优势、K7后 2.5640 vs 2.4073 样本内保留，修订5 明确不声称预测优势；市面维度（频次/遗漏追冷/家禽野兽/五行/六冲/号码结构）经审计平坦或与本史相反，不进排序。[候选](../observations/2026360-candidate.json) · [机器审计](../observations/2026360-analysis-audit.json) · [359复盘与360分析](../observations/2026359-settlement.md) · [修订5](../observations/2026359-strategy-correction.json)。
- 359及更早的候选、结算、冻结记录与SHA清单均未覆盖。

## 2026359条件候选登记（非预注册；已按359结算）'''
assert h.count(old_pr) == 1, 'pr 359 head'
h = h.replace(old_pr, new_pr, 1)
p.write_text(h, encoding='utf-8')
print('patched pre-registration/README.md')

# ==================================================== archive release README
arc_dir = OBS / 'archive' / '2026360-release'
arc_dir.mkdir(parents=True, exist_ok=True)
arc_readme = f'''# 2026360 发布快照（对应远端 8de3f7d / Actions #117 Success 时的线上文件）

本目录存放 **2026359 关闭时刻**（2026-12-25，2026359 发布后、2026360 未上线前）的线上关键文件副本，供回溯核对；文件未被 2026360 覆盖（2026360 是新的追加发布）。

## 快照内容

- `live-files-at-359-close/`：2026359 发布后的 zodiac_trend.html、observations/index.html、observations/README.md、README.md、pre-registration/README.md。
- `live-files-at-359-close.sha256`：快照文件的 sha256。

## 2026359 结果与 2026360 候选（本发布）

- 2026359：`11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬`（K=7；用户截图转录，第三方年度接口同源，非官方认证）。359候选（修订4首期）：Top馬命中、二肖馬＋牛完整、三肖1/3、展示 2/5、六肖池 2/6、21码中2个、替补蛇未中。
- K=7 走势、多维市面审计与修订5 → [../../2026359-settlement.md](../../2026359-settlement.md)；机器档 [../../2026359-strategy-correction.json](../../2026359-strategy-correction.json)。
- 2026360 候选：Top馬；展示 馬、豬、猴、鷄、蛇；羊替补；二肖馬＋豬；三肖馬＋猴＋鷄；六肖池 馬、豬、猴、鷄、蛇、羊。详见 [../../2026360-index.html](../../2026360-index.html)。

## 边界

- 快照非官方认证；2026360 为事后探索性候选（非预注册），不声称预测优势。
'''
(arc_dir / 'README.md').write_text(arc_readme, encoding='utf-8')
print('wrote observations/archive/2026360-release/README.md')

# ================================================================== verify
h = CHART.read_text(encoding='utf-8')
assert h.count('[2026359,') >= 1
assert '新澳门 2026096–2026359 · 264期数据' in h
assert '360条件候选（依据359）' in h
# 2026359 decision entry: pool indices 馬=6,豬=11,猴=8,鷄=9,蛇=5,羊=7
assert '"2026359":{"U":[6,11,8,9,5,7]' in h
assert h.count('360条件候选（依据359）') >= 1
print('verified chart')

print('render ok')
