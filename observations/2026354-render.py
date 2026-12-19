#!/usr/bin/env python3
"""Render every page / index / README patch for the 2026354 release.

Idempotent: each textual patch is applied only if its anchor is present and the
target block is not already there. Reads the JSON records written by
2026354-reanalysis.py and never rewrites an earlier release file.
"""
import json, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
CHART = ROOT / 'zodiac_trend.html'
Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']


def rd(p):
    return Path(p).read_text(encoding='utf-8')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dumpj(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


cand = json.loads(rd(OBS / '2026354-candidate.json'))
audit = json.loads(rd(OBS / '2026354-analysis-audit.json'))
settle = json.loads(rd(OBS / '2026353-settlement-v2.json'))
sel = cand['selection']
st = audit['statistics']
s_v2 = settle['v2_settlement']
s_v1 = settle['v1_settlement_kept_separate']
nums = settle['numbers_ordered']
zods = settle['zodiacs_ordered']

# ---------------------------------------------------------------- chart page
html = rd(CHART)
if '"rows":[[2026096' in html and '[2026353,' not in html:
    old = '[2026352,"12/18",[31,2,23,12,44,17],[0,5,8,7,11,2],16,3]'
    new = old + ',[2026353,"12/19",[34,46,43,16,42,31],[9,9,0,3,1,0],21,10]'
    assert html.count(old) == 1
    html = html.replace(old, new)
    html = html.replace('新澳门 2026096–2026352 · 257期数据', '新澳门 2026096–2026353 · 258期数据')
    html = html.replace('人工方案展示 · 353条件候选 v2（依据352）·六肖含替补·无摇号',
                        '人工方案展示 · 354条件候选（依据353）·六肖含替补·无摇号')
    # manual decision map: append 2026353 key (drives the 2026354 target)
    anchor = '"2026352":{"U":[6,0,2,5,9,1],"top":6,"A":0,"B":2,"C":5,"D":9,"top_overlap_mode":"coverage"}};'
    assert html.count(anchor) == 1
    html = html.replace(anchor, anchor[:-2] + ',"2026353":{"U":[6,9,0,7,3,5],"top":6,"A":9,"B":0,"C":7,"D":3,"top_overlap_mode":"coverage"}};')
    # comment block for the new key
    ca = '// 2026352键：353修订v2（2026-12-19）'
    i = html.index(ca)
    j = html.index('\n', i)
    html = html[:j + 1] + ('// 2026353键：354条件候选（2026-12-19）；Top馬(五码)，A鷄，B鼠，C羊，D兔，蛇替补；展示为3旧2新，'
                           '依据见observations/2026354-analysis.md。352/353结果均由用户提供、非官方认证。\n') + html[j + 1:]
    # 353 row is user-provided too
    html = html.replace('const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351;',
                        'const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351;\n    // 2026353 was pasted by the user as text; its date comes from the issue sequence, so it is shown as unverified like 351.')
    html = html.replace("const rowDateOrScope = userProvidedManual ? '手工未核验' : r[1];",
                        "const rowDateOrScope = userProvidedManual ? '手工未核验' : r[1];\n    const rowDateShown = (r[0]===2026353) ? '手工未核验' : rowDateOrScope;")
    html = html.replace("${r[0]}<span>${rowDateOrScope}</span>", "${r[0]}<span>${rowDateShown}</span>")
    Path(CHART).write_text(html, encoding='utf-8')
    print('chart patched')

# ---------------------------------------------------------------- settlement markdown
md = f"""# 2026353开奖复盘（按用户消息转录，并核对第三方历史接口）

> 本页为结果后的单独结算记录，不覆盖或改写 353 的 v1/v2 候选、分析、审计、冻结记录与 SHA 清单。用户在 2026-12-19 以文字消息给出当期的 7 个号码与生肖；第三方年度历史接口（history.macaumarksix.com，本仓库 2403 期历史文件的同一来源线）列出的期号、顺序、生肖与开奖时间一致，**不构成官方或监管认证**，也不是两次独立确认。

## 结果

`34鷄、46鷄、43鼠、16兔、42牛、31鼠 + 21狗`（第三方接口开奖时间 2026-12-19 21:32:32；日期由期号顺序推定，用户消息本身未带日期）。

- 七码互不重复，**鷄与鼠各出 2 球**，去重生肖 **鷄、鼠、兔、牛、狗**（5 种，本期重 2 球）。
- 上一期 352 的去重身份为 鼠、蛇、猴、羊、豬、虎、兔（7 种）；352→353 只重复 **兔、鼠** 两个身份，**不是** 3 个。

## 逐项结算

当期对外展示的是 **v2**；v1 在赛前已被 v2 取代，此处只留档，**不可与 v2 混算**。

|栏目|v2（展示版本，结算对象）|v1（赛前已被取代，仅留档）|
|---|---|---|
|Top|馬 未开 → 0/1，0 球|狗 开出 → **1/1**，1 球（21）|
|二肖|鼠＋虎 → 命中鼠 → **1/2**，2 球|牛＋鼠 → 命中牛、鼠 → **2/2 完整**，3 球|
|三肖|鼠＋蛇＋鷄 → 命中鼠、鷄 → **2/3**，4 球|牛＋羊＋猴 → 命中牛 → 1/3，1 球|
|展示五肖|馬、鼠、虎、蛇、鷄 → **2/5** 身份|狗、牛、鼠、羊、猴 → **3/5** 身份|
|展示号码|命中 `31 34 43 46` → **4/21**（均匀期望 3.00）|命中 `21 31 42 43` → **4/20**（均匀期望 2.86）|
|六肖池|命中 鼠、鷄、牛 → **3/6** 身份；号码 `31 34 42 43 46` → **5/25**（期望 3.57）|命中 狗、牛、鼠、鷄 → **4/6** 身份；号码 `21 31 34 42 43 46` → **6/24**（期望 3.43）|
|替补|牛 开出 → 命中（42）|鷄 开出 → 命中（34、46）|

机器记录：`2026353-settlement-v2.json`（v2 与 v1 分别留档）。

## 失败原因（按 v2 归因）

1. **Top 押在五码肖 馬，当期 馬 缺席。** v2 的核心改动就是把五码肖 馬 提到 Top（单肖出现概率 55.4% 对四码 47.2%，全量历史缺席五码肖回归率 54.6%）。这个"概率更高"是真结构，但每期仍有约 45% 不开；本期正好落在不开的那一侧，Top 直接 0/1。
2. **旧肖一侧的连开排序落到 虎、蛇 上，两个都没开。** v2 按连开期数在 352 的 7 个身份里取 鼠(连5)、虎(连3)、蛇(连1)；实际复现的是 鼠 和 兔，而兔按同一规则排第 4。本数据集里连开≥3 对连开1 的回归率差只有 0.5–1.5 个百分点（z≈0.6），不显著——用一个不显著的信号来决定 2/5 的展示位，是当期最大的结构代价。
3. **五码肖的 gap 规则在样本内成立、当期失效。** 馬 在 352 已缺席 1 期，v2 用"刚缺席就回来"的理由选它；全量历史五码肖 gap 1 回归率 59.0%（576 次），是各档最高，但 576 次里仍有 41% 落空，本期即属此列。
4. **新肖一侧其实选对了，但 牛 被压到替补。** v2 的新肖一侧给出 馬、鷄、牛，鷄（2 球）与 牛（1 球）都开了；只是 牛 被放在替补位，展示五肖里拿不到它。换句话说，失分集中在 Top 与两个旧肖位，而不是"新肖方向"。
5. **"展示含 3 个旧身份"连续第二期与现实不符。** 352→353 实际重 2 个（兔、鼠），351→352 也是 2 个。这是名单结构约定，不是预测，本期再次以具体反例呈现。
6. **号码 4/21 高于均匀期望 3.00，不能读成"选号有效"。** 4 个命中里有 2 个来自 鷄 单肖的 2 球（34、46）；展示里 2 个身份命中带 4 个号码完全是重球放大的结果，与 21 码随机抽取的差别在抽样波动内。

## 必须记下的一点：v2 版本当期比 v1 差

v1（狗、牛、鼠、鷄、羊、猴；Top狗；20/24 码）如果继续展示，当期是 Top 狗 1/1、二肖 2/2 完整、展示 3/5 身份、池 4/6 身份 6/24 码；v2 是 Top 0/1、二肖 1/2、展示 2/5、池 3/6。**2026-12-19 应要求做的这次修订，在本期降低了命中。** 单期不能证明 v1 的规则更优（v1 当初漏掉五码肖同样是结构缺陷），但这次修订的代价必须如实记录，不能只讲改版理由。

## 这次复盘的可执行结论

- 五码肖 馬 的 +3 个百分点优势是概率，不是"必定开出"；放在 Top 就是单点风险，约 45% 概率整栏归零。354 的规则仍然把"缺席的五码肖"放在名单里并继续放在 Top——为的是不因单期结果临时改规则；这个集中风险在本页与 354 分析页都明确标出，读者可自行把 Top 当作高风险栏位看待。
- 连开期数、近 30 期出现率在这份历史上都没有显著预测力，只能作描述性排序；354 沿用它们只是为了保持同一套规则、便于日后检验，不是"依据"。
- 展示"3 旧 2 新"继续只作名单结构；连续两期实际都是重 2 个身份，说明这个结构不承诺任何重复数。
- 球数命中与身份命中继续分开报告；本期 鷄、鼠 各 2 球，身份 2 个却带出 4 个号码。

## 来源与边界

用户文字消息（无截图）：`34 46 43 16 42 31 21 鸡鸡鼠兔牛鼠狗`，7 组号码-生肖全部符合站内 2026 码表；第三方年度历史接口给出相同的期号、顺序、生肖与时间。该接口与仓库的 2403 期历史文件同源，**不构成独立复核或官方认证**；核对只用于结算，未用于选号。记录见 `2026354-source-353.json`、`2026354-source-crosscheck.json`、`2026354-user-input-audit.csv`。
"""
(OBS / '2026353-settlement-v2.md').write_text(md, encoding='utf-8')
print('settlement md written')

# ---------------------------------------------------------------- 354 analysis report (markdown)
five = st['five_code_sign_appear_rate_by_gap_short']
gp = st['absent_appear_rate_by_gap_four_code_short']
strk = st['repeat_rate_by_streak_four_code_short']
r = st['identity_class_rates_short']
lr = st['identity_class_rates_long']
k5s, k5l = st['after_previous_K5_short'], st['after_previous_K5_long']
mb, mlb = st['multi_ball_vs_single_ball_short'], st['multi_ball_vs_single_ball_long']
exp = audit['expected_identities_hit_2026354']
base = audit['exact_uniform_structural_baseline']['for_2026354_layout']
bt = audit['rule_backtest_in_sample']

rows_st = '\n'.join(
    f"| {z} | {'旧' if zn['in_2026353'] else '新'} | {zn['code_count_2026']} | {zn['ball_count_2026353'] or '—'} | "
    f"{zn['streak'] or '—'} | {zn['gap'] or '—'} | {100*zn['rate30']:.1f}% | {100*zn['rate50']:.1f}% | {100*zn['rate100']:.1f}% | {100*zn['rate250']:.1f}% |"
    for z, zn in sorted(st['state_after_2026353'].items(), key=lambda kv: (not kv[1]['in_2026353'], -kv[1]['streak'], kv[0])))

md2 = f"""# 2026354 条件候选（依据 2026353 结果）

> 人工探索候选，**非官方、非预注册、不保证命中**。目标期 2026354，数据截点 2026353。
> 2026353 结果来自用户文字消息（`34 46 43 16 42 31 21 / 鸡鸡鼠兔牛鼠狗`），第三方年度历史接口与之相符；两者同源，**不是官方认证**。

## 一、354 名单

| 项目 | 内容 |
|---|---|
| 六肖池 | **馬 · 鷄 · 鼠 · 羊 · 兔 · 蛇** |
| Top | **馬**（五码肖，353 缺席、gap 2）|
| A / B / C / D | 鷄 / 鼠 / 羊 / 兔（按近 30 期出场率排序）|
| 二肖 | 鷄 ＋ 鼠 |
| 三肖 | 鷄 ＋ 羊 ＋ 兔（含二肖，A=鷄 为共因位）|
| 展示五肖 | 馬 · 鷄 · 鼠 · 羊 · 兔 |
| 未展示替补 | 蛇 |

- 展示 21 码：`{' '.join(f'{n:02d}' for n in sel['display_codes_sorted'])}`
- 六肖池 25 码：`{' '.join(f'{n:02d}' for n in sel['universe_codes_sorted'])}`
- 结构：展示五肖 = 353 的 3 个身份（鷄、鼠、兔）+ 五码肖 馬（353 缺席）+ 新肖 羊；池内替补 蛇。**3 旧 2 新是名单结构约定，不是预测下期真会重复 3 个身份**（352→353 实际重 2 个，351→352 也是 2 个）。
- 二肖是 三肖 的子集：鷄 缺席则二肖与三肖同时不完整；鼠 缺席只影响二肖。

## 二、规则（与 353 v2 同一套，只换数据）

1. **旧肖一侧**：在 353 出现的 5 个身份里，按"连开期数 → 近 30 期出场率 → 近 50 期出场率"取前 3 个 → 鼠(连6)、兔(连2)、鷄(连1)。
2. **新肖一侧**：五码肖 馬 缺席，按结构优先原则必取；其余取"刚缺席（gap 1）且近 30 期出场率最高"的四码肖 → 羊，其次 蛇（替补）。
3. **角色**：Top 取五码肖 馬；A–D 按近 30 期出场率排序得 鷄、鼠、羊、兔；二肖取 A+B，三肖取 A+C+D。

规则在 2026-12-19 看到 353 结果之后写下，**没有样本外地位**。

## 三、这份数据里各条依据的强度（1084 行 / 2404 行口径）

| 依据 | 短表(1084行，同年对) | 长表(2404行，同年对) | 结论 |
|---|---|---|---|
| 上期出现·四码 次期再现 | {100*r['present_4']['rate']:.1f}%（{r['present_4']['trials']} 次） | {100*lr['present_4']['rate']:.1f}%（{lr['present_4']['trials']} 次） | 与均匀 47.2% 差 +1~+2pp |
| 上期缺席·四码 次期出现 | {100*r['absent_4']['rate']:.1f}% | {100*lr['absent_4']['rate']:.1f}% | 差 z≈{st['present_vs_absent_four_code_short']['z']:.1f}(短) / {st['present_vs_absent_four_code_long']['z']:.1f}(长) |
| 五码肖缺席时出现 | {100*r['absent_5']['rate']:.1f}%（{r['absent_5']['trials']} 次） | {100*lr['absent_5']['rate']:.1f}%（{lr['absent_5']['trials']} 次） | 均匀 55.4%，**不是优势** |
| 五码肖 gap 1 | {100*five['gap1']['rate']:.1f}%（{five['gap1']['trials']}） | — | 各档最高，但仍有 ~41% 落空 |
| 五码肖 gap 2 | {100*five['gap2']['rate']:.1f}%（{five['gap2']['trials']}） | — | 354 的 馬 属于此档，样本仅 {five['gap2']['trials']} 次 |
| 四码缺席 gap 1 | {100*gp['1']['rate']:.1f}%（{gp['1']['trials']}） | — | 羊、蛇、虎 均为 gap 1 |
| 连开 1 / 2 / 3 / ≥4 | {' / '.join(f"{100*strk[k]['rate']:.1f}%" for k in ('1','2','3','4'))} | — | 单调整体无显著趋势（z≈0.6） |
| 上期出 2+ 球 vs 1 球（身份再现） | {100*mb['multi_ball_identities']['rate']:.1f}% vs {100*mb['single_ball_identities']['rate']:.1f}%（z={mb['z']:.2f}） | {100*mlb['multi_ball_identities']['rate']:.1f}% vs {100*mlb['single_ball_identities']['rate']:.1f}%（z={mlb['z']:.2f}） | 反向且弱；不是可靠信号 |
| 上期 K=5 后重肖均值 | {k5s['overlap_mean']:.2f}（n={k5s['n']}，P≥3 {100*k5s['P_ge3']:.0f}%）| {k5l['overlap_mean']:.2f}（n={k5l['n']}，P≥3 {100*k5l['P_ge3']:.0f}%）| 353 是 K=5 |

**期望命中身份数**：展示五肖 {exp['display_empirical']:.2f}（本数据集）/ {exp['display_uniform']:.2f}（均匀）；六肖池 {exp['pool_empirical']:.2f} / {exp['pool_uniform']:.2f}；随便选 6 个四码肖 {exp['random_six_uniform']:.2f}（均匀）/ {exp['random_six_empirical']:.2f}（本数据集）。
**样本内回放**：同一规则在 {bt['transitions']} 个相邻期对上平均命中 {bt['mean_identities_hit']:.3f} 个身份——这是样本内数字，不是样本外证据。

## 四、354 的结构风险（均匀 7/49，精确组合）

三栏（Top / 二肖 / 三肖）平均完整栏位数 **{base['expected_complete_columns']:.4f}**，与 353 v2 布局完全相同（两者都是 3 旧 2 新、5 展示 + 1 替补、21/25 码）：
- Top 完成概率 = {100*base['individual_column_completion']['top']['probability']:.1f}%（五码肖）
- 二肖完成概率 = {100*base['individual_column_completion']['pair']['probability']:.2f}%
- 三肖完成概率 = {100*base['individual_column_completion']['triple']['probability']:.2f}%

**Top 押 馬 是最大的单点风险**：五码肖每期约 45% 不开，一旦不开 Top 栏直接归零，且 354 的 Top 与 353 是同一个肖——这是对规则的坚持，不是判断 馬 "该开了"。

## 五、353 之后 12 肖状态

| 肖 | 与353关系 | 码数 | 353球数 | 连开 | 缺席 | 近30 | 近50 | 近100 | 近250 |
|---|---|---|---|---|---|---|---|---|---|
{rows_st}

## 六、边界

- 本候选是**探索性人工方案**，不是概率承诺、不是模型验证、不是预注册；不构成任何投注建议。
- 规则在 353 结果公布后确定，没有样本外地位；单期命中与否都不能验证或否定规则。
- 353 结果由用户文字消息提供，第三方接口同源比对，**非官方认证**；若录入有误，本文所有统计都要重算。
- 2026 年码表：鼠 7/19/31/43、牛 6/18/30/42、虎 5/17/29/41、兔 4/16/28/40、龍 3/15/27/39、蛇 2/14/26/38、馬 1/13/25/37/49、羊 12/24/36/48、猴 11/23/35/47、鷄 10/22/34/46、狗 9/21/33/45、豬 8/20/32/44。
- 相关文件：`2026354-candidate.json`、`2026354-freeze-record.json`、`2026354-analysis-audit.json`、`2026353-settlement-v2.md/json`、`2026354-source-353.json`、`2026354-source-crosscheck.json`、`2026354-user-input-audit.csv`。
"""
(OBS / '2026354-analysis.md').write_text(md2, encoding='utf-8')
print('analysis md written')

# ---------------------------------------------------------------- 354 index html
def codes(lst):
    return ' '.join(f'{n:02d}' for n in lst)


CSS = ('<style>:root{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#202735;'
       'background:#f4f6f9}*{box-sizing:border-box}body{max-width:1000px;margin:0 auto;padding:24px 16px 48px}'
       'header{background:linear-gradient(135deg,#16283f,#8a3b12);color:white;padding:24px;border-radius:14px}'
       'h1{font-size:clamp(24px,4vw,36px);margin:5px 0 8px}h2{font-size:20px;margin:0 0 12px}h3{font-size:16px;margin:18px 0 8px}'
       'p{line-height:1.65;margin:8px 0}.sub{color:#f3dfd0}.card{background:#fff;border:1px solid #dfe5ee;border-radius:12px;'
       'padding:18px;margin:14px 0;box-shadow:0 2px 8px #273a5b0a}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));'
       'gap:9px}.item{border:1px solid #e1e6ee;border-radius:9px;padding:11px;background:#fbfcfe}.item b{display:block;'
       'font-size:12px;color:#5a6575}.item strong{font-size:18px}.codes{font:600 14px/1.9 ui-monospace,monospace;padding:11px;'
       'background:#f5f7fa;border-radius:9px;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;font-size:13px}'
       'th,td{text-align:left;padding:7px 6px;border-bottom:1px solid #e1e6ee;vertical-align:top}th{background:#f5f7fa}'
       '.links{display:flex;flex-wrap:wrap;gap:8px 16px}a{color:#1457a6;text-decoration:none}a:hover{text-decoration:underline}'
       '.back{color:white;display:inline-block;margin-top:11px;font-weight:600}.muted{font-size:13px;color:#657184}'
       '.warn{border-left:4px solid #d39b16;padding-left:11px}.bad{border-left:4px solid #c0392b;padding-left:11px}'
       '@media(max-width:620px){body{padding:10px}.card{padding:14px;overflow-x:auto}header{padding:20px 16px}table{min-width:720px}}</style>')

html2 = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="按用户提供的2026353文字消息复盘，并为2026354给出探索性人工候选。">
<title>2026354候选 · 353复盘</title>{CSS}</head><body>
<header><p>公开观察 · 人工探索候选 · 不保证命中</p><h1>2026354候选与353开奖复盘</h1>
<p class="sub">2026353 结果由用户文字消息提供（<code>34 46 43 16 42 31 21 / 鸡鸡鼠兔牛鼠狗</code>），第三方年度历史接口给出相同期号、顺序、生肖与时间；该接口与仓库历史文件同源，非官方认证。候选仅作观察，不是可信赛前时间戳。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>
<section class="card"><h2>2026354 候选</h2><div class="grid">
<div class="item"><b>六肖池</b><strong>馬 · 鷄 · 鼠 · 羊 · 兔 · 蛇</strong></div>
<div class="item"><b>Top（五码肖）</b><strong>馬</strong></div>
<div class="item"><b>A / B</b><strong>鷄 / 鼠</strong></div>
<div class="item"><b>C / D</b><strong>羊 / 兔</strong></div>
<div class="item"><b>二肖</b><strong>鷄 ＋ 鼠</strong></div>
<div class="item"><b>三肖</b><strong>鷄 ＋ 羊 ＋ 兔</strong></div>
<div class="item"><b>展示五肖</b><strong>馬 · 鷄 · 鼠 · 羊 · 兔</strong></div>
<div class="item"><b>未展示替补</b><strong>蛇</strong></div></div>
<h3>展示 21 码</h3><div class="codes">{codes(sel['display_codes_sorted'])}</div>
<h3>六肖池 25 码</h3><div class="codes">{codes(sel['universe_codes_sorted'])}</div>
<p><strong>结构：</strong>展示五肖 = 353 的 3 个身份（鷄、鼠、兔）+ 五码肖 馬（353 缺席，gap 2）+ 新肖 羊；池内替补 蛇。3 旧 2 新是名单结构约定，<strong>不是</strong>预测下期会重复 3 个身份——352→353 实际只重 2 个（兔、鼠），351→352 也是 2 个。</p>
<p class="warn"><strong>Top 单点风险：</strong>Top 仍是五码肖 馬，与 353 相同。五码肖单期出现概率约 55%，每期约 45% 不开；一旦不开，Top 栏直接归零。这是对同一套规则的坚持，不是判断 馬“该开了”。</p>
<p class="muted">规则与 353 v2 相同，只换数据：旧肖按“连开期数 → 近30期 → 近50期”取 鼠、兔、鷄；新肖必含缺席的五码肖 馬，再取刚缺席（gap 1）且近30期最高的 羊，替补 蛇；A–D 按近30期出场率排 鷄、鼠、羊、兔；二肖=鷄＋鼠，三肖=鷄＋羊＋兔。规则在 353 结果之后写下，无样本外地位。</p>
</section>
<section class="card"><h2>353 结果与结算</h2>
<p><strong>结果：</strong>34鷄、46鷄、43鼠、16兔、42牛、31鼠 + 21狗。七码互不重复，鷄、鼠各出 2 球；去重 5 个身份（鷄、鼠、兔、牛、狗）。352→353 只重复 <strong>兔、鼠</strong> 2 个身份。</p>
<p><strong>已发布 v2（当期展示版本）：</strong>Top 馬 0/1，0 球；二肖 鼠＋虎 命中鼠（1/2，2 球）；三肖 鼠＋蛇＋鷄 命中鼠、鷄（2/3，4 球）；展示五肖 2/5 身份、21 码命中 <code>31 34 43 46</code> 4 个；六肖池 3/6 身份、25 码命中 5 个；替补 牛 命中（42）。</p>
<p class="bad"><strong>v1 留档（赛季前已被 v2 取代，不可与 v2 混算）：</strong>Top 狗 1/1；二肖 牛＋鼠 2/2 完整；三肖 牛＋羊＋猴 1/3；展示 3/5 身份、20 码 4 个；池 4/6 身份、24 码 6 个；替补 鷄 命中。<strong>本次应要求做的 v2 修订，在当期降低了命中</strong>，必须如实记录。</p>
<p class="muted">单期低于或高于均匀期望（21 码 3.00、25 码 3.57）都不能证明规则有效或无效。</p>
</section>
<section class="card"><h2>失败原因</h2><ol>
<li><strong>Top 押五码肖 馬，当期 馬 缺席</strong>，Top 直接 0/1（约 45% 概率会发生）。</li>
<li><strong>旧肖按连开排序挑出 虎、蛇，两个都没开</strong>；实际复现的 兔 按同一规则排第 4。连开≥3 对连开1 的回归率差仅 0.5–1.5pp（z≈0.6），不显著，却被用来决定 2/5 展示位。</li>
<li><strong>五码肖 gap 规则样本内成立、当期失效</strong>：gap 1 回归率 59%（576 次）为各档最高，但仍有 41% 落空。</li>
<li><strong>新肖方向其实是对的</strong>：鷄、牛 都开出，但 牛 被压在替补位，展示里拿不到。</li>
<li><strong>“展示含 3 个旧身份”连续第二期与现实不符</strong>（351→352 重 2，352→353 重 2）。</li>
<li><strong>号码 4/21 高于期望 3.00 不算“选号有效”</strong>：4 个命中里 2 个来自 鷄 的 2 球，是重球放大的结果。</li>
</ol>
<div class="links"><a href="2026353-settlement-v2.md">353 完整复盘</a><a href="2026353-settlement-v2.json">353 机器结算</a><a href="2026354-analysis.md">354 完整分析</a></div>
</section>
<section class="card"><h2>依据强度（1084 行 / 2404 行历史）</h2>
<table><thead><tr><th>依据</th><th>短表（1084行·同年对）</th><th>长表（2404行·同年对）</th></tr></thead><tbody>
<tr><td>上期出现·四码 → 次期再现</td><td>48.0%</td><td>47.6%</td></tr>
<tr><td>上期缺席·四码 → 次期出现</td><td>44.8%（z≈3.5）</td><td>45.5%（z≈3.3）</td></tr>
<tr><td>五码肖缺席 → 出现</td><td>55.3%（均匀 55.4%）</td><td>54.6%</td></tr>
<tr><td>五码肖 gap 1 / gap 2</td><td>58.1%（272 次） / 64.0%（114 次）</td><td>—</td></tr>
<tr><td>四码缺席 gap 1</td><td>45.9%（2865 次）</td><td>—</td></tr>
<tr><td>连开 1 / 2 / 3 / ≥4</td><td>47.3% / 49.2% / 47.6% / 49.4%</td><td>—</td></tr>
<tr><td>上期 2+ 球 vs 1 球（身份再现）</td><td>47.4% vs 48.1%（反向）</td><td>45.8% vs 48.0%（反向）</td></tr>
<tr><td>上期 K=5 后重肖均值</td><td>2.42（n=385）</td><td>2.40（n=803）</td></tr>
</tbody></table>
<p class="muted">期望命中身份数：展示五肖 {exp['display_empirical']:.2f}（本数据集）/ {exp['display_uniform']:.2f}（均匀）；六肖池 {exp['pool_empirical']:.2f} / {exp['pool_uniform']:.2f}；随机 6 个四码肖 {exp['random_six_uniform']:.2f}（均匀）。差约 0.03–0.06，几乎全部来自“把五码肖放进名单”，不是挑肖规则的功劳。均匀结构下三栏平均完整 {base['expected_complete_columns']:.4f} 栏，与 353 v2 布局相同。样本内回放均值 {bt['mean_identities_hit']:.3f}（{bt['transitions']} 个期对，非样本外证据）。</p>
</section>
<section class="card"><h2>边界与来源</h2>
<p>353 结果由用户文字消息提供，第三方年度历史接口（history.macaumarksix.com，与仓库 2403 期历史文件同源）在期号、顺序、生肖与时间上一致；这不是两次独立确认，也不是官方或监管认证。本文所有排名、规则与“期望命中”都是事后探索，不是预注册模型，也不构成投注建议。</p>
<div class="links"><a href="2026354-candidate.json">354候选JSON</a><a href="2026354-freeze-record.json">354冻结记录（非预注册）</a><a href="2026354-analysis-audit.json">354机器审计</a><a href="2026354-source-353.json">353来源记录</a><a href="2026354-source-crosscheck.json">353第三方核对</a><a href="2026354-user-input-audit.csv">录入审计CSV</a><a href="2026353-settlement-v2.md">353复盘</a><a href="2026353-candidate-v2.json">353 v2候选（保留）</a><a href="2026353-candidate.json">353 v1候选（保留）</a><a href="2026354.sha256">本版SHA-256</a></div>
</section></body></html>
"""
(OBS / '2026354-index.html').write_text(html2, encoding='utf-8')
print('354 index written')

# ---------------------------------------------------------------- observations/index.html + READMEs
p = OBS / 'index.html'
ix = rd(p)
if '2026354候选' not in ix:
    # header paragraph
    old_p = ix[ix.index('<p>走势图已更新至'):ix.index('</p>', ix.index('<p>走势图已更新至')) + 4]
    new_p = ('<p>走势图已更新至2026353；该期号码与生肖转录自用户2026-12-19的文字消息，第三方年度历史接口（与仓库历史文件同源）在期号、顺序、生肖与时间上一致，'
             '但这不是官方或监管认证。2026354现展示为2026-12-19的条件候选（探索性、事后、非预注册）；352、353的已发布候选与353的v1/v2版本分别留存，未回写。</p>')
    ix = ix.replace(old_p, new_p)
    card = """<section class="card">
<h2>2026354条件候选（探索性人工方案；非官方）</h2>
<p><strong>当前候选：</strong>六肖池馬、鷄、鼠、羊、兔、蛇；Top馬（五码肖）；A鷄、B鼠、C羊、D兔；二肖鷄＋鼠；三肖鷄＋羊＋兔；展示馬、鷄、鼠、羊、兔；蛇替补。展示五肖中鷄、鼠、兔是353的3个身份；3旧2新是名单结构约定，不是对下一期实际重复数的保证。</p>
<p><strong>展示21码：</strong><code>01 04 07 10 12 13 16 19 22 24 25 28 31 34 36 37 40 43 46 48 49</code><br><strong>六肖池25码：</strong><code>01 02 04 07 10 12 13 14 16 19 22 24 25 26 28 31 34 36 37 40 43 46 48 49</code></p>
<p class="muted">规则与353 v2相同，只换数据。期望命中身份数展示约2.44、池约2.89，与均匀基线差约0.03–0.06，几乎全部来自“把五码肖放进名单”，不构成预测优势。Top仍是五码肖馬（与353相同），约45%概率不开、一旦不开该栏归零。规则在353结果后写下，无样本外地位。</p>
<ul><li><a href="2026354-index.html">354说明页</a> · <a href="2026354-analysis.md">完整分析</a> · <a href="2026354-candidate.json">候选JSON</a> · <a href="2026354-analysis-audit.json">机器审计</a> · <a href="2026354-freeze-record.json">冻结记录（非预注册）</a> · <a href="2026354.sha256">SHA-256</a></li></ul>
</section>
<section class="card">
<h2>2026353结果复盘（按已发布v2结算；v1另存留档）</h2>
<p>用户文字消息：34鷄、46鷄、43鼠、16兔、42牛、31鼠 + 21狗。鷄、鼠各2球，去重5个身份（鷄、鼠、兔、牛、狗）；352→353只重复兔、鼠2个身份。已发布v2：Top馬0/1；二肖鼠＋虎1/2；三肖鼠＋蛇＋鷄2/3；展示五肖2/5身份、21码命中4个；六肖池3/6身份、25码命中5个；替补牛命中。v1若继续展示当期为Top狗1/1、二肖2/2完整、展示3/5、池4/6——本次修订在当期降低了命中，已如实记录。</p>
<p class="muted">本卡只结算2026353；352/353未创建方法预注册，其候选、分析、审计、冻结记录与SHA均未被改写。单期结果不能证明规则有效或无效。</p>
<ul><li><a href="2026353-settlement-v2.md">353完整复盘</a> · <a href="2026353-settlement-v2.json">机器结算</a> · <a href="2026353-candidate-v2.json">353 v2候选（保留）</a> · <a href="2026353-candidate.json">353 v1候选（保留）</a> · <a href="2026354-source-353.json">353来源记录</a></li></ul>
</section>
"""
    anchor = '<main>\n'
    assert anchor in ix
    ix = ix.replace(anchor, anchor + card, 1)
    Path(p).write_text(ix, encoding='utf-8')
    print('observations/index.html patched')

p = OBS / 'README.md'
o = rd(p)
if '2026354条件候选' not in o:
    block = """## 2026354条件候选（当前展示；探索性、非预注册）

- 六肖池馬、鷄、鼠、羊、兔、蛇；Top馬（五码肖）；A=鷄、B=鼠、C=羊、D=兔；二肖鷄＋鼠；三肖鷄＋羊＋兔；展示馬、鷄、鼠、羊、兔；蛇替补。展示21码／池25码。
- 规则与353 v2相同，只换数据：旧肖按连开取鼠、兔、鷄；新肖必含缺席的五码肖馬，再取gap 1且近30期最高的羊，替补蛇。期望命中身份数展示2.44／池2.89，与均匀基线差约0.03–0.06，几乎全部来自五码肖。
- [说明页](2026354-index.html) · [完整分析](2026354-analysis.md) · [候选JSON](2026354-candidate.json) · [机器审计](2026354-analysis-audit.json) · [冻结记录（非预注册）](2026354-freeze-record.json) · [SHA](2026354.sha256)。

## 353结算（v2为结算对象；v1留档，不混算）

34鷄、46鷄、43鼠、16兔、42牛、31鼠 + 21狗（用户文字消息；第三方年度接口同源，非官方认证）。v2：Top馬0/1，二鼠＋虎1/2，三鼠＋蛇＋鷄2/3，展示2/5身份、21码4个，池3/6身份、25码5个，替补牛命中。v1当期：Top狗1/1，二牛＋鼠2/2完整，展示3/5，池4/6——本次v2修订在当期降低命中，已如实记录。352→353只重兔、鼠2个身份。

- [353完整复盘](2026353-settlement-v2.md) · [机器结算](2026353-settlement-v2.json) · [353来源记录](2026354-source-353.json) · [第三方核对](2026354-source-crosscheck.json) · [录入审计](2026354-user-input-audit.csv)。

"""
    if '## 2026353候选修订 v2（当前展示）' in o:
        o = o.replace('## 2026353候选修订 v2（当前展示）', block + '## 2026353候选修订 v2（历史候选；已于353结算）', 1)
    else:
        o = o.replace('# 观察、结算与复盘档案\n', '# 观察、结算与复盘档案\n\n' + block, 1)
    Path(p).write_text(o, encoding='utf-8')
    print('observations/README.md patched')


