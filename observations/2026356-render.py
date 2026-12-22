#!/usr/bin/env python3
"""Render the 2026356 release: chart patch, 355 settlement md, 356 statement page,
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


cand = json.loads(rd(OBS / '2026356-candidate.json'))
audit = json.loads(rd(OBS / '2026356-analysis-audit.json'))
settle = json.loads(rd(OBS / '2026355-settlement.json'))
sel = cand['selection']
s = settle['settlement']
tr = audit['track_record_published_lists']
stt = audit['state_after_2026355']
ct = audit['class_table_era_corrected']
fivep = audit['five_code_pooled']
wlk = audit['walk_forward']
rng = audit['ranking_at_2026356']
lay = audit['layout_baselines']
exc = audit['expected_identities_hit_2026356']

# ---------------------------------------------------------------- chart patch
html = rd(CHART)
if '[2026355,' not in html:
    old = '[2026354,"12/20",[6,41,2,49,23,45],[1,2,5,6,8,10],24,7]'
    new = old + ',[2026355,"12/21",[5,12,21,20,42,1],[2,7,10,11,1,6],6,1]'
    assert html.count(old) == 1
    html = html.replace(old, new)
    assert html.count('新澳门 2026096–2026354 · 259期数据') == 1
    html = html.replace('新澳门 2026096–2026354 · 259期数据', '新澳门 2026096–2026355 · 260期数据')
    assert html.count('人工方案展示 · 355条件候选（依据354）·六肖含替补·无摇号') == 1
    html = html.replace('人工方案展示 · 355条件候选（依据354）·六肖含替补·无摇号',
                        '人工方案展示 · 356条件候选（依据355）·六肖含替补·无摇号')
    anchor = '"2026354":{"U":[6,10,1,3,0,8],"top":6,"A":10,"B":1,"C":3,"D":0,"top_overlap_mode":"coverage"}};'
    assert html.count(anchor) == 1
    html = html.replace(anchor, anchor[:-2] +
                        ',"2026355":{"U":[6,2,7,10,8,11],"top":6,"A":2,"B":7,"C":10,"D":8,'
                        '"top_overlap_mode":"coverage"}};')
    ca = '// 2026354键：355条件候选·修订2（2026-12-20）'
    assert html.count(ca) == 1
    i = html.index(ca)
    j = html.index('\n', i)
    html = html[:j + 1] + (
        '// 2026355键：356条件候选（2026-12-22），沿用修订2的档位规则（码表按春节纪元识别、状态类按期聚类）。'
        'Top馬，A虎，B羊，C狗，D猴，豬替补；二肖虎＋羊，三肖虎＋狗＋猴；依据见observations/2026355-settlement.md'
        '（355复盘与356分析同文）。355结果由用户截图提供、第三方年度接口同源相符，非官方认证。\n') + html[j + 1:]
    old_u = "const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351 || r[0]===2026353 || r[0]===2026354;"
    assert html.count(old_u) == 1
    html = html.replace(old_u, "const userProvidedManual = (r[0]>=2026334 && r[0]<=2026340) || r[0]===2026351 || r[0]===2026353 || r[0]===2026354 || r[0]===2026355;")
    old_d = "const rowDateShown = (r[0]===2026353 || r[0]===2026354) ? '手工未核验' : rowDateOrScope;"
    assert html.count(old_d) == 1
    html = html.replace(old_d, "const rowDateShown = (r[0]===2026353 || r[0]===2026354 || r[0]===2026355) ? '手工未核验' : rowDateOrScope;")
    Path(CHART).write_text(html, encoding='utf-8')
    print('chart patched')
else:
    print('chart already has 2026355 row')

rows_cls = '\n'.join(
    f"| {c} | {100*ct[c]['rate']:.2f}% | {ct[c]['hits']}/{ct[c]['trials']} | {100*ct[c]['structural_uniform']:.2f}% | "
    f"{ct[c]['excess_pp']:+.2f}pp | {ct[c]['clustered_t_vs_structural']:+.2f} |" for c in ct)
rows_tier = '\n'.join(
    f"| {r['zodiac']} | {r['tier_name']} | {r['class']} | {100*ct[r['class']]['rate']:.2f}% | "
    f"{100*r['own_4code_base_rate']:.2f}% | {stt[r['zodiac']]['balls_in_2026355']} 球 | "
    f"{'出现' if stt[r['zodiac']]['in_2026355'] else '缺席'} | {stt[r['zodiac']]['streak'] or '—'} | "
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

md = f"""# 2026355开奖复盘（用户截图转录，第三方年度历史接口相符）

> 结果后的单独结算记录，不改写 355 的候选、纠正记录、冻结记录与 SHA 清单。
> 2026355 结果来自用户 2026-12-22 的截图（仅 7 组号码-生肖，图上没有期号与开奖时间）；第三方年度历史接口（history.macaumarksix.com，与仓库历史文件同源）给出期号 2026355、时间 2026-12-21 21:32:32、号码与生肖完全相同。**两者同源，不是官方或监管认证。**

## 结果

`05虎、12羊、21狗、20豬、42牛、01馬 + 06牛`。

- 号码 7 个互不相同；**牛出现两次**（42 平码、06 特码），所以去重身份只有 **6 个**（K=6）：牛、虎、羊、狗、豬、馬。
- 与 354 的 7 个身份（牛、虎、蛇、馬、猴、狗、羊）重复 **虎、羊、狗、馬、牛** 5 个，只有 蛇、猴 掉出，豬 是新面孔。

## 逐项结算（对象：2026355 已发布候选·修订2）

| 栏目 | 当期候选 | 结果 |
|---|---|---|
| Top | 馬（五码肖） | **命中**（01），1 球 → 1/1 |
| 二肖 | 狗 ＋ 牛 | **2/2 全中**（21 狗，42 与 06 都是 牛），3 球 |
| 三肖 | 狗 ＋ 兔 ＋ 鼠 | 中 狗 → 1/3，1 球 |
| 展示五肖 | 馬、狗、牛、兔、鼠 | **3/5 身份**（馬、狗、牛）|
| 展示号码 | 21 码 | 命中 `{ ' '.join(f'{n:02d}' for n in s['display_number_hits']) }` = **{s['display_number_hit_count']}/21**（均匀期望 3.00）|
| 六肖池 | 6 肖 / 25 码 | 3/6 身份（馬、狗、牛）；号码同样 4 个 = **4/25**（均匀期望 3.57）|
| 替补 | 猴 | 未中 |

- 漏掉的身份：**虎、羊、豬**。虎、羊 在 355 时属 `4present_other`（上期出现但不在前两档）；豬 属 `4absent_gap2-3`（缺席两期）。
- 同日被取代的修订1（馬狗牛鷄鼠／替补兔／三肖狗鷄鼠）本期得分与修订2 **完全相同**（Top 中、二肖 2/2、展示 3/5、21 码中 4）；区别只在 C 位（鷄 vs 兔）与替补（猴 vs 兔），而鷄、兔、猴 都没开。
- 机器记录：`2026355-settlement.json`。

## 这一期为什么算“没中”（拆开看）

1. **命中数其实在正常范围。** 展示 5 个身份中 3 个，均匀期望 5×6/12 = 2.50（K=6 的期）；21 码中 4 个，均匀期望 3.00。二肖栏 41 期里第 11 次完整（26.8%，均匀 20.52%），属于偏高波动，不是选肖水平变化。
2. **真正的失手在“漏谁”。** 没进的三个是 虎、羊、豬：
   - 虎、羊 上期各出 1 球、连开只 1（355 之前那一期 354 有它们），按修订2 归入 `4present_other`（并列档），与“缺席 1 期”的那一类实测只差 0.58pp（聚类 t 0.32），**本来就不该分先后**，但它们恰好在这期都开了。
   - 豬 缺席 2 期，属 T4（缺席 2–3 期，历史 45.16%），是“低概率档”；它这期开了，属于低概率档反弹。
   - 也就是说：这期的失手没有指向任何“规则被证伪”，它落在规则的噪声带里。反过来说，**修订2 删掉的那些说法（近30期频率、按生肖独立的 z 值）也没有因为这一期变得可用**。
3. **Top 位连续两期命中，但不应据此加码。** 馬 是五码肖，每期有 55.39% 的存在概率（7/49 抽 7 球），两连中是 0.31 概率事件；历史上五码肖 Top 的长期命中率 61%（41 期 25 中），与结构概率接近。
4. **牛 的两个球同时进了二肖**（42 平码 + 06 特码），这是“身份去重后 6 个”带来的额外收益：同一身份出两球时，身份栏目仍只算 1 个命中，但号码栏会多算。这类期（K=6）在历史上占 {100*audit['K_and_repeat_history']['K6_share_long']:.1f}%，近期 10 期有 5 期是 K≤6。

---

# 2026356 条件候选

> 探索性人工方案，**非官方、非预注册、不保证命中**。目标期 2026356，数据截点 2026355（短表 1086 行 / 长历史 2406 行，同纪元相邻期对 2399 个）。

## 一、356 名单

| 项目 | 内容 |
|---|---|
| 六肖池 | **馬 · 虎 · 羊 · 狗 · 猴 · 豬** |
| Top | **馬**（2026码表五码肖，5 个码：1/13/25/37/49，均匀存在概率 55.39%）|
| A / B / C / D | 虎 / 羊 / 狗 / 猴 |
| 二肖 | 虎 ＋ 羊 |
| 三肖 | 虎 ＋ 狗 ＋ 猴（A=虎 为共因位）|
| 展示五肖 | 馬 · 虎 · 羊 · 狗 · 猴 |
| 未展示替补 | 豬 |

- 展示 21 码：`{codes(sel['display_codes_sorted'])}`
- 六肖池 25 码：`{codes(sel['universe_codes_sorted'])}`
- 与 355（馬狗牛兔鼠／替补猴／三肖狗兔鼠）相比：**牛、兔、鼠 退出，虎、羊、猴 进入，替补 猴→豬**；Top 仍是 馬，二肖由 狗＋牛 变 **虎＋羊**，三肖由 狗＋兔＋鼠 变 **虎＋狗＋猴**。**规则没换**，变的只是 355 开完之后各生肖的状态。

## 二、355 之后的状态与分档（沿用修订2 的五档，未改规则）

| 肖 | 档位 | 状态类 | 类命中率 | 自身四码基线 | 355出球 | 355 | 连开 | 缺席 |
|---|---|---|---|---|---|---|---|---|
{rows_tier}

- **T1** 馬（五码·出现，连2，1 球）；**T2 三个**：虎、羊（连2·单球）、狗（连3·单球）；**T3 并列档 4 个**：猴、豬（上期出现但非 T2）、蛇（缺席1期）；**T4** 兔、鼠、鷄（缺席 2 期）；**T5** 龍（缺席 5 期）。
- 从并列档 T3 取 1 个展示位（第 5 位）＋1 个替补位，只按各生肖自身四码长期基线：猴 47.69 > 豬 47.57 > 蛇 45.72 → **猴** 展示、**豬** 替补。**这个并列规则与页面顺序在走前向回放里没有差别**（{wlk['rule_mean_ownbase_tiebreak']:.4f} vs {wlk['rule_mean_page_tiebreak']:.4f}），它是确定性排序，不是预测力。
- 所以 356 = Top **馬**；A **虎**、B **羊**、C **狗**、D **猴**；二肖 **虎＋羊**；三肖 **虎＋狗＋猴**；替补 **豬**。

## 三、把 355 结果加进数据后的类别命中率（按期聚类）

| 状态类 | 次期出现率 | 命中/次数 | 结构均匀 | 超出 | 聚类 t |
|---|---|---|---|---|---|
{rows_cls}
| 五码肖合计 | {100*fivep['rate']:.2f}% | {fivep['hits']}/{fivep['trials']} | {100*fivep['structural_uniform']:.2f}% | {fivep['excess_pp']:+.2f}pp | {fivep['clustered_t_vs_structural']:+.2f} |

- 加进 355 这一行（2406 行、2399 个同纪元相邻期对）后，各档数字几乎没动：连≥2·单球 49.41%（t +3.24）、缺席≥4期 42.41%（t −4.86）、缺席2–3期 45.16%（t −3.11）、并列档两类仍不可分（46.89% vs 46.31%）。
- 五码肖合计 {100*fivep['rate']:.2f}% 对结构 55.39%，t {fivep['clustered_t_vs_structural']:+.2f}——**优势仍是码数结构，不是信号**。

## 四、近 41 期已发布名单的复盘（含 355）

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

- 41 期整体：展示均值 {tr['display_identity_hits_mean']:.2f} 比均匀基线高 {pa['diff']:+.2f}（t {pa['t']:+.2f}），**不能声称有预测优势**；最近 8 期偏低（{p8['diff']:+.2f}，t {p8['t']:+.2f}）也在噪声内。
- 二肖完整 41 期中 {int(round(tr['pair_full_rate']*tr['n']))} 次、三肖完整 {int(round(tr['triple_full_rate']*tr['n']))} 次；三肖 0 命中只有 {int(round(tr['triple_zero_rate']*tr['n']))} 次。**二肖/三肖 的“多次不完整”是布局概率，不是选肖质量。**

## 五、356 的结构风险（均匀 7/49，精确组合）

| 布局 | P(Top) | P(二肖) | P(三肖) | 平均完整栏位 | P(≥1 栏完整) | P(三栏全完整) |
|---|---|---|---|---|---|---|
{rows_lay}

- 356 用第一行（Top 馬 与二肖 虎＋羊、三肖 虎＋狗＋猴 完全分开）：均匀下平均完整栏位 {lay[0]['expected_complete_columns']:.4f}、P(至少一栏完整) {lay[0]['P_any_column']:.4f}、P(三栏全完整) 仅 {lay[0]['P_all_three']:.4f}。
- **虎 是 A 位，同时在二肖和三肖里**：虎 不开则二肖、三肖两栏同时不完整；狗、猴 也在三肖内，羊 只在二肖。
- **馬 是 Top 单点**：五码肖每期约 44.6% 不开；这两期连中属于 55.39% 的结构概率，不是“稳”。
- 期望命中身份数（均匀 7/49，按各自身份码数精确）：展示五肖 {exc['display_uniform_7_of_49_by_code_count']:.4f}、六肖池 {exc['pool_uniform_7_of_49_by_code_count']:.4f}；若按 K=6 粗算为 {exc['display_uniform_K_over_12_at_K6']:.2f} / {exc['pool_uniform_K_over_12_at_K6']:.2f}。
- 走前向回放 2399 个期对：档位规则 {wlk['rule_mean_ownbase_tiebreak']:.4f}、页面顺序破并列 {wlk['rule_mean_page_tiebreak']:.4f}、均匀基线 {wlk['uniform_null_mean']:.4f}——**任何排序规则对均匀的优势只有约 +0.1 个身份（5 个位里）**。

## 六、边界

- 本候选是**探索性人工方案**，不是概率承诺、不是模型验证、不是预注册；不构成任何投注建议。
- 类别命中率在同一份历史上估计、又用来排序，**没有样本外地位**；从 353 到 356 的规则变化（3旧2新 → 状态类全排序 → 五档）都是事后修改，每一版的成绩都只应看作该版发布当时的记录。
- 355 结果来自用户截图（无期号与时间）与同源第三方年度历史接口，**非官方认证**；若录入有误，全部统计需重算。
- 2026 码表：鼠 7/19/31/43、牛 6/18/30/42、虎 5/17/29/41、兔 4/16/28/40、龍 3/15/27/39、蛇 2/14/26/38、馬 1/13/25/37/49、羊 12/24/36/48、猴 11/23/35/47、鷄 10/22/34/46、狗 9/21/33/45、豬 8/20/32/44。
- 相关文件：`2026356-candidate.json`、`2026356-freeze-record.json`、`2026356-analysis-audit.json`、`2026355-settlement.json`、`2026356-source-355.json`、`2026356-source-crosscheck.json`、`2026356-user-input-audit.csv`、`2026355-strategy-correction.json`。
"""
(OBS / '2026355-settlement.md').write_text(md, encoding='utf-8')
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
<meta name="description" content="结算2026355，复盘失手原因，给出2026356探索性人工候选（沿用修订2的档位规则）。">
<title>2026356候选 · 355复盘</title>{CSS}</head><body>
<header><p>公开观察 · 人工探索候选 · 不保证命中</p><h1>2026356候选与355复盘</h1>
<p class="sub">2026355 结果由用户截图提供（<code>05虎 12羊 21狗 20豬 42牛 01馬 + 06牛</code>，截图只有号码与生肖，没有期号和时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026355、时间 2026-12-21 21:32:32，号码与生肖完全一致，非官方认证。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>

<section class="card"><h2>2026356 候选（沿用修订2 的档位规则，未改规则）</h2><div class="grid">
<div class="item"><b>六肖池</b><strong>馬 · 虎 · 羊 · 狗 · 猴 · 豬</strong></div>
<div class="item"><b>Top</b><strong>馬</strong></div>
<div class="item"><b>A / B</b><strong>虎 / 羊</strong></div>
<div class="item"><b>C / D</b><strong>狗 / 猴</strong></div>
<div class="item"><b>二肖</b><strong>虎 ＋ 羊</strong></div>
<div class="item"><b>三肖</b><strong>虎 ＋ 狗 ＋ 猴</strong></div>
<div class="item"><b>展示五肖</b><strong>馬 · 虎 · 羊 · 狗 · 猴</strong></div>
<div class="item"><b>未展示替补</b><strong>豬</strong></div></div>
<h3>展示 21 码</h3><div class="codes">{codes(sel['display_codes_sorted'])}</div>
<h3>六肖池 25 码</h3><div class="codes">{codes(sel['universe_codes_sorted'])}</div>
<p class="ok"><strong>与 355 相比：</strong>牛、兔、鼠 退出，虎、羊、猴 进入，替补 猴→豬；Top 仍是 馬，二肖 狗＋牛 → <strong>虎＋羊</strong>，三肖 狗＋兔＋鼠 → <strong>虎＋狗＋猴</strong>。规则没有改，变的是 355 开奖后各生肖的状态。</p>
<p><strong>为什么是这五个：</strong>355 之后按修订2 的档位重新归类——T1 五码肖 馬（355 出 1 球）；T2 连≥2·单球档 三个：虎、羊（连2）、狗（连3，已连续三期出现）；T3 并列档 4 个：猴、豬（上期出现但非 T2）与 蛇（缺席 1 期），档内不排序，按各自四码长期基线取 猴 展示、豬 替补；T4 缺席 2 期：兔、鼠、鷄；T5 缺席 5 期：龍。</p>
<p class="warn"><strong>结构风险：</strong>虎 是 A 位，同时在二肖与三肖里——虎 不开则两栏同时不完整；狗、猴 也在三肖内；馬 是 Top 单点，五码肖每期约 44.6% 不开。均匀 7/49 下三栏平均完整 {lay[0]['expected_complete_columns']:.4f} 栏、P(至少一栏完整) {lay[0]['P_any_column']:.4f}、P(三栏全完整) 仅 {lay[0]['P_all_three']:.4f}。</p>
<p class="muted">期望命中身份数（均匀 7/49，按身份码数精确）：展示 {exc['display_uniform_7_of_49_by_code_count']:.2f}、池 {exc['pool_uniform_7_of_49_by_code_count']:.2f}（K=6 粗算 {exc['display_uniform_K_over_12_at_K6']:.2f} / {exc['pool_uniform_K_over_12_at_K6']:.2f}）。走前向回放 2399 个期对：档位规则 {wlk['rule_mean_ownbase_tiebreak']:.4f} / 均匀基线 {wlk['uniform_null_mean']:.4f}——**排序规则的优势只有约 +0.1 个身份，不构成预测优势**。</p>
</section>

<section class="card"><h2>2026355 结果与结算</h2>
<p><strong>结果：</strong>05虎、12羊、21狗、20豬、42牛、01馬 + 06牛。7 个号码互不相同，但 <strong>牛 出现两次</strong>（42 平码、06 特码），去重身份 <strong>K=6</strong>：牛、虎、羊、狗、豬、馬；与 354 重复 虎、羊、狗、馬、牛 5 个身份。</p>
<table><thead><tr><th>栏目</th><th>355 候选（修订2）</th><th>结果</th></tr></thead><tbody>
<tr><td>Top</td><td>馬（五码肖）</td><td><strong>命中</strong>（01）1/1</td></tr>
<tr><td>二肖</td><td>狗 ＋ 牛</td><td><strong>2/2 全中</strong>（21 狗；42、06 皆为 牛）3 球</td></tr>
<tr><td>三肖</td><td>狗 ＋ 兔 ＋ 鼠</td><td>中 狗 → 1/3</td></tr>
<tr><td>展示五肖</td><td>馬、狗、牛、兔、鼠</td><td><strong>3/5</strong>（馬、狗、牛）</td></tr>
<tr><td>展示号码 21 码</td><td>—</td><td>中 <code>{ ' '.join(f'{n:02d}' for n in s['display_number_hits']) }</code> = <strong>4/21</strong>（均匀期望 3.00）</td></tr>
<tr><td>六肖池 6 肖 / 25 码</td><td>—</td><td>3/6 身份（馬、狗、牛）；号码 <code>{ ' '.join(f'{n:02d}' for n in s['pool_number_hits']) }</code> = <strong>4/25</strong>（期望 3.57）</td></tr>
<tr><td>替补</td><td>猴</td><td>未中</td></tr>
</tbody></table>
<p class="muted">漏掉的是 虎、羊、豬：虎、羊 当时属上期出现但不在前两档（并列档），豬 属缺席 2–3 期的低概率档。同日被取代的修订1（鷄在 C 位、兔替补）本期得分完全相同。</p>
</section>

<section class="card"><h2>这一期为什么算失手（拆开看）</h2>
<p><strong>1. 命中数本身在正常范围。</strong>展示 5 个身份中 3 个，K=6 的均匀期望是 2.50；21 码中 4 个，均匀期望 3.00。二肖栏是 41 期里第 11 次完整（26.8%，均匀 20.52%）。</p>
<p><strong>2. 失手在“漏谁”。</strong>虎、羊 在 355 之前属于并列档——与“缺席 1 期”的那一类实测只差 0.58pp（聚类 t 0.32），规则明确写了这两类<b>不可排序</b>，这期它们都开了，正好落在规则承认的噪声带里；豬 是缺席 2 期的低概率档（历史 45.16%），低概率档反弹。**这一期没有证伪修订2，也没有让被删掉的旧说法（近30期频率、按生肖独立的 z 值）重新可用。**</p>
<p><strong>3. Top 两连中不该加码。</strong>馬 是五码肖，每期存在概率 55.39%（结构），两连中是 0.31 概率事件；41 期 Top 命中 61%，与结构概率接近。</p>
<p><strong>4. 号码栏多赚了 1 个。</strong>牛 出两球（42 平码 + 06 特码），身份栏只算 1 个命中，号码栏算 2 个。K=6 的期在历史占 {100*audit['K_and_repeat_history']['K6_share_long']:.1f}%。</p>
</section>

<section class="card"><h2>近 41 期已发布名单（{tr['periods'][0]}–{tr['periods'][1]}）</h2>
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
<h3>类别命中率（含 355，按期聚类）</h3>
<table><thead><tr><th>状态类</th><th>次期出现率</th><th>命中/次数</th><th>结构均匀</th><th>超出</th><th>聚类 t</th></tr></thead><tbody>
{rows_cls_h}
</tbody></table>
<p class="muted">五码肖合计 {100*fivep['rate']:.2f}%（结构 55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）——优势来自 5 个码；并列档两类（46.89% / 46.31%）不可分。</p>
<h3>356 布局的均匀基线</h3>
<table><thead><tr><th>布局</th><th>平均完整栏位</th><th>P(≥1 栏完整)</th><th>P(三栏全完整)</th></tr></thead><tbody>
{rows_lay_h}
</tbody></table>
<div class="links"><a href="2026355-settlement.md">355复盘与356完整分析</a><a href="2026355-settlement.json">355机器结算</a><a href="2026356-candidate.json">356候选JSON</a></div>
</section>

<section class="card"><h2>边界与来源</h2>
<p>2026355 结果来自用户截图（只有号码与生肖，没有期号和时间）与同源第三方年度历史接口，<strong>不是官方或监管认证</strong>，也不是两次独立确认。本候选是探索性人工方案，非预注册、非概率承诺、不构成任何投注建议；类别命中率在同一份历史上估计又用来排序，没有样本外地位。</p>
<div class="links"><a href="2026356-candidate.json">356候选JSON</a><a href="2026356-freeze-record.json">356冻结记录（非预注册）</a><a href="2026356-analysis-audit.json">356机器审计</a><a href="2026356-source-355.json">355来源记录</a><a href="2026356-source-crosscheck.json">355第三方核对</a><a href="2026356-user-input-audit.csv">录入审计CSV</a><a href="2026355-candidate.json">355候选（含修订1/修订2，保留）</a><a href="2026355-strategy-correction.json">355策略纠正记录</a><a href="2026356.sha256">本版SHA-256</a></div>
</section></body></html>
"""
(OBS / '2026356-index.html').write_text(page, encoding='utf-8')
print('356 index written')

# ---------------------------------------------------------------- observations/index.html
p = OBS / 'index.html'
ix = rd(p)
if '2026356条件候选' not in ix:
    i = ix.index('<p>走势图已更新至')
    old_p = ix[i:ix.index('</p>', i) + 4]
    new_p = ('<p>走势图已更新至2026355；该期号码与生肖转录自用户2026-12-22的截图（图上只有号码与生肖，没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026355、时间 2026-12-21 21:32:32，号码与生肖一致，'
             '但这不是官方或监管认证。2026356现展示为2026-12-22的条件候选（探索性、事后、非预注册），沿用修订2 的档位规则（码表按春节纪元识别、状态类按期聚类）。'
             '355及更早的候选、结算与SHA清单分别留存，未回写。</p>')
    ix = ix.replace(old_p, new_p)
    card = f"""<section class="card">
<h2>2026356条件候选（探索性人工方案；非官方；沿用修订2 规则）</h2>
<p><strong>当前候选：</strong>六肖池馬、虎、羊、狗、猴、豬；Top馬；A虎、B羊、C狗、D猴；二肖虎＋羊；三肖虎＋狗＋猴；展示馬、虎、羊、狗、猴；豬替补。与355相比 牛、兔、鼠 退出，虎、羊、猴 进入，替补 猴→豬；规则未变，变的是355开奖后的状态。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['universe_codes_sorted'])}</code></p>
<p class="muted">分档：T1 五码肖 馬（355出1球）→ T2 连≥2·单球 虎、羊、狗 → T3 并列档（猴、豬 上期出现但非T2；蛇 缺席1期，不可排序，按自身长期基线取 猴 展示、豬 替补）→ T4 缺席2期 兔、鼠、鷄 → T5 缺席5期 龍。期望命中身份数（均匀7/49，按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}。走前向回放2399个期对：档位规则{wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀{wlk['uniform_null_mean']:.4f}。虎同时在二肖与三肖、馬是Top单点，是集中风险。</p>
<ul><li><a href="2026356-index.html">356说明页</a> · <a href="2026355-settlement.md">355复盘与356完整分析</a> · <a href="2026356-candidate.json">候选JSON</a> · <a href="2026356-analysis-audit.json">机器审计</a> · <a href="2026356-freeze-record.json">冻结记录（非预注册）</a> · <a href="2026356.sha256">SHA-256</a></li></ul>
</section>
<section class="card">
<h2>2026355结果与结算</h2>
<p>用户截图：05虎 12羊 21狗 20豬 42牛 01馬 + 06牛（牛出两球，K=6；与354重复虎、羊、狗、馬、牛 5 个身份）。355候选（修订2）：Top馬命中（01）；二肖狗＋牛 <b>2/2</b>（21；42、06）；三肖狗＋兔＋鼠 1/3；展示 3/5 身份、21码命中4个（期望3.00）；六肖池 3/6 身份、25码命中4个（期望3.57）；替补猴未中。漏掉 虎、羊、豬。</p>
<p class="muted">这一期失手在“漏谁”而不是命中数：展示 3/5 对 K=6 期望 2.50、号码 4/21 对期望 3.00；虎、羊 当时属不可排序的并列档，豬 属缺席2–3期低概率档。41期已发布名单：展示均值{tr['display_identity_hits_mean']:.2f}（均匀{tr['uniform_null_mean']:.2f}，t={pa['t']:+.2f}），Top {100*tr['top_hit_rate']:.0f}%，二肖完整{100*tr['pair_full_rate']:.1f}%、三肖完整{100*tr['triple_full_rate']:.1f}%。详见说明页。</p>
<ul><li><a href="2026355-settlement.md">355复盘与356分析</a> · <a href="2026355-settlement.json">机器结算</a> · <a href="2026356-source-355.json">355来源记录</a> · <a href="2026356-source-crosscheck.json">第三方核对</a> · <a href="2026355-candidate.json">355候选（保留）</a></li></ul>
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
if '2026356条件候选' not in o:
    block = f"""## 2026356条件候选（当前展示；探索性、非预注册；沿用修订2 规则）

- 六肖池馬、虎、羊、狗、猴、豬；Top馬；A=虎、B=羊、C=狗、D=猴；二肖虎＋羊；三肖虎＋狗＋猴；展示馬、虎、羊、狗、猴；豬替补。展示21码／池25码。
- 规则未变（修订2 的档位规则），只是 355 开奖后状态改变：T1 五码肖馬（355出1球，连2）；T2 连≥2·单球 虎、羊（连2）、狗（连3）；T3 并列档 猴、豬（上期出现非T2）与 蛇（缺席1期），不可排序，按自身四码长期基线取 猴 展示、豬 替补；T4 缺席2期 兔、鼠、鷄；T5 缺席5期 龍。
- 类别命中率（2406行、2399个同纪元期对，按期聚类）：连≥2·单球 49.41%（t +3.24）、缺席2–3期 45.16%（t −3.11）、缺席≥4期 42.41%（t −4.86）、五码肖合计 {100*fivep['rate']:.2f}%（结构55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）、并列档两类 46.89%/46.31%（不可分）。
- 期望命中身份数（均匀7/49按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}；走前向回放2399个期对：档位规则{wlk['rule_mean_ownbase_tiebreak']:.4f} vs 均匀{wlk['uniform_null_mean']:.4f}，**不构成预测优势**。
- [说明页](2026356-index.html) · [355复盘与356完整分析](2026355-settlement.md) · [候选JSON](2026356-candidate.json) · [机器审计](2026356-analysis-audit.json) · [冻结记录（非预注册）](2026356-freeze-record.json) · [SHA](2026356.sha256)。

## 355结算与失手复盘

05虎、12羊、21狗、20豬、42牛、01馬 + 06牛（用户截图，图上无期号与时间；第三方年度接口同源，非官方认证）。牛出两球 → K=6；与354重复虎、羊、狗、馬、牛 5 个身份。355候选（修订2）：Top馬 1/1 命中（01）；二肖狗＋牛 **2/2**（21；42、06）；三肖狗＋兔＋鼠 1/3（狗）；展示 3/5 身份、21码中4（期望3.00）；六肖池 3/6 身份、25码中4（期望3.57）；替补猴未中。漏掉 虎、羊、豬。同日被取代的修订1（鷄在C位、兔替补）本期得分相同。近41期（2026309–2026355）展示命中均值{tr['display_identity_hits_mean']:.2f} vs 均匀{tr['uniform_null_mean']:.2f}（t={pa['t']:+.2f}）；Top {100*tr['top_hit_rate']:.0f}%；二肖完整{100*tr['pair_full_rate']:.1f}%、三肖完整{100*tr['triple_full_rate']:.1f}%；最近8期偏低属普通波动（t={p8['t']:+.2f}）。

- [355复盘](2026355-settlement.md) · [机器结算](2026355-settlement.json) · [355来源记录](2026356-source-355.json) · [第三方核对](2026356-source-crosscheck.json) · [录入审计](2026356-user-input-audit.csv)。

"""
    old_head = '## 2026355条件候选（当前展示；探索性、非预注册；修订2·策略已纠正）'
    assert old_head in o
    o = o.replace(old_head, block + '## 2026355条件候选（历史候选；已按355结算）', 1)
    Path(p).write_text(o, encoding='utf-8')
    print('observations/README.md patched')

# ---------------------------------------------------------------- root README.md
p = ROOT / 'README.md'
r = rd(p)
if '## 2026356条件候选' not in r:
    i = r.index('这是GitHub Pages静态站点。')
    j = r.index('\n', i)
    new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
                '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
                '[2026356候选与355复盘](https://fffsw.github.io/zodiac-trend/observations/2026356-index.html)。'
                '走势图已追加用户截图提供的355结果（05虎、12羊、21狗、20豬、42牛、01馬 + 06牛；牛出两球 K=6；第三方年度历史'
                '接口在期号、顺序、生肖与时间上一致，与2406期历史文件同源，非官方认证），日期标作手工未核验；原始CSV不覆盖。'
                '2026356为新一轮探索性人工候选（2026-12-22），沿用修订2 的档位规则，不保证命中，也不是可信赛前时间戳。')
    r = r[:i] + new_lead + r[j:]
    anchor = '## 历史数据'
    assert r.count(anchor) == 1
    hist = ('## 历史数据（2406期，2020130–2026355）\\n\\n'
            '- [observations/macaujc2-history-2020130-2026355.csv](observations/macaujc2-history-2020130-2026355.csv)：**2406 期**（2020130–2026355，含355追加行；355来自用户截图）；'
            '此前 2405 期版本 [macaujc2-history-2020130-2026354.csv](observations/macaujc2-history-2020130-2026354.csv) 与 2404 期版本 '
            '[macaujc2-history-2020130-2026353.csv](macaujc2-history-2020130-2026353.csv) 保留不覆盖。\\n')
    k = r.index(anchor)
    e = r.index('## 2026355条件候选', k)
    r = r[:k] + hist + r[r.index('\n', r.index('来源与清理说明见', k)) + 1:e] + r[e:]
    r = r.replace('## 历史数据说明（2403期基表）（2403期，2020130–2026352）', '## 历史数据说明（2403期基表）')
    block = f"""## 2026356条件候选（当前展示；沿用修订2 规则）

- 六肖池**馬、虎、羊、狗、猴、豬**；Top**馬**；A虎/B羊/C狗/D猴；二肖**虎＋羊**；三肖**虎＋狗＋猴**；展示五肖**馬、虎、羊、狗、猴**；**豬**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['universe_codes_sorted'])}`。
- **规则未变**（修订2 的五档：T1 五码肖 → T2 连≥2·单球 → T3 并列档不可排序 → T4 缺席2–3期 → T5 缺席≥4期；并列档内按各生肖自身四码长期基线取位）。356 之所以换人，是 355 开奖后状态改变：馬(连2,1球) 留 T1；虎、羊 升入 T2（连2·单球），狗 连3·单球；猴、豬 落入 T3（上期出现但非 T2），蛇 T3（缺席1期）；兔、鼠、鷄 降 T4（缺席2期）；龍 T5（缺席5期）。T3 取位：猴 47.69% > 豬 47.57% > 蛇 45.72%。
- 类别命中率（2406行、2399个同纪元期对，按期聚类）：连≥2·单球 49.41%（t +3.24）、缺席2–3期 45.16%（t −3.11）、缺席≥4期 42.41%（t −4.86）、五码肖合计 {100*fivep['rate']:.2f}%（结构55.39%，t {fivep['clustered_t_vs_structural']:+.2f}）、并列档两类 46.89%／46.31% 不可分。
- 期望命中身份数（均匀7/49按码数精确）：展示{exc['display_uniform_7_of_49_by_code_count']:.2f}、池{exc['pool_uniform_7_of_49_by_code_count']:.2f}；走前向回放2399个期对：档位规则{wlk['rule_mean_ownbase_tiebreak']:.4f} / 页面顺序破并列{wlk['rule_mean_page_tiebreak']:.4f} / 均匀{wlk['uniform_null_mean']:.4f}——**任何排序规则的增益约 +0.1 个身份，不构成预测优势**。
- 集中风险：虎 同时是 A 位、二肖与三肖成员（虎不开则两栏同时不完整）；狗、猴 也在三肖内；馬 是 Top 单点（五码肖每期约44.6%不开）。
- [356说明页](observations/2026356-index.html) · [355复盘与356完整分析](observations/2026355-settlement.md) · [候选JSON](observations/2026356-candidate.json) · [机器审计](observations/2026356-analysis-audit.json) · [冻结记录（非预注册）](observations/2026356-freeze-record.json) · [SHA清单](observations/2026356.sha256)。

## 2026355已发布候选结算与失手复盘

- 用户截图结果：`05虎、12羊、21狗、20豬、42牛、01馬 + 06牛`（图上只有号码与生肖；第三方年度接口给出期号2026355与 2026-12-21 21:32:32，与仓库历史同源，非官方认证）。牛出两球（42平码、06特码）→ 去重身份 **K=6**；与354重复 虎、羊、狗、馬、牛 5 个身份。
- 355候选（修订2）结算：Top馬 **命中**（01）1/1；二肖狗＋牛 **2/2 全中**（21狗；42、06皆牛）3球；三肖狗＋兔＋鼠 1/3（狗）；展示五肖 **3/5** 身份、21码命中 `01 06 21 42` 4个（均匀期望3.00）；六肖池 3/6 身份、25码命中4个（期望3.57）；替补猴未中。漏掉 虎、羊、豬。同日被取代的修订1（鷄在C位、兔替补）本期得分完全相同。
- **失手原因**：命中数在正常范围（3/5 对 K=6 期望2.50；4/21 对期望3.00；二肖栏41期第11次完整）。失手在“漏谁”——虎、羊 当时属不可排序的并列档（与缺席1期一类差0.58pp、聚类t 0.32），豬 属缺席2–3期低概率档。Top 两连中是 55.39% 结构概率下的 0.31 事件，不应加码。
- **近41期审计（2026309–2026355）**：展示五肖身份命中均值 **{tr['display_identity_hits_mean']:.2f}**（均匀基线 {tr['uniform_null_mean']:.2f}，差 {pa['diff']:+.2f}，t={pa['t']:+.2f}）；Top {100*tr['top_hit_rate']:.0f}%；二肖完整 {100*tr['pair_full_rate']:.1f}%、三肖完整 {100*tr['triple_full_rate']:.1f}%、三肖0命中 {100*tr['triple_zero_rate']:.1f}%；六肖池 {tr['pool_identity_hits_mean']:.2f}（均匀 {tr['pool_uniform_mean']:.2f}）；展示号码 {tr['display_number_hits_mean']:.2f}（均匀 {tr['display_number_uniform_mean']:.2f}）；最近8期偏低（{p8['diff']:+.2f}，t={p8['t']:+.2f}）在噪声内。
- [355复盘与356完整分析](observations/2026355-settlement.md) · [机器结算](observations/2026355-settlement.json) · [355来源记录](observations/2026356-source-355.json) · [第三方核对](observations/2026356-source-crosscheck.json) · [录入审计](observations/2026356-user-input-audit.csv) · [355候选（保留）](observations/2026355-candidate.json) · [355策略纠正记录](observations/2026355-strategy-correction.json)。

"""
    head = '## 2026355条件候选（当前展示；修订2·策略已纠正）'
    assert r.count(head) == 1
    r = r.replace(head, block + '## 2026355条件候选（历史候选；已按355结算）', 1)
    Path(p).write_text(r, encoding='utf-8')
    print('README.md patched')

# ---------------------------------------------------------------- pre-registration/README.md
p = ROOT / 'pre-registration' / 'README.md'
pr = rd(p)
if '2026356条件候选登记' not in pr:
    head = '## 2026355条件候选登记（非预注册；修订2）'
    assert pr.count(head) == 1
    blk = (f"## 2026356条件候选登记（非预注册）\n\n"
           f"- 截点2026355，目标2026356；六肖馬、虎、羊、狗、猴、豬；Top馬；二虎＋羊；三虎＋狗＋猴；展示馬、虎、羊、狗、猴；豬替补；展示21码／池25码。\n"
           f"- 未创建2026356方法预注册：沿用同日修订2 的档位规则（规则在 2026354 结果公布后、修订1 修正时写下），本版只更新状态，"
           f"无样本外地位；走前向回放显示档位规则与页面顺序破并列、与均匀基线三者无实质差别（{wlk['rule_mean_ownbase_tiebreak']:.4f} vs {wlk['rule_mean_page_tiebreak']:.4f} vs {wlk['uniform_null_mean']:.4f}）。"
           f"[候选](../observations/2026356-candidate.json) · [机器审计](../observations/2026356-analysis-audit.json) · [355复盘与356分析](../observations/2026355-settlement.md) · [355结算](../observations/2026355-settlement.json)。\n"
           f"- 355及更早的候选、结算、冻结记录与SHA清单均未覆盖。\n\n")
    pr = pr.replace(head, blk + head.replace('（非预注册；修订2）', '（历史登记；已按355结算）'), 1)
    Path(p).write_text(pr, encoding='utf-8')
    print('pre-registration/README.md patched')

# ---------------------------------------------------------------- archive README
(OBS / 'archive' / '2026356-release' / 'README.md').write_text(f"""# 2026356 发布档案索引

每天固定追加：走势图加一行新结果、结算上一期候选、发布下一期探索性候选。本版不覆盖任何更早的候选、纠正记录、冻结记录或 SHA 清单。

## 2026355 结果与结算

- 来源：用户截图（`observations/archive/2026356-sources/2026355-result-user-screenshot.png`，仅号码-生肖，无期号与时间），第三方年度历史接口给出期号 2026355、2026-12-21 21:32:32，同源相符（非官方认证）。
- 结果：`05虎 12羊 21狗 20豬 42牛 01馬 + 06牛`；牛出两球 → K=6；与 354 重复 虎、羊、狗、馬、牛 5 个身份。
- 结算记录：[../../2026355-settlement.json](../../2026355-settlement.json) · [复盘与356分析](../../2026355-settlement.md)
- 355 候选（修订2）结算：Top馬 1/1 命中（01）；二肖狗＋牛 **2/2**；三肖 1/3；展示 3/5 身份、4/21 码；池 3/6 身份、4/25 码；替补猴未中。同日被取代的修订1 得分相同。

## 2026356 候选（沿用修订2 档位规则，未改规则）

- 展示：馬、虎、羊、狗、猴；替补 豬；Top 馬；A虎 B羊 C狗 D猴；二肖 虎＋羊；三肖 虎＋狗＋猴。
- [候选JSON](../../2026356-candidate.json) · [冻结记录（非预注册）](../../2026356-freeze-record.json) · [机器审计](../../2026356-analysis-audit.json) · [说明页](../../2026356-index.html) · [SHA-256](../../2026356.sha256)
- 生成脚本：[../../2026356-reanalysis.py](../../2026356-reanalysis.py) · [../../2026356-render.py](../../2026356-render.py) · [../../2026356-frontend-qc.js](../../2026356-frontend-qc.js)

## 发布前线上文件快照

- [live-files-at-355-close/](live-files-at-355-close/)：收到 355 结果前、提交 `a83bb3f` 时线上四个文件的逐字节副本；校验清单 [live-files-at-355-close.sha256](live-files-at-355-close.sha256)。

## 数据文件

- [../../2026356-all7-draws.csv](../../2026356-all7-draws.csv)：2026 年 1086 期（含 355 追加行）。
- [../../macaujc2-history-2020130-2026355.csv](../../macaujc2-history-2020130-2026355.csv)：全量 2406 期（含 355 追加行）；2405 期及更早版本保留不覆盖。
""", encoding='utf-8')
print('archive README written')
