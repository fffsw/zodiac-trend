#!/usr/bin/env python3
"""Render the 2026357 release: chart patch, 356 settlement md, 357 statement page,
index / README updates.  Idempotent: every patch is applied only when its anchor
is present and the target block is not already there.  Never rewrites an earlier
release file.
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


cand = json.loads(rd(OBS / '2026357-candidate.json'))
audit = json.loads(rd(OBS / '2026357-analysis-audit.json'))
settle = json.loads(rd(OBS / '2026356-settlement.json'))
sel = cand['selection']
s = settle['settlement']
tr = audit['track_record_published_lists']
stt = audit['state_after_2026356']
ct = audit['class_table_era_corrected']
fivep = audit['five_code_pooled']
wlk = audit['walk_forward']
rng = audit['ranking_at_2026357']
lay = audit['layout_baselines']
exc = audit['expected_identities_hit_2026357']

# ---------------------------------------------------------------- chart patch
html = rd(CHART)
if '[2026356,' not in html:
    old = '[2026355,"12/21",[5,12,21,20,42,1],[2,7,10,11,1,6],6,1]'
    new = old + ',[2026356,"12/22",[39,24,37,26,41,33],[4,7,6,5,2,10],40,3]'
    assert html.count(old) == 1
    html = html.replace(old, new)
    assert html.count('新澳门 2026096–2026355 · 260期数据') == 1
    html = html.replace('新澳门 2026096–2026355 · 260期数据', '新澳门 2026096–2026356 · 261期数据')
    assert html.count('人工方案展示 · 356条件候选（依据355）·六肖含替补·无摇号') == 1
    html = html.replace('人工方案展示 · 356条件候选（依据355）·六肖含替补·无摇号',
                        '人工方案展示 · 357条件候选（依据356）·六肖含替补·无摇号')
    anchor = '"2026355":{"U":[6,2,7,10,8,11],"top":6,"A":2,"B":7,"C":10,"D":8,"top_overlap_mode":"coverage"}};'
    assert html.count(anchor) == 1
    new_key = '"2026356":{"U":[6,2,7,10,3,11],"top":6,"A":2,"B":7,"C":10,"D":3,"top_overlap_mode":"coverage"'
    html = html.replace(anchor, anchor[:-2] + ',' + new_key + '}};')
    ca_prefix = '// 2026355键：356条件候选'
    assert html.count(ca_prefix) == 1
    i = html.index(ca_prefix)
    j = html.index('\n', i)
    html = html[:j + 1] + (
        '// 2026356键：357条件候选（2026-12-23），沿用修订2的档位规则（码表按春节纪元识别、状态类按期聚类）。'
        'Top馬，A虎，B羊，C狗，D兔，豬替补；二肖虎＋羊，三肖虎＋狗＋兔；依据见observations/2026356-settlement.md'
        '（356复盘与357分析同文）。356结果由用户截图提供、第三方年度接口同源相符，非官方认证。\n') + html[j + 1:]
    old_u = "const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351 || r[0]===2026353 || r[0]===2026354 || r[0]===2026355;"
    assert html.count(old_u) == 1
    html = html.replace(old_u, "const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351 || r[0]===2026353 || r[0]===2026354 || r[0]===2026355 || r[0]===2026356;")
    old_d = "const rowDateShown = (r[0]===2026353 || r[0]===2026354 || r[0]===2026355) ? '手工未核验' : rowDateOrScope;"
    assert html.count(old_d) == 1
    html = html.replace(old_d, "const rowDateShown = (r[0]===2026353 || r[0]===2026354 || r[0]===2026355 || r[0]===2026356) ? '手工未核验' : rowDateOrScope;")
    Path(CHART).write_text(html, encoding='utf-8')
    print('chart patched')
else:
    print('chart already has 2026356 row')

rows_cls = '\n'.join(
    f"| {c} | {100*ct[c]['rate']:.2f}% | {ct[c]['hits']}/{ct[c]['trials']} | {100*ct[c]['structural_uniform']:.2f}% | "
    f"{ct[c]['excess_pp']:+.2f}pp | {ct[c]['clustered_t_vs_structural']:+.2f} |" for c in ct)
rows_tier = '\n'.join(
    f"| {r['zodiac']} | {r['tier_name']} | {r['class']} | {100*ct[r['class']]['rate']:.2f}% | "
    f"{100*r['own_4code_base_rate']:.2f}% | {stt[r['zodiac']]['balls_in_2026356']} 球 | "
    f"{'出现' if stt[r['zodiac']]['in_2026356'] else '缺席'} | {stt[r['zodiac']]['streak'] or '—'} | "
    f"{stt[r['zodiac']]['gap'] or '—'} |" for r in rng)
rows_lay = '\n'.join(
    f"| {l['label']} | {l['P_top']:.4f} | {l['P_pair']:.4f} | {l['P_triple']:.4f} | "
    f"{l['expected_complete_columns']:.4f} | {l['P_any_column']:.4f} | {l['P_all_three']:.4f} |" for l in lay)
rows_blk = '\n'.join(
    f"| {b['from']}–{b['to']} | {b['n']} | {b['published_display_hits_mean']:.2f} | {b['uniform_null_mean']:.2f} | "
    f"{b['published_minus_null']:+.2f} | {b['top_hits']}/{b['n']} | {b['pair_full']}/{b['n']} | "
    f"{b['triple_full']}/{b['n']} | {b['triple_zero']}/{b['n']} |" for b in tr['blocks'])
rows_pp = '\n'.join(
    f"| {r['target']} | {r['display']} | {r['hits']}/5 | {r['null']:.2f} | {r['K']} | "
    f"{'✔' if r['top_hit'] else '✘'} | {r['pair_hits']}/2 | {r['triple_hits']}/3 |" for r in tr['per_period'])
pa = tr['paired_diff_vs_null_all']
p8 = tr['paired_diff_vs_null_last8']

md = f"""# 2026356开奖复盘（用户截图转录，第三方年度历史接口相符）

> 结果后的单独结算记录，不改写 356 的候选、冻结记录与 SHA 清单。
> 2026356 结果来自用户 2026-12-23 的截图（仅 7 组号码-生肖，图上没有期号与开奖时间）；第三方年度历史接口（history.macaumarksix.com，与仓库历史文件同源）给出期号 2026356、时间 2026-12-22 21:32:32、号码与生肖完全相同。**两者同源，不是官方或监管认证。**

## 结果

`39龍、24羊、37馬、26蛇、41虎、33狗 + 40兔`。

- 7 个号码互不相同，7 个身份也互不相同，**K=7**（没有重复球）：龍、羊、馬、蛇、虎、狗、兔。
- 与 355 的 6 个身份（牛、狗、羊、虎、豬、馬）重复 **羊、馬、虎、狗** 4 个；新面孔 龍、蛇、兔；牛、豬、猴 掉出。

## 逐项结算（对象：2026356 已发布候选）

| 栏目 | 当期候选 | 结果 |
|---|---|---|
| Top | 馬（五码肖） | **命中**（37），1 球 → 1/1 |
| 二肖 | 虎 ＋ 羊 | **2/2 全中**（41 虎、24 羊），2 球 |
| 三肖 | 虎 ＋ 狗 ＋ 猴 | 中 虎、狗 → 2/3，2 球 |
| 展示五肖 | 馬、虎、羊、狗、猴 | **4/5 身份**（馬、虎、羊、狗），只漏 猴 |
| 展示号码 | 21 码 | 命中 `{ ' '.join(f'{n:02d}' for n in s['display_number_hits']) }` = **{s['display_number_hit_count']}/21**（均匀期望 3.00）|
| 六肖池 | 6 肖 / 25 码 | 4/6 身份（漏 猴、豬）；号码同样 4 个 = **4/25**（均匀期望 3.57）|
| 替补 | 豬 | 未中 |

- 号码栏命中的 4 个球恰好是 4 个命中身份各出 1 球；池外被开出的是 **龍、蛇、兔**（都不在六肖池里）。
- 机器记录：`2026356-settlement.json`。

## 这一期为什么算“没中”（拆开看）

1. **命中数其实偏上，不是命中数的问题。** 展示 5 个身份中 4 个，K=7 的均匀期望是 5×7/12 = 2.92；21 码中 4 个，均匀期望 3.00。二肖栏是 42 期里第 12 次完整（28.6%，均匀 20.52%）；Top 连中三期。身份与号码两栏都在均匀基线之上——“没中”指的是**没有 5/5、三肖没有全中、替补没开**，不是表现低于随机。
2. **唯一的展示漏项是 猴，它正是并列档的破并列取位。** 猴 当时属 T3 并列档（缺席 1 期），靠自身四码长期基线以 47.69% 对 47.57% 的 **0.12pp** 微弱优势压过 豬 拿到展示位。并列档规则明文**不排序、无预测力**：这期并列档里 猴、豬 都没开，排第三的 蛇 开了，而更低两档的 兔（40 特码）与 龍（39）反而都开了——低档回补、高档落空同时发生，正是“档内档间都在噪声里”的样子。**这一期没有证伪修订2，也没有让被删掉的旧说法（近30期频率、按生肖独立的 z 值）重新可用。**
3. **Top 三连中仍不应加码。** 馬 是五码肖，每期存在概率 55.39%（结构），三连中约是 0.17 概率的事件；42 期 Top 命中 {100*tr['top_hit_rate']:.0f}%，与结构概率同量级。
4. **这期没有“重复球加成”。** K=7 七个身份各出一次，号码栏与身份栏一一对应；上一期那种同一身份出两球多赚号码的情形（K=6，历史占 {100*audit['K_and_repeat_history']['K6_share_long']:.1f}%）这次不存在。

---

# 2026357 条件候选

> 探索性人工方案，**非官方、非预注册、不保证命中**。目标期 2026357，数据截点 2026356（短表 1087 行 / 长历史 2407 行，同纪元相邻期对 2400 个）。

## 一、357 名单

| 项目 | 内容 |
|---|---|
| 六肖池 | **馬 · 虎 · 羊 · 狗 · 兔 · 豬** |
| Top | **馬**（2026码表五码肖，5 个码：1/13/25/37/49，均匀存在概率 55.39%）|
| A / B / C / D | 虎 / 羊 / 狗 / 兔 |
| 二肖 | 虎 ＋ 羊 |
| 三肖 | 虎 ＋ 狗 ＋ 兔（A=虎 为共因位）|
| 展示五肖 | 馬 · 虎 · 羊 · 狗 · 兔 |
| 未展示替补 | 豬 |

- 展示 21 码：`{codes(sel['display_codes_sorted'])}`
- 六肖池 25 码：`{codes(sel['universe_codes_sorted'])}`
- 与 356（馬虎羊狗猴／替补豬／三肖虎狗猴）相比：**猴 退出、兔 进入**，替补仍是 豬；Top 仍是 馬，二肖仍是 **虎＋羊**，三肖由 虎＋狗＋猴 变 **虎＋狗＋兔**。**规则没换**，变的只是 356 开完之后各生肖的状态。

## 二、356 之后的状态与分档（沿用修订2 的五档，未改规则）

| 肖 | 档位 | 状态类 | 类命中率 | 自身四码基线 | 356出球 | 356 | 连开 | 缺席 |
|---|---|---|---|---|---|---|---|---|
{rows_tier}

- **T1** 馬（五码·出现，连3，1 球）；**T2 三个**：虎、羊（连3·单球）、狗（连4·单球）；**T3 并列档 5 个**：兔、龍、蛇（上期出现但非 T2）与 牛、豬（缺席 1 期）；**T4** 鼠、猴、鷄（缺席 2–3 期）；**T5 空**。
- 从并列档 T3 取 1 个展示位（第 5 位）＋1 个替补位，只按各生肖自身四码长期基线：兔 48.62 > 豬 47.59 > 蛇 45.70 > 牛 45.52 > 龍 42.45 → **兔** 展示、**豬** 替补。**这个并列规则与页面顺序在走前向回放里没有差别**（{wlk['rule_mean_ownbase_tiebreak']:.4f} vs {wlk['rule_mean_page_tiebreak']:.4f}），它是确定性排序，不是预测力。
- 所以 357 = Top **馬**；A **虎**、B **羊**、C **狗**、D **兔**；二肖 **虎＋羊**；三肖 **虎＋狗＋兔**；替补 **豬**。

## 三、把 356 结果加进数据后的类别命中率（按期聚类）

| 状态类 | 次期出现率 | 命中/次数 | 结构均匀 | 超出 | 聚类 t |
|---|---|---|---|---|---|
{rows_cls}
| 五码肖合计 | {100*fivep['rate']:.2f}% | {fivep['hits']}/{fivep['trials']} | {100*fivep['structural_uniform']:.2f}% | {fivep['excess_pp']:+.2f}pp | {fivep['clustered_t_vs_structural']:+.2f} |

- 加进 356 这一行（2407 行、2400 个同纪元相邻期对）后，各档数字几乎没动：连≥2·单球 49.44%（t +3.29）、缺席≥4期 42.43%（t −4.84）、缺席2–3期 45.16%（t −3.12）、并列档两类仍不可分（46.89% vs 46.30%，差 0.59pp）。
- 五码肖合计 {100*fivep['rate']:.2f}% 对结构 55.39%，t {fivep['clustered_t_vs_structural']:+.2f}——**优势仍是码数结构，不是信号**。

## 四、近 42 期已发布名单的复盘（含 356）

| 指标 | 数值 |
|---|---|
| 期数 | {tr['n']}（{tr['periods'][0]}–{tr['periods'][1]}）|
| 展示五肖身份命中均值 | **{tr['display_identity_hits_mean']:.2f}**（均匀基线 {tr['uniform_null_mean']:.2f}，差 {tr['display_identity_hits_mean']-tr['uniform_null_mean']:+.2f}，配对 t {pa['t']:+.2f}）|
| 命中分布 | {'、'.join(f'{k} 中 {v} 期' for k, v in tr['distribution_display_hits'].items())} |
| Top 命中率 | {100*tr['top_hit_rate']:.0f}%（近 10 期 {100*tr['top_hit_rate_last10']:.0f}%）|
| 二肖完整率 | {100*tr['pair_full_rate']:.1f}%（均匀 20.52%）|
| 三肖完整率 | {100*tr['triple_full_rate']:.1f}%（均匀 8.05%）；三肖 0 命中 {100*tr['triple_zero_rate']:.1f}% |
| 六肖池身份均值 | {tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）|
| 展示号码均值 | {tr['display_number_hits_mean']:.2f}（均匀 {tr['display_number_uniform_mean']:.2f}）|
| 最近 8 期配对差 | {p8['diff']:+.2f}（t {p8['t']:+.2f}）|

**分段：**

| 期间 | 期数 | 展示均值 | 均匀基线 | 差 | Top | 二肖完整 | 三肖完整 | 三肖 0 |
|---|---|---|---|---|---|---|---|---|
{rows_blk}

**逐期（最近 10 期）：**

| 目标期 | 展示五肖 | 命中 | 均匀期望 | K | Top | 二肖 | 三肖 |
|---|---|---|---|---|---|---|---|
{rows_pp}

- 42 期整体：展示均值 {tr['display_identity_hits_mean']:.2f} 比均匀基线高 {pa['diff']:+.2f}（t {pa['t']:+.2f}），**不能声称有预测优势**——这些名单与类别率出自同一份历史，是样本内记录；最近 8 期（{p8['diff']:+.2f}，t {p8['t']:+.2f}）回到基线附近也在噪声内。
- 二肖完整 42 期中 {int(round(tr['pair_full_rate']*tr['n']))} 次、三肖完整 {int(round(tr['triple_full_rate']*tr['n']))} 次；三肖 0 命中只有 {int(round(tr['triple_zero_rate']*tr['n']))} 次。**二肖/三肖 的“多次不完整”是布局概率，不是选肖质量。**

## 五、357 的结构风险（均匀 7/49，精确组合）

| 布局 | P(Top) | P(二肖) | P(三肖) | 平均完整栏位 | P(≥1 栏完整) | P(三栏全完整) |
|---|---|---|---|---|---|---|
{rows_lay}

- 357 用第一行（Top 馬 与二肖 虎＋羊、三肖 虎＋狗＋兔 完全分开）：均匀下平均完整栏位 {lay[0]['expected_complete_columns']:.4f}、P(至少一栏完整) {lay[0]['P_any_column']:.4f}、P(三栏全完整) 仅 {lay[0]['P_all_three']:.4f}。
- **虎 是 A 位，同时在二肖和三肖里**：虎 不开则二肖、三肖两栏同时不完整；狗、兔 也在三肖内，羊 只在二肖。
- **馬 是 Top 单点**：五码肖每期约 44.6% 不开；三连中属于 55.39% 的结构概率，不是“稳”。
- 期望命中身份数（均匀 7/49，按各自身份码数精确）：展示五肖 {exc['display_uniform_7_of_49_by_code_count']:.4f}、六肖池 {exc['pool_uniform_7_of_49_by_code_count']:.4f}；若按 K=7 粗算为 {exc['display_uniform_K_over_12_at_K7']:.2f} / {exc['pool_uniform_K_over_12_at_K7']:.2f}。
- 走前向回放 2400 个期对：档位规则 {wlk['rule_mean_ownbase_tiebreak']:.4f}、页面顺序破并列 {wlk['rule_mean_page_tiebreak']:.4f}、均匀基线 {wlk['uniform_null_mean']:.4f}——**任何排序规则对均匀的优势只有约 +0.1 个身份（5 个位里）**。

## 六、边界

- 本候选是**探索性人工方案**，不是概率承诺、不是模型验证、不是预注册；不构成任何投注建议。
- 类别命中率在同一份历史上估计、又用来排序，**没有样本外地位**；从 353 到 356 的规则变化（3旧2新 → 状态类全排序 → 五档）都是事后修改，每一版的成绩都只应看作该版发布当时的记录。
- 356 结果来自用户截图（无期号与时间）与同源第三方年度历史接口，**非官方认证**；若录入有误，全部统计需重算。
- 2026 码表：鼠 7/19/31/43、牛 6/18/30/42、虎 5/17/29/41、兔 4/16/28/40、龍 3/15/27/39、蛇 2/14/26/38、馬 1/13/25/37/49、羊 12/24/36/48、猴 11/23/35/47、鷄 10/22/34/46、狗 9/21/33/45、豬 8/20/32/44。
- 相关文件：`2026357-candidate.json`、`2026357-freeze-record.json`、`2026357-analysis-audit.json`、`2026356-settlement.json`、`2026357-source-356.json`、`2026357-source-crosscheck.json`、`2026357-user-input-audit.csv`、`2026355-strategy-correction.json`。
"""
(OBS / '2026356-settlement.md').write_text(md, encoding='utf-8')
print('combined settlement+analysis md written')
# ---------------------------------------------------------------- 356 statement page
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

page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="结算2026356，复盘失手原因，给出2026357探索性人工候选（沿用修订2的档位规则）。">
<title>2026357候选 · 356复盘</title>{CSS}</head><body>
<header><p>公开观察 · 人工探索候选 · 不保证命中</p><h1>2026357候选与356复盘</h1>
<p class="sub">2026356 结果由用户截图提供（<code>39龍 24羊 37馬 26蛇 41虎 33狗 + 40兔</code>，截图只有号码与生肖，没有期号和时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026356、时间 2026-12-22 21:32:32，号码与生肖完全一致，非官方认证。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>

<section class="card"><h2>2026357 候选（沿用修订2 的档位规则，未改规则）</h2><div class="grid">
<div class="item"><b>六肖池</b><strong>馬 · 虎 · 羊 · 狗 · 兔 · 豬</strong></div>
<div class="item"><b>Top</b><strong>馬</strong></div>
<div class="item"><b>A / B</b><strong>虎 / 羊</strong></div>
<div class="item"><b>C / D</b><strong>狗 / 兔</strong></div>
<div class="item"><b>二肖</b><strong>虎 ＋ 羊</strong></div>
<div class="item"><b>三肖</b><strong>虎 ＋ 狗 ＋ 兔</strong></div>
<div class="item"><b>展示五肖</b><strong>馬 · 虎 · 羊 · 狗 · 兔</strong></div>
<div class="item"><b>未展示替补</b><strong>豬</strong></div></div>
<h3>展示 21 码</h3><div class="codes">{codes(sel['display_codes_sorted'])}</div>
<h3>六肖池 25 码</h3><div class="codes">{codes(sel['universe_codes_sorted'])}</div>
<p class="ok"><strong>与 356 相比：</strong>猴 退出、兔 进入，替补仍是 豬；Top 仍是 馬，二肖仍是 <strong>虎＋羊</strong>，三肖 虎＋狗＋猴 → <strong>虎＋狗＋兔</strong>。规则没有改，变的是 356 开奖后各生肖的状态。</p>
<p><strong>为什么是这五个：</strong>356 之后按修订2 的档位重新归类——T1 五码肖 馬（356 出 1 球，连3）；T2 连≥2·单球档 三个：虎、羊（连3）、狗（连4）；T3 并列档 5 个：兔、龍、蛇（上期出现但非 T2）与 牛、豬（缺席 1 期），档内不排序，按各自四码长期基线 兔 48.62 &gt; 豬 47.59 &gt; 蛇 45.70 &gt; 牛 45.52 &gt; 龍 42.45，取 兔 展示、豬 替补；T4 缺席 2–3 期：鼠、猴、鷄；T5 空。</p>
<p class="warn"><strong>结构风险：</strong>虎 是 A 位，同时在二肖与三肖里——虎 不开则两栏同时不完整；狗、兔 也在三肖内；馬 是 Top 单点，五码肖每期约 44.6% 不开。均匀 7/49 下三栏平均完整 {lay[0]['expected_complete_columns']:.4f} 栏、P(至少一栏完整) {lay[0]['P_any_column']:.4f}、P(三栏全完整) 仅 {lay[0]['P_all_three']:.4f}。</p>
<p class="muted">期望命中身份数（均匀 7/49，按身份码数精确）：展示 {exc['display_uniform_7_of_49_by_code_count']:.2f}、池 {exc['pool_uniform_7_of_49_by_code_count']:.2f}（K=7 粗算 {exc['display_uniform_K_over_12_at_K7']:.2f} / {exc['pool_uniform_K_over_12_at_K7']:.2f}）。走前向回放 2400 个期对：档位规则 {wlk['rule_mean_ownbase_tiebreak']:.4f} / 均匀基线 {wlk['uniform_null_mean']:.4f}——<b>排序规则的优势只有约 +0.1 个身份，不构成预测优势</b>。</p>
</section>

<section class="card"><h2>2026356 结果与结算</h2>
<p><strong>结果：</strong>39龍、24羊、37馬、26蛇、41虎、33狗 + 40兔。7 个号码与 7 个身份全部互不相同，<strong>K=7</strong>；与 355 重复 羊、馬、虎、狗 4 个身份，新面孔 龍、蛇、兔。</p>
<table><thead><tr><th>栏目</th><th>356 候选</th><th>结果</th></tr></thead><tbody>
<tr><td>Top</td><td>馬（五码肖）</td><td><strong>命中</strong>（37）1/1</td></tr>
<tr><td>二肖</td><td>虎 ＋ 羊</td><td><strong>2/2 全中</strong>（41 虎、24 羊）2 球</td></tr>
<tr><td>三肖</td><td>虎 ＋ 狗 ＋ 猴</td><td>中 虎、狗 → 2/3</td></tr>
<tr><td>展示五肖</td><td>馬、虎、羊、狗、猴</td><td><strong>4/5</strong>（只漏 猴）</td></tr>
<tr><td>展示号码 21 码</td><td>—</td><td>中 <code>{ ' '.join(f'{n:02d}' for n in s['display_number_hits']) }</code> = <strong>4/21</strong>（均匀期望 3.00）</td></tr>
<tr><td>六肖池 6 肖 / 25 码</td><td>—</td><td>4/6 身份（漏 猴、豬）；号码 <code>{ ' '.join(f'{n:02d}' for n in s['pool_number_hits']) }</code> = <strong>4/25</strong>（期望 3.57）</td></tr>
<tr><td>替补</td><td>豬</td><td>未中</td></tr>
</tbody></table>
<p class="muted">池外被开出的是 龍、蛇、兔，都不在六肖池里；同日没有其他版本，356 只有这一版候选。</p>
</section>

<section class="card"><h2>这一期为什么算失手（拆开看）</h2>
<p><strong>1. 命中数其实偏上。</strong>展示 5 个身份中 4 个，K=7 的均匀期望是 2.92；21 码中 4 个，均匀期望 3.00。二肖栏是 42 期里第 12 次完整（28.6%，均匀 20.52%），Top 连中三期——“失手”指的是没有 5/5、三肖没全中、替补没开，不是低于随机。</p>
<p><strong>2. 唯一的展示漏项是 猴，正是并列档的破并列取位。</strong>猴 靠自身四码基线以 47.69% 对 47.57% 的 <b>0.12pp</b> 压过 豬 拿到展示位；并列档规则明文不排序、无预测力——这期 猴、豬 都没开，排第三的 蛇 开了，更低两档的 兔（40 特码）与 龍（39）反而都开了。低档回补、高档落空同时发生，正是噪声的样子。<b>这一期没有证伪修订2，也没有让被删掉的旧说法（近30期频率、按生肖独立的 z 值）重新可用。</b></p>
<p><strong>3. Top 三连中不该加码。</strong>馬 是五码肖，每期存在概率 55.39%（结构），三连中约是 0.17 概率事件；42 期 Top 命中 {100*tr['top_hit_rate']:.0f}%，与结构概率同量级。</p>
<p><strong>4. 这期没有重复球加成。</strong>K=7 七个身份各出一次，号码栏与身份栏一一对应；上一期那种同一身份出两球多赚号码的情形（K=6）这次不存在。K=7 的期在历史占 {100*audit['K_and_repeat_history']['share_K7_long']:.1f}%。</p>
</section>

<section class="card"><h2>近 42 期已发布名单（{tr['periods'][0]}–{tr['periods'][1]}）</h2>
<table><thead><tr><th>指标</th><th>数值</th></tr></thead><tbody>
<tr><td>展示五肖身份命中均值</td><td><strong>{tr['display_identity_hits_mean']:.2f}</strong>（均匀基线 {tr['uniform_null_mean']:.2f}，差 {tr['display_identity_hits_mean']-tr['uniform_null_mean']:+.2f}，t={pa['t']:+.2f}）</td></tr>
<tr><td>Top 命中率</td><td>{100*tr['top_hit_rate']:.0f}%（近 10 期 {100*tr['top_hit_rate_last10']:.0f}%）</td></tr>
<tr><td>二肖完整率 / 三肖完整率</td><td>{100*tr['pair_full_rate']:.1f}% / {100*tr['triple_full_rate']:.1f}%（均匀 20.5% / 8.05%）</td></tr>
<tr><td>三肖 0 命中率</td><td>{100*tr['triple_zero_rate']:.1f}%</td></tr>
<tr><td>六肖池身份均值</td><td>{tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）</td></tr>
<tr><td>展示号码命中均值</td><td>{tr['display_number_hits_mean']:.2f}（均匀 {tr['display_number_uniform_mean']:.2f}）</td></tr>
<tr><td>最近 8 期配对差（观测−均匀）</td><td>{p8['diff']:+.2f}（t={p8['t']:+.2f}）；最近 10 期 {tr['paired_diff_vs_null_last10']['diff']:+.2f}（t={tr['paired_diff_vs_null_last10']['t']:+.2f}）</td></tr>
</tbody></table>
<h3>分段</h3>
<table><thead><tr><th>期间</th><th>展示均值</th><th>均匀基线</th><th>差</th><th>Top</th><th>二肖完整</th><th>三肖完整</th></tr></thead><tbody>
{rows_blk_h}
</tbody></table>
<h3>类别命中率（含 356，按期聚类）</h3>
<table><thead><tr><th>状态类</th><th>次期出现率</th><th>命中/次数</th><th>结构均匀</th><th>超出</th><th>聚类 t</th></tr></thead><tbody>
{rows_cls_h}
</tbody></table>
<p class="muted">五码肖合计 {100*fivep['rate']:.2f}%（结构 55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）——优势来自 5 个码；并列档两类（46.89% / 46.30%）不可分。</p>
<h3>357 布局的均匀基线</h3>
<table><thead><tr><th>布局</th><th>平均完整栏位</th><th>P(≥1 栏完整)</th><th>P(三栏全完整)</th></tr></thead><tbody>
{rows_lay_h}
</tbody></table>
<div class="links"><a href="2026356-settlement.md">356复盘与357完整分析</a><a href="2026356-settlement.json">356机器结算</a><a href="2026357-candidate.json">357候选JSON</a></div>
</section>

<section class="card"><h2>边界与来源</h2>
<p>2026356 结果来自用户截图（只有号码与生肖，没有期号和时间）与同源第三方年度历史接口，<strong>不是官方或监管认证</strong>，也不是两次独立确认。本候选是探索性人工方案，非预注册、非概率承诺、不构成任何投注建议；类别命中率在同一份历史上估计又用来排序，没有样本外地位。</p>
<div class="links"><a href="2026357-candidate.json">357候选JSON</a><a href="2026357-freeze-record.json">357冻结记录（非预注册）</a><a href="2026357-analysis-audit.json">357机器审计</a><a href="2026357-source-356.json">356来源记录</a><a href="2026357-source-crosscheck.json">356第三方核对</a><a href="2026357-user-input-audit.csv">录入审计CSV</a><a href="2026356-candidate.json">356候选（保留）</a><a href="2026355-strategy-correction.json">355策略纠正记录</a><a href="2026357.sha256">本版SHA-256</a></div>
</section></body></html>
"""
(OBS / '2026357-index.html').write_text(page, encoding='utf-8')
print('357 index written')
# ---------------------------------------------------------------- observations/index.html
p = OBS / 'index.html'
ix = rd(p)
if '2026357条件候选' not in ix:
    i = ix.index('<p>走势图已更新至')
    old_p = ix[i:ix.index('</p>', i) + 4]
    new_p = ('<p>走势图已更新至2026356；该期号码与生肖转录自用户2026-12-23的截图（图上只有号码与生肖，没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026356、时间 2026-12-22 21:32:32，号码与生肖一致，'
             '但这不是官方或监管认证。2026357现展示为2026-12-23的条件候选（探索性、事后、非预注册），沿用修订2 的档位规则（码表按春节纪元识别、状态类按期聚类）。'
             '356及更早的候选、结算与SHA清单分别留存，未回写。</p>')
    ix = ix.replace(old_p, new_p)
    card = f"""<section class="card">
<h2>2026357条件候选（探索性人工方案；非官方；沿用修订2 规则）</h2>
<p><strong>当前候选：</strong>六肖池馬、虎、羊、狗、兔、豬；Top馬；A虎、B羊、C狗、D兔；二肖虎＋羊；三肖虎＋狗＋兔；展示馬、虎、羊、狗、兔；豬替补。与356相比 猴 退出、兔 进入，替补仍是豬；规则未变，变的是356开奖后的状态。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['universe_codes_sorted'])}</code></p>
<p class="muted">分档：T1 五码肖 馬（356出1球，连3）→ T2 连≥2·单球 虎、羊（连3）、狗（连4）→ T3 并列档 5 个（兔、龍、蛇 上期出现但非T2；牛、豬 缺席1期，不可排序，按自身长期基线 兔48.62＞豬47.59＞蛇45.70＞牛45.52＞龍42.45 取 兔 展示、豬 替补）→ T4 缺席2–3期 鼠、猴、鷄 → T5 空。期望命中身份数（均匀7/49，按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}。走前向回放2400个期对：档位规则{wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀{wlk['uniform_null_mean']:.4f}。虎同时在二肖与三肖、馬是Top单点，是集中风险。</p>
<ul><li><a href="2026357-index.html">357说明页</a> · <a href="2026356-settlement.md">356复盘与357完整分析</a> · <a href="2026357-candidate.json">候选JSON</a> · <a href="2026357-analysis-audit.json">机器审计</a> · <a href="2026357-freeze-record.json">冻结记录（非预注册）</a> · <a href="2026357.sha256">SHA-256</a></li></ul>
</section>
<section class="card">
<h2>2026356结果与结算</h2>
<p>用户截图：39龍 24羊 37馬 26蛇 41虎 33狗 + 40兔（7 个号码与 7 个身份全部互不相同，K=7；与355重复羊、馬、虎、狗 4 个身份）。356候选：Top馬命中（37）；二肖虎＋羊 <b>2/2</b>（41、24）；三肖虎＋狗＋猴 2/3；展示 <b>4/5</b> 身份（只漏猴）、21码命中4个（期望3.00）；六肖池 4/6 身份、25码命中4个（期望3.57）；替补豬未中。池外开出 龍、蛇、兔。</p>
<p class="muted">这一期失手在“漏猴”而不是命中数：展示 4/5 对 K=7 期望 2.92、号码 4/21 对期望 3.00，都在基线之上；猴 是并列档以 0.12pp 压过 豬 的破并列取位，档内无预测力——同期并列档的 蛇 开了、更低两档的 兔 与 龍 也开了，属噪声。42期已发布名单：展示均值{tr['display_identity_hits_mean']:.2f}（均匀{tr['uniform_null_mean']:.2f}，t={pa['t']:+.2f}），Top {100*tr['top_hit_rate']:.0f}%，二肖完整{100*tr['pair_full_rate']:.1f}%、三肖完整{100*tr['triple_full_rate']:.1f}%。详见说明页。</p>
<ul><li><a href="2026356-settlement.md">356复盘与357分析</a> · <a href="2026356-settlement.json">机器结算</a> · <a href="2026357-source-356.json">356来源记录</a> · <a href="2026357-source-crosscheck.json">第三方核对</a> · <a href="2026356-candidate.json">356候选（保留）</a></li></ul>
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
if '2026357条件候选' not in o:
    block = f"""## 2026357条件候选（当前展示；探索性、非预注册；沿用修订2 规则）

- 六肖池馬、虎、羊、狗、兔、豬；Top馬；A=虎、B=羊、C=狗、D=兔；二肖虎＋羊；三肖虎＋狗＋兔；展示馬、虎、羊、狗、兔；豬替补。展示21码／池25码。
- 规则未变（修订2 的档位规则），只是 356 开奖后状态改变：T1 五码肖馬（356出1球，连3）；T2 连≥2·单球 虎、羊（连3）、狗（连4）；T3 并列档 5 个：兔、龍、蛇（上期出现非T2）与 牛、豬（缺席1期），不可排序，按自身四码长期基线 兔48.62＞豬47.59＞蛇45.70＞牛45.52＞龍42.45 取 兔 展示、豬 替补；T4 缺席2–3期 鼠、猴、鷄；T5 空。
- 类别命中率（2407行、2400个同纪元期对，按期聚类）：连≥2·单球 49.44%（t +3.29）、缺席2–3期 45.16%（t −3.12）、缺席≥4期 42.43%（t −4.84）、五码肖合计 {100*fivep['rate']:.2f}%（结构55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）、并列档两类 46.89%/46.30%（不可分）。
- 期望命中身份数（均匀7/49按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}；走前向回放2400个期对：档位规则{wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀{wlk['uniform_null_mean']:.4f}，**不构成预测优势**。
- [说明页](2026357-index.html) · [356复盘与357完整分析](2026356-settlement.md) · [候选JSON](2026357-candidate.json) · [机器审计](2026357-analysis-audit.json) · [冻结记录（非预注册）](2026357-freeze-record.json) · [SHA](2026357.sha256)。

## 356结算与失手复盘

39龍、24羊、37馬、26蛇、41虎、33狗 + 40兔（用户截图，图上无期号与时间；第三方年度接口同源，非官方认证）。7 个号码与身份全部互不相同 → K=7；与355重复羊、馬、虎、狗 4 个身份。356候选：Top馬 1/1 命中（37）；二肖虎＋羊 **2/2**（41、24）；三肖虎＋狗＋猴 2/3（虎、狗）；展示 **4/5** 身份（只漏猴）、21码中4（期望3.00）；六肖池 4/6 身份、25码中4（期望3.57）；替补豬未中。池外开出 龍、蛇、兔。失手在“漏猴”——并列档以 0.12pp 压过 豬 的破并列取位，档内无预测力，同期蛇、兔、龍 反而开出，属噪声。近42期（2026309–2026356）展示命中均值{tr['display_identity_hits_mean']:.2f} vs 均匀{tr['uniform_null_mean']:.2f}（t={pa['t']:+.2f}）；Top {100*tr['top_hit_rate']:.0f}%；二肖完整{100*tr['pair_full_rate']:.1f}%、三肖完整{100*tr['triple_full_rate']:.1f}%；最近8期回到基线附近（t={p8['t']:+.2f}）。

- [356复盘](2026356-settlement.md) · [机器结算](2026356-settlement.json) · [356来源记录](2026357-source-356.json) · [第三方核对](2026357-source-crosscheck.json) · [录入审计](2026357-user-input-audit.csv)。

"""
    old_head = '## 2026356条件候选（当前展示；探索性、非预注册；沿用修订2 规则）'
    assert old_head in o
    o = o.replace(old_head, block + '## 2026356条件候选（历史候选；已按356结算）', 1)
    Path(p).write_text(o, encoding='utf-8')
    print('observations/README.md patched')

# ---------------------------------------------------------------- root README.md
p = ROOT / 'README.md'
r = rd(p)
if '## 2026357条件候选' not in r:
    i = r.index('这是GitHub Pages静态站点。')
    j = r.index('\n', i)
    new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
                '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
                '[2026357候选与356复盘](https://fffsw.github.io/zodiac-trend/observations/2026357-index.html)。'
                '走势图已追加用户截图提供的356结果（39龍、24羊、37馬、26蛇、41虎、33狗 + 40兔；7 个号码与身份全部互不相同 K=7；第三方年度历史'
                '接口在期号、顺序、生肖与时间上一致，与2407期历史文件同源，非官方认证），日期标作手工未核验；原始CSV不覆盖。'
                '2026357为新一轮探索性人工候选（2026-12-23），沿用修订2 的档位规则，不保证命中，也不是可信赛前时间戳。')
    r = r[:i] + new_lead + r[j:]
    # replace the (literal-\n-buggy) history section up to the 356 candidate heading
    hs = r.index('## 历史数据')
    he = r.index('## 2026356条件候选（当前展示')
    hist = ('## 历史数据（2407期，2020130–2026356）\n\n'
            '- [observations/macaujc2-history-2020130-2026356.csv](observations/macaujc2-history-2020130-2026356.csv)：**2407 期**（2020130–2026356，含356追加行；356来自用户截图）；'
            '此前 2406 期版本 [macaujc2-history-2020130-2026355.csv](observations/macaujc2-history-2020130-2026355.csv) 及更早版本保留不覆盖。\n'
            '- 统计口径（2407 期）：每期不同生肖均值 5.68（K=7 占 13.6%）；相邻期重肖均值 2.75；四码肖上一期出现→次期再现约 46~47%、缺席→出现约 45~47%，五码肖出现约 57%。\n\n')
    r = r[:hs] + hist + r[he:]
    block = f"""## 2026357条件候选（当前展示；沿用修订2 规则）

- 六肖池**馬、虎、羊、狗、兔、豬**；Top**馬**；A虎/B羊/C狗/D兔；二肖**虎＋羊**；三肖**虎＋狗＋兔**；展示五肖**馬、虎、羊、狗、兔**；**豬**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['universe_codes_sorted'])}`。
- **规则未变**（修订2 的五档：T1 五码肖 → T2 连≥2·单球 → T3 并列档不可排序 → T4 缺席2–3期 → T5 缺席≥4期；并列档内按各生肖自身四码长期基线取位）。357 换人是 356 开奖后状态改变：馬(连3,1球) 留 T1；虎、羊 连3·单球，狗 连4·单球 留 T2；兔 上期开出（40 特码）从 T4 升入 T3 并列档，猴 缺席2期降到 T4，豬 缺席1期仍在 T3；T3 取位 兔 48.62% > 豬 47.59% > 蛇 45.70% > 牛 45.52% > 龍 42.45% → 兔 展示、豬 替补。
- 类别命中率（2407行、2400个同纪元期对，按期聚类）：连≥2·单球 49.44%（t +3.29）、缺席2–3期 45.16%（t −3.12）、缺席≥4期 42.43%（t −4.84）、五码肖合计 {100*fivep['rate']:.2f}%（结构55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）、并列档两类 46.89%／46.30% 不可分。
- 期望命中身份数（均匀7/49按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}；走前向回放2400个期对：档位规则{wlk['rule_mean_ownbase_tiebreak']:.4f} / 页面顺序破并列{wlk['rule_mean_page_tiebreak']:.4f} / 均匀{wlk['uniform_null_mean']:.4f}——**任何排序规则的增益约 +0.1 个身份，不构成预测优势**。
- 集中风险：虎 同时是 A 位、二肖与三肖成员（虎不开则两栏同时不完整）；狗、兔 也在三肖内；馬 是 Top 单点（五码肖每期约44.6%不开）。
- [357说明页](observations/2026357-index.html) · [356复盘与357完整分析](observations/2026356-settlement.md) · [候选JSON](observations/2026357-candidate.json) · [机器审计](observations/2026357-analysis-audit.json) · [冻结记录（非预注册）](observations/2026357-freeze-record.json) · [SHA清单](observations/2026357.sha256)。

## 2026356已发布候选结算与失手复盘

- 用户截图结果：`39龍、24羊、37馬、26蛇、41虎、33狗 + 40兔`（图上只有号码与生肖；第三方年度接口给出期号2026356与 2026-12-22 21:32:32，与仓库历史同源，非官方认证）。7 个号码与 7 个身份全部互不相同 → **K=7**；与355重复 羊、馬、虎、狗 4 个身份，新面孔 龍、蛇、兔。
- 356候选结算：Top馬 **命中**（37）1/1；二肖虎＋羊 **2/2 全中**（41虎、24羊）2球；三肖虎＋狗＋猴 2/3（虎、狗）；展示五肖 **4/5** 身份（只漏猴）、21码命中 `24 33 37 41` 4个（均匀期望3.00）；六肖池 4/6 身份、25码命中4个（期望3.57）；替补豬未中。池外被开出的是 龍、蛇、兔。
- **失手原因**：命中数在正常范围之上（4/5 对 K=7 期望2.92；4/21 对期望3.00；二肖栏42期第12次完整）。失手在“漏猴”——猴 是并列档以 47.69% 对 47.57% 的 **0.12pp** 压过 豬 的破并列取位，档内规则明文无预测力；同期并列档的 蛇 开了，更低两档的 兔（40）、龍（39）也都开了，属噪声。Top 三连中是 55.39% 结构概率下的事件，不应加码。
- **近42期审计（2026309–2026356）**：展示五肖身份命中均值 **{tr['display_identity_hits_mean']:.2f}**（均匀基线 {tr['uniform_null_mean']:.2f}，差 {pa['diff']:+.2f}，t={pa['t']:+.2f}）；Top {100*tr['top_hit_rate']:.0f}%；二肖完整 {100*tr['pair_full_rate']:.1f}%、三肖完整 {100*tr['triple_full_rate']:.1f}%、三肖0命中 {100*tr['triple_zero_rate']:.1f}%；六肖池 {tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）；展示号码 {tr['display_number_hits_mean']:.2f}（均匀 {tr['display_number_uniform_mean']:.2f}）；最近8期回到基线附近（{p8['diff']:+.2f}，t={p8['t']:+.2f}）。名单与类别率同源，**不构成预测优势**。
- [356复盘与357完整分析](observations/2026356-settlement.md) · [机器结算](observations/2026356-settlement.json) · [356来源记录](observations/2026357-source-356.json) · [第三方核对](observations/2026357-source-crosscheck.json) · [录入审计](observations/2026357-user-input-audit.csv) · [356候选（保留）](observations/2026356-candidate.json) · [355策略纠正记录](observations/2026355-strategy-correction.json)。

"""
    head = '## 2026356条件候选（当前展示；沿用修订2 规则）'
    assert r.count(head) == 1
    r = r.replace(head, block + '## 2026356条件候选（历史候选；已按356结算）', 1)
    Path(p).write_text(r, encoding='utf-8')
    print('README.md patched')

# ---------------------------------------------------------------- pre-registration/README.md
p = ROOT / 'pre-registration' / 'README.md'
pr = rd(p)
if '2026357条件候选登记' not in pr:
    head = '## 2026356条件候选登记（非预注册）'
    assert pr.count(head) == 1
    blk = (f"## 2026357条件候选登记（非预注册）\n\n"
           f"- 截点2026356，目标2026357；六肖馬、虎、羊、狗、兔、豬；Top馬；二虎＋羊；三虎＋狗＋兔；展示馬、虎、羊、狗、兔；豬替补；展示21码／池25码。\n"
           f"- 未创建2026357方法预注册：沿用修订2 的档位规则（规则在 2026354 结果公布后、修订1 修正时写下），本版只更新状态，"
           f"无样本外地位；走前向回放显示档位规则与页面顺序破并列、与均匀基线三者无实质差别（{wlk['rule_mean_ownbase_tiebreak']:.4f} vs {wlk['rule_mean_page_tiebreak']:.4f} vs {wlk['uniform_null_mean']:.4f}）。"
           f"[候选](../observations/2026357-candidate.json) · [机器审计](../observations/2026357-analysis-audit.json) · [356复盘与357分析](../observations/2026356-settlement.md) · [356结算](../observations/2026356-settlement.json)。\n"
           f"- 356及更早的候选、结算、冻结记录与SHA清单均未覆盖。\n\n")
    pr = pr.replace(head, blk + head.replace('（非预注册）', '（历史登记；已按356结算）'), 1)
    Path(p).write_text(pr, encoding='utf-8')
    print('pre-registration/README.md patched')

# ---------------------------------------------------------------- archive README
(OBS / 'archive' / '2026357-release' / 'README.md').write_text(f"""# 2026357 发布档案索引

每天固定追加：走势图加一行新结果、结算上一期候选、发布下一期探索性候选。本版不覆盖任何更早的候选、纠正记录、冻结记录或 SHA 清单。

## 2026356 结果与结算

- 来源：用户截图（`observations/archive/2026357-sources/2026356-result-user-screenshot.png`，仅号码-生肖，无期号与时间），第三方年度历史接口给出期号 2026356、2026-12-22 21:32:32，同源相符（非官方认证）。
- 结果：`39龍 24羊 37馬 26蛇 41虎 33狗 + 40兔`；7 个号码与身份全部互不相同 → K=7；与 355 重复 羊、馬、虎、狗 4 个身份。
- 结算记录：[../../2026356-settlement.json](../../2026356-settlement.json) · [复盘与357分析](../../2026356-settlement.md)
- 356 候选结算：Top馬 1/1 命中（37）；二肖虎＋羊 **2/2**（41、24）；三肖 2/3；展示 **4/5** 身份、4/21 码（只漏猴）；池 4/6 身份、4/25 码；替补豬未中；池外开出 龍、蛇、兔。

## 2026357 候选（沿用修订2 档位规则，未改规则）

- 展示：馬、虎、羊、狗、兔；替补 豬；Top 馬；A虎 B羊 C狗 D兔；二肖 虎＋羊；三肖 虎＋狗＋兔。
- [候选JSON](../../2026357-candidate.json) · [冻结记录（非预注册）](../../2026357-freeze-record.json) · [机器审计](../../2026357-analysis-audit.json) · [说明页](../../2026357-index.html) · [SHA-256](../../2026357.sha256)
- 生成脚本：[../../2026357-reanalysis.py](../../2026357-reanalysis.py) · [../../2026357-render.py](../../2026357-render.py) · [../../2026357-frontend-qc.js](../../2026357-frontend-qc.js)

## 发布前线上文件快照

- [live-files-at-356-close/](live-files-at-356-close/)：收到 356 结果前、提交 `cfcace8` 时线上四个文件的逐字节副本；校验清单 [live-files-at-356-close.sha256](live-files-at-356-close.sha256)。

## 数据文件

- [../../2026357-all7-draws.csv](../../2026357-all7-draws.csv)：2026 年 1087 期（含 356 追加行）。
- [../../macaujc2-history-2020130-2026356.csv](../../macaujc2-history-2020130-2026356.csv)：全量 2407 期（含 356 追加行）；2406 期及更早版本保留不覆盖。
""", encoding='utf-8')
print('archive README written')
