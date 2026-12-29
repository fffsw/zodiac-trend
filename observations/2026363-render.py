#!/usr/bin/env python3
"""Render the 2026363 release:
  zodiac_trend.html                           patched (2026362 row + 2026362 decision key holding 363 picks)
  observations/2026362-settlement.md          362复盘 (revision 8 scored; revision 7 counterfactual) + K7 update
                                              + market-audit retest (2406) + rule-set confirmation + 363 candidate
  observations/2026363-index.html             363 candidate page
  observations/index.html                     head + current card replaced (363 card + 362 settlement card)
  observations/README.md                      363 section inserted; 362 section marked settled
  README.md                                   lead + history counts + 363 section
  pre-registration/README.md                  363 registration section inserted
  observations/archive/2026363-release/README.md
Inputs (all produced by 2026363-reanalysis.py unless noted):
  observations/2026363-candidate.json         next-candidate record (target 2026363)
  observations/2026363-analysis-audit.json    states/ranking at 363, track record (48 lists)
  observations/2026362-settlement.json        362 settlement (revision 8; revision-7 counterfactual inside)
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


sel = _norm(rd('2026363-candidate.json')['selection'])
s = rd('2026362-settlement.json')
audit = rd('2026363-analysis-audit.json')

tr = audit['track_record_published_lists']
fivep = audit['five_code_pooled']
stt = audit['state_after_2026362']
rng = audit['ranking_at_2026363']
exc = audit['expected_identities_hit_2026362']
fa = audit['failure_audit_multi_period']
k7 = audit['k7_aftermath_analysis']
mdim = audit['multi_dim_market_audit']
rp = audit['rule_replays_by_prevK']
lay_cur = audit['layout_baselines'][0]

st = s['settlement']
cf = s['superseded_revision7_counterfactual']['settlement']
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
                   f"{sv['absence_len']} | {sv['balls_in_2026362']} | {'中' if sv['in_2026362'] else '未中'} | "
                   f"{sv['freq10']} |\n")

rank_rows = ''
for x in rng:
    rank_rows += (f"| {x['rank']} | {x['zodiac']} | {x['tier']} | {x['subklass3']} "
                  f"({x['subklass3_rate']:.4f}) | {x['streak']} | {x['absence_len']} | "
                  f"{x['balls_in_2026362']} | {x['freq10']} |\n")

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
if '[2026362,' not in html:
    old_row = '[2026361,"12/27",[5,31,24,6,17,12],[2,0,7,1,2,7],30,1]'
    rep('chart row', old_row,
        old_row + ',[2026362,"12/28",[11,22,8,42,3,16],[8,9,11,1,4,3],49,6]')
    rep('chart header',
        '新澳门 2026096–2026361 · 266期数据',
        '新澳门 2026096–2026362 · 267期数据')
    rep('chart banner',
        '人工方案展示 · 362条件候选（依据361）·六肖含替补·无摇号',
        '人工方案展示 · 363条件候选（依据362）·六肖含替补·无摇号')
    old_tail = ('"2026361":{"U":[6,9,11,0,1,2],"top":6,"A":9,"B":11,"C":0,"D":1,'
                '"pair":[6,9],"triple":[6,11,0],"top_overlap_mode":"coverage"}}; let COLS=100')
    new_tail = ('"2026361":{"U":[6,9,11,0,1,2],"top":6,"A":9,"B":11,"C":0,"D":1,'
                '"pair":[6,9],"triple":[6,11,0],"top_overlap_mode":"coverage"},\n'
                '  "2026362":{"U":[6,1,4,8,0,2],"top":6,"A":1,"B":4,"C":8,"D":0,'
                '"pair":[6,1],"triple":[6,4,8],"top_overlap_mode":"coverage"}}; let COLS=100')
    rep('site decision 2026362', old_tail, new_tail)
    rep('decision ledger comment',
        'const MANUAL_SITE_DECISIONS_V50={',
        '// 2026362键：363条件候选（2026-12-29），修订7统一排序（上期362为K=7，修订8的K4分支休眠；无新修订；pair=Top+A、triple=Top+B+C 布局不变）。\n'
        '// Top馬，A牛，B龍，C猴，D鼠，虎替补；二肖馬＋牛，三肖馬＋龍＋猴；依据见observations/2026362-settlement.md（362复盘含修订8结算与修订7反事实、K=7走势更新、多维市面审计复测2406期对、规则集确认与363分析同文）。362结果由用户截图转录、第三方年度接口相符，非官方认证。\n'
        'const MANUAL_SITE_DECISIONS_V50={')
    rep('userProvidedManual',
        '|| r[0]===2026361;',
        '|| r[0]===2026361 || r[0]===2026362;')
    rep('rowDateShown',
        "|| r[0]===2026361) ? '手工未核验'",
        "|| r[0]===2026361 || r[0]===2026362) ? '手工未核验'")
    print('chart patched: 267 rows')
else:
    print('chart already patched (267 rows)')

CHART.write_text(html, encoding='utf-8')
print('wrote zodiac_trend.html (267 rows)')

# ================================================================== settlement.md
md = f"""# 2026362复盘 · K=7走势更新 · 多维审计复测（2406期对） · 2026363条件候选（规则集不变）

## 1. 2026362开奖

`11猴 22鷄 08豬 42牛 03龍 16兔 + 49馬`（期号 2026362；号码与生肖转录自用户截图，第三方年度接口给出时间 2026-12-28 21:32:32、号码与生肖一致，与仓库历史文件同源，非官方或监管认证）。七个身份全不同 → **K=7**；与361重复的身份只有 **牛**（{s['actual_repeated_identity_count_from_361']} 个）；特码 49馬 为绿色波。362 是修订8首期，其截点为361（K=4）之后，名单为开奖前替换修订7而来（见 §2 反事实）。

## 2. 362候选逐项结算（修订8；机器档 `2026362-settlement.json`）

被结算的是开奖前已更换的修订8名单（`2026362-candidate-rev8.json`）：Top馬；A鷄、B豬、C鼠、D牛；替补虎；二肖馬＋鷄；三肖馬＋豬＋鼠。

| 项目 | 结果 | 对照 |
|---|---|---|
| Top 馬 | **命中**（特码 49馬） | 五码结构优势 5/49 |
| 二肖 馬＋鷄 | **完整 2/2** | — |
| 三肖 馬＋豬＋鼠 | 2/3（馬、豬） | — |
| 展示五肖 | **4/5**（馬、鷄、豬、牛） | 均匀期望 {exp_disp:.4f} 个身份 |
| 展示21码 | 命中 4 个 `08 22 42 49` | 均匀期望 3.00 |
| 六肖池 | 4/6（替补虎未中） | 均匀期望 {exp_pool:.4f} |
| 六肖池25码 | 命中 4 个 | 均匀期望 3.57 |
| 池外开出 | 猴、龍、兔 | 池内未开：鼠、虎 |

**完整栏 2/2**（Top 与二肖）。唯一展示落空是 D位鼠（连开359–361后于362缺席）；这也是修订8名单里按上期K=4放送的排序把一个刚连开三期的身份放在展示末位、结果断档的样本。替补虎（gap1）落空。

**已披露的反事实（非结算对象）**：被开奖前替换的修订7名单（`2026362-candidate.json`，保留不覆盖）在同一开奖下的得分为：Top馬 命中、二肖馬＋鼠 1/2、三肖馬＋牛＋虎 2/3、展示 2/5（馬、牛）、六肖池 3/6（含替补龍命中）、池码中 3 个（`03 42 49`），漏在池外的身份多出鷄、豬。即修订8本期高于修订7——这是用户要求更换后承诺披露的对照（见 `2026361-revision8-correction.json`），单期结果**不能**验证修订8：其 K=4 截点回放前后半程 `+0.0162/−0.0081`，约等于均匀零线（本册复测见 §4）。两份名单口径与文件均未回写。

## 3. 失利归因（362）

- **命中部分来自结构、部分来自运气**：Top馬命中使 Top 与二肖同开（共因，马不开则两栏同空）；展示4/5高于单一均匀期望 2.4408，但这是 48 期已发布名单里第 9 张打到4个身份的名单（分布见 §7），单期不作规则证据。
- **落空在 D位与替补**：D=鼠断档（连3后缺席）、替补虎未中；池外三开 猴、龍、兔——其中猴、龍在363排序中升至前列（见 §6 状态表），属事后回看，不改写当时名单。
- **D位槽位**：D位牛命中后，修订2口径 D位记录为 {d_hits}/{d_n}（354–359连漏6期、360命中、361再漏、362命中）。D仍是展示里最弱的位置，但槽位本身不进排序键。
- **K=4之后落 K=7**：361（K=4）→362（K=7）。K=4截点迟迟不进入已测排序优势区（回放仍在零线附近），故363截点回到统一排序，修订8分支休眠（§6）。

## 4. K=7走势更新（2413 行；2406 个同纪元期对）

口径：长历史 2413 行（2020130–2026362），同纪元可判定相邻期对 2406 个；K = 上期不同身份数。K=7 事件 **{k7['events']} 次，占 {k7['share_of_history']*100:.2f}%**；K7 之后再现 K7 的概率 **{k7['P_next_is_K7_after']*100:.2f}%**（全体基线 {k7['P_next_is_K7_overall']*100:.2f}%）。K7 后下期 K 分布：{k7dist_line}。最新一期 361→362 由 K=4 落到 K=7（与 358→359 同型：K4后首期弹回K7）。

按上期 K 分层走前向回放（样本内、条件率同源估计，无样本外地位）：

- **全体 2406 期对**：修订7 {rp_all['mean']:.4f} vs 修订6 {rp_all6['mean']:.4f} vs 均匀 {rp_null:.4f}（差 +{rp_all['diff']:.4f}，噪声内）。
- **K=7 之后（n={rp_k7['n']}）**：修订7 {rp_k7['mean']:.4f} vs 均匀 {rp_k7['null']:.4f}，前后半程差值 {h7e:+.4f}/{h7l:+.4f} 同正——在场身份在K7后略增幅，与历史分层一致，但属样本内描述，不声称样本外优势。
- **K=4 之后（n={rp_k4['n']}）**：修订7 {rp_k4['mean']:.4f} vs 均匀 {rp_k4_null:.4f}，仍在零线下；修订8 的 K4 广义类分支当年跨半程约零（见修订8纠正记录），故该分支保留为 K4 截点的排序替换、但不作增益宣称，K7截点不启用。

## 5. 多维市面审计复测（2406 期对；只审计不进排序）

用更新后的 2413 行历史复测上一轮的全部维度，结论方向不变：

- **遗漏长度单调衰减**（非五码条件再现率）：{gap_line}；上期在场组 0.4747。追最冷（gap越大越该出）与数据相反，gap≥4 维持最后档。
- **连期与球数**：连≥2 单球身份再现率仍居非五码前列，球数越多（多球连开）再现率不升反降——与修订7档内键（连≥2单球优先、多球靠后）方向一致，未见新拆分能稳定单调且样本足够者。
- **回归间隔**：刚回归1期（s1ret1）高于回归≥2期（s1ret2p），方向与既有档位一致。
- **频次三窗口（10/20/30）、家禽野兽、五行、六冲、号码结构（奇偶/大小/波色）、folk十分区（天肖/地肖/阴阳/单笔双笔/红蓝绿/吉美凶丑/黑中白边/男女肖/季节组/三合/六合）**：复测仍全部平坦（组间差在聚类噪声内；逐项表见 `2026363-analysis-audit.json` 的 `multi_dim_market_audit`），继续只审计、不进排序键。
- **五码肖缺席拆分（修订7）复测**：fgap 单调方向在 2406 期对上保持，修订7 保留；更新后的三级子类率见 §6 状态表。

## 6. 规则集确认（本轮无新修订）

现行规则集 = **修订7统一排序**（K≠4上期时启用；含五码缺席按缺席长拆分、gap≥3降并列档）＋**修订8 K=4分支**（上期K=4时以宽义类排序替换，跨半程约零、不宣称优势）＋布局 pair=Top+A、triple=Top+B+C。

本轮不改规则：362 单期结果（修订8高于修订7的反事实）与修订8的跨半程回放（约零）互相矛盾的解释力都不足——单期不能验证、也不能证伪分支；分支的存在理由是 K4截点统一排序系统性低于零线（本次145期对复测仍然，见 §4），与单期输赢无关。363截点上期为 K=7，分支休眠，统一排序启用。治理记录：`2026361-strategy-correction.json`（修订7）、`2026361-revision8-correction.json`（修订8）。

**状态表（截至 2026362，行为页序）：**

| 生肖 | 槽位 | 档位 | 三级子类 | 连 | 缺 | 362球数 | 362 | 近10频 |
|---|---|---|---|---|---|---|---|---|
{state_rows}
**排序（ranking_at_2026363）：**

| 名次 | 生肖 | 档 | 三级子类（率） | 连 | 缺 | 362球数 | 近10频 |
|---|---|---|---|---|---|---|---|
{rank_rows}
## 7. 2026363条件候选（探索性、事后、非预注册；截点为K=7之后）

- 六肖池 **馬、牛、龍、猴、鼠、虎**；Top**馬**；A**牛**、B**龍**、C**猴**、D**鼠**；替补**虎**；二肖**馬＋牛**；三肖**馬＋龍＋猴**。
- 展示21码：`{codes(sel['display_codes_sorted'])}`
- 六肖池25码：`{codes(sel['pool_codes_sorted'])}`
- 与362（修订8名单）相比：保留馬、牛；退出鷄、豬、鼠（鼠降入展示D位）；新增龍、猴；替补虎不变；二肖馬＋鷄→馬＋牛；三肖馬＋豬＋鼠→馬＋龍＋猴。规则切回修订7统一排序（K7截点），非新修订。
- **结构明示**：展示与362开奖重合 4 个身份（馬、牛、龍、猴）——K=7截点下上期在场7个身份中4个按状态居前（馬五码在场、牛连4单球、龍/猴回归1期），系统一排序在K7状态的正常输出，继续完整披露，不包装成重号优势；K7后在场略占优仅为样本内分层描述（§4）。
- 集中风险：二三肖共因全是 Top馬（结构均匀概率见审计 `layout_baselines`：P_top {lay_cur['P_top']:.4f}、P_pair {lay_cur['P_pair']:.4f}、P_triple {lay_cur['P_triple']:.4f}）。
- 48期已发布名单未结算率：展示均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}，Top命中 {tr['top_hit_rate']*100:.1f}%，二肖完整 {tr['pair_full_rate']*100:.1f}%、三肖完整 {tr['triple_full_rate']*100:.1f}%（分布 {tr['distribution_display_hits']}）；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席1位 {ts['gap1']['hits']}/{ts['gap1']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}；48期反事实：旧布局完整栏 {lc0['completed_columns_total']}/全空 {lc0['zero_column_lists']} → 现布局 {lc2['completed_columns_total']}/{lc2['zero_column_lists']}（362两布局同为完整）。

## 8. 局限与边界

- 探索性、事后、非预注册；条件率与回放均为同一 2413 行历史的样本内描述，**不声称预测优势**。
- 362结果来自用户截图（图上只有号码与生肖、无期号时间）＋第三方年度接口同源核对，非官方认证；363名单为条件候选，假设发布时尚未开奖，非可信时间戳。
- 单期（含362）不能验证或证伪任何排序分支；K4分支与统一排序的取舍依据是大样本分层回放，见 `2026363-analysis-audit.json`。
- 既往候选、结算、冻结记录与SHA清单均未回写；362修订7文件按其当时状态保留为反事实审计记录。
"""
(OBS / '2026362-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2026362-settlement.md')

# ================================================================== index page
page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>2026362复盘 · 2026363条件候选（规则集不变）</title>
<style>
body{{font-family:system-ui,'PingFang SC','Microsoft YaHei',sans-serif;max-width:900px;margin:24px auto;padding:0 16px;line-height:1.75;color:#222}}
table{{border-collapse:collapse;margin:10px 0}}td,th{{border:1px solid #bbb;padding:4px 10px;text-align:center}}
code{{background:#f0f0f0;padding:1px 5px}} .note{{color:#555;font-size:.92em}}
</style></head><body>
<h1>2026362复盘：修订8展示4/5、完整2栏 → 2026363条件候选（统一排序；K4分支休眠）</h1>
<p>2026362 开奖（2026-12-28）：11猴 22鷄 08豬 42牛 03龍 16兔 + 49馬，七身份全不同 <b>K=7</b>，与361只重 牛。号码与生肖转录自用户截图，第三方年度接口时间 2026-12-28 21:32:32 相符，非官方认证。362 结算（修订8名单）：Top馬 <b>命中</b>（特码49馬）、二肖馬＋鷄 <b>完整</b>、三肖馬＋豬＋鼠 2/3、展示 <b>4/5</b>（馬、鷄、豬、牛）、21码中4个、六肖池4/6、替补虎未中；唯一展示落空 D位鼠连开三期后断档，池外开出猴、龍、兔。被开奖前替换的修订7名单同开奖下为展示2/5、六肖池3/6（披露的反事实，单期不验证任何分支）。</p>
<p class="note">K=7走势更新（2413行/2406期对）：K7事件 {k7['events']} 次（{k7['share_of_history']*100:.2f}%），其后再现K7概率 {k7['P_next_is_K7_after']*100:.2f}%（基线 {k7['P_next_is_K7_overall']*100:.2f}%）；K7后下期分布 {k7dist_line}。分层回放（样本内）：全体修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}（前后半 {h7e:+.4f}/{h7l:+.4f}）；K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f} 仍在零线下——修订8的K4分支理由在此，不因362单期改规则。多维审计复测（2406期对）：遗漏单调衰减（{gap_line}）、频次三窗口/家禽野兽/五行/六冲/号码结构/folk十分区仍全平坦，只审计不进键。</p>
<h2>2026363条件候选（探索性、事后、非预注册；上期K=7，统一排序）</h2>
<p><strong>当前候选：</strong>六肖池馬、牛、龍、猴、鼠、虎；Top馬；A牛、B龍、C猴、D鼠；替补虎；二肖馬＋牛；三肖馬＋龍＋猴；展示馬、牛、龍、猴、鼠。与362相比：鷄、豬退出，龍、猴进入，鼠由C降D，替补虎不变。展示与362开奖重合4个身份（馬牛龍猴），系K7截点状态排序的正常输出，已明示披露。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<h3>状态表（截至2026362）</h3>
<table><tr><th>生肖</th><th>槽位</th><th>档位</th><th>三级子类</th><th>连</th><th>缺</th><th>362球数</th><th>362</th><th>近10频</th></tr>
"""
for z in Z:
    sv = stt[z]
    page += (f"<tr><td>{z}</td><td>{slot_of(z)}</td><td>{sv['tier_name']}</td><td>{sv['subklass3']}</td>"
             f"<td>{sv['streak']}</td><td>{sv['absence_len']}</td><td>{sv['balls_in_2026362']}</td>"
             f"<td>{'中' if sv['in_2026362'] else '未中'}</td><td>{sv['freq10']}</td></tr>\n")
page += f"""</table>
<p class="note">性质：事后、探索性、无样本外地位，不声称预测优势（全体回放与修订6差 {rp_all['diff']:.4f}，噪声内；K7后样本内描述）。二三肖共因全是 Top馬。机器档见下。</p>
<ul><li><a href="2026363-candidate.json">候选JSON</a> · <a href="2026363-analysis-audit.json">机器审计</a> · <a href="2026362-settlement.json">362结算</a> · <a href="2026362-settlement.md">362复盘完整分析</a> · <a href="2026363-freeze-record.json">冻结记录</a> · <a href="2026361-strategy-correction.json">修订7</a> · <a href="2026361-revision8-correction.json">修订8</a></li></ul>
</body></html>
"""
(OBS / '2026363-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026363-index.html')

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
i = html.find('<p>走势图已更新至2026361')
assert i != -1, 'obs index head start'
j = html.find('</p>', i) + 4
new_head = ('<p>走势图已更新至2026362；该期号码与生肖转录自用户2026-12-28的截图（图上只有号码与生肖，'
            '没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026362、时间 '
            '2026-12-28 21:32:32，号码与生肖一致，但这不是官方或监管认证。362候选（修订8首期，开奖前更换）展示4/5'
            '（Top馬命中、二肖馬＋鷄完整、三肖2/3，替补虎未中），复盘、K=7走势更新与多维审计复测（2406期对）见下；'
            '2026363现展示为2026-12-29的条件候选（探索性、事后、非预注册），规则集不变'
            '（上期K=7启用修订7统一排序，修订8的K4分支休眠，记录于 2026361-strategy-correction.json 与 2026361-revision8-correction.json）。'
            '362及更早的候选、结算与SHA清单分别留存，未回写。</p>')
html = html[:i] + new_head + html[j:]

s_i = html.find('<h2>2026362条件候选（探索性人工方案；非官方；修订8 首期；K4 截点，开奖前已更换）</h2>')
assert s_i != -1, 'obs index current card'
sec_start = html.rfind('<section class="card">', 0, s_i)
sec_end = html.find('</section>', s_i) + len('</section>')
new_cards = f'''<section class="card">
<h2>2026363条件候选（探索性人工方案；非官方；规则集不变，K4分支休眠）</h2>
<p><strong>当前候选：</strong>六肖池馬、牛、龍、猴、鼠、虎；Top馬；A牛、B龍、C猴、D鼠；二肖馬＋牛；三肖馬＋龍＋猴；展示馬、牛、龍、猴、鼠；虎替补。与362相比 鷄、豬 退出、龍、猴 进入，鼠由C降至D，替补虎不变；<b>规则切回修订7统一排序</b>（上期362为K=7；修订8的K4宽义类分支休眠，单期胜负不改规则），pair=Top+A、triple=Top+B+C 布局不变。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="muted">触发：362 K=7（11猴 22鷄 08豬 42牛 03龍 16兔 + 49馬，七身份全不同，与361仅重牛）→ 截点为K7之后状态，统一排序启用。362 结算（修订8）：Top馬命中（特码49）、二肖完整、展示4/5、替补虎未中，池外开猴龍兔；展示与362重合4个身份（馬牛龍猴）系K7截点在场占优的输出，已披露。走前向回放2406个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（与修订6差 {rp_all['diff']-rp_all6['diff']:+.4f}，噪声内；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}），<b>不构成预测优势</b>。</p>
<ul><li><a href="2026363-index.html">363说明页</a> · <a href="2026362-settlement.md">362复盘与363完整分析</a> · <a href="2026363-candidate.json">候选JSON</a> · <a href="2026363-analysis-audit.json">机器审计</a> · <a href="2026363-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026362结果与结算（Top中、展示4/5、二肖完整；修订8首期）</h2>
<p>用户截图：11猴 22鷄 08豬 42牛 03龍 16兔 + 49馬（七身份 <b>K=7</b>，继361的K4之后；与361重复仅 牛；特码49馬）。362候选（修订8，开奖前由修订7更换）：Top馬 <b>命中</b>；二肖馬＋鷄 <b>完整2/2</b>；三肖馬＋豬＋鼠 2/3；展示 <b>4/5</b>（馬、鷄、豬、牛）、21码中4个（期望3.00）；六肖池 4/6、25码中4个（期望3.57）；替补虎未中；D位鼠断档（连开359–361后缺席），池外开出猴、龍、兔。修订7反事实同开奖展示2/5、六肖池3/6（已披露，单期不验证分支）。</p>
<p class="muted">48期已发布名单：展示均值{tr['display_identity_hits_mean']:.3f}（均匀{tr['uniform_null_mean']:.3f}），Top {tr['top_hit_rate']*100:.1f}%，二肖完整{tr['pair_full_rate']*100:.1f}%、三肖完整{tr['triple_full_rate']*100:.1f}%；槽位——五码位{ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位{ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']}撑住，并列位{ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位{ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位{d_hits}/{d_n}（362D位牛命中）；48期反事实 完整栏{lc0['completed_columns_total']}/全空{lc0['zero_column_lists']} → 现布局{lc2['completed_columns_total']}/{lc2['zero_column_lists']}。K=7走势更新、多维审计复测（2406期对）见 2026363-index.html 与 2026362-settlement.md。</p>
<ul><li><a href="2026362-settlement.md">362复盘与363分析</a> · <a href="2026362-settlement.json">机器结算</a> · <a href="2026363-source-362.json">362来源记录</a> · <a href="2026363-source-crosscheck.json">第三方核对</a> · <a href="2026362-candidate-rev8.json">362候选修订8（结算）</a> · <a href="2026362-candidate.json">362候选修订7（反事实保留）</a></li></ul>
</section>'''
html = html[:sec_start] + new_cards + html[sec_end:]
p.write_text(html, encoding='utf-8')
print('patched observations/index.html')

# ============================================================ observations/README.md
old_h = '## 2026362条件候选（当前展示；非预注册；修订8 首期；K4 截点，开奖前已由修订7更换）'
new_block = f'''## 2026363条件候选（当前展示；非预注册；规则集不变，修订8 K4分支休眠）

- 六肖池馬、牛、龍、猴、鼠、虎；Top馬；A=牛、B=龍、C=猴、D=鼠；二肖馬＋牛；三肖馬＋龍＋猴；展示馬、牛、龍、猴、鼠；虎替补。展示21码／池25码。
- **规则集不变（本轮无新修订）**：修订7统一排序（五码缺席按缺席长拆分、gap≥3降并列档）＋修订8 K=4分支（上期K=4时启用）。363截点上期362为K=7，统一排序启用、K4分支休眠；362单期（修订8优于修订7反事实）不作改规则依据，分支取舍依据分层回放（K4后统一排序 {rp_k4['mean']:.4f} vs 均匀 {rp_k4_null:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}，样本内描述）。市面维度复测（2406期对）仍全平坦、只审计不进键。事后、探索性、不声称预测优势。
- 触发：362 K=7 → 馬（五码在场）Top、牛（连4·单球）A、龍/猴（s1ret1）B/C、鼠（gap1）D、虎（gap1）替补；羊（gap1）、鷄/豬/兔（s1ret2p）、蛇（gap2_3）、狗（gap4p）殿后。展示与362重合4个身份（馬牛龍猴）已披露，系K7截点排序输出。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2406个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（修订6 {rp_all6['mean']:.4f}，差在噪声内），**不构成预测优势**。共因全是 Top：馬不开则二三肖同空。
- [说明页](2026363-index.html) · [362复盘与363完整分析](2026362-settlement.md) · [候选JSON](2026363-candidate.json) · [机器审计](2026363-analysis-audit.json) · [冻结记录（非预注册）](2026363-freeze-record.json)。

## 2026362已按362结算（展示4/5、二肖完整；修订8 首期，历史记录）

- 结果 `11猴 22鷄 08豬 42牛 03龍 16兔 + 49馬`（K=7，361K4之后弹回；与361仅重牛；用户截图，第三方年度接口同源，非官方认证）。362候选（修订8，开奖前替换修订7）：Top馬命中（特码49）、二肖馬＋鷄完整、三肖馬＋豬＋鼠 2/3、展示 **4/5**（馬、鷄、豬、牛；21码中4个，期望3.00）、六肖池 **4/6**（25码中4个，期望3.57）、替补虎未中；D位鼠断档；池外开猴、龍、兔；完整栏2个。修订7反事实：展示2/5、六肖池3/6。
- 48期（2026309–2026362）量化：展示均值{tr['display_identity_hits_mean']:.3f} vs 均匀{tr['uniform_null_mean']:.3f}；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}；48期反事实 旧布局完整栏{lc0['completed_columns_total']}/全空{lc0['zero_column_lists']} → 现布局{lc2['completed_columns_total']}/{lc2['zero_column_lists']}。

## 2026362条件候选（历史记录；修订8 首期，K4截点，开奖前由修订7更换）'''
repf(OBS / 'README.md', 'obs readme current section', old_h, new_block)

# ============================================================ root README.md
p = ROOT / 'README.md'
h = p.read_text(encoding='utf-8')
i = h.find('这是GitHub Pages静态站点。')
assert i != -1
j = h.find('\n\n', i)
new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
            '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
            '[2026363候选与362复盘](https://fffsw.github.io/zodiac-trend/observations/2026363-index.html)。'
            '走势图已追加用户截图提供的362结果（11猴、22鷄、08豬、42牛、03龍、16兔 + 49馬；七个不同身份 → K=7，'
            '361的K4之后弹回；第三方年度历史接口在期号、顺序、生肖与时间 2026-12-28 21:32:32 上一致，与2413期历史文件同源，非官方认证），日期标作手工未核验；'
            '原始CSV不覆盖。362候选（修订8首期，开奖前更换）展示4/5、二肖完整（Top馬命中），多维审计在2406期对上复测后规则集不变：'
            '363上期为K=7启用修订7统一排序，修订8的K4分支休眠（2026-12-29；分类排序无样本外优势已披露），不保证命中，也不是可信赛前时间戳。')
assert h.count(h[i:j]) == 1, 'root lead count'
h = h.replace(h[i:j], new_lead, 1)

old_hist = '## 历史数据（2412期，2020130–2026361）'
if h.count(old_hist) == 1:
    h = h.replace(old_hist, '## 历史数据（2413期，2020130–2026362）', 1)
    print('patched root hist head')
else:
    print(f'root hist head count={h.count(old_hist)} (skipped)')

lines = h.split('\n')
for idx, ln in enumerate(lines):
    if 'macaujc2-history-2020130-2026361.csv' in ln and ln.startswith('- '):
        lines[idx] = ('- [observations/macaujc2-history-2020130-2026362.csv](observations/macaujc2-history-2020130-2026362.csv)：'
                      '**2413 期**（2020130–2026362，含362追加行；362来自用户截图）；此前 2412 期版本 '
                      '[macaujc2-history-2020130-2026361.csv](observations/macaujc2-history-2020130-2026361.csv) 及更早版本保留不覆盖。')
        print('patched root csv bullet')
        break
h = '\n'.join(lines)

# recompute root stat bullet from the 2413-row history
import csv as _csv
rows = list(_csv.DictReader(open(OBS / 'macaujc2-history-2020130-2026362.csv', encoding='utf-8')))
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
new_stat = (f'- 统计口径（2413 期）：每期不同生肖均值 {mean_k:.4f}；相邻期重肖均值 {mean_rep:.4f}；四码肖上一期出现→次期再现约 46~47%、'
            f'缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 {share4:.2f}%、其后 K=4 连锁概率 {p44*100:.2f}%，'
            f'恰为7个身份（K=7）占 {share7:.2f}%、其后 K=7 连锁概率 {p77*100:.2f}%（均为样本内观察，见复盘）。')
done = False
lines = h.split('\n')
for idx, ln in enumerate(lines):
    if ln.startswith('- 统计口径（2412 期）'):
        lines[idx] = new_stat
        done = True
        print('patched root stat bullet')
        break
assert done, 'root stat bullet not found'
h = '\n'.join(lines)

old_sec = '## 2026362条件候选（当前展示；修订8 首期；K4 截点，开奖前更换）'
new_sec = f'''## 2026363条件候选（当前展示；规则集不变，K4分支休眠）

- 六肖池**馬、牛、龍、猴、鼠、虎**；Top**馬**；A牛/B龍/C猴/D鼠；二肖**馬＋牛**；三肖**馬＋龍＋猴**；展示五肖**馬、牛、龍、猴、鼠**；**虎**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['pool_codes_sorted'])}`。
- **规则集不变（无新修订）**：修订7统一排序（五码缺席按缺席长拆分、gap≥3降并列档）＋修订8 K=4分支；363上期为K=7，统一排序启用、K4分支休眠，pair=Top+A、triple=Top+B+C 不变。362单期不作改规则依据（修订8回放跨半程约零、K4后统一排序仍在零线下的大样本事实才是分支理由）；folk分区与频次三窗口在2406期对上复测仍平坦，不进排序。事后、探索性、不声称预测优势。
- 与362（修订8）相比：保留馬、牛；去掉鷄、豬；新增龍、猴；鼠由C降D；替补虎不变；二肖馬鷄→馬牛；三肖馬豬鼠→馬龍猴。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2406个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（修订6 {rp_all6['mean']:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}）——**不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开则二三肖同空；展示与362开奖重合 4 个身份（馬牛龍猴）系K7截点状态排序的输出，已完整披露，不包装成重号优势。
- [363说明页](observations/2026363-index.html) · [362复盘与363完整分析](observations/2026362-settlement.md) · [候选JSON](observations/2026363-candidate.json) · [机器审计](observations/2026363-analysis-audit.json) · [冻结记录（非预注册）](observations/2026363-freeze-record.json) · [SHA清单](observations/2026363.sha256)。

## 2026362已按362结算（展示4/5、二肖完整；修订8 首期，历史记录）

- 用户截图结果：`11猴、22鷄、08豬、42牛、03龍、16兔 + 49馬`（图上只有号码与生肖；第三方年度接口给出期号2026362与 2026-12-28 21:32:32，与仓库历史同源，非官方认证）。七个不同身份 → **K=7**（361的K4之后弹回，与358→359同型）；与361重复仅 牛；特码49馬。
- 362候选结算：Top馬 命中（二肖馬＋鷄 完整、完整栏2个）；三肖馬＋豬＋鼠 2/3；展示五肖 **4/5**（馬、鷄、豬、牛）、21码中4个（期望3.00）；六肖池 **4/6**、25码中4个（期望3.57）；替补虎未中；D位鼠断档（连开359–361后缺席）；池外开猴、龍、兔。被替换的修订7同开奖得展示2/5、六肖池3/6（披露反事实，单期不验证分支）。
- 48期（2026309–2026362）量化：展示均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}（362命中）；48期反事实：旧布局完整栏 {lc0['completed_columns_total']}/全空 {lc0['zero_column_lists']}，现布局 {lc2['completed_columns_total']}/{lc2['zero_column_lists']}。K=7走势更新与多维审计复测（2406期对）见 [observations/2026362-settlement.md](observations/2026362-settlement.md)。

## 2026362条件候选（历史记录；修订8 首期，K4截点，开奖前更换）'''
assert h.count(old_sec) == 1, 'root current section'
h = h.replace(old_sec, new_sec, 1)
p.write_text(h, encoding='utf-8')
print('patched README.md')

# ============================================================ pre-registration README
old_pr = '## 2026362条件候选登记（非预注册；修订8，开奖前更换）'
new_pr = f'''## 2026363条件候选登记（非预注册；规则集不变）

- 截点2026362，目标2026363；六肖馬、牛、龍、猴、鼠、虎；Top馬；二馬＋牛；三馬＋龍＋猴；展示馬、牛、龍、猴、鼠；虎替补；展示21码／池25码。
- 未创建2026363方法预注册：规则集不变（修订7统一排序＋修订8 K=4分支；363上期K=7，分支休眠、同一K7统一排序启用，无新修订；记录于 2026361-strategy-correction.json 与 2026361-revision8-correction.json），属362结果公布后的条件候选，无样本外地位；整体回放修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（与修订6差噪声内）、K7后样本内 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}，明确不声称预测优势；市面维度（频次三窗口/遗漏追冷/家禽野兽/五行/六冲/号码结构/folk十分区）复测平坦，不进排序。[候选](../observations/2026363-candidate.json) · [机器审计](../observations/2026363-analysis-audit.json) · [362复盘与363分析](../observations/2026362-settlement.md)。
- 362及更早的候选、结算、冻结记录与SHA清单均未覆盖。

## 2026362条件候选登记（非预注册；修订8，开奖前更换；已按362结算）'''
repf(ROOT / 'pre-registration' / 'README.md', 'pr current head', old_pr, new_pr)

# ============================================================ archive release README
arc_dir = OBS / 'archive' / '2026363-release'
arc_dir.mkdir(parents=True, exist_ok=True)
arc_readme = f'''# 2026363 发布快照（2026362 关闭时刻的线上文件）

本目录存放 **2026362 关闭时刻**（2026-12-28，2026362 发布后、2026363 未上线前读取）的线上关键文件副本，供回溯核对；文件未被 2026363 覆盖（2026363 是新的追加发布，含修订8→统一排序的切换说明）。

## 快照内容

- `live-files-at-362-close/`：2026362 发布后的 zodiac_trend.html、observations/index.html、observations/README.md、README.md、pre-registration/README.md。
- `live-files-at-362-close.sha256`：快照文件的 sha256（生成后全量校验通过）。

## 2026362 结果与 2026363 候选（本发布）

- 2026362：`11猴 22鷄 08豬 42牛 03龍 16兔 + 49馬`（K=7，361K4之后弹回，与361仅重牛；用户截图转录，第三方年度接口同源，非官方认证）。362候选（修订8首期，开奖前由修订7更换）：Top馬命中、二肖馬＋鷄完整、三肖馬＋豬＋鼠 2/3、展示 4/5、六肖池 4/6、替补虎未中；完整栏2个。修订7反事实展示2/5（已披露）。
- K=7 走势更新（331次事件）、多维市面审计复测（2406期对：遗漏单调衰减，folk十分区与频次三窗口仍平坦、只审计不进键）与规则集确认（无新修订；K7截点统一排序、K4分支休眠） → [../../2026362-settlement.md](../../2026362-settlement.md)。
- 2026363 候选：Top馬；展示 馬、牛、龍、猴、鼠；虎替补；二肖馬＋牛；三肖馬＋龍＋猴；六肖池 馬、牛、龍、猴、鼠、虎。详见 [../../2026363-index.html](../../2026363-index.html)。

## 边界

- 快照非官方认证；2026363 为事后探索性候选（非预注册），不声称预测优势。
'''
(arc_dir / 'README.md').write_text(arc_readme, encoding='utf-8')
print('wrote observations/archive/2026363-release/README.md')

# ================================================================== verify
h = CHART.read_text(encoding='utf-8')
assert h.count('[2026362,') >= 1
assert '新澳门 2026096–2026362 · 267期数据' in h
assert '363条件候选（依据362）' in h
# 2026362 decision entry: pool indices 馬=6,牛=1,龍=4,猴=8,鼠=0,虎=2
assert '"2026362":{"U":[6,1,4,8,0,2],"top":6,"A":1,"B":4,"C":8,"D":0,"pair":[6,1],"triple":[6,4,8]' in h
print('verified chart')

print('render ok')
