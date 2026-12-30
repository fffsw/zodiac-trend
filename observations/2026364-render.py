#!/usr/bin/env python3
"""Render the 2026364 release:
  zodiac_trend.html                           patched (2026363 row + 2026363 decision key holding 364 picks)
  observations/2026363-settlement.md          363复盘 (Top hit, display 2/5) + K7-aftermath update (362->363 lands K=5)
                                              + market-audit retest (2407) + rule-set confirmation + 364 candidate
  observations/2026364-index.html             364 candidate page
  observations/index.html                     head + current card replaced (364 card + 363 settlement card)
  observations/README.md                      364 section inserted; 363 section marked settled
  README.md                                   lead + history counts + 364 section
  pre-registration/README.md                  364 registration section inserted
  observations/archive/2026364-release/README.md
Inputs (all produced by 2026364-reanalysis.py unless noted):
  observations/2026364-candidate.json         next-candidate record (target 2026364)
  observations/2026364-analysis-audit.json    states/ranking at 364, track record (49 lists)
  observations/2026363-settlement.json        363 settlement
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OBS = ROOT / 'observations'
CHART = ROOT / 'zodiac_trend.html'

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZI = {z: i for i, z in enumerate(Z)}


def rd(name):
    return json.loads((OBS / name).read_text(encoding='utf-8'))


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
        'overlap': gs.get('display_previous_identity_overlap', []),
    }


sel = _norm(rd('2026364-candidate.json')['selection'])
s = rd('2026363-settlement.json')
audit = rd('2026364-analysis-audit.json')

tr = audit['track_record_published_lists']
fivep = audit['five_code_pooled']
stt = audit['state_after_2026363']
rng = audit['ranking_at_2026364']
exc = audit['expected_identities_hit_2026363']
fa = audit['failure_audit_multi_period']
k7 = audit['k7_aftermath_analysis']
mdim = audit['multi_dim_market_audit']
rp = audit['rule_replays_by_prevK']
lay_cur = audit['layout_baselines'][0]

st = s['settlement']
d_hits = sum(1 for r in fa['d_slot_revision2']['record'] if r['D_in_next'])
d_n = len(fa['d_slot_revision2']['record'])
exp_disp = exc['display_uniform_7_of_49_by_code_count']
exp_pool = exc['pool_uniform_7_of_49_by_code_count']
rp_all = rp['all']['rev7']; rp_all6 = rp['all']['rev6']; rp_null = rp['all']['rev7']['null']
rp_k7 = rp['after_K7']['rev7']; rp_k4 = rp['after_K4']['rev7']; rp_k4_null = rp['after_K4']['rev7']['null']
h7e = rp['after_K7_halves']['rev7_early']['diff']; h7l = rp['after_K7_halves']['rev7_late']['diff']
ts = fa['tier_slots_of_published_columns']
lc0 = fa['layout_counterfactual']['L0_prior_coverage']
lc2 = fa['layout_counterfactual']['L2_revision3']
gapc = mdim['gap_continuous_nonfive']


def slot_of(z):
    if z == sel['top_zodiac']:
        return 'Top'
    for lbl in ('A', 'B', 'C', 'D'):
        if sel[lbl] == z:
            return lbl
    if z == sel['reserve_zodiac']:
        return '替补'
    return '—'


state_rows = ''
for z in Z:
    sv = stt[z]
    state_rows += (f"| {z} | {slot_of(z)} | {sv['tier_name']} | {sv['subklass3']} | {sv['streak']} | "
                   f"{sv['absence_len']} | {sv['balls_in_2026363']} | {'中' if sv['in_2026363'] else '未中'} | "
                   f"{sv['freq10']} |\n")

rank_rows = ''
for x in rng:
    rank_rows += (f"| {x['rank']} | {x['zodiac']} | {x['tier']} | {x['subklass3']} "
                  f"({x['subklass3_rate']:.4f}) | {x['streak']} | {x['absence_len']} | "
                  f"{x['balls_in_2026363']} | {x['freq10']} |\n")

gap_line = '、'.join(f"gap{k} {v['rate']:.4f}" for k, v in gapc.items() if k != 'present')
k7dist = k7['next_K_distribution_after_K7']
k7dist_line = '；'.join(f"K={kk} {k7dist[kk]}期" for kk in sorted(k7dist, key=int))

# =============================================================== chart patch
def rep(tag, old, new):
    global html
    n = html.count(old)
    assert n == 1, f'{tag}: expected 1 match of {old[:80]!r}, got {n}'
    html = html.replace(old, new, 1)
    print(f'patched {tag}')


html = CHART.read_text(encoding='utf-8')
if '[2026363,' not in html:
    old_row = '[2026362,"12/28",[11,22,8,42,3,16],[8,9,11,1,4,3],49,6]'
    rep('chart row', old_row,
        old_row + ',[2026363,"12/29",[37,40,46,25,1,9],[6,3,9,6,6,10],7,0]')
    rep('chart header',
        '新澳门 2026096–2026362 · 267期数据',
        '新澳门 2026096–2026363 · 268期数据')
    rep('chart banner',
        '人工方案展示 · 363条件候选（依据362）·六肖含替补·无摇号',
        '人工方案展示 · 364条件候选（依据363）·六肖含替补·无摇号')
    old_tail = ('"2026362":{"U":[6,1,4,8,0,2],"top":6,"A":1,"B":4,"C":8,"D":0,'
                '"pair":[6,1],"triple":[6,4,8],"top_overlap_mode":"coverage"}}; let COLS=100')
    new_tail = ('"2026362":{"U":[6,1,4,8,0,2],"top":6,"A":1,"B":4,"C":8,"D":0,'
                '"pair":[6,1],"triple":[6,4,8],"top_overlap_mode":"coverage"},\n'
                '  "2026363":{"U":[6,3,9,0,1,4],"top":6,"A":3,"B":9,"C":0,"D":1,'
                '"pair":[6,3],"triple":[6,9,0],"top_overlap_mode":"coverage"}}; let COLS=100')
    rep('site decision 2026363', old_tail, new_tail)
    rep('decision ledger comment',
        'const MANUAL_SITE_DECISIONS_V50={',
        '// 2026363键：364条件候选（2026-12-29），修订7统一排序（上期363为K=5，修订8的K4分支休眠；无新修订；pair=Top+A、triple=Top+B+C 布局不变）。\n'
        '// Top馬，A兔，B鷄，C鼠，D牛，龍替补；二肖馬＋兔，三肖馬＋鷄＋鼠；依据见observations/2026363-settlement.md（363复盘、K=7之后走势更新含362→363落K=5边界、多维市面审计复测2407期对、规则集确认与364分析同文）。363结果由用户截图转录、第三方年度接口相符，非官方认证。\n'
        'const MANUAL_SITE_DECISIONS_V50={')
    rep('userProvidedManual',
        '|| r[0]===2026362;',
        '|| r[0]===2026362 || r[0]===2026363;')
    rep('rowDateShown',
        "|| r[0]===2026362) ? '手工未核验'",
        "|| r[0]===2026362 || r[0]===2026363) ? '手工未核验'")
    print('chart patched: 268 rows')
else:
    print('chart already patched (268 rows)')

CHART.write_text(html, encoding='utf-8')
print('wrote zodiac_trend.html (268 rows)')

# ================================================================== settlement.md
md = f"""# 2026363复盘 · K=7之后走势更新（落K=5） · 多维审计复测（2407期对） · 2026364条件候选（规则集不变）

## 1. 2026363开奖

`37馬 40兔 46鷄 25馬 01馬 09狗 + 07鼠`（期号 2026363；号码与生肖转录自用户截图，第三方年度接口给出时间 2026-12-29 21:32:32、号码与生肖一致，与仓库历史文件同源，非官方或监管认证）。五个不同身份 → **K=5**；五码肖馬占三球（37、25、01）；特码 07鼠。与362重复的身份为 **馬、兔、鷄**（{s['actual_repeated_identity_count_from_362']} 个）。

## 2. 363候选逐项结算（修订7统一排序；机器档 `2026363-settlement.json`）

被结算的是363名单（`2026363-candidate.json`，K=7截点统一排序）：Top馬；A牛、B龍、C猴、D鼠；替补虎；二肖馬＋牛；三肖馬＋龍＋猴。

| 项目 | 结果 | 对照 |
|---|---|---|
| Top 馬 | **命中**（主球三见 37/25/01；特码为 07鼠） | 五码结构优势 5/49 |
| 二肖 馬＋牛 | 1/2（馬） | — |
| 三肖 馬＋龍＋猴 | 1/3（馬） | — |
| 展示五肖 | 2/5（馬、鼠） | 均匀期望 {exp_disp:.4f} 个身份 |
| 展示21码 | 命中 4 个 `01 07 25 37` | 均匀期望 3.00 |
| 六肖池 | 2/6（替补虎未中） | 均匀期望 {exp_pool:.4f} |
| 六肖池25码 | 命中 4 个 | 均匀期望 3.57 |
| 池外开出 | 兔、鷄、狗 | 池内未开：牛、龍、猴、虎 |

**完整栏 1 个**（仅 Top）。失利集中在展示其余四位：A牛（连4单球后363缺席）、B龍、C猴（362回归后次期缺席）与替补虎全落空；D位鼠以特码命中。值得注意的量差：展示身份数 2/5 低于均匀期望（2.4408），但号码数 4/21 高于期望（3.00）——全部来自馬的三球集中。池外开出的兔、鷄在362截点的状态为回归2期以上（殿后区），363连开第二期后升入364排序前列（见 §6），属事后回看，不改写当时名单。

## 3. 失利归因（363）

- **Top连续两期命中（362特码、363三球）撑住一栏，但二三肖共因结构使两栏只得1/3与1/2**：馬命中只完成第一肖，A牛与B龍/C猴的落空直接决定二三肖不完整。
- **展示2/5的构成**：命中为 Top馬 与 D位鼠；A牛是最长连开（4期单球）后转缺席的那一位，B龍/C猴是362的回归者次期回落，替补虎（gap1）连缺两期。排序键的方向（连开单球优先、刚回归次之）在这一期没有兑现——单期方差，非键的方向性证据（见 §4/§8）。
- **D位**：鼠命中后，修订2口径 D位记录为 {d_hits}/{d_n}（354–359连漏6期后于360、362、363命中）。D位本身不进排序键。
- **K=7之后落K=5**：362（K7）→363（K5）。K7截点统一排序本期身份分低于期望、号码分高于期望，两项并看与均匀无显著出入，不构成改规则触发点。

## 4. K=7之后走势更新（2414 行；2407 个同纪元期对）

口径：长历史 2414 行（2020130–2026363），同纪元可判定相邻期对 2407 个；K = 上期不同身份数。K=7 事件 **{k7['events']} 次，占 {k7['share_of_history']*100:.2f}%**；K7 之后再现 K7 的概率 **{k7['P_next_is_K7_after']*100:.2f}%**（全体基线 {k7['P_next_is_K7_overall']*100:.2f}%）。K7 后下期 K 分布：{k7dist_line}。最新一期 362→363 由 K=7 落到 K=5（分布内常见落点，非边界异常）。

按上期 K 分层走前向回放（样本内、条件率同源估计，无样本外地位）：

- **全体 2407 期对**：修订7 {rp_all['mean']:.4f} vs 修订6 {rp_all6['mean']:.4f} vs 均匀 {rp_null:.4f}（差 +{rp_all['diff']:.4f}，噪声内）。
- **K=7 之后（n={rp_k7['n']}）**：修订7 {rp_k7['mean']:.4f} vs 均匀 {rp_k7['null']:.4f}，前后半程差值 {h7e:+.4f}/{h7l:+.4f} 同正——在场身份在K7后略增幅，属样本内描述，不声称样本外优势。
- **K=4 之后（n={rp_k4['n']}）**：修订7 {rp_k4['mean']:.4f} vs 均匀 {rp_k4_null:.4f}，仍在零线下；修订8 的 K4 广义类分支跨半程约零（见修订8纠正记录），保留为 K4 截点的排序替换、不作增益宣称，K5截点不启用（分支只对K4）。

## 5. 多维市面审计复测（2407 期对；只审计不进排序）

用更新后的 2414 行历史复测上一轮的全部维度，结论方向不变：

- **遗漏长度单调衰减**（非五码条件再现率）：{gap_line}；上期在场组与上期在场子类的层级保持。追最冷（gap越大越该出）与数据相反，gap≥4 维持最后档。
- **连期与球数**：连≥2 单球身份再现率仍居非五码前列，球数越多再现率不升反降——与修订7档内键（连≥2单球优先、多球靠后）方向一致，未见新拆分能稳定单调且样本足够者。
- **回归间隔**：刚回归1期（s1ret1）高于回归≥2期（s1ret2p），方向与既有档位一致。
- **频次三窗口（10/20/30）、家禽野兽、五行、六冲、号码结构（奇偶/大小/波色）、folk十分区（天肖/地肖/阴阳/单笔双笔/红蓝绿肖/吉美凶丑/黑中白边/男女肖/季节组/三合/六合）**：复测仍全部平坦（组间差在聚类噪声内；逐项表见 `2026364-analysis-audit.json` 的 `multi_dim_market_audit`），继续只审计、不进排序键。
- **五码肖缺席拆分（修订7）复测**：fgap 单调方向在 2407 期对上保持，修订7 保留；更新后的三级子类率见 §6 状态表。

## 6. 规则集确认（本轮无新修订）

现行规则集 = **修订7统一排序**（K≠4上期时启用；含五码缺席按缺席长拆分、gap≥3降并列档）＋**修订8 K=4分支**（上期K=4时以宽义类排序替换，跨半程约零、不宣称优势）＋布局 pair=Top+A、triple=Top+B+C。

本轮不改规则：363 单期（Top命中而展示2/5）与 362 单期（修订8展示4/5、二肖完整）方向不一致，任何一期都不足以验证或证伪分支；分支取舍依据大样本分层回放（§4）。364截点上期为 K=5，统一排序启用，K4分支休眠。治理记录：`2026361-strategy-correction.json`（修订7）、`2026361-revision8-correction.json`（修订8）。

**状态表（截至 2026363，行为页序）：**

| 生肖 | 槽位 | 档位 | 三级子类 | 连 | 缺 | 363球数 | 363 | 近10频 |
|---|---|---|---|---|---|---|---|---|
{state_rows}
**排序（ranking_at_2026364）：**

| 名次 | 生肖 | 档 | 三级子类（率） | 连 | 缺 | 363球数 | 近10频 |
|---|---|---|---|---|---|---|---|
{rank_rows}
## 7. 2026364条件候选（探索性、事后、非预注册；截点为K=5之后）

- 六肖池 **馬、兔、鷄、鼠、牛、龍**；Top**馬**；A**兔**、B**鷄**、C**鼠**、D**牛**；替补**龍**；二肖**馬＋兔**；三肖**馬＋鷄＋鼠**。
- 展示21码：`{codes(sel['display_codes_sorted'])}`
- 六肖池25码：`{codes(sel['pool_codes_sorted'])}`
- 与363相比：保留馬、牛、鼠；退出龍、猴；新增兔、鷄（两人363池外连开后升入前列）；替补虎→龍；二肖馬＋牛→馬＋兔；三肖馬＋龍＋猴→馬＋鷄＋鼠。规则仍为修订7统一排序（K5截点），非新修订。
- **结构明示**：展示与363开奖重合 4 个身份（馬、兔、鷄、鼠）——363present的四位中，马为五码在场且连2三球、兔鷄为连2单球、鼠为刚回归1期，属状态排序在K5截点的前列输出，完整披露，不包装成重号优势。
- 集中风险：二三肖共因全是 Top馬（结构均匀概率见审计 `layout_baselines`：P_top {lay_cur['P_top']:.4f}、P_pair {lay_cur['P_pair']:.4f}、P_triple {lay_cur['P_triple']:.4f}）。
- 49期已发布名单：展示均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}，Top命中 {tr['top_hit_rate']*100:.1f}%，二肖完整 {tr['pair_full_rate']*100:.1f}%、三肖完整 {tr['triple_full_rate']*100:.1f}%（分布 {tr['distribution_display_hits']}）；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席1位 {ts['gap1']['hits']}/{ts['gap1']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}；49期反事实：旧布局完整栏 {lc0['completed_columns_total']}/全空 {lc0['zero_column_lists']} → 现布局 {lc2['completed_columns_total']}/{lc2['zero_column_lists']}（363两布局同为仅Top一栏）。

## 8. 局限与边界

- 探索性、事后、非预注册；条件率与回放均为同一 2414 行历史的样本内描述，**不声称预测优势**。
- 363结果来自用户截图（图上只有号码与生肖、无期号时间）＋第三方年度接口同源核对，非官方认证；364名单为条件候选，假设发布时尚未开奖，非可信时间戳。
- 单期（含362、363）不能验证或证伪任何排序分支；K4分支与统一排序的取舍依据是大样本分层回放，见 `2026364-analysis-audit.json`。
- 既往候选、结算、冻结记录与SHA清单均未回写。
"""
(OBS / '2026363-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2026363-settlement.md')

# ================================================================== index page
page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>2026363复盘 · 2026364条件候选（规则集不变）</title>
<style>
body{{font-family:system-ui,'PingFang SC','Microsoft YaHei',sans-serif;max-width:900px;margin:24px auto;padding:0 16px;line-height:1.75;color:#222}}
table{{border-collapse:collapse;margin:10px 0}}td,th{{border:1px solid #bbb;padding:4px 10px;text-align:center}}
code{{background:#f0f0f0;padding:1px 5px}} .note{{color:#555;font-size:.92em}}
</style></head><body>
<h1>2026363复盘：Top命中三球、展示2/5 → 2026364条件候选（统一排序；K4分支休眠）</h1>
<p>2026363 开奖（2026-12-29）：37馬 40兔 46鷄 25馬 01馬 09狗 + 07鼠，五个身份 <b>K=5</b>，馬占三球，与362重复 馬、兔、鷄。号码与生肖转录自用户截图，第三方年度接口时间 2026-12-29 21:32:32 相符，非官方认证。363 结算：Top馬 <b>命中</b>（主球三见）、二肖馬＋牛 1/2、三肖馬＋龍＋猴 1/3、展示 <b>2/5</b>（馬、鼠）、21码中4个、六肖池2/6、替补虎未中；D位鼠以特码命中，池外开出兔、鷄、狗。完整栏仅Top一栏。</p>
<p class="note">走势更新（2414行/2407期对）：K=7事件 {k7['events']} 次（{k7['share_of_history']*100:.2f}%），其后再现K7概率 {k7['P_next_is_K7_after']*100:.2f}%（基线 {k7['P_next_is_K7_overall']*100:.2f}%），362→363落K=5为分布内常见落点。分层回放（样本内）：全体修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}（前后半 {h7e:+.4f}/{h7l:+.4f}）；K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f} 仍在零线下——修订8的K4分支理由在此，本轮K=5截点分支休眠。多维审计复测（2407期对）：遗漏单调衰减（{gap_line}）、频次三窗口/家禽野兽/五行/六冲/号码结构/folk十分区仍全平坦，只审计不进键。</p>
<h2>2026364条件候选（探索性、事后、非预注册；上期K=5，统一排序）</h2>
<p><strong>当前候选：</strong>六肖池馬、兔、鷄、鼠、牛、龍；Top馬；A兔、B鷄、C鼠、D牛；替补龍；二肖馬＋兔；三肖馬＋鷄＋鼠；展示馬、兔、鷄、鼠、牛。与363相比：龍、猴退出，兔、鷄进入，鼠由D升C，替补虎→龍。展示与363开奖重合4个身份（馬兔鷄鼠），系K=5截点状态排序输出，已明示披露。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<h3>状态表（截至2026363）</h3>
<table><tr><th>生肖</th><th>槽位</th><th>档位</th><th>三级子类</th><th>连</th><th>缺</th><th>363球数</th><th>363</th><th>近10频</th></tr>
"""
for z in Z:
    sv = stt[z]
    page += (f"<tr><td>{z}</td><td>{slot_of(z)}</td><td>{sv['tier_name']}</td><td>{sv['subklass3']}</td>"
             f"<td>{sv['streak']}</td><td>{sv['absence_len']}</td><td>{sv['balls_in_2026363']}</td>"
             f"<td>{'中' if sv['in_2026363'] else '未中'}</td><td>{sv['freq10']}</td></tr>\n")
page += f"""</table>
<p class="note">性质：事后、探索性、无样本外地位，不声称预测优势（全体回放与修订6差在噪声内；K7后样本内描述）。二三肖共因全是 Top馬。机器档见下。</p>
<ul><li><a href="2026364-candidate.json">候选JSON</a> · <a href="2026364-analysis-audit.json">机器审计</a> · <a href="2026363-settlement.json">363结算</a> · <a href="2026363-settlement.md">363复盘完整分析</a> · <a href="2026364-freeze-record.json">冻结记录</a> · <a href="2026361-strategy-correction.json">修订7</a> · <a href="2026361-revision8-correction.json">修订8</a></li></ul>
</body></html>
"""
(OBS / '2026364-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026364-index.html')

# ============================================================ observations/index.html
def repf(path, tag, old, new):
    p = Path(path)
    h = p.read_text(encoding='utf-8')
    n = h.count(old)
    assert n == 1, f'{tag}: expected 1 match, got {n} in {p}'
    p.write_text(h.replace(old, new, 1), encoding='utf-8')
    print(f'patched {tag}')


p = OBS / 'index.html'
html = p.read_text(encoding='utf-8')
i = html.find('<p>走势图已更新至2026362')
assert i != -1, 'obs index head start'
j = html.find('</p>', i) + 4
new_head = ('<p>走势图已更新至2026363；该期号码与生肖转录自用户2026-12-29的截图（图上只有号码与生肖，'
            '没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026363、时间 '
            '2026-12-29 21:32:32，号码与生肖一致，但这不是官方或监管认证。363候选（统一排序，K=7截点）展示2/5'
            '（Top馬命中三球、二肖1/2、三肖1/3，替补虎未中），复盘、K=7之后走势更新与多维审计复测（2407期对）见下；'
            '2026364现展示为2026-12-29的条件候选（探索性、事后、非预注册），规则集不变'
            '（上期K=5启用修订7统一排序，修订8的K4分支休眠，记录于 2026361-strategy-correction.json 与 2026361-revision8-correction.json）。'
            '363及更早的候选、结算与SHA清单分别留存，未回写。</p>')
html = html[:i] + new_head + html[j:]

s_i = html.find('<h2>2026363条件候选（探索性人工方案；非官方；规则集不变，K4分支休眠）</h2>')
assert s_i != -1, 'obs index current card'
sec_start = html.rfind('<section class="card">', 0, s_i)
sec_end = html.find('</section>', s_i) + len('</section>')
new_cards = f'''<section class="card">
<h2>2026364条件候选（探索性人工方案；非官方；规则集不变，K4分支休眠）</h2>
<p><strong>当前候选：</strong>六肖池馬、兔、鷄、鼠、牛、龍；Top馬；A兔、B鷄、C鼠、D牛；二肖馬＋兔；三肖馬＋鷄＋鼠；展示馬、兔、鷄、鼠、牛；龍替补。与363相比 龍、猴 退出、兔、鷄 进入，鼠由D升C，替补虎→龍；<b>仍用修订7统一排序</b>（上期363为K=5；修订8的K4宽义类分支休眠，单期胜负不改规则），pair=Top+A、triple=Top+B+C 布局不变。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="muted">触发：363 K=5（37馬 40兔 46鷄 25馬 01馬 09狗 + 07鼠，馬占三球）→ 截点为K5之后状态，统一排序启用。363 结算：Top馬命中、二肖1/2、三肖1/3、展示2/5、替补虎未中，池外开兔鷄狗；展示与363重合4个身份（馬兔鷄鼠）系K5截点状态输出，已披露。走前向回放2407个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（与修订6差 {rp_all['diff']-rp_all6['diff']:+.4f}，噪声内；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}），<b>不构成预测优势</b>。</p>
<ul><li><a href="2026364-index.html">364说明页</a> · <a href="2026363-settlement.md">363复盘与364完整分析</a> · <a href="2026364-candidate.json">候选JSON</a> · <a href="2026364-analysis-audit.json">机器审计</a> · <a href="2026364-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026363结果与结算（Top中三球，展示2/5，仅Top一栏；统一排序）</h2>
<p>用户截图：37馬 40兔 46鷄 25馬 01馬 09狗 + 07鼠（五身份 <b>K=5</b>，馬占三球；与362重复 馬、兔、鷄；特码07鼠）。363候选：Top馬 <b>命中</b>；二肖馬＋牛 1/2；三肖馬＋龍＋猴 1/3；展示 <b>2/5</b>（馬、鼠）、21码中4个（期望3.00，马三球集中）；六肖池 2/6、25码中4个（期望3.57）；替补虎未中；D位鼠以特码命中。开出的兔、鷄、狗全在池外。</p>
<p class="muted">49期已发布名单：展示均值{tr['display_identity_hits_mean']:.3f}（均匀{tr['uniform_null_mean']:.3f}），Top {tr['top_hit_rate']*100:.1f}%，二肖完整{tr['pair_full_rate']*100:.1f}%、三肖完整{tr['triple_full_rate']*100:.1f}%；槽位——五码位{ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位{ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']}撑住，并列位{ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位{ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位{d_hits}/{d_n}（363D位鼠命中）；49期反事实 完整栏{lc0['completed_columns_total']}/全空{lc0['zero_column_lists']} → 现布局{lc2['completed_columns_total']}/{lc2['zero_column_lists']}。K=7之后走势更新、多维审计复测（2407期对）见 2026364-index.html 与 2026363-settlement.md。</p>
<ul><li><a href="2026363-settlement.md">363复盘与364分析</a> · <a href="2026363-settlement.json">机器结算</a> · <a href="2026364-source-363.json">363来源记录</a> · <a href="2026364-source-crosscheck.json">第三方核对</a> · <a href="2026363-candidate.json">363候选（保留）</a></li></ul>
</section>'''
html = html[:sec_start] + new_cards + html[sec_end:]
p.write_text(html, encoding='utf-8')
print('patched observations/index.html')

# ============================================================ observations/README.md
old_h = '## 2026363条件候选（当前展示；非预注册；规则集不变，修订8 K4分支休眠）'
new_block = f'''## 2026364条件候选（当前展示；非预注册；规则集不变，修订8 K4分支休眠）

- 六肖池馬、兔、鷄、鼠、牛、龍；Top馬；A=兔、B=鷄、C=鼠、D=牛；二肖馬＋兔；三肖馬＋鷄＋鼠；展示馬、兔、鷄、鼠、牛；龍替补。展示21码／池25码。
- **规则集不变（本轮无新修订）**：修订7统一排序（五码缺席按缺席长拆分、gap≥3降并列档）＋修订8 K=4分支（上期K=4时启用）。364截点上期363为K=5，统一排序启用、K4分支休眠；363单期（Top命中而展示2/5）与362单期方向不一致，均不作改规则依据，分支取舍依据分层回放（K4后统一排序 {rp_k4['mean']:.4f} vs 均匀 {rp_k4_null:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}，样本内描述）。市面维度复测（2407期对）仍全平坦、只审计不进键。事后、探索性、不声称预测优势。
- 触发：363 K=5 → 馬（五码在场·连2三球）Top、兔（连2·单球）A、鷄（连2·单球）B、鼠（s1ret1）C、牛（gap1）D、龍（gap1）替补；猴（gap1）、豬（gap1）、狗（s1ret2p）、虎/羊（gap2）、蛇（gap2_3）殿后。展示与363重合4个身份（馬兔鷄鼠）已披露，系K5截点排序输出。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2407个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（修订6 {rp_all6['mean']:.4f}，差在噪声内），**不构成预测优势**。共因全是 Top：馬不开则二三肖同空。
- [说明页](2026364-index.html) · [363复盘与364完整分析](2026363-settlement.md) · [候选JSON](2026364-candidate.json) · [机器审计](2026364-analysis-audit.json) · [冻结记录（非预注册）](2026364-freeze-record.json)。

## 2026363已按363结算（展示2/5；Top命中三球，历史记录）

- 结果 `37馬 40兔 46鷄 25馬 01馬 09狗 + 07鼠`（K=5，K7之后落K5；馬占三球；用户截图，第三方年度接口同源，非官方认证）。363候选（统一排序）：Top馬命中、二肖馬＋牛 1/2、三肖馬＋龍＋猴 1/3、展示 **2/5**（馬、鼠；21码中4个，期望3.00）、六肖池 **2/6**（25码中4个，期望3.57）、替补虎未中；D位鼠命中；池外开兔、鷄、狗；完整栏仅Top。
- 49期（2026309–2026363）量化：展示均值{tr['display_identity_hits_mean']:.3f} vs 均匀{tr['uniform_null_mean']:.3f}；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}；49期反事实 旧布局完整栏{lc0['completed_columns_total']}/全空{lc0['zero_column_lists']} → 现布局{lc2['completed_columns_total']}/{lc2['zero_column_lists']}。

## 2026363条件候选（历史记录；规则集不变，K7截点）'''
repf(OBS / 'README.md', 'obs readme current section', old_h, new_block)

# ============================================================ root README.md
p = ROOT / 'README.md'
h = p.read_text(encoding='utf-8')
i = h.find('这是GitHub Pages静态站点。')
assert i != -1
j = h.find('\n\n', i)
new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
            '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
            '[2026364候选与363复盘](https://fffsw.github.io/zodiac-trend/observations/2026364-index.html)。'
            '走势图已追加用户截图提供的363结果（37馬、40兔、46鷄、25馬、01馬、09狗 + 07鼠；只有5个不同身份 → K=5，'
            '馬占三球；第三方年度历史接口在期号、顺序、生肖与时间 2026-12-29 21:32:32 上一致，与2414期历史文件同源，非官方认证），日期标作手工未核验；'
            '原始CSV不覆盖。363候选（统一排序，K=7截点）展示2/5（Top馬命中三球，仅Top一栏完整），多维审计在2407期对上复测后规则集不变：'
            '364上期为K=5启用修订7统一排序，修订8的K4分支休眠（2026-12-29；分类排序无样本外优势已披露），不保证命中，也不是可信赛前时间戳。')
assert h.count(h[i:j]) == 1, 'root lead count'
h = h.replace(h[i:j], new_lead, 1)

old_hist = '## 历史数据（2413期，2020130–2026362）'
if h.count(old_hist) == 1:
    h = h.replace(old_hist, '## 历史数据（2414期，2020130–2026363）', 1)
    print('patched root hist head')
else:
    print(f'root hist head count={h.count(old_hist)} (skipped)')

lines = h.split('\n')
for idx, ln in enumerate(lines):
    if 'macaujc2-history-2020130-2026362.csv' in ln and ln.startswith('- '):
        lines[idx] = ('- [observations/macaujc2-history-2020130-2026363.csv](observations/macaujc2-history-2020130-2026363.csv)：'
                      '**2414 期**（2020130–2026363，含363追加行；363来自用户截图）；此前 2413 期版本 '
                      '[macaujc2-history-2020130-2026362.csv](observations/macaujc2-history-2020130-2026362.csv) 及更早版本保留不覆盖。')
        print('patched root csv bullet')
        break
h = '\n'.join(lines)

import csv as _csv
rows = list(_csv.DictReader(open(OBS / 'macaujc2-history-2020130-2026363.csv', encoding='utf-8')))
Ks = []
repeats = []
for a, b in zip(rows, rows[1:]):
    za = {a[f'zodiac_{k}'] for k in range(1, 8)}
    zb = {b[f'zodiac_{k}'] for k in range(1, 8)}
    Ks.append(len(za))
    repeats.append(len(za & zb))
mean_k = sum(Ks) / len(Ks)
mean_rep = sum(repeats) / len(repeats)
n4 = sum(1 for k in Ks[:-1] if k == 4)
p44 = sum(1 for k, nx in zip(Ks, Ks[1:]) if k == 4 and nx == 4) / n4 if n4 else 0
n7 = sum(1 for k in Ks[:-1] if k == 7)
p77 = sum(1 for k, nx in zip(Ks, Ks[1:]) if k == 7 and nx == 7) / n7 if n7 else 0
share4 = 100 * sum(1 for k in Ks if k == 4) / len(Ks)
share7 = 100 * sum(1 for k in Ks if k == 7) / len(Ks)
new_stat = (f'- 统计口径（2414 期）：每期不同生肖均值 {mean_k:.4f}；相邻期重肖均值 {mean_rep:.4f}；四码肖上一期出现→次期再现约 46~47%、'
            f'缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 {share4:.2f}%、其后 K=4 连锁概率 {p44*100:.2f}%，'
            f'恰为7个身份（K=7）占 {share7:.2f}%、其后 K=7 连锁概率 {p77*100:.2f}%（均为样本内观察，见复盘）。')
done = False
lines = h.split('\n')
for idx, ln in enumerate(lines):
    if ln.startswith('- 统计口径（2413 期）'):
        lines[idx] = new_stat
        done = True
        print('patched root stat bullet')
        break
assert done, 'root stat bullet not found'
h = '\n'.join(lines)

old_sec = '## 2026363条件候选（当前展示；规则集不变，K4分支休眠）'
new_sec = f'''## 2026364条件候选（当前展示；规则集不变，K4分支休眠）

- 六肖池**馬、兔、鷄、鼠、牛、龍**；Top**馬**；A兔/B鷄/C鼠/D牛；二肖**馬＋兔**；三肖**馬＋鷄＋鼠**；展示五肖**馬、兔、鷄、鼠、牛**；**龍**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['pool_codes_sorted'])}`。
- **规则集不变（无新修订）**：修订7统一排序（五码缺席按缺席长拆分、gap≥3降并列档）＋修订8 K=4分支；364上期为K=5，统一排序启用、K4分支休眠，pair=Top+A、triple=Top+B+C 不变。363单期（Top三球命中、展示2/5）与362单期方向不一致，不作改规则依据；folk分区与频次三窗口在2407期对上复测仍平坦，不进排序。事后、探索性、不声称预测优势。
- 与363相比：保留馬、牛、鼠；去掉龍、猴；新增兔、鷄；替补虎→龍；二肖馬牛→馬兔；三肖馬龍猴→馬鷄鼠。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2407个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（修订6 {rp_all6['mean']:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}）——**不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开则二三肖同空；展示与363开奖重合 4 个身份（馬兔鷄鼠）系K5截点状态排序的输出，已完整披露，不包装成重号优势。
- [364说明页](observations/2026364-index.html) · [363复盘与364完整分析](observations/2026363-settlement.md) · [候选JSON](observations/2026364-candidate.json) · [机器审计](observations/2026364-analysis-audit.json) · [冻结记录（非预注册）](observations/2026364-freeze-record.json) · [SHA清单](observations/2026364.sha256)。

## 2026363已按363结算（展示2/5；Top命中三球，历史记录）

- 用户截图结果：`37馬、40兔、46鷄、25馬、01馬、09狗 + 07鼠`（图上只有号码与生肖；第三方年度接口给出期号2026363与 2026-12-29 21:32:32，与仓库历史同源，非官方认证）。五个不同身份 → **K=5**（K7之后落K5）；馬占三球（37、25、01）；与362重复 馬、兔、鷄；特码07鼠。
- 363候选结算：Top馬 命中（二肖馬＋牛 1/2、三肖馬＋龍＋猴 1/3，完整栏仅Top）；展示五肖 **2/5**（馬、鼠）、21码中4个（期望3.00，马三球集中）；六肖池 **2/6**、25码中4个（期望3.57）；替补虎未中；D位鼠以特码命中——开出的 兔、鷄、狗 全在池外。
- 49期（2026309–2026363）量化：展示均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}（363命中）；49期反事实：旧布局完整栏 {lc0['completed_columns_total']}/全空 {lc0['zero_column_lists']}，现布局 {lc2['completed_columns_total']}/{lc2['zero_column_lists']}。K=7之后走势更新与多维审计复测（2407期对）见 [observations/2026363-settlement.md](observations/2026363-settlement.md)。

## 2026363条件候选（历史记录；规则集不变，K7截点）'''
assert h.count(old_sec) == 1, 'root current section'
h = h.replace(old_sec, new_sec, 1)
p.write_text(h, encoding='utf-8')
print('patched README.md')

# ============================================================ pre-registration README
old_pr = '## 2026363条件候选登记（非预注册；规则集不变）'
new_pr = f'''## 2026364条件候选登记（非预注册；规则集不变）

- 截点2026363，目标2026364；六肖馬、兔、鷄、鼠、牛、龍；Top馬；二馬＋兔；三馬＋鷄＋鼠；展示馬、兔、鷄、鼠、牛；龍替补；展示21码／池25码。
- 未创建2026364方法预注册：规则集不变（修订7统一排序＋修订8 K=4分支；364上期K=5，分支休眠、统一排序启用，无新修订；记录于 2026361-strategy-correction.json 与 2026361-revision8-correction.json），属363结果公布后的条件候选，无样本外地位；整体回放修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（与修订6差噪声内）、K7后样本内 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}，明确不声称预测优势；市面维度（频次三窗口/遗漏追冷/家禽野兽/五行/六冲/号码结构/folk十分区）复测平坦，不进排序。[候选](../observations/2026364-candidate.json) · [机器审计](../observations/2026364-analysis-audit.json) · [363复盘与364分析](../observations/2026363-settlement.md)。
- 363及更早的候选、结算、冻结记录与SHA清单均未覆盖。

## 2026363条件候选登记（非预注册；规则集不变；已按363结算）'''
repf(ROOT / 'pre-registration' / 'README.md', 'pr current head', old_pr, new_pr)

# ============================================================ archive release README
arc_dir = OBS / 'archive' / '2026364-release'
arc_dir.mkdir(parents=True, exist_ok=True)
arc_readme = f'''# 2026364 发布快照（2026363 关闭时刻的线上文件）

本目录存放 **2026363 关闭时刻**（2026-12-29，2026363 发布后、2026364 未上线前读取）的线上关键文件副本，供回溯核对；文件未被 2026364 覆盖（2026364 是新的追加发布）。

## 快照内容

- `live-files-at-363-close/`：2026363 发布后的 zodiac_trend.html、observations/index.html、observations/README.md、README.md、pre-registration/README.md。
- `live-files-at-363-close.sha256`：快照文件的 sha256（生成后全量校验通过）。

## 2026363 结果与 2026364 候选（本发布）

- 2026363：`37馬 40兔 46鷄 25馬 01馬 09狗 + 07鼠`（K=5，K7之后落K5，馬占三球；用户截图转录，第三方年度接口同源，非官方认证）。363候选（统一排序，K=7截点）：Top馬命中、二肖馬＋牛 1/2、三肖馬＋龍＋猴 1/3、展示 2/5、六肖池 2/6、替补虎未中；完整栏仅Top。
- K=7之后走势更新（362→363落K=5边界）、多维市面审计复测（2407期对：遗漏单调衰减，folk十分区与频次三窗口仍平坦、只审计不进键）与规则集确认（无新修订；K5截点统一排序、K4分支休眠） → [../../2026363-settlement.md](../../2026363-settlement.md)。
- 2026364 候选：Top馬；展示 馬、兔、鷄、鼠、牛；龍替补；二肖馬＋兔；三肖馬＋鷄＋鼠；六肖池 馬、兔、鷄、鼠、牛、龍。详见 [../../2026364-index.html](../../2026364-index.html)。

## 边界

- 快照非官方认证；2026364 为事后探索性候选（非预注册），不声称预测优势。
'''
(arc_dir / 'README.md').write_text(arc_readme, encoding='utf-8')
print('wrote observations/archive/2026364-release/README.md')

# ================================================================== verify
h = CHART.read_text(encoding='utf-8')
assert h.count('[2026363,') >= 1
assert '新澳门 2026096–2026363 · 268期数据' in h
assert '364条件候选（依据363）' in h
# 2026363 decision entry: pool indices 馬=6,兔=3,鷄=9,鼠=0,牛=1,龍=4
assert '"2026363":{"U":[6,3,9,0,1,4],"top":6,"A":3,"B":9,"C":0,"D":1,"pair":[6,3],"triple":[6,9,0]' in h
print('verified chart')

print('render ok')
