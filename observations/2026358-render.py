#!/usr/bin/env python3
"""Render the 2026358 release: chart row + site logic patch (explicit pair/triple),
357 settlement md (with multi-period failure audit and revision-3 correction),
358 statement page, index / README updates.  Idempotent: every patch is applied
only when its anchor is present and the target block is not already there.
Never rewrites an earlier release file.
"""
import json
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


cand = json.loads(rd(OBS / '2026358-candidate.json'))
audit = json.loads(rd(OBS / '2026358-analysis-audit.json'))
settle = json.loads(rd(OBS / '2026357-settlement.json'))
corr = json.loads(rd(OBS / '2026357-strategy-correction.json'))
sel = cand['selection']
s = settle['settlement']
tr = audit['track_record_published_lists']
stt = audit['state_after_2026357']
ct = audit['class_table_era_corrected']
fivep = audit['five_code_pooled']
wlk = audit['walk_forward']
rng = audit['ranking_at_2026358']
lay = audit['layout_baselines']
exc = audit['expected_identities_hit_2026357']
fa = audit['failure_audit_multi_period']
sub = fa['finer_class_splits']
tiers = fa['tier_slots_of_published_columns']
lc = fa['layout_counterfactual']

# ---------------------------------------------------------------- chart patch
html = rd(CHART)
if '[2026357,' not in html:
    old = '[2026356,"12/22",[39,24,37,26,41,33],[4,7,6,5,2,10],40,3]'
    new = old + ',[2026357,"12/23",[2,24,25,27,14,44],[5,7,6,4,5,11],45,10]'
    assert html.count(old) == 1
    html = html.replace(old, new)
    assert html.count('新澳门 2026096–2026356 · 261期数据') == 1
    html = html.replace('新澳门 2026096–2026356 · 261期数据', '新澳门 2026096–2026357 · 262期数据')
    assert html.count('人工方案展示 · 357条件候选（依据356）·六肖含替补·无摇号') == 1
    html = html.replace('人工方案展示 · 357条件候选（依据356）·六肖含替补·无摇号',
                        '人工方案展示 · 358条件候选（依据357）·六肖含替补·无摇号')
    anchor = '"2026356":{"U":[6,2,7,10,3,11],"top":6,"A":2,"B":7,"C":10,"D":3,"top_overlap_mode":"coverage"}};'
    assert html.count(anchor) == 1
    new_key = ('"2026357":{"U":[6,4,7,10,2,3],"top":6,"A":4,"B":7,"C":10,"D":2,'
               '"pair":[6,4],"triple":[6,7,10],"top_overlap_mode":"coverage"')
    html = html.replace(anchor, anchor[:-2] + ',' + new_key + '}};')
    ca_prefix = '// 2026356键：357条件候选'
    assert html.count(ca_prefix) == 1
    i = html.index(ca_prefix)
    j = html.index('\n', i)
    html = html[:j + 1] + (
        '// 2026357键：358条件候选（2026-12-24），修订3（并列档只按页面顺序取位；二三肖改为 Top 共因布局 pair=Top+A、triple=Top+B+C，'
        'D 位只在展示五肖里）。Top馬，A龍，B羊，C狗，D虎，兔替补；二肖馬＋龍，三肖馬＋羊＋狗；'
        '依据见observations/2026357-settlement.md（357复盘、多期失利总结、修订3与358分析同文）。'
        '357结果由用户截图提供、第三方年度接口同源相符，非官方认证。\n') + html[j + 1:]
    old_u = "const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351 || r[0]===2026353 || r[0]===2026354 || r[0]===2026355 || r[0]===2026356;"
    assert html.count(old_u) == 1
    html = html.replace(old_u, old_u[:-1] + ' || r[0]===2026357;')
    old_d = "const rowDateShown = (r[0]===2026353 || r[0]===2026354 || r[0]===2026355 || r[0]===2026356) ? '手工未核验' : rowDateOrScope;"
    assert html.count(old_d) == 1
    html = html.replace(old_d, "const rowDateShown = (r[0]===2026353 || r[0]===2026354 || r[0]===2026355 || r[0]===2026356 || r[0]===2026357) ? '手工未核验' : rowDateOrScope;")
    # ---- site logic: accept explicit pair/triple on default decisions (revision 3)
    old_ret = ('  const overlapMode=abcd.includes(roles.top)?\'concentrated\':\'coverage\';\n'
               '  if(raw.top_overlap_mode&&raw.top_overlap_mode!==overlapMode) throw new Error(\'v5.0 manual top_overlap_mode mismatch\');\n'
               '  return {target, U, roles, top_overlap_mode:overlapMode};')
    assert html.count(old_ret) == 1
    new_ret = ('  const overlapMode=abcd.includes(roles.top)?\'concentrated\':\'coverage\';\n'
               '  if(raw.top_overlap_mode&&raw.top_overlap_mode!==overlapMode) throw new Error(\'v5.0 manual top_overlap_mode mismatch\');\n'
               '  if(raw.pair!==undefined||raw.triple!==undefined){\n'
               '    if(!Array.isArray(raw.pair)||raw.pair.length!==2||!Array.isArray(raw.triple)||raw.triple.length!==3)\n'
               '      throw new Error(\'explicit pair must have 2 and triple 3 zodiacs\');\n'
               '    const pair=raw.pair.map(zi), triple=raw.triple.map(zi);\n'
               '    if([...pair,...triple].some(z=>!U.includes(z))) throw new Error(\'explicit pair/triple must be inside Universe\');\n'
               '    if(new Set(pair).size!==2||new Set(triple).size!==3) throw new Error(\'explicit pair/triple members must be distinct\');\n'
               '    return {target, U, roles, pair, triple, top_overlap_mode:overlapMode};\n'
               '  }\n'
               '  return {target, U, roles, top_overlap_mode:overlapMode};')
    html = html.replace(old_ret, new_ret)
    old_t = ("    t2:(dec.mode==='disjoint6'||dec.mode==='overlap5')?dec.pair.slice():[dec.roles.A,dec.roles.B],\n"
             "    t3:(dec.mode==='disjoint6'||dec.mode==='overlap5')?dec.triple.slice():[dec.roles.A,dec.roles.C,dec.roles.D],")
    assert html.count(old_t) == 1
    new_t = ("    t2:(dec.mode==='disjoint6'||dec.mode==='overlap5')?dec.pair.slice():(dec.pair?dec.pair.slice():[dec.roles.A,dec.roles.B]),\n"
             "    t3:(dec.mode==='disjoint6'||dec.mode==='overlap5')?dec.triple.slice():(dec.triple?dec.triple.slice():[dec.roles.A,dec.roles.C,dec.roles.D]),")
    html = html.replace(old_t, new_t)
    Path(CHART).write_text(html, encoding='utf-8')
    print('chart patched (row, banner, decision key, pair/triple logic)')
else:
    print('chart already has 2026357 row')

rows_cls = '\n'.join(
    f"| {c} | {100*ct[c]['rate']:.2f}% | {ct[c]['hits']}/{ct[c]['trials']} | {100*ct[c]['structural_uniform']:.2f}% | "
    f"{ct[c]['excess_pp']:+.2f}pp | {ct[c]['clustered_t_vs_structural']:+.2f} |" for c in ct)
rows_tier = '\n'.join(
    f"| {r['zodiac']} | {r['tier_name']} | {r['class']} | {100*ct[r['class']]['rate']:.2f}% | "
    f"{100*r['own_4code_base_rate']:.2f}% | {stt[r['zodiac']]['balls_in_2026357']} 球 | "
    f"{'出现' if stt[r['zodiac']]['in_2026357'] else '缺席'} | {stt[r['zodiac']]['streak'] or '—'} | "
    f"{stt[r['zodiac']]['gap'] or '—'} |" for r in rng)
rows_lay = '\n'.join(
    f"| {l['label']} | {l['P_top']:.4f} | {l['P_pair']:.4f} | {l['P_triple']:.4f} | "
    f"{l['expected_complete_columns']:.4f} | {l['P_any_column']:.4f} | {l['P_all_three']:.4f} |" for l in lay)
rows_blk = '\n'.join(
    f"| {b['from']}–{b['to']} | {b['n']} | {b['published_display_hits_mean']:.2f} | {b['uniform_null_mean']:.2f} | "
    f"{b['published_minus_null']:+.2f} | {b['top_hits']}/{b['n']} | {b['pair_full']}/{b['n']} | "
    f"{b['triple_full']}/{b['n']} | {b['triple_zero']}/{b['n']} |" for b in tr['blocks'])
rows_pp = '\n'.join(
    f"| {r['target']} | {'、'.join(r['display'])} | {r['hits']}/5 | {r['null']:.2f} | {r['K']} | "
    f"{'✔' if r['top_hit'] else '✘'} | {r['pair_hits']}/2 | {r['triple_hits']}/3 |" for r in tr['per_period'][-10:])
pa = tr['paired_diff_vs_null_all']
p8 = tr['paired_diff_vs_null_last8']
rows_slot = '\n'.join(
    f"| {k} | {v['hits']}/{v['present']} | {100*v['rate']:.1f}% |" for k, v in tiers.items())
rows_sub = '\n'.join(
    f"| {k} | {v['hits']}/{v['present']} | {100*v['rate']:.2f}% |" for k, v in sub.items())

md = f"""# 2026357开奖复盘（用户截图转录，第三方年度历史接口相符）

> 结果后的单独结算记录，不改写 357 的候选、冻结记录与 SHA 清单。
> 2026357 结果来自用户 2026-12-24 的截图（仅 7 组号码-生肖，图上没有期号与开奖时间）；第三方年度历史接口（history.macaumarksix.com，与仓库历史文件同源）给出期号 2026357、时间 2026-12-23 21:32:32、号码与生肖完全相同。**两者同源，不是官方或监管认证。**

## 结果

`02蛇、24羊、25馬、27龍、14蛇、44豬 + 45狗`。

- 7 个号码里蛇出了两次（02、14），身份只有 6 个：蛇、羊、馬、龍、豬、狗 → **K=6**（重复球 +1）。
- 与 356 的 7 个身份（龍、羊、馬、蛇、虎、狗、兔）重复 **狗、羊、蛇、馬、龍 5 个**；只有 猪 是新面孔；虎、兔 掉出。

## 逐项结算（对象：2026357 已发布候选）

| 栏目 | 当期候选 | 结果 |
|---|---|---|
| Top | 馬（五码肖） | **命中**（25），1 球 → 1/1 |
| 二肖 | 虎 ＋ 羊 | 中 羊 → 1/2（羊 24），1 球 |
| 三肖 | 虎 ＋ 狗 ＋ 兔 | 中 狗 → 1/3（狗 45），1 球 |
| 展示五肖 | 馬、虎、羊、狗、兔 | 中 馬、羊、狗 → **3/5 身份**（漏 虎、兔） |
| 展示号码 | 21 码 | 命中 `24 25 45` = **3/21**（均匀期望 3.00）|
| 六肖池 | 6 肖 / 25 码 | 4/6 身份（漏 虎、兔）；号码 `24 25 44 45` = **4/25**（均匀期望 3.57）|
| 替补 | 豬 | **命中**（44）|

- 号码栏命中的 4 个球 = 4 个命中身份各 1 球；**池外被开出的是 蛇、龍，两个都中**——池内漏的 虎、兔 恰是当期两个展示漏项。
- 机器记录：`2026357-settlement.json`。

## 这一期为什么算“没中”（拆开看）

1. **命中数在基线附近，不是崩盘。** 展示 3/5，K=6 的均匀期望 5×6/12 = 2.50；21 码中 3 个，均匀期望 3.00；池 4/6 对期望 3.00、4/25 码对期望 3.57。号码与身份两栏都贴着随机基线——“没中”指的是没有 5/5、二三肖没有全中、Top 之外只中了替补。
2. **真正的结构问题是共因位。** A=虎 同时在二肖与三肖里，虎 不开 → 二肖、三肖**两栏一起死**（这期正是如此：虎 全场未开，二肖只剩 羊、三肖只剩 狗）。修订2 的三肖布局 A+C+D 在 43 期已发布名单里只完整过 **2 次**（结构期望约 3.5 次），共因位把三肖栏的方差推到了最坏处。
3. **展示漏的两个恰是并列档取位。** 虎（T2 单球位）与 兔（并列档第 5 位，靠自身四码基线 48.62% 破并列压过 豬）双双未开；并列档规则明文不排序、无预测力，而 355 鼠、356 猴、357 兔——修订2 的三个自身基线破并列展示位**连续三期全漏（0/3）**。
4. **池外 蛇、龍 双中不是“选错生肖”的证据，但暴露了池的边界。** 六肖池按档位取，池外开出率历史均值约 2.74 个身份/期，这期 2 个属于正常波动；不过它提醒：档位筛选把“出现过但不够格”的身份（蛇 连2但两球、龍 连2单球——龍 其实够 T2 格，是被并列档的排序挤出的）留在了池外。**修订3 正是因此取消自身基线排序。**

---

# 多期失利总结（43 期已发布名单，量化）

> 对象：2026309–2026357 全部 43 期已发布候选（含修订1/修订2 期间的名单）。以下数字全部来自 `2026358-analysis-audit.json` 的 `failure_audit_multi_period` 与 `track_record_published_lists`，按期聚类，样本内。

## 一、总体成绩单

| 指标 | 数值 |
|---|---|
| 期数 | {tr['n']}（{tr['periods'][0]}–{tr['periods'][1]}）|
| 展示五肖身份命中均值 | **{tr['display_identity_hits_mean']:.3f}**（均匀基线 {tr['uniform_null_mean']:.3f}，差 {pa['diff']:+.3f}，配对 t {pa['t']:+.2f}）|
| 命中分布 | {'、'.join(f'{k} 中 {v} 期' for k, v in tr['distribution_display_hits'].items())} —— **43 期里没有一期 5/5** |
| Top 命中率 | {100*tr['top_hit_rate']:.1f}%（近 10 期 {100*tr['top_hit_rate_last10']:.0f}%）|
| 二肖完整率 | {100*tr['pair_full_rate']:.1f}%（{int(round(tr['pair_full_rate']*tr['n']))}/{tr['n']}，均匀 20.52%）|
| 三肖完整率 | {100*tr['triple_full_rate']:.1f}%（{int(round(tr['triple_full_rate']*tr['n']))}/{tr['n']}，均匀 8.05%）；三肖 0 命中 {100*tr['triple_zero_rate']:.1f}% |
| 六肖池身份均值 | {tr['pool_identity_hits_mean']:.3f}（均匀 {tr['pool_uniform_mean']:.3f}）|
| 最近 8 期配对差 | {p8['diff']:+.3f}（t {p8['t']:+.2f}）—— 已回到基线附近 |

- 整体均值高出均匀 {pa['diff']:+.3f}（t {pa['t']:+.2f}），但**这不构成预测优势**：名单与类别率出自同一份历史（样本内），且含修订前名单；走前向回放里页面顺序排序 {wlk['rule_mean_page_tiebreak']:.4f} vs 均匀 {wlk['uniform_null_mean']:.4f}，优势只有约 +0.12 个身份/5 位，**在噪声量级**。
- 分段（最近两段已转负）：

| 期间 | 期数 | 展示均值 | 均匀基线 | 差 | Top | 二肖完整 | 三肖完整 | 三肖 0 |
|---|---|---|---|---|---|---|---|---|
{rows_blk}

## 二、按槽位拆解（43 期、每个非替补池位按选位时状态归类）

| 状态槽 | 命中/出现 | 命中率 |
|---|---|---|
{rows_slot}

- **五码肖位 25/37（67.6%）与 连≥2·单球位 33/52（63.5%）是唯二撑住的槽位**——与类别证据一致（五码结构 55.39%、连≥2单球 49.46% t +3.31）。
- **并列（出现但非 T2）位只有 16/39（41.0%）**，比它自己的类别率 46.31% 还低 5 个百分点——并列档不但档内无排序证据，槽位本身也是全表最弱的“出现类”。
- **缺席≥4 位 0/10**：这类位一次都没中过（类别率 42.43%、t −4.84），发布名单把它们放进替补/边缘位的做法等于白送。
- 缺席 2–3 位 11/26（42.3%）贴着类别率；缺席 1 位 29/48（60.4%）暂时偏高，属小样本波动，不作为上调理由。

## 三、D 位（第 5 展示位）记录：修订2 自身基线破并列 0/3

- 37 期有 D 位的名单里中 17 次（45.9%）；最近三期 **355 鼠 ✘、356 猴 ✘、357 兔 ✘——修订2 用“自身四码长期基线”在并列档里挑的三个展示位连续全漏**。
- 这不是“基线反着走”的证据（0/3 在 46% 类别率下概率约 0.10，抽样噪声内），但它足以**否定该排序的任何正向主张**：既然走前向回放里它与页面顺序无差（2.4848 vs 2.4890）、交付又连续落空，就没有理由继续保留它。**修订3 直接删掉这个排序。**

## 四、布局反事实：同一批 43 期名单，两种二三肖布局

| 布局 | Top 单栏完整 | 二肖完整 | 三肖完整 | 合计完整栏 | 三栏全空期数 |
|---|---|---|---|---|---|
| L0 修订2（pair A＋B，triple A＋C＋D）| {lc['L0_prior_coverage']['completed_single_top']} | {lc['L0_prior_coverage']['completed_pair']} | {lc['L0_prior_coverage']['completed_triple']} | {lc['L0_prior_coverage']['completed_columns_total']} | {lc['L0_prior_coverage']['zero_column_lists']} |
| L2 修订3（pair Top＋A，triple Top＋B＋C）| {lc['L2_revision3']['completed_single_top']} | {lc['L2_revision3']['completed_pair']} | {lc['L2_revision3']['completed_triple']} | {lc['L2_revision3']['completed_columns_total']} | {lc['L2_revision3']['zero_column_lists']} |

- 同一批名单，修订3 布局多完整 {lc['L2_revision3']['completed_columns_total']-lc['L0_prior_coverage']['completed_columns_total']} 栏（{lc['L0_prior_coverage']['completed_columns_total']} → {lc['L2_revision3']['completed_columns_total']}），代价是**三栏全空从 {lc['L0_prior_coverage']['zero_column_lists']} 期升到 {lc['L2_revision3']['zero_column_lists']} 期**——因为修订3 的二三肖都含 Top，Top 不开则三栏同时空（这正是 357 的死法从“共因 A”换成了“共因 Top”，用更大概率的共因换掉了更弱的共因）。
- 三肖 A＋C＋D 只完整过 2 次 vs 结构期望 0.0805×43≈3.5 次；二肖 A＋B 完整 12 次 vs 期望 0.2052×43≈8.8 次（28.6% vs 20.52%，小样本偏高）。**布局换血的依据是结构与 357 的实证死因，不是回放命中率的许诺。**

## 五、更细的类别拆分（2408 行、{wlk['transitions']} 个同纪元期对）

| 状态类 | 次期出现率 | 命中/次数 |
|---|---|---|
{rows_sub}

- 五码肖出现 {100*sub['five_present']['rate']:.2f}% vs 缺席 {100*sub['five_absent']['rate']:.2f}%：差 1.9pp，**出现/缺席之分在噪声内**，五码优势就是 5/49 对 4/49 的码数结构。
- 连≥2 里**单球 {100*sub['streak2p_single']['rate']:.2f}%（t +3.31）与多球 {100*sub['streak2p_multi']['rate']:.2f}%（超额≈0）差 2.4pp**——单球条件保留在 T2 里是这组拆分支持的。
- 缺席梯度单调：1 期 {100*sub['gap1']['rate']:.2f}% → 2–3 期 {100*sub['gap2_3']['rate']:.2f}%（t −3.16）→ ≥4 期 {100*sub['gap4p']['rate']:.2f}%（t −4.84）。

---

# 策略纠正：修订3（记录于 2026357-strategy-correction.json）

> 触发：357 失手 + 用户要求“总结多期失利原因并纠正选生肖方案”。修订3 取代修订2 的两处，其余不动。**这是结构与去噪的修正，不是命中率承诺。**

## 改动一：并列档取位——删掉“自身四码基线”排序，只按页面顺序

| | 修订2 | 修订3 |
|---|---|---|
| 档内并列 | 自身四码长期基线 → 页面顺序 | **只按生肖表页面顺序** |
| 走前向回放 | 2.4848 | 2.4890（均匀 2.3641，2401 个期对）|
| 交付记录 | 355 鼠 ✘、356 猴 ✘、357 兔 ✘（0/3）| 尚无 |

- 两者差 0.0042，在噪声内；自身基线的早晚段相关只有约 0.5，交付 0/3。**保留一个既无回放优势又交付落空的排序没有意义——删掉它，档内一律页面顺序。** 页面顺序是编号约定，不是预测力，这一点写死在候选与审计里。

## 改动二：二三肖布局——共因从四码 A 换成五码 Top，D 位退出组合栏

| | 修订2（357 及以前）| 修订3（358 起）|
|---|---|---|
| 二肖 | A ＋ B | **Top ＋ A** |
| 三肖 | A ＋ C ＋ D | **Top ＋ B ＋ C** |
| D 位 | 在三肖里 | **只在展示五肖，不进组合栏** |

- 均匀 7/49 精确结构：二肖完整 0.2052 → **0.2427**，三肖完整 0.0805 → **0.0959**，平均完整栏 0.8395 → **0.8925**；同时 P(三栏全空) 0.3076 → **0.4461**（Top 不开则三栏全空）、P(≥1 栏完整) 0.6924 → 0.5539。
- 43 期反事实（上表）：完整栏 41 → 51，全空 11 → 16。
- **代价明说**：修订3 的三栏全部含 Top，五码肖每期 44.61% 不开——那 44.61% 里三栏同死；换来的是共因从“4 个码、缺席率 53% 的 A 位”换成“5 个码、缺席率 44.6% 的 Top”，且 D 位（41% 命中率的最弱槽）不再拖累三肖。
- 357 死因直接触发：A=虎 缺席 → 二三肖同轮（shared-A 风险实锤）；修订3 下同样死法只剩 Top 一种共因，且三肖不再包含并列档位。

## 不变的部分

- 五档分层与类别证据：T2 单球条件（{100*ct['4present_streak2p_single']['rate']:.2f}%，t +3.31）、缺席梯度、五码结构优势，全部沿用。
- 春节纪元码表（纪元 6 五码肖 馬）、状态按期聚类。
- 展示五肖＋1 替补、Top 独立于 A–D、展示“前三期身份”格式约束。
- **探索性、事后、非预注册；不声称预测优势**（走前向回放 {wlk['rule_mean_page_tiebreak']:.4f} vs {wlk['uniform_null_mean']:.4f}）。

---

# 2026358 条件候选（修订3 首期）

> 探索性人工方案，**非官方、非预注册、不保证命中**。目标期 2026358，数据截点 2026357（短表 1088 行 / 长历史 2408 行，同纪元相邻期对 {wlk['transitions']} 个）。

## 一、358 名单

| 项目 | 内容 |
|---|---|
| 六肖池 | **馬 · 龍 · 羊 · 狗 · 虎 · 兔** |
| Top | **馬**（2026码表五码肖，5 个码：1/13/25/37/49，均匀存在概率 55.39%）|
| A / B / C / D | 龍 / 羊 / 狗 / 虎（D 只在展示里）|
| 二肖 | **馬 ＋ 龍**（Top 共因）|
| 三肖 | **馬 ＋ 羊 ＋ 狗**（Top 共因）|
| 展示五肖 | **馬 · 龍 · 羊 · 狗 · 虎** |
| 未展示替补 | **兔** |

- 展示 21 码：`{codes(sel['display_codes_sorted'])}`
- 六肖池 25 码：`{codes(sel['universe_codes_sorted'])}`
- 与 357（馬虎羊狗兔／替补豬／二肖虎羊／三肖虎狗兔）相比：**兔 退出、龍 进入**，替补 豬 → 兔；二肖 虎＋羊 → **馬＋龍**，三肖 虎＋狗＋兔 → **馬＋羊＋狗**；布局由修订2 换为修订3。**规则本身换了（修订3），变的不只是状态。**
- 展示五肖与 357 开奖（蛇羊馬龍蛇豬狗）的共同身份：馬、龍、羊、狗 = 4 个（格式约束“展示含前三期 3 个身份”，非预测）。

## 二、357 之后的状态与分档（修订3：档内只按页面顺序）

| 肖 | 档位 | 状态类 | 类命中率 | 自身四码基线 | 357出球 | 357 | 连开 | 缺席 |
|---|---|---|---|---|---|---|---|---|
{rows_tier}

- **T1** 馬（五码·出现，连4，1 球）；**T2 三个（页面顺序 龍、羊、狗）**：龍（连2·单球）、羊（连4·单球）、狗（连5·单球）；**T3 并列档 4 个（页面顺序 虎、兔、蛇、豬）**：虎、兔（缺席 1 期）与 蛇（连2但两球）、豬（上期开出）——**档内不排序**，取 虎 为 D、兔 为替补，纯页面顺序；**T4** 牛、猴（缺席 2–3 期）；**T5** 鼠、鷄（缺席 ≥4 期，0/10 槽位记录）。
- 所以 358 = Top **馬**；A **龍**、B **羊**、C **狗**、D **虎**；二肖 **馬＋龍**；三肖 **馬＋羊＋狗**；替补 **兔**。蛇（两球）按 T2 单球条件不入 T2，留在并列档第三顺位。

## 三、把 357 结果加进数据后的类别命中率（按期聚类）

| 状态类 | 次期出现率 | 命中/次数 | 结构均匀 | 超出 | 聚类 t |
|---|---|---|---|---|---|
{rows_cls}
| 五码肖合计 | {100*fivep['rate']:.2f}% | {fivep['hits']}/{fivep['trials']} | {100*fivep['structural_uniform']:.2f}% | {fivep['excess_pp']:+.2f}pp | {fivep['clustered_t_vs_structural']:+.2f} |

- 加进 357 这一行（2408 行、{wlk['transitions']} 个同纪元相邻期对）：连≥2·单球 {100*ct['4present_streak2p_single']['rate']:.2f}%（t +3.31）、缺席≥4期 {100*ct['4absent_gap4p']['rate']:.2f}%（t −4.84）、缺席2–3期 {100*ct['4absent_gap2-3']['rate']:.2f}%（t −3.16）、并列两类仍不可分（{100*ct['4absent_gap1']['rate']:.2f}% vs {100*ct['4present_other']['rate']:.2f}%）。
- 五码肖合计 {100*fivep['rate']:.2f}% 对结构 55.39%，t {fivep['clustered_t_vs_structural']:+.2f}——**优势仍是码数结构，不是信号**。

## 四、近 43 期已发布名单的复盘（含 357）

| 指标 | 数值 |
|---|---|
| 期数 | {tr['n']}（{tr['periods'][0]}–{tr['periods'][1]}）|
| 展示五肖身份命中均值 | **{tr['display_identity_hits_mean']:.2f}**（均匀基线 {tr['uniform_null_mean']:.2f}，差 {pa['diff']:+.2f}，配对 t {pa['t']:+.2f}）|
| 命中分布 | {'、'.join(f'{k} 中 {v} 期' for k, v in tr['distribution_display_hits'].items())} |
| Top 命中率 | {100*tr['top_hit_rate']:.0f}%（近 10 期 {100*tr['top_hit_rate_last10']:.0f}%）|
| 二肖完整率 | {100*tr['pair_full_rate']:.1f}%（均匀 20.52%）|
| 三肖完整率 | {100*tr['triple_full_rate']:.1f}%（均匀 8.05%）；三肖 0 命中 {100*tr['triple_zero_rate']:.1f}% |
| 六肖池身份均值 | {tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）|
| 最近 8 期配对差 | {p8['diff']:+.2f}（t {p8['t']:+.2f}）|

**分段：**

| 期间 | 期数 | 展示均值 | 均匀基线 | 差 | Top | 二肖完整 | 三肖完整 | 三肖 0 |
|---|---|---|---|---|---|---|---|---|
{rows_blk}

**逐期（最近 10 期）：**

| 目标期 | 展示五肖 | 命中 | 均匀期望 | K | Top | 二肖 | 三肖 |
|---|---|---|---|---|---|---|---|
{rows_pp}

- 43 期整体 +{pa['diff']:.2f}（t {pa['t']:+.2f}）是**样本内记录**；最近 8 期 {p8['diff']:+.2f}（t {p8['t']:+.2f}）回到基线附近。**不构成预测优势。**

## 五、358 的结构风险（均匀 7/49，精确组合）

| 布局 | P(Top) | P(二肖) | P(三肖) | 平均完整栏位 | P(≥1 栏完整) | P(三栏全完整) |
|---|---|---|---|---|---|---|
{rows_lay}

- 358 用第一行（修订3：二肖 馬＋龍、三肖 馬＋羊＋狗 共因全是 Top）：平均完整栏位 {lay[0]['expected_complete_columns']:.4f}、P(≥1 栏完整) {lay[0]['P_any_column']:.4f}、P(三栏全完整) {lay[0]['P_all_three']:.4f}。
- **共因 Top 马**：馬 不开（44.61%）则二肖、三肖**同时空**——这是修订3 明示的代价，用 Top 的 5 码结构换掉 A 位的 4 码共因与 D 位的弱槽。
- **龍 只在二肖，羊、狗 只在三肖，虎 只在展示**（D 位退出组合栏）：组合栏成员的最弱环节从 41% 的并列档位换成 46~49% 的 T2/Top 位。
- 期望命中身份数（均匀 7/49，按各自身份码数精确）：展示五肖 {exc['display_uniform_7_of_49_by_code_count']:.4f}、六肖池 {exc['pool_uniform_7_of_49_by_code_count']:.4f}；按 K=7 粗算 {exc['display_uniform_K_over_12_at_K7']:.2f} / {exc['pool_uniform_K_over_12_at_K7']:.2f}。
- 走前向回放 {wlk['transitions']} 个期对：修订2 自身基线排序 {wlk['rule_mean_ownbase_tiebreak']:.4f}、修订3 页面顺序 {wlk['rule_mean_page_tiebreak']:.4f}、均匀 {wlk['uniform_null_mean']:.4f}——**排序规则的优势只有约 +0.12 个身份（5 个位里），不构成预测优势**。

## 六、边界

- 本候选是**探索性人工方案**，不是概率承诺、不是模型验证、不是预注册；不构成任何投注建议。
- 类别命中率在同一份历史上估计、又用来排序，**没有样本外地位**；353→358 的规则变化（3旧2新 → 状态类全排序 → 五档+自身基线 → 修订3 页面顺序+Top 共因）全部是事后修改，每一版成绩只应看作该版发布当时的记录。
- 357 结果来自用户截图（无期号与时间）与同源第三方年度历史接口，**非官方认证**；若录入有误，全部统计需重算。
- 2026 码表：鼠 7/19/31/43、牛 6/18/30/42、虎 5/17/29/41、兔 4/16/28/40、龍 3/15/27/39、蛇 2/14/26/38、馬 1/13/25/37/49、羊 12/24/36/48、猴 11/23/35/47、鷄 10/22/34/46、狗 9/21/33/45、豬 8/20/32/44。
- 相关文件：`2026358-candidate.json`、`2026358-freeze-record.json`、`2026358-analysis-audit.json`、`2026357-settlement.json`、`2026357-strategy-correction.json`、`2026358-source-357.json`、`2026358-source-crosscheck.json`、`2026358-user-input-audit.csv`。
"""
(OBS / '2026357-settlement.md').write_text(md, encoding='utf-8')
print('combined settlement+audit+correction+358 analysis md written')
# ---------------------------------------------------------------- 357 settlement page (358 release)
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
rows_cls_h = '\n'.join(
    f"<tr><td>{c}</td><td>{100*ct[c]['rate']:.2f}%</td><td>{ct[c]['hits']}/{ct[c]['trials']}</td>"
    f"<td>{100*ct[c]['structural_uniform']:.2f}%</td><td>{ct[c]['excess_pp']:+.2f}pp</td>"
    f"<td>{ct[c]['clustered_t_vs_structural']:+.2f}</td></tr>" for c in ct)
rows_blk_h = '\n'.join(
    f"<tr><td>{b['from']}–{b['to']}</td><td>{b['published_display_hits_mean']:.2f}</td>"
    f"<td>{b['uniform_null_mean']:.2f}</td><td>{b['published_minus_null']:+.2f}</td>"
    f"<td>{b['top_hits']}/{b['n']}</td><td>{b['pair_full']}/{b['n']}</td><td>{b['triple_full']}/{b['n']}</td></tr>"
    for b in tr['blocks'])
rows_lay_h = '\n'.join(
    f"<tr><td>{l['label']}</td><td>{l['expected_complete_columns']:.4f}</td>"
    f"<td>{l['P_any_column']:.4f}</td><td>{l['P_all_three']:.4f}</td></tr>" for l in lay)
rows_slot_h = '\n'.join(
    f"<tr><td>{k}</td><td>{v['hits']}/{v['present']}</td><td>{100*v['rate']:.1f}%</td></tr>"
    for k, v in tiers.items())

page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="结算2026357，多期失利量化总结，公布修订3策略纠正与2026358探索性候选。">
<title>2026358候选 · 357复盘与修订3</title>{CSS}</head><body>
<header><p>公开观察 · 人工探索候选 · 不保证命中</p><h1>2026358候选 · 357复盘 · 修订3</h1>
<p class="sub">2026357 结果由用户截图提供（<code>02蛇 24羊 25馬 27龍 14蛇 44豬 + 45狗</code>，截图只有号码与生肖，没有期号和时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026357、时间 2026-12-23 21:32:32，号码与生肖完全一致，非官方认证。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>

<section class="card"><h2>2026358 候选（修订3 首期：页面顺序取位 + Top 共因布局）</h2><div class="grid">
<div class="item"><b>六肖池</b><strong>馬 · 龍 · 羊 · 狗 · 虎 · 兔</strong></div>
<div class="item"><b>Top</b><strong>馬</strong></div>
<div class="item"><b>A / B</b><strong>龍 / 羊</strong></div>
<div class="item"><b>C / D</b><strong>狗 / 虎</strong></div>
<div class="item"><b>二肖</b><strong>馬 ＋ 龍</strong></div>
<div class="item"><b>三肖</b><strong>馬 ＋ 羊 ＋ 狗</strong></div>
<div class="item"><b>展示五肖</b><strong>馬 · 龍 · 羊 · 狗 · 虎</strong></div>
<div class="item"><b>未展示替补</b><strong>兔</strong></div></div>
<h3>展示 21 码</h3><div class="codes">{codes(sel['display_codes_sorted'])}</div>
<h3>六肖池 25 码</h3><div class="codes">{codes(sel['universe_codes_sorted'])}</div>
<p class="ok"><strong>与 357 相比：</strong>兔 退出、龍 进入，替补 豬 → 兔；Top 仍是 馬；二肖 虎＋羊 → <strong>馬＋龍</strong>，三肖 虎＋狗＋兔 → <strong>馬＋羊＋狗</strong>。这不是状态刷新，是<strong>规则换成修订3</strong>：并列档只按页面顺序取位（删掉自身四码基线排序），组合栏共因从四码 A 换成五码 Top，D 位虎 只留在展示五肖。</p>
<p><strong>为什么是这五个：</strong>357 之后按修订3 重新归类——T1 五码肖 馬（357 出 1 球，连4）；T2 连≥2·单球 三个，页面顺序 龍（连2）、羊（连4）、狗（连5）；T3 并列档 4 个，页面顺序 虎、兔（均缺席 1 期）、蛇（连2但两球）、豬（上期开出）——<b>档内不排序</b>，取 虎 为 D、兔 为替补；T4 缺席 2–3 期：牛、猴；T5 缺席 ≥4 期：鼠、鷄（历史 0/10 槽位）。</p>
<p class="warn"><strong>结构风险（明示代价）：</strong>二肖、三肖的共因都是 <strong>Top 馬</strong>——馬 不开（每期 44.61%）则两栏同时空，三栏全空概率 {lay[0]['P_all_three']:.4f}（旧布局 {lay[1]['P_all_three']:.4f}）。换来的结构收益：二肖完整 0.2052 → {lay[0]['P_pair']:.4f}、三肖完整 0.0805 → {lay[0]['P_triple']:.4f}、平均完整栏 {lay[1]['expected_complete_columns']:.4f} → {lay[0]['expected_complete_columns']:.4f}，且 41% 命中率的并列档位不再进组合栏。</p>
<p class="muted">期望命中身份数（均匀 7/49，按身份码数精确）：展示 {exc['display_uniform_7_of_49_by_code_count']:.2f}、池 {exc['pool_uniform_7_of_49_by_code_count']:.2f}。走前向回放 {wlk['transitions']} 个期对：修订2 自身基线 {wlk['rule_mean_ownbase_tiebreak']:.4f} / 修订3 页面顺序 {wlk['rule_mean_page_tiebreak']:.4f} / 均匀 {wlk['uniform_null_mean']:.4f}——<b>排序优势约 +0.12 个身份，不构成预测优势</b>。</p>
</section>

<section class="card"><h2>2026357 结果与结算</h2>
<p><strong>结果：</strong>02蛇、24羊、25馬、27龍、14蛇、44豬 + 45狗。蛇出两次 → <strong>K=6</strong>；与 356 重复 狗、羊、蛇、馬、龍 5 个身份，只有 豬 是新面孔。</p>
<table><thead><tr><th>栏目</th><th>357 候选</th><th>结果</th></tr></thead><tbody>
<tr><td>Top</td><td>馬（五码肖）</td><td><strong>命中</strong>（25）1/1</td></tr>
<tr><td>二肖</td><td>虎 ＋ 羊</td><td>中 羊 → 1/2（羊 24）</td></tr>
<tr><td>三肖</td><td>虎 ＋ 狗 ＋ 兔</td><td>中 狗 → 1/3（狗 45）</td></tr>
<tr><td>展示五肖</td><td>馬、虎、羊、狗、兔</td><td><strong>3/5</strong>（漏 虎、兔）</td></tr>
<tr><td>展示号码 21 码</td><td>—</td><td>中 <code>24 25 45</code> = <strong>3/21</strong>（均匀期望 3.00）</td></tr>
<tr><td>六肖池 6 肖 / 25 码</td><td>—</td><td>4/6 身份（漏 虎、兔）；号码 <code>24 25 44 45</code> = <strong>4/25</strong>（期望 3.57）</td></tr>
<tr><td>替补</td><td>豬</td><td><strong>命中</strong>（44）</td></tr>
</tbody></table>
<p class="muted">池外被开出的是 蛇、龍，两个都中；同日没有其他版本，357 只有这一版候选。</p>
</section>

<section class="card"><h2>多期失利总结（43 期量化）</h2>
<p><strong>1. 总体：</strong>43 期展示命中均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}（t {pa['t']:+.2f}，样本内）；命中分布 {'、'.join(f'{k}中{v}' for k, v in tr['distribution_display_hits'].items())}——<b>没有一期 5/5</b>；最近 8 期 {p8['diff']:+.3f}（t {p8['t']:+.2f}）回到基线。</p>
<h3>按槽位拆解（非替补池位 × 选位时状态）</h3>
<table><thead><tr><th>状态槽</th><th>命中/出现</th><th>命中率</th></tr></thead><tbody>
{rows_slot_h}
</tbody></table>
<p><strong>撑住的：</strong>五码肖位 25/37（67.6%）、连≥2·单球位 33/52（63.5%）。<strong>塌掉的：</strong>并列（出现非T2）位 16/39（41.0%）、缺席≥4 位 <b>0/10</b>；三肖 A＋C＋D 在 43 期只完整 <b>2 次</b>（结构期望约 3.5）；D 位 17/37，且修订2 自身基线挑的 355 鼠、356 猴、357 兔 <b>连续三期全漏（0/3）</b>。</p>
<p><strong>2. 死因链条：</strong>共因位（A 同时在二三肖）让 357 一次死两栏；并列档的“预测性排序”既无回放优势（2.4848 vs 页面 2.4890）又交付 0/3；缺席≥4 位从未命中。这三个证据分别对应修订3 的三处处理：共因换 Top、排序删除、T5 只做观察不进组合。</p>
<p class="muted">机器记录：<code>2026358-analysis-audit.json → failure_audit_multi_period</code>；43 期反事实：旧布局完整栏 {lc['L0_prior_coverage']['completed_columns_total']} / 全空 {lc['L0_prior_coverage']['zero_column_lists']} 期，新布局 {lc['L2_revision3']['completed_columns_total']} / {lc['L2_revision3']['zero_column_lists']} 期。</p>
</section>

<section class="card"><h2>修订3 纠正（记录于 2026357-strategy-correction.json）</h2>
<table><thead><tr><th>项</th><th>修订2（357 及以前）</th><th>修订3（358 起）</th></tr></thead><tbody>
<tr><td>并列档取位</td><td>自身四码长期基线 → 页面顺序</td><td><strong>只按页面顺序</strong>（回放 2.4890 vs 自身 2.4848，交付 0/3，删除排序）</td></tr>
<tr><td>二肖</td><td>A ＋ B</td><td><strong>Top ＋ A</strong></td></tr>
<tr><td>三肖</td><td>A ＋ C ＋ D（共因四码 A，D 在内）</td><td><strong>Top ＋ B ＋ C</strong>（共因五码 Top，D 退出）</td></tr>
<tr><td>结构（均匀 7/49）</td><td>二肖 0.2052 / 三肖 0.0805 / 平均完整 0.8395 / 全空 0.3076</td><td><strong>0.2427 / 0.0959 / 0.8925 / 0.4461</strong></td></tr>
</tbody></table>
<p class="warn"><strong>代价：</strong>三栏全含 Top，馬 不开（44.61%）三栏同死——全空期数 11 → 16（43 期反事实）。<strong>换的是共因质量与最弱槽位，不是命中率承诺。</strong>五档、纪元码表、展示五肖＋替补、探索性定位全部不变；不声称预测优势。</p>
</section>

<section class="card"><h2>近 43 期已发布名单（{tr['periods'][0]}–{tr['periods'][1]}）</h2>
<table><thead><tr><th>指标</th><th>数值</th></tr></thead><tbody>
<tr><td>展示五肖身份命中均值</td><td><strong>{tr['display_identity_hits_mean']:.2f}</strong>（均匀基线 {tr['uniform_null_mean']:.2f}，差 {pa['diff']:+.2f}，t={pa['t']:+.2f}）</td></tr>
<tr><td>Top 命中率</td><td>{100*tr['top_hit_rate']:.0f}%（近 10 期 {100*tr['top_hit_rate_last10']:.0f}%）</td></tr>
<tr><td>二肖完整率 / 三肖完整率</td><td>{100*tr['pair_full_rate']:.1f}% / {100*tr['triple_full_rate']:.1f}%（均匀 20.5% / 8.05%）</td></tr>
<tr><td>六肖池身份均值</td><td>{tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）</td></tr>
<tr><td>最近 8 期配对差（观测−均匀）</td><td>{p8['diff']:+.2f}（t={p8['t']:+.2f}）；最近 10 期 {tr['paired_diff_vs_null_last10']['diff']:+.2f}（t={tr['paired_diff_vs_null_last10']['t']:+.2f}）</td></tr>
</tbody></table>
<h3>分段</h3>
<table><thead><tr><th>期间</th><th>展示均值</th><th>均匀基线</th><th>差</th><th>Top</th><th>二肖完整</th><th>三肖完整</th></tr></thead><tbody>
{rows_blk_h}
</tbody></table>
<h3>类别命中率（含 357，按期聚类）</h3>
<table><thead><tr><th>状态类</th><th>次期出现率</th><th>命中/次数</th><th>结构均匀</th><th>超出</th><th>聚类 t</th></tr></thead><tbody>
{rows_cls_h}
</tbody></table>
<p class="muted">五码肖合计 {100*fivep['rate']:.2f}%（结构 55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）——优势来自 5 个码；连≥2 单球 {100*ct['4present_streak2p_single']['rate']:.2f}%（t +3.31）与多球 {100*sub['streak2p_multi']['rate']:.2f}%（超额≈0）支持保留单球条件。</p>
<h3>358 布局的均匀基线</h3>
<table><thead><tr><th>布局</th><th>平均完整栏位</th><th>P(≥1 栏完整)</th><th>P(三栏全完整)</th></tr></thead><tbody>
{rows_lay_h}
</tbody></table>
<div class="links"><a href="2026357-settlement.md">357复盘与358完整分析</a><a href="2026357-settlement.json">357机器结算</a><a href="2026358-candidate.json">358候选JSON</a></div>
</section>

<section class="card"><h2>边界与来源</h2>
<p>2026357 结果来自用户截图（只有号码与生肖，没有期号和时间）与同源第三方年度历史接口，<strong>不是官方或监管认证</strong>，也不是两次独立确认。本候选是探索性人工方案，非预注册、非概率承诺、不构成任何投注建议；类别命中率在同一份历史上估计又用来排序，没有样本外地位。</p>
<div class="links"><a href="2026358-candidate.json">358候选JSON</a><a href="2026358-freeze-record.json">358冻结记录（非预注册）</a><a href="2026358-analysis-audit.json">358机器审计</a><a href="2026357-strategy-correction.json">修订3纠正记录</a><a href="2026358-source-357.json">357来源记录</a><a href="2026358-source-crosscheck.json">357第三方核对</a><a href="2026358-user-input-audit.csv">录入审计CSV</a><a href="2026357-candidate.json">357候选（保留）</a><a href="2026357.sha256">357版SHA-256</a></div>
</section></body></html>
"""
(OBS / '2026358-index.html').write_text(page, encoding='utf-8')
print('358 index written')
# ---------------------------------------------------------------- observations/index.html
p = OBS / 'index.html'
ix = rd(p)
if '2026358条件候选' not in ix:
    i = ix.index('<p>走势图已更新至')
    old_p = ix[i:ix.index('</p>', i) + 4]
    new_p = ('<p>走势图已更新至2026357；该期号码与生肖转录自用户2026-12-24的截图（图上只有号码与生肖，没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026357、时间 2026-12-23 21:32:32，号码与生肖一致，'
             '但这不是官方或监管认证。2026358现展示为2026-12-24的条件候选（探索性、事后、非预注册），首用修订3（并列档页面顺序取位、二三肖 Top 共因布局，记录于 2026357-strategy-correction.json）。'
             '357及更早的候选、结算与SHA清单分别留存，未回写。</p>')
    ix = ix.replace(old_p, new_p)
    ix = ix.replace('<p><strong>当前候选：</strong>六肖池馬、虎、羊、狗、兔、豬',
                    '<p><strong>357候选（已按357结算）：</strong>六肖池馬、虎、羊、狗、兔、豬', 1)
    card = f"""<section class="card">
<h2>2026358条件候选（探索性人工方案；非官方；修订3 首期）</h2>
<p><strong>当前候选：</strong>六肖池馬、龍、羊、狗、虎、兔；Top馬；A龍、B羊、C狗、D虎；二肖馬＋龍；三肖馬＋羊＋狗；展示馬、龍、羊、狗、虎；兔替补。与357相比 兔 退出、龍 进入，替补 豬→兔；<b>规则换为修订3</b>：并列档只按页面顺序取位，二三肖共因改为 Top，D 位不进组合栏。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['universe_codes_sorted'])}</code></p>
<p class="muted">分档：T1 五码肖 馬（357出1球，连4）→ T2 连≥2·单球 龍（连2）、羊（连4）、狗（连5），页面顺序 → T3 并列档 4 个（虎、兔 缺席1期；蛇 连2两球；豬 上期开出），档内不排序，页面顺序取 虎 为 D、兔 为替补 → T4 缺席2–3期 牛、猴 → T5 缺席≥4期 鼠、鷄。43期失利总结：并列档位 16/39、缺席≥4位 0/10、三肖A+C+D仅2/43、自身基线D位 0/3——修订3 对症删排序、换共因、D位退出。走前向回放 {wlk['transitions']}个期对：页面顺序{wlk['rule_mean_page_tiebreak']:.4f} vs 均匀{wlk['uniform_null_mean']:.4f}，不构成预测优势。</p>
<ul><li><a href="2026358-index.html">358说明页</a> · <a href="2026357-settlement.md">357复盘与358完整分析</a> · <a href="2026358-candidate.json">候选JSON</a> · <a href="2026358-analysis-audit.json">机器审计</a> · <a href="2026357-strategy-correction.json">修订3纠正记录</a> · <a href="2026358-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026357结果与结算</h2>
<p>用户截图：02蛇 24羊 25馬 27龍 14蛇 44豬 + 45狗（蛇出两次，K=6；与356重复狗、羊、蛇、馬、龍 5个身份，猪是唯一新面孔）。357候选：Top馬命中（25）；二肖虎＋羊 1/2（羊）；三肖虎＋狗＋兔 1/3（狗）——<b>A=虎缺席，共因位一次杀死两栏</b>；展示 <b>3/5</b> 身份（漏虎、兔）、21码命中3个（期望3.00）；六肖池 4/6 身份、25码命中4个（期望3.57）；替补豬命中（44）。池外开出 蛇、龍，两个都中。</p>
<p class="muted">43期已发布名单：展示均值{tr['display_identity_hits_mean']:.2f}（均匀{tr['uniform_null_mean']:.2f}，t={pa['t']:+.2f}），Top {100*tr['top_hit_rate']:.0f}%，二肖完整{100*tr['pair_full_rate']:.1f}%、三肖完整{100*tr['triple_full_rate']:.1f}%；槽位拆解与修订3依据见说明页与 2026357-strategy-correction.json。</p>
<ul><li><a href="2026357-settlement.md">357复盘与358分析</a> · <a href="2026357-settlement.json">机器结算</a> · <a href="2026358-source-357.json">357来源记录</a> · <a href="2026358-source-crosscheck.json">第三方核对</a> · <a href="2026357-candidate.json">357候选（保留）</a></li></ul>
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
if '2026358条件候选' not in o:
    block = f"""## 2026358条件候选（当前展示；非预注册；修订3 首期）

- 六肖池馬、龍、羊、狗、虎、兔；Top馬；A=龍、B=羊、C=狗、D=虎；二肖馬＋龍；三肖馬＋羊＋狗；展示馬、龍、羊、狗、虎；兔替补。展示21码／池25码。
- **修订3（记录于 2026357-strategy-correction.json）**：并列档只按页面顺序取位（删自身四码基线排序：回放 2.4890 vs 自身 2.4848 无差、交付 0/3）；二三肖共因从四码 A 换成五码 Top（pair=Top+A、triple=Top+B+C），D 位退出组合栏。档位与纪元码表不变。
- 分档：T1 五码肖馬（357出1球，连4）；T2 连≥2·单球 龍（连2）、羊（连4）、狗（连5）页面顺序；T3 并列档 虎、兔（缺席1期）、蛇（连2两球）、豬（上期开出）页面顺序取 虎 D、兔 替补；T4 牛、猴；T5 鼠、鷄（槽位 0/10）。
- 类别命中率（2408行、{wlk['transitions']}个同纪元期对，按期聚类）：连≥2·单球 {100*ct['4present_streak2p_single']['rate']:.2f}%（t +3.31）、缺席2–3期 {100*ct['4absent_gap2-3']['rate']:.2f}%（t −3.16）、缺席≥4期 {100*ct['4absent_gap4p']['rate']:.2f}%（t −4.84）、五码肖合计 {100*fivep['rate']:.2f}%（结构55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）、并列两类 {100*ct['4absent_gap1']['rate']:.2f}%/{100*ct['4present_other']['rate']:.2f}%（不可分）。
- 期望命中身份数（均匀7/49按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}；走前向回放{wlk['transitions']}个期对：页面顺序{wlk['rule_mean_page_tiebreak']:.4f} vs 均匀{wlk['uniform_null_mean']:.4f}，**不构成预测优势**。共因全是 Top：馬不开则二三肖同空（P全空 {lay[0]['P_all_three']:.4f}）。
- [说明页](2026358-index.html) · [357复盘与358完整分析](2026357-settlement.md) · [候选JSON](2026358-candidate.json) · [机器审计](2026358-analysis-audit.json) · [修订3纠正记录](2026357-strategy-correction.json) · [冻结记录（非预注册）](2026358-freeze-record.json)。

## 357结算与多期失利总结

02蛇、24羊、25馬、27龍、14蛇、44豬 + 45狗（用户截图，图上无期号与时间；第三方年度接口同源，非官方认证）。蛇出两次 → K=6；与356重复 狗、羊、蛇、馬、龍 5个身份，猪唯一新面孔。357候选：Top馬 1/1 命中（25）；二肖虎＋羊 1/2（羊）；三肖虎＋狗＋兔 1/3（狗）——A=虎缺席共因杀死两栏；展示 **3/5** 身份（漏虎、兔）、21码中3（期望3.00）；六肖池 4/6 身份、25码中4（期望3.57）；替补豬命中（44）；池外 蛇、龍 双中。
**多期（43期）失利量化**：展示均值{tr['display_identity_hits_mean']:.2f} vs 均匀{tr['uniform_null_mean']:.2f}（t={pa['t']:+.2f}，样本内）；槽位拆解——五码位 25/37、连≥2单球位 33/52 撑住，并列位 16/39、缺席≥4位 0/10、三肖A+C+D仅2/43、D位 17/37 且自身基线三连选 355鼠/356猴/357兔 全漏；43期反事实 旧布局完整栏41/全空11 → 新布局51/16。据此出修订3。

- [357复盘与358分析](2026357-settlement.md) · [机器结算](2026357-settlement.json) · [修订3](2026357-strategy-correction.json) · [357来源记录](2026358-source-357.json) · [第三方核对](2026358-source-crosscheck.json) · [录入审计](2026358-user-input-audit.csv)。

"""
    old_head = '## 2026357条件候选（当前展示；探索性、非预注册；沿用修订2 规则）'
    assert old_head in o
    o = o.replace(old_head, block + '## 2026357条件候选（历史候选；已按357结算）', 1)
    Path(p).write_text(o, encoding='utf-8')
    print('observations/README.md patched')

# ---------------------------------------------------------------- root README.md
p = ROOT / 'README.md'
r = rd(p)
if '## 2026358条件候选' not in r:
    i = r.index('这是GitHub Pages静态站点。')
    j = r.index('\n', i)
    new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
                '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
                '[2026358候选与357复盘](https://fffsw.github.io/zodiac-trend/observations/2026358-index.html)。'
                '走势图已追加用户截图提供的357结果（02蛇、24羊、25馬、27龍、14蛇、44豬 + 45狗；蛇出两次 K=6；第三方年度历史'
                '接口在期号、顺序、生肖与时间上一致，与2408期历史文件同源，非官方认证），日期标作手工未核验；原始CSV不覆盖。'
                '2026358为修订3首期探索性人工候选（2026-12-24）：并列档页面顺序取位、二三肖 Top 共因布局，不保证命中，也不是可信赛前时间戳。')
    r = r[:i] + new_lead + r[j:]
    hs = r.index('## 历史数据')
    he = r.index('## 2026357条件候选（当前展示')
    hist = ('## 历史数据（2408期，2020130–2026357）\n\n'
            '- [observations/macaujc2-history-2020130-2026357.csv](observations/macaujc2-history-2020130-2026357.csv)：**2408 期**（2020130–2026357，含357追加行；357来自用户截图）；'
            '此前 2407 期版本 [macaujc2-history-2020130-2026356.csv](observations/macaujc2-history-2020130-2026356.csv) 及更早版本保留不覆盖。\n'
            '- 统计口径（2408 期）：每期不同生肖均值 5.68（K=7 占 13.6%）；相邻期重肖均值 2.74；四码肖上一期出现→次期再现约 46~47%、缺席→出现约 45~47%，五码肖出现约 57%。\n\n')
    r = r[:hs] + hist + r[he:]
    block = f"""## 2026358条件候选（当前展示；修订3 首期）

- 六肖池**馬、龍、羊、狗、虎、兔**；Top**馬**；A龍/B羊/C狗/D虎；二肖**馬＋龍**；三肖**馬＋羊＋狗**；展示五肖**馬、龍、羊、狗、虎**；**兔**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['universe_codes_sorted'])}`。
- **修订3（本版换规则，记录于 2026357-strategy-correction.json）**：① 并列档取位删掉自身四码基线排序、只按页面顺序（走前向回放 2.4890 vs 自身 2.4848 无实质差，且 355鼠/356猴/357兔 三个自身基线展示位连续全漏 0/3）；② 二三肖共因从四码 A 换成五码 Top（pair=Top+A、triple=Top+B+C），D 位虎 只留展示不进组合。档位、纪元码表、展示五肖＋替补不变。
- 43期失利量化（2026309–2026357）：展示均值 {tr['display_identity_hits_mean']:.2f} vs 均匀 {tr['uniform_null_mean']:.2f}（t {pa['t']:+.2f}，样本内）；槽位——五码位 25/37（67.6%）、连≥2单球位 33/52（63.5%）撑住，并列位 16/39（41.0%）、缺席≥4位 **0/10**、三肖A+C+D 43期仅 2/43；43期反事实：旧布局完整栏 41/全空 11，新布局 51/16。
- 类别命中率（2408行、{wlk['transitions']}个同纪元期对，按期聚类）：连≥2·单球 {100*ct['4present_streak2p_single']['rate']:.2f}%（t +3.31）、缺席2–3期 {100*ct['4absent_gap2-3']['rate']:.2f}%（t −3.16）、缺席≥4期 {100*ct['4absent_gap4p']['rate']:.2f}%（t −4.84）、五码肖合计 {100*fivep['rate']:.2f}%（结构55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）、并列两类 {100*ct['4absent_gap1']['rate']:.2f}%／{100*ct['4present_other']['rate']:.2f}% 不可分。
- 期望命中身份数（均匀7/49按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}；走前向回放{wlk['transitions']}个期对：修订2自身基线{wlk['rule_mean_ownbase_tiebreak']:.4f} / 修订3页面顺序{wlk['rule_mean_page_tiebreak']:.4f} / 均匀{wlk['uniform_null_mean']:.4f}——**任何排序规则的增益约 +0.12 个身份，不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开（44.61%）则二三肖同空、三栏全空 {lay[0]['P_all_three']:.4f}；換掉的是 41% 命中率的并列档 D 位与 4 码 A 共因。
- [358说明页](observations/2026358-index.html) · [357复盘与358完整分析](observations/2026357-settlement.md) · [候选JSON](observations/2026358-candidate.json) · [机器审计](observations/2026358-analysis-audit.json) · [修订3纠正记录](observations/2026357-strategy-correction.json) · [冻结记录（非预注册）](observations/2026358-freeze-record.json) · [SHA清单](observations/2026358.sha256)。

## 2026357已发布候选结算与多期失利总结

- 用户截图结果：`02蛇、24羊、25馬、27龍、14蛇、44豬 + 45狗`（图上只有号码与生肖；第三方年度接口给出期号2026357与 2026-12-23 21:32:32，与仓库历史同源，非官方认证）。蛇出两次 → **K=6**（重复球+1）；与356重复 狗、羊、蛇、馬、龍 5 个身份，猪是唯一新面孔。
- 357候选结算：Top馬 **命中**（25）1/1；二肖虎＋羊 1/2（羊24）；三肖虎＋狗＋兔 1/3（狗45）——**A=虎缺席，共因位一次杀死两栏**；展示五肖 **3/5** 身份（漏虎、兔）、21码命中 `24 25 45` 3个（均匀期望3.00）；六肖池 4/6 身份、25码命中4个（期望3.57）；替补豬 **命中**（44）；池外被开出的是 蛇、龍，两个都中。
- **多期失利总结（43期，2026309–2026357）**：展示均值 **{tr['display_identity_hits_mean']:.2f}**（均匀 {tr['uniform_null_mean']:.2f}，t {pa['t']:+.2f}，样本内）；槽位拆解五码 25/37、连≥2单球 33/52 撑住，**并列位 16/39、缺席≥4位 0/10、三肖A+C+D仅2/43、D位自身基线三连漏（355鼠/356猴/357兔）**；43期反事实旧布局完整栏41/全空11 → 新布局51/16。据此发布**修订3**（页面顺序取位 + Top 共因布局），详见 [357复盘与358完整分析](observations/2026357-settlement.md) 与 [修订3记录](observations/2026357-strategy-correction.json)。
- [357复盘与358完整分析](observations/2026357-settlement.md) · [机器结算](observations/2026357-settlement.json) · [修订3记录](observations/2026357-strategy-correction.json) · [357来源记录](observations/2026358-source-357.json) · [第三方核对](observations/2026358-source-crosscheck.json) · [录入审计](observations/2026358-user-input-audit.csv) · [357候选（保留）](observations/2026357-candidate.json)。

"""
    head = '## 2026357条件候选（当前展示；沿用修订2 规则）'
    assert r.count(head) == 1
    r = r.replace(head, block + '## 2026357条件候选（历史候选；已按357结算）', 1)
    Path(p).write_text(r, encoding='utf-8')
    print('README.md patched')

# ---------------------------------------------------------------- pre-registration/README.md
p = ROOT / 'pre-registration' / 'README.md'
pr = rd(p)
if '2026358条件候选登记' not in pr:
    head = '## 2026357条件候选登记（非预注册）'
    assert pr.count(head) == 1
    blk = (f"## 2026358条件候选登记（非预注册）\n\n"
           f"- 截点2026357，目标2026358；六肖馬、龍、羊、狗、虎、兔；Top馬；二馬＋龍；三馬＋羊＋狗；展示馬、龍、羊、狗、虎；兔替补；展示21码／池25码。\n"
           f"- 未创建2026358方法预注册：本版换为**修订3**（并列档只按页面顺序取位、二三肖 Top 共因布局、D 位不进组合栏；记录于 2026357-strategy-correction.json），"
           f"属357结果公布后的事后修正，无样本外地位；走前向回放显示修订2自身基线与修订3页面顺序、与均匀基线三者无实质差别（{wlk['rule_mean_ownbase_tiebreak']:.4f} vs {wlk['rule_mean_page_tiebreak']:.4f} vs {wlk['uniform_null_mean']:.4f}）。"
           f"[候选](../observations/2026358-candidate.json) · [机器审计](../observations/2026358-analysis-audit.json) · [357复盘与358分析](../observations/2026357-settlement.md) · [修订3](../observations/2026357-strategy-correction.json)。\n"
           f"- 357及更早的候选、结算、冻结记录与SHA清单均未覆盖。\n\n")
    pr = pr.replace(head, blk + head.replace('（非预注册）', '（历史登记；已按357结算）'), 1)
    Path(p).write_text(pr, encoding='utf-8')
    print('pre-registration/README.md patched')

# ---------------------------------------------------------------- archive README
(OBS / 'archive' / '2026358-release' / 'README.md').write_text(f"""# 2026358 发布档案索引

每天固定追加：走势图加一行新结果、结算上一期候选、发布下一期探索性候选。本版不覆盖任何更早的候选、纠正记录、冻结记录或 SHA 清单。

## 2026357 结果与结算

- 来源：用户截图（`observations/archive/2026358-sources/2026357-result-user-screenshot.png`，仅号码-生肖，无期号与时间），第三方年度历史接口给出期号 2026357、2026-12-23 21:32:32，同源相符（非官方认证）。
- 结果：`02蛇 24羊 25馬 27龍 14蛇 44豬 + 45狗`；蛇出两次 → K=6；与 356 重复 狗、羊、蛇、馬、龍 5 个身份。
- 结算记录：[../../2026357-settlement.json](../../2026357-settlement.json) · [复盘、多期失利总结与358分析](../../2026357-settlement.md)
- 357 候选结算：Top馬 1/1 命中（25）；二肖虎＋羊 1/2（羊）；三肖虎＋狗＋兔 1/3（狗）——A=虎缺席共因杀死两栏；展示 **3/5** 身份、3/21 码（漏虎、兔）；池 4/6 身份、4/25 码；替补豬命中（44）；池外 蛇、龍 双中。

## 2026358 候选（修订3 首期）

- 展示：馬、龍、羊、狗、虎；替补 兔；Top 馬；A龍 B羊 C狗 D虎；二肖 馬＋龍；三肖 馬＋羊＋狗。
- **修订3**：并列档只按页面顺序取位；二三肖共因改为 Top（pair=Top+A、triple=Top+B+C）；D 位退出组合栏。记录：[../../2026357-strategy-correction.json](../../2026357-strategy-correction.json)
- [候选JSON](../../2026358-candidate.json) · [冻结记录（非预注册）](../../2026358-freeze-record.json) · [机器审计](../../2026358-analysis-audit.json) · [说明页](../../2026358-index.html) · [SHA-256](../../2026358.sha256)
- 生成脚本：[../../2026358-reanalysis.py](../../2026358-reanalysis.py) · [../../2026358-render.py](../../2026358-render.py) · [../../2026358-frontend-qc.js](../../2026358-frontend-qc.js)

## 发布前线上文件快照

- [live-files-at-357-close/](live-files-at-357-close/)：收到 357 结果前、提交 `c4040a2` 时线上四个文件的逐字节副本；校验清单 [live-files-at-357-close.sha256](live-files-at-357-close.sha256)。

## 数据文件

- [../../2026358-all7-draws.csv](../../2026358-all7-draws.csv)：2026 年 1088 期（含 357 追加行）。
- [../../macaujc2-history-2020130-2026357.csv](../../macaujc2-history-2020130-2026357.csv)：全量 2408 期（含 357 追加行）；2407 期及更早版本保留不覆盖。
""", encoding='utf-8')
print('archive README written')
