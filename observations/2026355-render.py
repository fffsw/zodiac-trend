#!/usr/bin/env python3
"""Render the 2026355 release: chart patch, 354 settlement md, 355 analysis md,
355 index page, and the README / index / pre-registration updates.
Idempotent: every patch is applied only when its anchor is present and the
target block is not already there.  Never rewrites an earlier release file.
"""
import json, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
CHART = ROOT / 'zodiac_trend.html'
Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZI = {z: i for i, z in enumerate(Z)}
CODE = {'鼠': [7, 19, 31, 43], '牛': [6, 18, 30, 42], '虎': [5, 17, 29, 41], '兔': [4, 16, 28, 40],
        '龍': [3, 15, 27, 39], '蛇': [2, 14, 26, 38], '馬': [1, 13, 25, 37, 49], '羊': [12, 24, 36, 48],
        '猴': [11, 23, 35, 47], '鷄': [10, 22, 34, 46], '狗': [9, 21, 33, 45], '豬': [8, 20, 32, 44]}


def rd(p):
    return Path(p).read_text(encoding='utf-8')


def codes(lst):
    return ' '.join(f'{n:02d}' for n in lst)


cand = json.loads(rd(OBS / '2026355-candidate.json'))
audit = json.loads(rd(OBS / '2026355-analysis-audit.json'))
corr = json.loads(rd(OBS / '2026355-strategy-correction.json'))
settle = json.loads(rd(OBS / '2026354-settlement.json'))
source = json.loads(rd(OBS / '2026355-source-354.json'))
sel = cand['selection']
st = audit['statistics'] if 'statistics' in audit else audit
s = settle['settlement']
ct = corr['class_table_era_corrected']
fivep = corr['five_code_pooled']
wlk = corr['walk_forward']

# ---------------------------------------------------------------- chart patch
html = rd(CHART)
if '[2026354,' not in html:
    old = '[2026353,"12/19",[34,46,43,16,42,31],[9,9,0,3,1,0],21,10]'
    new = old + ',[2026354,"12/20",[6,41,2,49,23,45],[1,2,5,6,8,10],24,7]'
    assert html.count(old) == 1
    html = html.replace(old, new)
    assert html.count('新澳门 2026096–2026353 · 258期数据') == 1
    html = html.replace('新澳门 2026096–2026353 · 258期数据', '新澳门 2026096–2026354 · 259期数据')
    assert html.count('人工方案展示 · 354条件候选（依据353）·六肖含替补·无摇号') == 1
    html = html.replace('人工方案展示 · 354条件候选（依据353）·六肖含替补·无摇号',
                        '人工方案展示 · 355条件候选（依据354）·六肖含替补·无摇号')
    anchor = '"2026353":{"U":[6,9,0,7,3,5],"top":6,"A":9,"B":0,"C":7,"D":3,"top_overlap_mode":"coverage"}};'
    assert html.count(anchor) == 1
    html = html.replace(anchor, anchor[:-2] +
                        ',"2026354":{"U":[6,10,1,9,0,3],"top":6,"A":10,"B":1,"C":9,"D":0,'
                        '"top_overlap_mode":"coverage"}};')
    ca = '// 2026353键：354条件候选（2026-12-19）'
    assert html.count(ca) == 1
    i = html.index(ca)
    j = html.index('\n', i)
    html = html[:j + 1] + (
        '// 2026354键：355条件候选·修订2（2026-12-20）；选肖策略已纠正：五码肖改按码表纪元（春节换表）识别，'
        '状态类按期聚类后只保留站得住的档。Top馬，A狗，B牛，C兔，D鼠，猴替补；二肖狗＋牛，三肖狗＋兔＋鼠；'
        '依据见observations/2026354-settlement.md（354复盘与355分析同文）。354结果由用户截图提供、非官方认证。\n') + html[j + 1:]
    old_u = "const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351;"
    assert html.count(old_u) == 1
    html = html.replace(old_u, "const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351 || r[0]===2026353 || r[0]===2026354;")
    old_d = "const rowDateShown = (r[0]===2026353) ? '手工未核验' : rowDateOrScope;"
    assert html.count(old_d) == 1
    html = html.replace(old_d, "const rowDateShown = (r[0]===2026353 || r[0]===2026354) ? '手工未核验' : rowDateOrScope;")
    Path(CHART).write_text(html, encoding='utf-8')
    print('chart patched')
else:
    print('chart already has 2026354 row')

# ---------------------------------------------------------------- 354 settlement md
tr = audit['track_record_published_lists']
exc = audit['expected_identities_hit_2026355']
kt = audit['K_and_repeat_history']
cls = audit['class_table_same_year_long_history']
stt = audit['state_after_2026354']
rng = audit['ranking_at_2026355']

rows_era = '\n'.join(
    f"| {e['era']} | {e['first_period']}–{e['last_period']} | {e['rows']} | **{e['five_code_zodiac']}** |"
    for e in corr['era_map_from_data'])
rows_tier = '\n'.join(
    f"| {r['zodiac']} | {r['tier_name']} | {r['class']} | {100*ct[r['class']]['rate']:.2f}% | "
    f"{100*r['own_4code_base_rate']:.2f}% | {r['balls_in_2026354']} 球 | "
    f"{'出现' if r['in_2026354'] else '缺席'} | {r['streak'] or '—'} | {r['gap'] or '—'} | {100*r['rate30']:.1f}% |"
    for r in sorted(corr['state_after_2026354'], key=lambda x: (x['tier'], -x['own_4code_base_rate'], ZI[x['zodiac']])))
rows_cls2 = '\n'.join(
    f"| {c} | {100*ct[c]['rate']:.2f}% | {ct[c]['hits']}/{ct[c]['trials']} | {100*ct[c]['structural_uniform']:.2f}% | "
    f"{ct[c]['excess_pp']:+.2f}pp | {ct[c]['clustered_t_vs_structural']:+.2f} |" for c in ct)
rows_cls = '\n'.join(
    f"| {k} | {100*v['rate']:.1f}% | {v['hits']}/{v['trials']} | {100*v['first_half']:.1f}% / {100*v['second_half']:.1f}% | "
    f"{100*v['last100_rate']:.1f}% ({v['last100_trials']}) |" for k, v in cls.items())
rows_state = '\n'.join(
    f"| {z} | {stt[z]['class']} | {100*stt[z]['class_rate']:.1f}% | {stt[z]['code_count_2026']} | "
    f"{'旧' if stt[z]['in_2026354'] else '新'} | {stt[z]['streak'] or '—'} | {stt[z]['gap'] or '—'} | "
    f"{100*stt[z]['rate30']:.1f}% | {100*stt[z]['rate50']:.1f}% |" for z in
    [r_['zodiac'] for r_ in rng])
rows_lay = '\n'.join(
    f"| {l['label']} | {l['uniform_expected_columns']:.4f} | {100*l['uniform_P_any_column']:.1f}% | "
    f"{100*l['uniform_P_all_three']:.2f}% | {l['empirical_expected_columns']:.4f} | "
    f"{100*l['empirical_P_top']:.1f}% / {100*l['empirical_P_pair']:.1f}% / {100*l['empirical_P_triple']:.1f}% |"
    for l in audit['layout_baselines'][:2])
rows_blk = '\n'.join(
    f"| {b['from']}–{b['to']} | {b['n']} | {b['published_display_hits_mean']:.2f} | {b['uniform_null_mean']:.2f} | "
    f"{b['published_minus_null']:+.2f} | {b['top_hits']}/{b['n']} | {b['pair_full']}/{b['n']} | "
    f"{b['triple_full']}/{b['n']} | {b['triple_zero']}/{b['n']} |" for b in tr['blocks'])
rows_pp = '\n'.join(
    f"| {r['target']} | {r['display']} | {r['hits']}/5 | {r['null']:.2f} | {r['K']} | "
    f"{'✔' if r['top_hit'] else '✘'} | {r['pair_hits']}/2 | {r['triple_hits']}/3 |" for r in tr['per_period'])
w = tr['windows']
wcl = audit['class_rule_vs_354_convention']
ct = corr['class_table_era_corrected']
fivep = corr['five_code_pooled']
wlk = corr['walk_forward']

md = f"""# 2026354开奖复盘（用户截图转录，第三方年度历史接口相符）

> 结果后的单独结算记录，不改写 354 的候选、分析、审计、冻结记录与 SHA 清单。
> 2026354 结果来自用户 2026-12-20 的截图：截图可见“第2026354期 / 2026-12-20 21:32:32”与 7 组号码-生肖；第三方年度历史接口（history.macaumarksix.com，与仓库 2405 期历史文件同源）给出相同期号、顺序、生肖与时间。**两者同源，不是官方或监管认证。**

## 结果

`06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊`（7 组全部互不相同，K=7，无重球）。

- 去重身份：**牛、虎、蛇、馬、猴、狗、羊**（7 种）。
- 与 353 的 5 个身份（鷄、鼠、兔、牛、狗）只重复 **牛、狗** 2 个。

## 逐项结算（对象：2026354 已发布候选）

| 栏目 | 当期候选 | 结果 |
|---|---|---|
| Top | 馬（五码肖） | **命中**（49），1 球 → 1/1 |
| 二肖 | 鷄 ＋ 鼠 | 0/2 身份，0 球 |
| 三肖 | 鷄 ＋ 羊 ＋ 兔 | 中 羊 → 1/3，1 球 |
| 展示五肖 | 馬、鷄、鼠、羊、兔 | **2/5 身份**（馬、羊） |
| 展示号码 | 21 码 | 命中 `{ ' '.join(f'{n:02d}' for n in s['display_number_hits']) }` = **{s['display_number_hit_count']}/21**（均匀期望 3.00） |
| 六肖池 | 池 6 肖 | 3/6 身份（馬、羊、蛇）；25 码命中 `{ ' '.join(f'{n:02d}' for n in s['pool_number_hits']) }` = **{s['pool_number_hit_count']}/25**（均匀期望 3.57） |
| 替补 | 蛇 | **命中**（02） |

机器记录：`2026354-settlement.json`。漏掉的身份是 牛、狗、猴、虎、蛇：其中 牛、狗 属 old4_streak1_single（状态类命中率 46.8%），猴、虎 属 new4_gap1（47.0%），蛇 只在替补位、不在展示位。

## 单期归因

1. Top 押五码肖 馬 这一期成立，但 二肖 鷄＋鼠 两个全灭——按同一套旧肖连开排序挑出的三个是 鼠(连6)、兔(连2)、鷄(连1)，实际重复的是 牛、狗，都没被选中。
2. 展示 2/5 身份、2/21 码；号码命中低于均匀期望 3.00，身份命中也在均匀噪声范围内（5×7/12=2.92）。
3. 354 是 K=7，而 352→353、353→354 都只重复 2 个身份；名单结构约定“展示含 3 个旧身份”连续第三期与现实不符。

---

# 2026355 条件候选与近 40 期失利审计

> 探索性人工方案，**非官方、非预注册、不保证命中**。目标期 2026355，数据截点 2026354（短表 1085 行 / 长历史 2405 行，同年相邻期对 2398 个）。

## 一、355 名单（修订2；策略已纠正）

| 项目 | 内容 |
|---|---|
| 六肖池 | **馬 · 狗 · 牛 · 兔 · 鼠 · 猴** |
| Top | **馬**（2026码表五码肖，5 个码：1/13/25/37/49，均匀出现概率 55.39%）|
| A / B / C / D | 狗 / 牛 / 兔 / 鼠 |
| 二肖 | 狗 ＋ 牛 |
| 三肖 | 狗 ＋ 兔 ＋ 鼠（A=狗 为共因位）|
| 展示五肖 | 馬 · 狗 · 牛 · 兔 · 鼠 |
| 未展示替补 | 猴 |

- 展示 21 码：`{codes(sel['display_codes_sorted'])}`
- 六肖池 25 码：`{codes(sel['universe_codes_sorted'])}`
- 与上一条已发布版本（修订1：馬狗牛鷄鼠／替补兔／三肖狗鷄鼠）相比：**鷄 退出、兔 由替补进 C 位、猴 进替补**；二肖仍是 狗＋牛，Top 仍是 馬，布局与 21 码个数不变，但号码全部随成员变化。

## 二、纠正了什么，为什么

**错误一：五码肖被按公历年赋值。** 号码→生肖的码表在**春节**换，不在 1 月 1 日换。2026 码表从 **2026048**（2026-02-19）才开始，2026001–2026047 仍是**蛇**码表。此前的两版（354、355修订1）用 `期号//1000` 判断年份，把 2026001–2026047 这一批记成了 2026 码表，导致 2405 行里 **{corr['bug']['rows_mislabeled']} 行（{100*corr['bug']['share_mislabeled']:.1f}%）** 的五码肖标签错误。本版改为**从数据本身识别码表纪元**：逐行比对，如果一行 7 个球里有 ≥4 个与当前码表冲突就开新纪元，然后在每个纪元内数出占 5 个号码的生肖。得到 7 个纪元：

| 纪元 | 期号范围 | 行数 | 五码肖 |
|---|---|---|---|
{rows_era}

修正后，只有 **馬**（2026048 起）和 **蛇**（2025029–2026047）的标签与旧写法不同层面地被改写；对“五码 vs 四码”的类别命中率影响很小（例如 five_present 57.30%→57.71%），但**逐行的五码肖归属变了**，这直接影响选肖结论的可靠性判断。

**错误二：把“状态类命中率”的差异当成排序依据，其中一半是噪声。** 按 2398 个同年（同码表纪元）相邻期对、并以“期”为单位做聚类标准误（同一期内 12 个生肖互相相关，不能按 12 个生肖独立计数），真实可分辨的只有三件事：

| 状态类 | 次期出现率 | 命中/次数 | 结构均匀 | 超出 | 聚类 t |
|---|---|---|---|---|---|
{rows_cls2}
| 五码肖合计（出现+缺席） | {100*fivep['rate']:.2f}% | {fivep['hits']}/{fivep['trials']} | {100*fivep['structural_uniform']:.2f}% | {fivep['excess_pp']:+.2f}pp | {fivep['clustered_t_vs_structural']:+.2f} |

- **五码肖的优势是码数结构，不是信号**：5 个码 vs 4 个码，均匀概率本身 55.39% vs 47.17%，观测 {100*fivep['rate']:.2f}% 只比结构多 {fivep['excess_pp']:+.2f}pp（t {fivep['clustered_t_vs_structural']:+.2f}）；五码肖“缺席”后的次期出现率 {100*ct['five_absent']['rate']:.2f}% 与 55.39% 几乎相同（{ct['five_absent']['excess_pp']:+.2f}pp，t {ct['five_absent']['clustered_t_vs_structural']:+.2f}）——“缺席后回补”是错觉。
- **连≥2 且上期只出 1 球** 是真信号：{100*ct['4present_streak2p_single']['rate']:.2f}%（{ct['4present_streak2p_single']['excess_pp']:+.2f}pp，t {ct['4present_streak2p_single']['clustered_t_vs_structural']:+.2f}），且相对各生肖自身基线（扣除“哪个肖”这一层）仍有 +2.87pp、t +4.15。
- **缺席 ≥4 期** 是真负信号：{100*ct['4absent_gap4p']['rate']:.2f}%（{ct['4absent_gap4p']['excess_pp']:+.2f}pp，t {ct['4absent_gap4p']['clustered_t_vs_structural']:+.2f}）；缺席 2–3 期 {100*ct['4absent_gap2-3']['rate']:.2f}%（t {ct['4absent_gap2-3']['clustered_t_vs_structural']:+.2f}）略低。
- **“上期出现 vs 缺席”更广的对比是噪声**：四码出现 {100*ct['4present_other']['rate']:.2f}% vs 缺席1期 {100*ct['4absent_gap1']['rate']:.2f}%，差 {100*(ct['4absent_gap1']['rate']-ct['4present_other']['rate']):+.2f}pp，t +0.32 —— 这两类**不能排序**，本版把它们合并成同一档。
- 旧版用“近 30 期 → 近 50 期”打破并列：近 30 期出场率是近期频率，与次期出现率无稳定关系（走前向回放里与随机顺序无差，t −0.23），本版不再使用。

**因此在修订2 中，规则简化为 5 个档（档内不排序，只按并列规则定位）：**

1. **T1 五码肖档** —— 2026 码表的五码肖是 馬；它排第一的理由是**码数结构（5/49）**，不是“预测它会开”。若五码肖在上期缺席，仍属此档但只按 55.89% 看待，不再宣称“回补”。
2. **T2 连≥2·单球档** —— 狗、牛（354 各出 1 球，且连续出现）。
3. **T3 并列档** —— 缺席 1 期（兔、鼠、鷄）与“上期出现但不属 T1/T2”（虎、蛇、羊、猴）；两类实测差 0.60pp、t 0.32，**不排序**，只按各生肖自身四码长期基线（兔 48.66 > 鼠 47.99 > 猴 47.67 > 虎 47.07 > 羊 46.59 > 鷄 45.55 > 蛇 45.69）作确定性并列规则取位：展示 **兔、鼠**，池内第 6 位 **猴**。
4. **T4 缺席 2–3 期档** —— 豬，出局。
5. **T5 缺席 ≥4 期档** —— 龍，出局。

**这不是“更准”的规则，而是“把没有支撑的说法删掉”的规则**：走前向回放 2398 个期对，修订2 {wlk['rev2_corrected_mean']:.4f} / 修订1 {wlk['rev1_published_mean']:.4f} / 均匀基线 {wlk['uniform_null_mean']:.4f}，修订2−修订1 {wlk['rev2_minus_rev1']['mean_diff']:+.4f}（t {wlk['rev2_minus_rev1']['paired_t']:+.2f}）；最近 300 期 修订2 {wlk['rev2_last300']:.3f} / 修订1 {wlk['rev1_last300']:.3f}。**两者没有统计差别。**

## 三、状态类命中率表（已按码表纪元修正，含聚类 t）

| 状态类 | 次期出现率 | 命中/次数 | 结构均匀 | 超出 | 聚类 t |
|---|---|---|---|---|---|
{rows_cls2}

- 上表以“期”为聚类单位：同一期里 12 个生肖的出现与否互相相关，不能当作 12 个独立样本。旧版按生肖独立算出的 z 值（例如“出现 vs 缺席 z≈3.3”）在聚类后缩到 t 0.74，属于噪声。
- 可分辨的只有：五码肖码数结构（+1.53pp，t 1.52，本身不显著）、连≥2·单球（+2.22pp，t 3.21）、缺席≥4期（−4.74pp，t −4.84）、缺席2–3期（−2.02pp，t −3.13）。
- 相对的，五码肖“出现”与“缺席”两类（57.71% / 55.89%）与 5 码结构的 55.39% 距离都在 2pp 上下，**不构成“热/冷”信号**；四码“出现”与“缺席1期”（46.31% / 46.91%）差 0.60pp、t 0.32，**不构成排序依据**。
- 分纪元看，连≥2·单球相对基线的超出：−2.85 / +4.94 / +5.19 / +4.07 / +2.72 / +0.95 / +4.95pp——方向一致但幅度不稳，说明这个信号也不是铁律。

## 四、355 截点的 12 肖分档（修订2）

| 肖 | 档位 | 状态类 | 类命中率 | 自身四码基线 | 354出球 | 354 | 连开 | 缺席 | 近30期 |
|---|---|---|---|---|---|---|---|---|---|
{rows_tier}

- **T1** 馬（five_present）；**T2** 狗、牛（连2·单球）；**T3 并列档 7 个**：兔、鼠、猴、虎、羊、鷄、蛇（缺席1期或上期出现但非 T2）；**T4** 豬；**T5** 龍。
- 从 T3 取 2 个展示位 + 1 个替补位，只按各生肖自身四码长期基线：兔 48.66 > 鼠 47.99 > 猴 47.67 > 虎 47.07 > 羊 46.59 > 鷄 45.55 > 蛇 45.69 → 取 **兔、鼠** 展示、**猴** 替补。这项并列规则在回放里与随机顺序无差（−0.004 个身份，t −0.23），所以它是“确定性”，不是“预测力”。
- 因此 355 = Top **馬**；A **狗**、B **牛**、C **兔**、D **鼠**；二肖 **狗＋牛**；三肖 **狗＋兔＋鼠**；替补 **猴**。

## 五、近 40 期为什么命中率低（定量，不只一句“运气差”）

已发布的 40 期（2026309–2026354，按 MANUAL_SITE_DECISIONS_V50 的实际展示五肖逐一结算）：

| 指标 | 数值 |
|---|---|
| 展示五肖身份命中均值 | **{tr['display_identity_hits_mean']:.2f}**（均匀基线 {tr['uniform_null_mean']:.2f}，差 {tr['display_identity_hits_mean']-tr['uniform_null_mean']:+.2f}）|
| 其中 K 均值 | {tr['mean_K']:.2f} |
| 命中分布 | {'、'.join(f'{k} 中 {v} 期' for k, v in tr['distribution_display_hits'].items())} |
| Top 命中率 | {tr['top_hit_rate']*100:.0f}%（近 10 期 {tr['top_hit_rate_last10']*100:.0f}%）|
| 二肖完整率 | {tr['pair_full_rate']*100:.0f}%（均匀 {100*tr['pair_expected_full_uniform']:.1f}%）|
| 三肖完整率 | {tr['triple_full_rate']*100:.0f}%（均匀 {100*tr['triple_expected_full_uniform']:.2f}%）|
| 三肖 0 命中率 | {tr['triple_zero_rate']*100:.0f}% |
| 六肖池身份均值 | {tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）|
| 展示号码命中均值 | {tr['display_number_hits_mean']:.2f}（均匀 {tr['display_number_uniform_mean']:.2f}）|
| 全 40 期配对差（观测−均匀）| {tr['paired_diff_vs_null_all40']['diff']:+.3f}，se {tr['paired_diff_vs_null_all40']['se']:.3f}，t={tr['paired_diff_vs_null_all40']['t']:+.2f} |
| 最近 10 期配对差 | {tr['paired_diff_vs_null_last10']['diff']:+.3f}，t={tr['paired_diff_vs_null_last10']['t']:+.2f} |
| 最近 8 期配对差 | {tr['paired_diff_vs_null_last8']['diff']:+.3f}，t={tr['paired_diff_vs_null_last8']['t']:+.2f} |
| 最近 6 期配对差 | {tr['paired_diff_vs_null_last6']['diff']:+.3f}，t={tr['paired_diff_vs_null_last6']['t']:+.2f} |

**分段（每段 8–10 期）：**

| 期间 | 期数 | 展示均值 | 均匀基线 | 差 | Top | 二肖完整 | 三肖完整 | 三肖 0 |
|---|---|---|---|---|---|---|---|---|
{rows_blk}

**窗口检验（按状态类命中率算出的二项分布，观测总命中 vs 期望）：**

| 窗口 | 观测 | 类模型期望 | P(≤观测) | 均匀模型期望 | P(≤观测) |
|---|---|---|---|---|---|
| 最近 6 期 | {w['last6']['class_rates_at_prev_draw']['observed']} | {w['last6']['class_rates_at_prev_draw']['expected']:.2f} | {w['last6']['class_rates_at_prev_draw']['P_at_most_observed']:.2f} | {w['last6']['uniform_K_over_12']['expected']:.2f} | {w['last6']['uniform_K_over_12']['P_at_most_observed']:.2f} |
| 最近 8 期 | {w['last8']['class_rates_at_prev_draw']['observed']} | {w['last8']['class_rates_at_prev_draw']['expected']:.2f} | {w['last8']['class_rates_at_prev_draw']['P_at_most_observed']:.2f} | {w['last8']['uniform_K_over_12']['expected']:.2f} | {w['last8']['uniform_K_over_12']['P_at_most_observed']:.2f} |
| 最近 10 期 | {w['last10']['class_rates_at_prev_draw']['observed']} | {w['last10']['class_rates_at_prev_draw']['expected']:.2f} | {w['last10']['class_rates_at_prev_draw']['P_at_most_observed']:.2f} | {w['last10']['uniform_K_over_12']['expected']:.2f} | {w['last10']['uniform_K_over_12']['P_at_most_observed']:.2f} |
| 全 40 期 | {w['all40']['class_rates_at_prev_draw']['observed']} | {w['all40']['class_rates_at_prev_draw']['expected']:.2f} | {w['all40']['class_rates_at_prev_draw']['P_at_most_observed']:.2f} | {w['all40']['uniform_K_over_12']['expected']:.2f} | {w['all40']['uniform_K_over_12']['P_at_most_observed']:.2f} |

**逐期（最近 10 期）：**

| 目标期 | 展示五肖 | 命中 | 均匀期望 | K | Top | 二肖 | 三肖 |
|---|---|---|---|---|---|---|---|
{rows_pp}

### 结论（失利的六个来源，按贡献排序）

1. **5 个身份的格式上限，而不是“规则坏了”。** 显示五个身份，均匀基线就是 5·E[K]/12 ≈ {tr['uniform_null_mean']:.2f}，即**每期本来就只该命中 2–3 个**。40 期实测 {tr['display_identity_hits_mean']:.2f}，比基线高 {tr['display_identity_hits_mean']-tr['uniform_null_mean']:+.2f} 个；最近 8 期 {w['last8']['class_rates_at_prev_draw']['observed']} 个命中对期望 {w['last8']['class_rates_at_prev_draw']['expected']:.2f}（P(这么低或更低)≈{w['last8']['class_rates_at_prev_draw']['P_at_most_observed']:.2f}），逐期配对差 {tr['paired_diff_vs_null_last8']['diff']:+.2f}（t={tr['paired_diff_vs_null_last8']['t']:+.2f}）——**“最近命中率低”在统计上是普通波动，不是规则崩坏。**
2. **二肖/三肖栏位几乎不可能完整。** 40 期里二肖完整只有 {tr['pair_full_rate']*100:.0f}% 的次数（均匀 {100*tr['pair_expected_full_uniform']:.1f}%），三肖完整只有 {tr['triple_full_rate']*100:.0f}%（均匀 {100*tr['triple_expected_full_uniform']:.2f}% 级别），三肖 0 命中 {tr['triple_zero_rate']*100:.0f}%。这两栏的低完工率是**布局问题**（下表），不是选肖质量问题；而 354 的布局（Top 与二肖/三肖完全分开）覆盖率是所有布局中最高的，依然只有 P(至少一栏完整)≈69%、P(三栏全完整)≈0.94%。
3. **“3 旧 2 新 + 五码肖必取 + 连开排序”的旧约定在数据里没有支撑。** 实际重复 3 个身份只占 {100*kt['convention_3_old_exact_rate']:.1f}%，K=7 时均值 {kt['repeat_count_mean_when_K7']:.2f}——而 354 之后 12 肖里可用的“旧身份”有 7 个，旧约定只留 3 个位，另外两个位被“缺席的五码肖 + 最优新肖”占掉，结果连开排序挑出的三个连续三期都不对。
4. **把注意力放在“上期出现/缺席”上本身收益很薄。** 旧版引用的是按生肖独立的 z≈3.3；按期聚类后同一对比只有 **t +0.74**（四码出现 {100*ct['4present_other']['rate']:.2f}% vs 缺席1期 {100*ct['4absent_gap1']['rate']:.2f}%），属于噪声。真正站得住的只有连≥2·单球与缺席档；**任何“按状态排序”的规则相对均匀基线的期望优势也只有约 +0.1 个身份（5 个位里）**，不足以把命中率抬到“看起来高”的水平。
5. **K 值上升反而压低了显示命中率。** K=7 的期（历史占 {100*kt['share_K7_long']:.1f}%，最近 60 期 {100*kt['share_K7_last60_long']:.1f}%）里，重复数均值 {kt['repeat_count_mean_when_K7']:.2f}、均匀基线 5×7/12=2.92，命中数被“摊薄”到更多身份上；K≤6 时基线只有 5×6/12 左右。近期 K=7 的期变多，观感上就是命中率下降。
6. **换规则也换不来可验证的增益。** 走前向回放（2398 个期对）：修订2 分档规则 **{wlk['rev2_corrected_mean']:.4f}**、修订1 状态类按类率全排序 **{wlk['rev1_published_mean']:.4f}**、353 v2 的 354 旧约定 **{wcl['walk_forward_expanding']['conv_354']['mean']:.3f}**、均匀基线 **{wlk['uniform_null_mean']:.3f}**；修订2−修订1 {wlk['rev2_minus_rev1']['mean_diff']:+.4f}（t {wlk['rev2_minus_rev1']['paired_t']:+.2f}）。**三条规则之间没有统计差别**；修订2 之所以采用，是因为它删掉了按公历年赋值五码肖、按生肖独立算显著、按近30/50期破并列这三处没有支撑的做法，而不是因为它被证明更准。

## 六、355 的结构风险（均匀 7/49，精确组合）

| 布局 | 均匀平均完整栏位 | P(≥1 栏完整) | P(三栏全完整) | 历史经验平均完整栏位 | 经验 P(Top) / P(二肖) / P(三肖) |
|---|---|---|---|---|---|
{rows_lay}

- 修订2 的布局（Top 馬 与二肖 狗＋牛、三肖 狗＋兔＋鼠 完全分开）与修订1 同型：均匀下平均完整栏位 {corr['layout_uniform']['expected_complete_columns']:.4f}、P(至少一栏完整) {100*corr['layout_uniform']['P_any_column']:.1f}%、P(三栏全完整) 仅 {100*corr['layout_uniform']['P_all_three']:.2f}%。
- **狗 是 A 位，同时在二肖和三肖里**：若 狗 不开，二肖与三肖两栏同时不完整；**兔 同时在 C 位与三肖、鼠 在 D 位与三肖**，同理。
- **馬 是 Top 单点**：五码肖每期约 44.6% 不开（均匀 1 − 55.39%）。
- 期望命中身份数（均匀 7/49，按各自身份码数精确计算）：展示五肖 {corr['expected_identity_hits_uniform']['display']:.4f}、六肖池 {corr['expected_identity_hits_uniform']['pool']:.4f}。旧版的“类模型期望 {exc['display_class_model']:.2f}”是样本内估计，且建立在按公历年赋值的五码肖标签上，本版不再引用。

## 七、边界

- 本候选是**探索性人工方案**，不是概率承诺、不是模型验证、不是预注册；不构成任何投注建议。
- 状态类命中率在同一份历史上估计、又用来排序，**没有样本外地位**；走前向回放显示修订2、修订1、旧约定三者没有统计差别。
- 修订2 的 355 名单在 2026355 开奖前写下（2026-12-20，第三方历史接口当时最新一期仍为 2026354），但它是对同一天已发布修订1 的修改，**不是预注册**。
- 2026354 结果来自用户截图（可见期号与 2026-12-20 21:32:32）与同源第三方年度历史接口，**非官方认证**；若录入有误，全部统计需重算。
- 2026 码表：鼠 7/19/31/43、牛 6/18/30/42、虎 5/17/29/41、兔 4/16/28/40、龍 3/15/27/39、蛇 2/14/26/38、馬 1/13/25/37/49、羊 12/24/36/48、猴 11/23/35/47、鷄 10/22/34/46、狗 9/21/33/45、豬 8/20/32/44。
- 相关文件：`2026355-candidate.json`、`2026355-strategy-correction.json`、`2026355-strategy-correction.py`、`2026355-freeze-record.json`、`2026355-analysis-audit.json`、`2026354-settlement.json`、`2026355-source-354.json`、`2026355-source-crosscheck.json`、`2026355-user-input-audit.csv`。
"""
(OBS / '2026354-settlement.md').write_text(md, encoding='utf-8')
print('combined settlement+analysis md written')

# ---------------------------------------------------------------- 355 statement page
CSS = ('<style>:root{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#202735;'
       'background:#f4f6f9}*{box-sizing:border-box}body{max-width:1000px;margin:0 auto;padding:24px 16px 48px}'
       'header{background:linear-gradient(135deg,#14304a,#1d5f8a);color:white;padding:24px;border-radius:14px}'
       'h1{font-size:clamp(24px,4vw,36px);margin:5px 0 8px}h2{font-size:20px;margin:0 0 12px}h3{font-size:16px;margin:18px 0 8px}'
       'p{line-height:1.65;margin:8px 0}.sub{color:#dbeafe}.card{background:#fff;border:1px solid #dfe5ee;border-radius:12px;'
       'padding:18px;margin:14px 0;box-shadow:0 2px 8px #273a5b0a}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));'
       'gap:9px}.item{border:1px solid #e1e6ee;border-radius:9px;padding:11px;background:#fbfcfe}.item b{display:block;'
       'font-size:12px;color:#5a6575}.item strong{font-size:18px}.codes{font:600 14px/1.9 ui-monospace,monospace;padding:11px;'
       'background:#f5f7fa;border-radius:9px;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;font-size:13px}'
       'th,td{text-align:left;padding:7px 6px;border-bottom:1px solid #e1e6ee;vertical-align:top}th{background:#f5f7fa}'
       '.links{display:flex;flex-wrap:wrap;gap:8px 16px}a{color:#1457a6;text-decoration:none}a:hover{text-decoration:underline}'
       '.back{color:white;display:inline-block;margin-top:11px;font-weight:600}.muted{font-size:13px;color:#657184}'
       '.warn{border-left:4px solid #d39b16;padding-left:11px}.bad{border-left:4px solid #c0392b;padding-left:11px}'
       '.ok{border-left:4px solid #2e7d32;padding-left:11px}'
       '@media(max-width:620px){body{padding:10px}.card{padding:14px;overflow-x:auto}header{padding:20px 16px}table{min-width:700px}}</style>')

rows_cls2_h = '\n'.join(
    f"<tr><td>{c}</td><td>{100*ct[c]['rate']:.2f}%</td><td>{ct[c]['hits']}/{ct[c]['trials']}</td>"
    f"<td>{100*ct[c]['structural_uniform']:.2f}%</td><td>{ct[c]['excess_pp']:+.2f}pp</td>"
    f"<td>{ct[c]['clustered_t_vs_structural']:+.2f}</td></tr>" for c in ct)
rows_cls_h = '\n'.join(
    f"<tr><td>{k}</td><td>{100*v['rate']:.1f}%</td><td>{v['hits']}/{v['trials']}</td>"
    f"<td>{100*v['last100_rate']:.1f}%</td></tr>" for k, v in cls.items())
rows_blk_h = '\n'.join(
    f"<tr><td>{b['from']}–{b['to']}</td><td>{b['published_display_hits_mean']:.2f}</td>"
    f"<td>{b['uniform_null_mean']:.2f}</td><td>{b['published_minus_null']:+.2f}</td>"
    f"<td>{b['top_hits']}/{b['n']}</td><td>{b['pair_full']}/{b['n']}</td><td>{b['triple_full']}/{b['n']}</td></tr>"
    for b in tr['blocks'])
rows_lay_h = '\n'.join(
    f"<tr><td>{l['label']}</td><td>{l['uniform_expected_columns']:.4f}</td>"
    f"<td>{100*l['uniform_P_any_column']:.1f}%</td><td>{100*l['uniform_P_all_three']:.2f}%</td></tr>"
    for l in audit['layout_baselines'][:2])

page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="按用户截图结算2026354，并对近40期低命中做定量审计，给出2026355探索性人工候选。">
<title>2026355候选 · 354复盘与近40期审计</title>{CSS}</head><body>
<header><p>公开观察 · 人工探索候选 · 不保证命中</p><h1>2026355候选与354复盘</h1>
<p class="sub">2026354 结果由用户截图提供（<code>06牛 41虎 02蛇 49馬 23猴 45狗 + 24羊</code>，截图可见期号与 2026-12-20 21:32:32），第三方年度历史接口（与仓库历史文件同源）在期号、顺序、生肖与时间上一致，非官方认证。本页还包含近 40 期低命中的定量审计。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>

<section class="card"><h2>2026355 候选（修订2：选肖策略已纠正）</h2><div class="grid">
<div class="item"><b>六肖池</b><strong>馬 · 狗 · 牛 · 兔 · 鼠 · 猴</strong></div>
<div class="item"><b>Top</b><strong>馬</strong></div>
<div class="item"><b>A / B</b><strong>狗 / 牛</strong></div>
<div class="item"><b>C / D</b><strong>兔 / 鼠</strong></div>
<div class="item"><b>二肖</b><strong>狗 ＋ 牛</strong></div>
<div class="item"><b>三肖</b><strong>狗 ＋ 兔 ＋ 鼠</strong></div>
<div class="item"><b>展示五肖</b><strong>馬 · 狗 · 牛 · 兔 · 鼠</strong></div>
<div class="item"><b>未展示替补</b><strong>猴</strong></div></div>
<h3>展示 21 码</h3><div class="codes">{codes(sel['display_codes_sorted'])}</div>
<h3>六肖池 25 码</h3><div class="codes">{codes(sel['universe_codes_sorted'])}</div>
<p class="ok"><strong>与修订1相比：</strong>鷄 退出展示、兔 从替补升入 C 位、猴 进替补；三肖 狗＋鷄＋鼠 → <strong>狗＋兔＋鼠</strong>。Top 仍为 馬、二肖仍为 狗＋牛。</p>
<p><strong>纠正一：</strong>旧版把五码肖按<strong>公历年</strong>（期号//1000）赋值。号码→生肖的码表在<strong>春节</strong>换：2026 码表从 2026048 才开始，2026001–2026047 仍是蛇码表，2405 行里有 {corr['bug']['rows_mislabeled']} 行（{100*corr['bug']['share_mislabeled']:.1f}%）标签被写错。本版从数据本身识别码表纪元（一行 7 球中 ≥4 个与当前码表冲突即开新纪元），得到 7 个纪元：鼠（2020130–2021042）、牛（2021043–2022031）、虎（2022032–2023021）、兔（2023022–2024040）、龍（2024041–2025028）、蛇（2025029–2026047）、馬（2026048–2026354）。</p>
<p><strong>纠正二：</strong>旧版把状态类命中率的高低都当排序依据。按期聚类（同一期 12 个生肖相关）后，只有三处站得住：五码肖的<strong>码数结构</strong>（5/49=55.39% vs 4/49=47.17%，观测五码肖合计 {100*fivep['rate']:.2f}%、超出 {fivep['excess_pp']:+.2f}pp、t {fivep['clustered_t_vs_structural']:+.2f}，本身不显著）、<strong>连≥2 且上期单球</strong> {100*ct['4present_streak2p_single']['rate']:.2f}%（t {ct['4present_streak2p_single']['clustered_t_vs_structural']:+.2f}）、<strong>缺席≥4 期</strong> {100*ct['4absent_gap4p']['rate']:.2f}%（t {ct['4absent_gap4p']['clustered_t_vs_structural']:+.2f}）与<strong>缺席 2–3 期</strong> {100*ct['4absent_gap2-3']['rate']:.2f}%（t {ct['4absent_gap2-3']['clustered_t_vs_structural']:+.2f}）。而“四码出现 vs 缺席1期”只差 {100*(ct['4absent_gap1']['rate']-ct['4present_other']['rate']):+.2f}pp（t +0.32），是噪声——旧版正是用“近30期高频”在噪声里挑人（挑走了鷄、留下了鼠），本版不用。</p>
<p><strong>修订2 规则（5 档）：</strong>T1 五码肖（馬，码数结构）→ T2 连≥2·单球（狗、牛）→ T3 并列档（缺席1期 与 上期出现但非 T2 的 7 个肖，<strong>不排序</strong>，只用自身长期基线取位：兔、鼠 展示、猴 替补）→ T4 缺席 2–3 期（豬）→ T5 缺席 ≥4 期（龍）。不再有“3旧2新”约定，不再用近30/50期破并列。</p>
<p class="warn"><strong>结构风险：</strong>狗 是 A 位，同时在二肖与三肖里——狗 不开则两栏同时不完整；兔、鼠 也同时在 C/D 位与三肖；馬 是 Top 单点，五码肖每期约 44.6% 不开。均匀 7/49 下三栏平均完整 {corr['layout_uniform']['expected_complete_columns']:.4f} 栏、P(至少一栏完整) {100*corr['layout_uniform']['P_any_column']:.1f}%、P(三栏全完整) 仅 {100*corr['layout_uniform']['P_all_three']:.2f}%。</p>
<p class="muted">期望命中身份数（按各自身份码数精确）：展示五肖 {corr['expected_identity_hits_uniform']['display']:.2f}、六肖池 {corr['expected_identity_hits_uniform']['pool']:.2f}。走前向回放 2398 个期对：修订2 {wlk['rev2_corrected_mean']:.4f} / 修订1 {wlk['rev1_published_mean']:.4f} / 均匀基线 {wlk['uniform_null_mean']:.4f}，修订2−修订1 {wlk['rev2_minus_rev1']['mean_diff']:+.4f}（t {wlk['rev2_minus_rev1']['paired_t']:+.2f}）——纠正的是说法与方法，<strong>不是</strong>“命中率更高”。</p>
<p class="muted">修订1（已发布、同日被本版取代）为：馬狗牛鷄鼠、替补兔、三肖狗鷄鼠，仍可在该版历史提交中看到。</p>
</section>

<section class="card"><h2>2026354 结果与结算</h2>
<p><strong>结果：</strong>06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊。七组号码-生肖互不相同，<strong>K=7</strong>；去重身份 牛、虎、蛇、馬、猴、狗、羊。与 353 只重复 <strong>牛、狗</strong> 2 个身份。</p>
<table><thead><tr><th>栏目</th><th>354 候选</th><th>结果</th></tr></thead><tbody>
<tr><td>Top</td><td>馬（五码肖）</td><td><strong>命中</strong>（49）1/1</td></tr>
<tr><td>二肖</td><td>鷄 ＋ 鼠</td><td>0/2 身份，0 球</td></tr>
<tr><td>三肖</td><td>鷄 ＋ 羊 ＋ 兔</td><td>中 羊 → 1/3</td></tr>
<tr><td>展示五肖</td><td>馬、鷄、鼠、羊、兔</td><td><strong>2/5</strong>（馬、羊）</td></tr>
<tr><td>展示号码 21 码</td><td>—</td><td>中 <code>{ ' '.join(f'{n:02d}' for n in s['display_number_hits']) }</code> = <strong>2/21</strong>（均匀期望 3.00）</td></tr>
<tr><td>六肖池 6 肖 / 25 码</td><td>—</td><td>3/6 身份（馬、羊、蛇）；号码 <code>{ ' '.join(f'{n:02d}' for n in s['pool_number_hits']) }</code> = <strong>3/25</strong>（期望 3.57）</td></tr>
<tr><td>替补</td><td>蛇</td><td><strong>命中</strong>（02）</td></tr>
</tbody></table>
<p class="muted">漏掉的身份 牛、狗 属 old4_streak1_single（46.8%），猴、虎 属 new4_gap1（47.0%），蛇 只在替补位。单期结果不能证明规则有效或无效。</p>
</section>

<section class="card"><h2>近 40 期失利审计（2026309–2026354）</h2>
<table><thead><tr><th>指标</th><th>数值</th></tr></thead><tbody>
<tr><td>展示五肖身份命中均值</td><td><strong>{tr['display_identity_hits_mean']:.2f}</strong>（均匀基线 {tr['uniform_null_mean']:.2f}，差 {tr['display_identity_hits_mean']-tr['uniform_null_mean']:+.2f}，t={tr['paired_diff_vs_null_all40']['t']:+.2f}）</td></tr>
<tr><td>Top 命中率</td><td>{tr['top_hit_rate']*100:.0f}%（近 10 期 {tr['top_hit_rate_last10']*100:.0f}%）</td></tr>
<tr><td>二肖完整率 / 三肖完整率</td><td>{tr['pair_full_rate']*100:.0f}% / {tr['triple_full_rate']*100:.0f}%（均匀 20.5% / 8.05%）</td></tr>
<tr><td>六肖池身份均值</td><td>{tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）</td></tr>
<tr><td>展示号码命中均值</td><td>{tr['display_number_hits_mean']:.2f}（均匀 {tr['display_number_uniform_mean']:.2f}）</td></tr>
<tr><td>最近 8 期配对差（观测−均匀）</td><td>{tr['paired_diff_vs_null_last8']['diff']:+.2f}（t={tr['paired_diff_vs_null_last8']['t']:+.2f}）；最近 10 期 {tr['paired_diff_vs_null_last10']['diff']:+.2f}（t={tr['paired_diff_vs_null_last10']['t']:+.2f}）</td></tr>
</tbody></table>
<h3>分段</h3>
<table><thead><tr><th>期间</th><th>展示均值</th><th>均匀基线</th><th>差</th><th>Top</th><th>二肖完整</th><th>三肖完整</th></tr></thead><tbody>
{rows_blk_h}
</tbody></table>
<p><strong>六个失利来源（按贡献）：</strong></p><ol>
<li><strong>格式上限：</strong>显示五个身份，均匀基线就是 2.46，每期本来就只该中 2–3 个；40 期实测 2.70 高于基线；最近 8 期偏低在统计上是普通波动（P(≤观测)≈{w['last8']['class_rates_at_prev_draw']['P_at_most_observed']:.2f}）。</li>
<li><strong>二肖/三肖栏位几乎不可能完整：</strong>40 期完整率 25% / 5%，三栏全完整在均匀下只有 0.94%——是布局问题，不是选肖质量问题。</li>
<li><strong>“3 旧 2 新 + 五码肖必取 + 连开排序”在数据里没有支撑：</strong>实际重 3 个身份的期只占 {100*kt['convention_3_old_exact_rate']:.1f}%，K=7 时重肖均值 {kt['repeat_count_mean_when_K7']:.2f}；354 之后有 7 个旧身份，旧约定只留 3 个位。</li>
<li><strong>状态信号本身很薄：</strong>出现/缺席差 +2pp（z≈3.3，样本 1.2 万次），连开期数与近 30 期出场率都在噪声内；任何排序规则相对均匀的优势只有约 +0.1 个身份。</li>
<li><strong>K 上升摊薄命中率：</strong>K=7 期均匀基线 2.92，K≤6 约 2.4–2.5；近期 K=7 占比升高（历史 13.6%，最近 60 期 16.7%）。</li>
<li><strong>换规则换不来可验证增益：</strong>走前向回放 状态类 {wcl['walk_forward_expanding']['class']['mean']:.3f} / 旧约定 {wcl['walk_forward_expanding']['conv_354']['mean']:.3f} / 均匀 {wcl['walk_forward_expanding']['uniform_null']:.3f}，最近 300 期配对差 {wcl['walk_forward_expanding']['paired_last300']['last300_diff']:+.3f}（t={wcl['walk_forward_expanding']['paired_last300']['last300_diff_t']:.1f}）。改规则的理由是去掉没有支撑的人为约定，不是被证明更准。</li>
</ol>
<h3>状态类命中率（已按码表纪元修正，含按“期”聚类的 t）</h3>
<table><thead><tr><th>状态类</th><th>次期出现率</th><th>命中/次数</th><th>结构均匀</th><th>超出</th><th>聚类 t</th></tr></thead><tbody>
{rows_cls2_h}
</tbody></table>
<p class="muted">五码肖合计 {100*fivep['rate']:.2f}%（结构 55.39%，超出 {fivep['excess_pp']:+.2f}pp，t {fivep['clustered_t_vs_structural']:+.2f}）——优势来自 5 个码而不是信号；五码肖缺席后 {100*ct['five_absent']['rate']:.2f}%，与 55.39% 一致，“缺席回补”是错觉。</p>
<h3>355 布局的均匀基线</h3>
<table><thead><tr><th>布局</th><th>平均完整栏位</th><th>P(≥1 栏完整)</th><th>P(三栏全完整)</th></tr></thead><tbody>
{rows_lay_h}
</tbody></table>
<div class="links"><a href="2026354-settlement.md">354复盘与355完整分析</a><a href="2026354-settlement.json">354机器结算</a><a href="2026355-candidate.json">355候选JSON</a></div>
</section>

<section class="card"><h2>边界与来源</h2>
<p>2026354 结果来自用户截图（可见期号与 2026-12-20 21:32:32）与同源第三方年度历史接口，<strong>不是官方或监管认证</strong>，也不是两次独立确认。本候选是探索性人工方案，非预注册、非概率承诺、不构成任何投注建议；状态类命中率在同一份历史上估计又用来排序，没有样本外地位。</p>
<div class="links"><a href="2026355-candidate.json">355候选JSON</a><a href="2026355-freeze-record.json">355冻结记录（非预注册）</a><a href="2026355-analysis-audit.json">355机器审计</a><a href="2026355-source-354.json">354来源记录</a><a href="2026355-source-crosscheck.json">354第三方核对</a><a href="2026355-user-input-audit.csv">录入审计CSV</a><a href="2026354-candidate.json">354候选（保留）</a><a href="2026355.sha256">本版SHA-256</a></div>
</section></body></html>
"""
(OBS / '2026355-index.html').write_text(page, encoding='utf-8')
print('355 index written')

# ---------------------------------------------------------------- observations/index.html
p = OBS / 'index.html'
ix = rd(p)
if '2026355条件候选' not in ix:
    i = ix.index('<p>走势图已更新至')
    old_p = ix[i:ix.index('</p>', i) + 4]
    new_p = ('<p>走势图已更新至2026354；该期号码与生肖转录自用户2026-12-20的截图（可见期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）在期号、顺序、生肖与时间上一致，'
             '但这不是官方或监管认证。2026355现展示为2026-12-20的条件候选（探索性、事后、非预注册），本版改为按状态类命中率排序，不再使用“3旧2新”约定。'
             '354及更早的候选、结算与SHA清单分别留存，未回写。</p>')
    ix = ix.replace(old_p, new_p)
    card = f"""<section class="card">
<h2>2026355条件候选（探索性人工方案；非官方；修订2·策略已纠正）</h2>
<p><strong>当前候选（修订2，策略已纠正）：</strong>六肖池馬、狗、牛、兔、鼠、猴；Top馬；A狗、B牛、C兔、D鼠；二肖狗＋牛；三肖狗＋兔＋鼠；展示馬、狗、牛、兔、鼠；猴替补。修订1（馬狗牛鷄鼠／替补兔／三肖狗鷄鼠）同日被本版取代：鷄出、兔进C位、猴进替补。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['universe_codes_sorted'])}</code></p>
<p class="muted">纠正内容：①五码肖此前按公历年赋值，实际码表在春节换（2026码表从2026048起），2405行中{corr['bug']['rows_mislabeled']}行（{100*corr['bug']['share_mislabeled']:.1f}%）标签写错，本版改由数据识别7个码表纪元；②按期聚类后只有连≥2·单球（{100*ct['4present_streak2p_single']['rate']:.2f}%，t {ct['4present_streak2p_single']['clustered_t_vs_structural']:+.2f}）与缺席档（2–3期 {100*ct['4absent_gap2-3']['rate']:.2f}%、≥4期 {100*ct['4absent_gap4p']['rate']:.2f}%）站得住，“出现 vs 缺席1期”只差{100*(ct['4absent_gap1']['rate']-ct['4present_other']['rate']):+.2f}pp（t +0.32）属噪声，旧版却用近30期频率在噪声里挑人；③新规则为5档，T3并列档按自身长期基线取位（兔、鼠展示，猴替补）。走前向回放2398个期对：修订2 {wlk['rev2_corrected_mean']:.4f} vs 修订1 {wlk['rev1_published_mean']:.4f}（t {wlk['rev2_minus_rev1']['paired_t']:+.2f}）——纠正的是方法，不是宣称更准。期望命中身份数（精确）：展示{corr['expected_identity_hits_uniform']['display']:.2f}、池{corr['expected_identity_hits_uniform']['pool']:.2f}。狗同时在二肖与三肖、馬是Top单点，是集中风险。</p>
<ul><li><a href="2026355-index.html">355说明页</a> · <a href="2026354-settlement.md">354复盘与355完整分析</a> · <a href="2026355-candidate.json">候选JSON</a> · <a href="2026355-analysis-audit.json">机器审计</a> · <a href="2026355-freeze-record.json">冻结记录（非预注册）</a> · <a href="2026355.sha256">SHA-256</a></li></ul>
</section>
<section class="card">
<h2>2026354结果复盘与近40期失利审计</h2>
<p>用户截图：06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊（K=7，与353只重复牛、狗）。354候选：Top馬命中（49）；二肖鷄＋鼠0/2；三肖鷄＋羊＋兔1/3；展示2/5身份、21码命中2个（期望3.00）；六肖池3/6身份、25码命中3个（期望3.57）；替补蛇命中（02）。</p>
<p class="muted">近40期已发布名单：展示五肖命中均值2.70（均匀基线2.46），Top命中60%，二肖完整25%、三肖完整5%。最近8期偏低在统计上是普通波动（配对差-0.30，t=-0.97）；根本原因是5个身份的格式上限与二肖/三肖布局概率，不是规则突然失效。详见说明页。</p>
<ul><li><a href="2026354-settlement.md">354复盘与355分析</a> · <a href="2026354-settlement.json">机器结算</a> · <a href="2026355-source-354.json">354来源记录</a> · <a href="2026355-source-crosscheck.json">第三方核对</a> · <a href="2026354-candidate.json">354候选（保留）</a></li></ul>
</section>
"""
    anchor = '<main>\n'
    assert anchor in ix
    ix = ix.replace(anchor, anchor + card, 1)
    Path(p).write_text(ix, encoding='utf-8')
    print('observations/index.html patched')

# ---------------------------------------------------------------- observations/README.md
p = OBS / 'README.md'
o = rd(p)
if '2026355条件候选' not in o:
    block = f"""## 2026355条件候选（当前展示；探索性、非预注册；规则已改）

- 六肖池馬、狗、牛、兔、鼠、猴；Top馬；A=狗、B=牛、C=兔、D=鼠；二肖狗＋牛；三肖狗＋兔＋鼠；展示馬、狗、牛、兔、鼠；猴替补。展示21码／池25码。
- **修订2（策略已纠正）**：①五码肖旧版按公历年赋值，实际码表在春节换（2026码表自2026048起），2405行中{corr['bug']['rows_mislabeled']}行（{100*corr['bug']['share_mislabeled']:.1f}%）标签写错，改由数据识别7个码表纪元（鼠/牛/虎/兔/龍/蛇/馬）；②按期聚类后站得住的只有连≥2·单球（49.39%，t +3.21）、缺席2–3期（45.15%，t −3.13）、缺席≥4期（42.43%，t −4.84）；五码肖本身是码数结构（5/49=55.39%，观测合计56.92%，t +1.52）；“出现 vs 缺席1期”差0.60pp（t +0.32）属噪声；③规则简化为5档：T1 五码肖 → T2 连≥2·单球 → T3 并列档（不排序，按自身长期基线取位）→ T4 缺席2–3期 → T5 缺席≥4期，不再用近30/50期破并列。
- 期望命中身份数（精确）：展示{corr['expected_identity_hits_uniform']['display']:.2f}、池{corr['expected_identity_hits_uniform']['pool']:.2f}；走前向回放修订2 {wlk['rev2_corrected_mean']:.4f} vs 修订1 {wlk['rev1_published_mean']:.4f}（t {wlk['rev2_minus_rev1']['paired_t']:+.2f}），**不构成预测优势**。
- 修订1（馬狗牛鷄鼠／替补兔／三肖狗鷄鼠）为同日已发布版本，已被本版取代。
- [说明页](2026355-index.html) · [354复盘与355完整分析](2026354-settlement.md) · [候选JSON](2026355-candidate.json) · [机器审计](2026355-analysis-audit.json) · [冻结记录（非预注册）](2026355-freeze-record.json) · [SHA](2026355.sha256)。

## 354结算与近40期失利审计

06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊（用户截图，可见期号与开奖时间；第三方年度接口同源，非官方认证）。K=7，与353只重复牛、狗。354候选：Top馬1/1命中；二肖鷄＋鼠0/2；三肖鷄＋羊＋兔1/3（羊）；展示2/5身份、21码中2（期望3.00）；六肖池3/6身份、25码中3（期望3.57）；替补蛇命中。近40期（2026309–2026354）展示命中均值2.70 vs 均匀2.46；Top 60%；二肖完整25%、三肖完整5%；最近8期偏低属普通波动（t=-0.97）。

- [354复盘](2026354-settlement.md) · [机器结算](2026354-settlement.json) · [354来源记录](2026355-source-354.json) · [第三方核对](2026355-source-crosscheck.json) · [录入审计](2026355-user-input-audit.csv)。

"""
    old_head = '## 2026354条件候选（当前展示；探索性、非预注册）'
    assert old_head in o
    o = o.replace(old_head, block + '## 2026354条件候选（历史候选；已按354结算）', 1)
    Path(p).write_text(o, encoding='utf-8')
    print('observations/README.md patched')

# ---------------------------------------------------------------- root README.md
p = ROOT / 'README.md'
r = rd(p)
if '## 2026355条件候选' not in r:
    i = r.index('这是GitHub Pages静态站点。')
    j = r.index('\n', i)
    new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
                '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
                '[2026355候选与354复盘](https://fffsw.github.io/zodiac-trend/observations/2026355-index.html)。'
                '走势图已追加用户截图提供的354结果（06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊；K=7；第三方年度历史'
                '接口在期号、顺序、生肖与时间上一致，与2405期历史文件同源，非官方认证），日期标作手工未核验；353为文字消息转录；原始CSV不覆盖。'
                '2026355为新一轮探索性人工候选（2026-12-20，修订2纠正选肖策略），不保证命中，也不是可信赛前时间戳。')
    r = r[:i] + new_lead + r[j:]
    anchor = '## 历史数据'
    assert r.count(anchor) == 1
    hist = ('## 历史数据（2405期，2020130–2026354）\n\n'
            '- [observations/macaujc2-history-2020130-2026354.csv](observations/macaujc2-history-2020130-2026354.csv)：**2405 期**（2020130–2026354，含354追加行；354来自用户截图）；'
            '此前 2404 期版本 [macaujc2-history-2020130-2026353.csv](observations/macaujc2-history-2020130-2026353.csv) 与 2403 期版本 '
            '[macaujc2-history-2020130-2026352.csv](observations/macaujc2-history-2020130-2026352.csv) 保留不覆盖。\n')
    k = r.index(anchor)
    e = r.index('## 2026354条件候选', k)
    r = r[:k] + hist + r[r.index('\n', r.index('来源与清理说明见', k)) + 1:e] + r[e:]
    r = r.replace('## 历史数据说明（2403期基表）（2403期，2020130–2026352）', '## 历史数据说明（2403期基表）')
    block = f"""## 2026355条件候选（当前展示；规则已改）

- 六肖池**馬、狗、牛、兔、鼠、猴**；Top**馬**；A狗/B牛/C兔/D鼠；二肖**狗＋牛**；三肖**狗＋兔＋鼠**；展示五肖**馬、狗、牛、兔、鼠**；**猴**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['universe_codes_sorted'])}`。
- **策略纠正（修订2）**：①五码肖旧版按公历年（期号//1000）赋值，实际号码→生肖码表在**春节**换；2026码表自2026048起，2405行里有{corr['bug']['rows_mislabeled']}行（{100*corr['bug']['share_mislabeled']:.1f}%）标签写错，本版改由数据识别7个码表纪元（五码肖依次 鼠/牛/虎/兔/龍/蛇/馬）。②状态类命中率按期聚类后（同一期12个生肖相关），站得住的只有：连≥2·单球 49.39%（t +3.21）、缺席2–3期 45.15%（t −3.13）、缺席≥4期 42.43%（t −4.84）；五码肖本身是码数结构（5/49=55.39% vs 4/49=47.17%，观测合计56.92%，t +1.52）；“四码出现 vs 缺席1期”只差0.60pp（t +0.32），属噪声。③规则简化为5档：T1 五码肖 → T2 连≥2·单球 → T3 并列档（不排序，按各生肖自身长期基线取位）→ T4 缺席2–3期 → T5 缺席≥4期；不再用近30/50期破并列，不再设3旧2新约定。
- 期望命中身份数（均匀7/49，按各自身份码数精确）：展示五肖 {corr['expected_identity_hits_uniform']['display']:.4f}、六肖池 {corr['expected_identity_hits_uniform']['pool']:.4f}。走前向回放2398个期对：修订2 {wlk['rev2_corrected_mean']:.4f} / 修订1 {wlk['rev1_published_mean']:.4f} / 均匀基线 {wlk['uniform_null_mean']:.4f}，修订2−修订1 {wlk['rev2_minus_rev1']['mean_diff']:+.4f}（t {wlk['rev2_minus_rev1']['paired_t']:+.2f}）——**纠正的是方法与说法，不构成预测优势**。
- 集中风险：狗 同时是 A 位、二肖与三肖成员（狗不开则两栏同时不完整）；兔、鼠 也同时在 C/D 位与三肖；馬 是 Top 单点（五码肖每期约44.6%不开）。
- [355说明页](observations/2026355-index.html) · [354复盘与355完整分析](observations/2026354-settlement.md) · [候选JSON](observations/2026355-candidate.json) · [机器审计](observations/2026355-analysis-audit.json) · [冻结记录（非预注册）](observations/2026355-freeze-record.json) · [SHA清单](observations/2026355.sha256)。

## 2026354已发布候选结算与近40期失利审计

- 用户截图结果：`06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊`（截图可见期号与 2026-12-20 21:32:32；K=7；与353只重复 牛、狗 2 个身份）。第三方年度历史接口给出相同期号、顺序、生肖与时间（与仓库历史文件同源，非官方认证）。
- 354候选结算：Top馬 **命中**（49）1/1；二肖鷄＋鼠 0/2；三肖鷄＋羊＋兔 1/3（羊）；展示五肖 **2/5** 身份、21码命中 `24 49` 2个（均匀期望3.00）；六肖池 3/6 身份、25码命中 `02 24 49` 3个（期望3.57）；替补蛇命中（02）。
- **近40期审计（2026309–2026354，已发布名单）**：展示五肖身份命中均值 **2.70**（均匀基线 2.46，差 +0.24，t=+1.74）；Top 命中率 60%；二肖完整 25%、三肖完整 5%（均匀 20.5%／8.05%）；六肖池 3.15（均匀 2.95）；展示号码 3.17（均匀 3.00）。最近 8 期偏低（配对差 -0.30，t=-0.97）在统计上是普通波动。主因：五个身份的格式上限、二肖/三肖栏位天然难完整、“3旧2新”约定与实际重肖数不符（实际刚好重3个身份只占 {100*kt['convention_3_old_exact_rate']:.1f}%）、状态信号本身很薄、K=7 期均匀基线升到 2.92。
- [354复盘与355完整分析](observations/2026354-settlement.md) · [机器结算](observations/2026354-settlement.json) · [354来源记录](observations/2026355-source-354.json) · [第三方核对](observations/2026355-source-crosscheck.json) · [录入审计](observations/2026355-user-input-audit.csv) · [354候选（保留）](observations/2026354-candidate.json) · [354分析（保留）](observations/2026354-analysis.md)。

"""
    head = '## 2026354条件候选（当前展示）'
    assert r.count(head) == 1
    r = r.replace(head, block + '## 2026354条件候选（历史候选；已按354结算）', 1)
    Path(p).write_text(r, encoding='utf-8')
    print('README.md patched')

# ---------------------------------------------------------------- pre-registration/README.md
p = ROOT / 'pre-registration' / 'README.md'
pr = rd(p)
if '2026355条件候选登记' not in pr:
    head = '## 2026354条件候选登记（非预注册）'
    assert pr.count(head) == 1
    blk = """## 2026355条件候选登记（非预注册）

- 截点2026354，目标2026355；六肖馬、狗、牛、兔、鼠、猴；Top馬；二狗＋牛；三狗＋兔＋鼠；展示馬、狗、牛、兔、鼠；猴替补；展示21码／池25码。修订1（馬狗牛鷄鼠／替补兔／三肖狗鷄鼠）同日被修订2取代。
- 未创建2026355方法预注册：修订2在2026354结果公布后、且在同日修订1之后写下（2026355开奖前，第三方历史接口当时最新一期为2026354），无样本外地位；走前向回放显示修订2与修订1、与354旧约定三者无显著差别。[候选](../observations/2026355-candidate.json) · [机器审计](../observations/2026355-analysis-audit.json) · [354复盘与355分析](../observations/2026354-settlement.md) · [354结算](../observations/2026354-settlement.json)。
- 354及更早的候选、结算、冻结记录与SHA清单均未覆盖。

"""
    pr = pr.replace(head, blk + head.replace('（非预注册）', '（历史登记；已按354结算）'), 1)
    Path(p).write_text(pr, encoding='utf-8')
    print('pre-registration/README.md patched')
