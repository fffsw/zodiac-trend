#!/usr/bin/env python3
"""Render the 2026366 release:
  zodiac_trend.html                           patched (2026365 row + 2026365 decision key holding 366 picks)
  observations/2026365-settlement.md          365复盘 (Top miss, display 2/5) + stratified replay update incl. K6 probe
                                              + market-audit retest (2409) + rule-set confirmation + 366 candidate
  observations/2026366-index.html             366 candidate page
  observations/index.html                     head + current card replaced (366 card + 365 settlement card)
  observations/README.md                      366 section inserted; 365 section marked settled
  README.md                                   lead + history counts + 366 section
  pre-registration/README.md                  366 registration section inserted
  observations/archive/2026366-release/README.md
Inputs (all produced by 2026366-reanalysis.py unless noted):
  observations/2026366-candidate.json         next-candidate record (target 2026366)
  observations/2026366-analysis-audit.json    states/ranking at 366, track record (51 lists)
  observations/2026365-settlement.json        365 settlement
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


sel = _norm(rd('2026366-candidate.json')['selection'])
s = rd('2026365-settlement.json')
audit = rd('2026366-analysis-audit.json')

tr = audit['track_record_published_lists']
fivep = audit['five_code_pooled']
stt = audit['state_after_2026365']
rng = audit['ranking_at_2026366']
exc = audit['expected_identities_hit_2026365']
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
rp_k6 = rp['after_K6']['rev7']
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
                   f"{sv['absence_len']} | {sv['balls_in_2026365']} | {'中' if sv['in_2026365'] else '未中'} | "
                   f"{sv['freq10']} |\n")

rank_rows = ''
for x in rng:
    rank_rows += (f"| {x['rank']} | {x['zodiac']} | {x['tier']} | {x['subklass3']} "
                  f"({x['subklass3_rate']:.4f}) | {x['streak']} | {x['absence_len']} | "
                  f"{x['balls_in_2026365']} | {x['freq10']} |\n")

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
if '[2026365,' not in html:
    old_row = '[2026364,"12/30",[25,41,14,45,5,17],[6,2,5,10,2,2],42,1]'
    rep('chart row', old_row,
        old_row + ',[2026365,"12/31",[38,7,35,19,42,36],[5,0,8,0,1,7],41,2]')
    rep('chart header',
        '新澳门 2026096–2026364 · 269期数据',
        '新澳门 2026096–2026365 · 270期数据')
    rep('chart banner',
        '人工方案展示 · 365条件候选（依据364）·六肖含替补·无摇号',
        '人工方案展示 · 366条件候选（依据365）·六肖含替补·无摇号')
    old_tail = ('"2026364":{"U":[6,10,1,0,3,9],"top":6,"A":10,"B":1,"C":0,"D":3,'
                '"pair":[6,10],"triple":[6,1,0],"top_overlap_mode":"coverage"}}; let COLS=100')
    new_tail = ('"2026364":{"U":[6,10,1,0,3,9],"top":6,"A":10,"B":1,"C":0,"D":3,'
                '"pair":[6,10],"triple":[6,1,0],"top_overlap_mode":"coverage"},\n'
                '  "2026365":{"U":[6,1,2,5,0,10],"top":6,"A":1,"B":2,"C":5,"D":0,'
                '"pair":[6,1],"triple":[6,2,5],"top_overlap_mode":"coverage"}}; let COLS=100')
    rep('site decision 2026364', old_tail, new_tail)
    rep('decision ledger comment',
        'const MANUAL_SITE_DECISIONS_V50={',
        '// 2026365键：366条件候选（2026-12-31），修订7统一排序（上期365为K=6，修订8的K4分支休眠；无新修订；pair=Top+A、triple=Top+B+C 布局不变）。\n'
        '// Top馬，A牛，B虎，C蛇，D鼠，狗替补；二肖馬＋牛，三肖馬＋虎＋蛇；依据见observations/2026365-settlement.md（365复盘、按上期K分层回放更新含K6探针、多维市面审计复测2409期对、规则集确认与366分析同文）。365结果由用户截图转录、第三方年度接口相符，非官方认证。\n'
        'const MANUAL_SITE_DECISIONS_V50={')
    rep('userProvidedManual',
        '|| r[0]===2026364;',
        '|| r[0]===2026364 || r[0]===2026365;')
    rep('rowDateShown',
        "|| r[0]===2026364) ? '手工未核验'",
        "|| r[0]===2026364 || r[0]===2026365) ? '手工未核验'")
    print('chart patched: 270 rows')
else:
    print('chart already patched (270 rows)')

CHART.write_text(html, encoding='utf-8')
print('wrote zodiac_trend.html (270 rows)')

# ================================================================== settlement.md
md = f"""# 2026365复盘 · 按上期K分层回放更新（含K6探针） · 多维审计复测（2409期对） · 2026366条件候选（规则集不变）

## 1. 2026365开奖

`38蛇 07鼠 35猴 19鼠 42牛 36羊 + 41虎`（期号 2026365；号码与生肖转录自用户截图，第三方年度接口给出时间 2026-12-31 21:32:32、号码与生肖一致，与仓库历史文件同源，非官方或监管认证）。六个不同身份 → **K=6**；鼠占两球（07、19）；特码 41虎。与364重复的身份为 **牛、虎、蛇**（{s['actual_repeated_identity_count_from_364']} 个）。

## 2. 365候选逐项结算（修订7统一排序；机器档 `2026365-settlement.json`）

被结算的是365名单（`2026365-candidate.json`）：Top馬；A狗、B牛、C鼠、D兔；替补鷄；二肖馬＋狗；三肖馬＋牛＋鼠。

| 项目 | 结果 | 对照 |
|---|---|---|
| Top 馬 | **未中**（三连命中后断） | 五码结构优势 5/49；Top 缺席 1 期 |
| 二肖 馬＋狗 | 0/2 | — |
| 三肖 馬＋牛＋鼠 | 2/3（牛、鼠） | — |
| 展示五肖 | 2/5（牛、鼠） | 均匀期望 {exp_disp:.4f} 个身份 |
| 展示21码 | 命中 3 个 `07 19 42` | 均匀期望 3.00 |
| 六肖池 | 2/6（替补鷄未中） | 均匀期望 {exp_pool:.4f} |
| 六肖池25码 | 命中 3 个 | 均匀期望 3.57 |
| 池外开出 | 猴、羊、虎、蛇 | 池内未开：馬、狗、兔、鷄 |

**完整栏 0 个**。失利构成：Top、A与二肖的另一半狗、D位兔全落空；展示命中只有牛（特码连二期）与鼠（双球），号码3个达期望但压在2个身份上。池外四开为：虎（364三球后以特码连2）、蛇（连2单球）——两者系 s1ret2p 组中段身份，截点居第7、8位；猴（缺2期回归）、羊（缺3期回归）——殿后档回归。四者当时都在展示截点之下，属事后回看，不改写当时名单；本轮排序中虎蛇因连2升入前列、牛虎蛇鼠四位重复上期开出，已在 §7 结构明示中完整披露并附 K6 探针检验。

## 3. 失利归因（365）

- **Top断连与共因风险兑现**：Top馬缺席 1 期即二肖 0/2、三肖虽 2/3 仍无完整栏——现布局（Top 与二三肖共因）在 Top 缺席期零栏，51 期反事实中现布局全空 {lc2['zero_column_lists']} 期（365 为最新一例），这是布局叙事中明示过的代价，未因一期改键。
- **池外连二与回归位**：虎、蛇作为 s1ret2p 中段身份本期连2开出（截点第7、8位），猴、羊为缺2–3期回归。分层回放方向（§4）下这些档位再现率本就低于缺1组，单期四位池外集中开出与该分布不矛盾——小样本下任何一档都可能连出，改键需要大样本证据。
- **D位**：兔未中后，修订2口径 D位记录为 {d_hits}/{d_n}（354–359连漏6期后于360、362、363、364命中）。D位本身不进排序键。
- **K=6截点的专门检验**：365 为 K=6 开奖，366 截点上期是 K=6。本轮发布前专门探针 K6 截点（§4）：统一排序在 K6 后事件样本内高于均匀基线，刚开身份的次期持续率不低于缺席者，未见 K=4 截点那种机制伪影——故不为 K6 设新分支；把刚开身份事后压后的跨半程排序在 K6 后探针为负，已拒绝。统一排序原样应用于 366，重复开出身份的集中风险在 §7 明示。

## 4. 按上期K分层回放更新（2416 行；2409 个同纪元期对）

口径：长历史 2416 行（2020130–2026365），同纪元可判定相邻期对 2409 个；K = 上期不同身份数。K=7 事件 **{k7['events']} 次，占 {k7['share_of_history']*100:.2f}%**；K7 之后再现 K7 的概率 **{k7['P_next_is_K7_after']*100:.2f}%**（全体基线 {k7['P_next_is_K7_overall']*100:.2f}%）。K7 后下期 K 分布：{k7dist_line}。

走前向回放（样本内、条件率同源估计，无样本外地位）：

- **全体 2409 期对**：修订7 {rp_all['mean']:.4f} vs 修订6 {rp_all6['mean']:.4f} vs 均匀 {rp_null:.4f}（差 +{rp_all['diff']:.4f}，噪声内）。
- **K=7 之后（n={rp_k7['n']}）**：修订7 {rp_k7['mean']:.4f} vs 均匀 {rp_k7['null']:.4f}，前后半程差值 {h7e:+.4f}/{h7l:+.4f} 同正——在场身份在K7后略增幅，属样本内描述，不声称样本外优势。
- **K=6 之后（n={rp_k6['n']}，本轮新增探针；366 截点即 K=6）**：修订7 {rp_k6['mean']:.4f} vs 均匀 {rp_k6['null']:.4f}，差 +{rp_k6['diff']:.4f}；探针前后半程差值 +0.1523/+0.1406 同正，刚开身份次期持续率（探针 0.489）不低于缺席者（探针 0.464）——未见 K=4 截点式的机制伪影；把刚开身份事后压后的跨半程改键探针为负（−0.0406），已拒绝。
- **K=4 之后（n={rp_k4['n']}）**：修订7 {rp_k4['mean']:.4f} vs 均匀 {rp_k4_null:.4f}，仍在零线下；修订8 的 K4 广义类分支跨半程约零（见修订8纠正记录），保留为 K4 截点的排序替换、不作增益宣称，K6截点不启用。

## 5. 多维市面审计复测（2409 期对；只审计不进排序）

用更新后的 2416 行历史复测上一轮的全部维度，结论方向不变：

- **遗漏长度单调衰减**（非五码条件再现率）：{gap_line}；上期在场组与上期在场子类的层级保持。追最冷（gap越大越该出）与数据相反，gap≥4 维持最后档。
- **连期与球数**：连≥2 单球身份再现率仍居非五码前列，球数越多再现率不升反降——与修订7档内键（连≥2单球优先、多球靠后）方向一致，未见新拆分能稳定单调且样本足够者。
- **回归间隔**：刚回归1期（s1ret1）高于回归≥2期（s1ret2p），方向与既有档位一致。
- **频次三窗口（10/20/30）、家禽野兽、五行、六冲、号码结构（奇偶/大小/波色）、folk十分区（天肖/地肖/阴阳/单笔双笔/红蓝绿肖/吉美凶丑/黑中白边/男女肖/季节组/三合/六合）**：复测仍全部平坦（组间差在聚类噪声内；逐项表见 `2026366-analysis-audit.json` 的 `multi_dim_market_audit`），继续只审计、不进排序键。
- **五码肖缺席拆分（修订7）复测**：fgap 单调方向在 2409 期对上保持，修订7 保留；更新后的三级子类率见 §6 状态表。

## 6. 规则集确认（本轮无新修订）

现行规则集 = **修订7统一排序**（K≠4上期时启用；含五码缺席按缺席长拆分、gap≥3降并列档）＋**修订8 K=4分支**（上期K=4时以宽义类排序替换，跨半程约零、不宣称优势）＋布局 pair=Top+A、triple=Top+B+C。

本轮不改规则：362（展示4/5、二肖完整）、363 与 364（Top命中、展示2/5）、365（Top未中、展示2/5）四期方向并存，任何一期都不足以验证或证伪分支；分支取舍依据大样本分层回放（§4）。366截点上期为 K=6，统一排序启用，K4分支休眠；K=6 截点已专门探针（§3、§4），未见机制伪影，不设新分支。治理记录：`2026361-strategy-correction.json`（修订7）、`2026361-revision8-correction.json`（修订8）。

**状态表（截至 2026365，行为页序）：**

| 生肖 | 槽位 | 档位 | 三级子类 | 连 | 缺 | 365球数 | 365 | 近10频 |
|---|---|---|---|---|---|---|---|---|
{state_rows}
**排序（ranking_at_2026366）：**

| 名次 | 生肖 | 档 | 三级子类（率） | 连 | 缺 | 365球数 | 近10频 |
|---|---|---|---|---|---|---|---|
{rank_rows}
## 7. 2026366条件候选（探索性、事后、非预注册；截点为K=6之后）

- 六肖池 **馬、牛、虎、蛇、鼠、狗**；Top**馬**；A**牛**、B**虎**、C**蛇**、D**鼠**；替补**狗**；二肖**馬＋牛**；三肖**馬＋虎＋蛇**。
- 展示21码：`{codes(sel['display_codes_sorted'])}`
- 六肖池25码：`{codes(sel['pool_codes_sorted'])}`
- 与365相比：保留馬、牛、鼠（鼠降D位）；狗由A降为替补；兔掉出展示（第9位）；新增虎、蛇（364–365连2升入前列）；替补鷄→狗；二肖馬＋狗→馬＋牛；三肖馬＋牛＋鼠→馬＋虎＋蛇。规则仍为修订7统一排序（K6截点），非新修订。
- **结构明示**：展示与365开奖重合 4 个身份（牛、虎、蛇、鼠）——馬五码缺席1期居首档、牛虎蛇连2单球居第二档、鼠刚回归居第三档首位，属状态排序在K6截点的前列输出。本轮发布前已专门检验 K6 截点（§3、§4）：未见 K4 式机制伪影，刚开身份持续率不低于缺席者，事后压后改键探针为负——故按统一排序原样发布并完整披露，不包装成重号优势；池外开出的猴、羊在本轮排序居第7、8位（回归间隔2期/3期），若再现将大面积落空，此为排序的已知代价。
- 集中风险：二三肖共因全是 Top馬（结构均匀概率见审计 `layout_baselines`：P_top {lay_cur['P_top']:.4f}、P_pair {lay_cur['P_pair']:.4f}、P_triple {lay_cur['P_triple']:.4f}）。
- 51期已发布名单：展示均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}，Top命中 {tr['top_hit_rate']*100:.1f}%，二肖完整 {tr['pair_full_rate']*100:.1f}%、三肖完整 {tr['triple_full_rate']*100:.1f}%（分布 {tr['distribution_display_hits']}）；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席1位 {ts['gap1']['hits']}/{ts['gap1']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}；51期反事实：旧布局完整栏 {lc0['completed_columns_total']}/全空 {lc0['zero_column_lists']} → 现布局 {lc2['completed_columns_total']}/{lc2['zero_column_lists']}（365两布局同为零栏：完整栏数不变、全空各 +1）。

## 8. 局限与边界

- 探索性、事后、非预注册；条件率与回放均为同一 2416 行历史的样本内描述，**不声称预测优势**。
- 365结果来自用户截图（图上只有号码与生肖、无期号时间）＋第三方年度接口同源核对，非官方认证；366名单为条件候选，假设发布时尚未开奖，非可信时间戳。
- 单期（含362–365）不能验证或证伪任何排序分支；K4分支与统一排序的取舍依据是大样本分层回放，见 `2026366-analysis-audit.json`。
- 既往候选、结算、冻结记录与SHA清单均未回写。
"""
(OBS / '2026365-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2026365-settlement.md')

# ================================================================== index page
page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>2026365复盘 · 2026366条件候选（规则集不变）</title>
<style>
body{{font-family:system-ui,'PingFang SC','Microsoft YaHei',sans-serif;max-width:900px;margin:24px auto;padding:0 16px;line-height:1.75;color:#222}}
table{{border-collapse:collapse;margin:10px 0}}td,th{{border:1px solid #bbb;padding:4px 10px;text-align:center}}
code{{background:#f0f0f0;padding:1px 5px}} .note{{color:#555;font-size:.92em}}
</style></head><body>
<h1>2026365复盘：Top断连、展示2/5 → 2026366条件候选（统一排序；K6探针无伪影、K4分支休眠）</h1>
<p>2026365 开奖（2026-12-31）：38蛇 07鼠 35猴 19鼠 42牛 36羊 + 41虎，六个身份 <b>K=6</b>，鼠占两球，与364重复 牛、虎、蛇。号码与生肖转录自用户截图，第三方年度接口时间 2026-12-31 21:32:32 相符，非官方认证。365 结算：Top馬 <b>未中</b>（三连命中后断）、二肖馬＋狗 0/2、三肖馬＋牛＋鼠 2/3、展示 <b>2/5</b>（牛、鼠）、21码中3个、六肖池2/6、替补鷄未中；D位兔未中，池外开出猴、羊、虎、蛇。完整栏 0 个。</p>
<p class="note">分层回放更新（2416行/2409期对，样本内）：全体修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}（前后半 {h7e:+.4f}/{h7l:+.4f}）；K6后 {rp_k6['mean']:.4f} vs {rp_k6['null']:.4f}（探针双半程同正、刚开身份持续率不低于缺席者，未见K4式伪影）；K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f} 仍在零线下——修订8的K4分支理由在此，本轮K=6截点分支休眠。多维审计复测（2409期对）：遗漏单调衰减（{gap_line}）、频次三窗口/家禽野兽/五行/六冲/号码结构/folk十分区仍全平坦，只审计不进键。</p>
<h2>2026366条件候选（探索性、事后、非预注册；上期K=6，统一排序）</h2>
<p><strong>当前候选：</strong>六肖池馬、牛、虎、蛇、鼠、狗；Top馬；A牛、B虎、C蛇、D鼠；替补狗；二肖馬＋牛；三肖馬＋虎＋蛇；展示馬、牛、虎、蛇、鼠。与365相比：狗由A降为替补，兔掉出展示，虎、蛇进入前列，替补鷄→狗。展示与365开奖重合4个身份（牛虎蛇鼠），系K=6截点状态排序输出；本轮已专门探针K6截点确认无K4式伪影，已明示披露。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<h3>状态表（截至2026365）</h3>
<table><tr><th>生肖</th><th>槽位</th><th>档位</th><th>三级子类</th><th>连</th><th>缺</th><th>365球数</th><th>365</th><th>近10频</th></tr>
"""
for z in Z:
    sv = stt[z]
    page += (f"<tr><td>{z}</td><td>{slot_of(z)}</td><td>{sv['tier_name']}</td><td>{sv['subklass3']}</td>"
             f"<td>{sv['streak']}</td><td>{sv['absence_len']}</td><td>{sv['balls_in_2026365']}</td>"
             f"<td>{'中' if sv['in_2026365'] else '未中'}</td><td>{sv['freq10']}</td></tr>\n")
page += f"""</table>
<p class="note">性质：事后、探索性、无样本外地位，不声称预测优势（全体回放与修订6差在噪声内；K7后、K6后样本内描述）。二三肖共因全是 Top馬。机器档见下。</p>
<ul><li><a href="2026366-candidate.json">候选JSON</a> · <a href="2026366-analysis-audit.json">机器审计</a> · <a href="2026365-settlement.json">365结算</a> · <a href="2026365-settlement.md">365复盘完整分析</a> · <a href="2026366-freeze-record.json">冻结记录</a> · <a href="2026361-strategy-correction.json">修订7</a> · <a href="2026361-revision8-correction.json">修订8</a></li></ul>
</body></html>
"""
(OBS / '2026366-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026366-index.html')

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
i = html.find('<p>走势图已更新至2026364')
assert i != -1, 'obs index head start'
j = html.find('</p>', i) + 4
new_head = ('<p>走势图已更新至2026365；该期号码与生肖转录自用户2026-12-31的截图（图上只有号码与生肖，'
            '没有期号与开奖时间），第三方年度历史接口（与仓库历史文件同源）给出期号 2026365、时间 '
            '2026-12-31 21:32:32，号码与生肖一致，但这不是官方或监管认证。365候选（统一排序，K=5截点）展示2/5'
            '（Top馬未中断连、二肖0/2、三肖2/3，替补鷄未中），复盘、分层回放更新（含K6探针）与多维审计复测（2409期对）见下；'
            '2026366现展示为2026-12-31的条件候选（探索性、事后、非预注册），规则集不变'
            '（上期K=6启用修订7统一排序，修订8的K4分支休眠，记录于 2026361-strategy-correction.json 与 2026361-revision8-correction.json）。'
            '365及更早的候选、结算与SHA清单分别留存，未回写。</p>')
html = html[:i] + new_head + html[j:]

s_i = html.find('<h2>2026365条件候选（探索性人工方案；非官方；规则集不变，K4分支休眠）</h2>')
assert s_i != -1, 'obs index current card'
sec_start = html.rfind('<section class="card">', 0, s_i)
sec_end = html.find('</section>', s_i) + len('</section>')
new_cards = f'''<section class="card">
<h2>2026366条件候选（探索性人工方案；非官方；规则集不变，K4分支休眠）</h2>
<p><strong>当前候选：</strong>六肖池馬、牛、虎、蛇、鼠、狗；Top馬；A牛、B虎、C蛇、D鼠；二肖馬＋牛；三肖馬＋虎＋蛇；展示馬、牛、虎、蛇、鼠；狗替补。与365相比 狗由A降为替补、兔掉出展示、虎蛇连2升入前列，替补鷄→狗；<b>仍用修订7统一排序</b>（上期365为K=6；修订8的K4宽义类分支休眠；本轮探针确认K6后无K4式伪影，单期胜负不改规则），pair=Top+A、triple=Top+B+C 布局不变。</p>
<p><strong>展示21码：</strong><code>{codes(sel['display_codes_sorted'])}</code><br><strong>六肖池25码：</strong><code>{codes(sel['pool_codes_sorted'])}</code></p>
<p class="muted">触发：365 K=6（38蛇 07鼠 35猴 19鼠 42牛 36羊 + 41虎，鼠占两球）→ 截点为K6之后状态，统一排序启用。365 结算：Top馬未中、二肖0/2、三肖2/3、展示2/5、替补鷄未中，池外开猴羊虎蛇；展示与365重合4个身份（牛虎蛇鼠）系K6截点状态输出，已披露并经K6探针检验。走前向回放2409个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（与修订6差噪声内；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K6后 {rp_k6['mean']:.4f} vs {rp_k6['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}），<b>不构成预测优势</b>。</p>
<ul><li><a href="2026366-index.html">366说明页</a> · <a href="2026365-settlement.md">365复盘与366完整分析</a> · <a href="2026366-candidate.json">候选JSON</a> · <a href="2026366-analysis-audit.json">机器审计</a> · <a href="2026366-freeze-record.json">冻结记录（非预注册）</a></li></ul>
</section>
<section class="card">
<h2>2026365结果与结算（Top未中、展示2/5、零完整栏；统一排序）</h2>
<p>用户截图：38蛇 07鼠 35猴 19鼠 42牛 36羊 + 41虎（六身份 <b>K=6</b>，鼠占两球；与364重复 牛、虎、蛇；特码41虎）。365候选：Top馬 <b>未中</b>；二肖馬＋狗 0/2；三肖馬＋牛＋鼠 2/3；展示 <b>2/5</b>（牛、鼠）、21码中3个（期望3.00）；六肖池 2/6、25码中3个（期望3.57）；替补鷄未中；D位兔未中。开出的猴、羊、虎、蛇全在池外。</p>
<p class="muted">51期已发布名单：展示均值{tr['display_identity_hits_mean']:.3f}（均匀{tr['uniform_null_mean']:.3f}），Top {tr['top_hit_rate']*100:.1f}%，二肖完整{tr['pair_full_rate']*100:.1f}%、三肖完整{tr['triple_full_rate']*100:.1f}%；槽位——五码位{ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位{ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']}撑住，并列位{ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位{ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位{d_hits}/{d_n}（365D位兔未中）；51期反事实 完整栏{lc0['completed_columns_total']}/全空{lc0['zero_column_lists']} → 现布局{lc2['completed_columns_total']}/{lc2['zero_column_lists']}。分层回放更新（含K6探针）、多维审计复测（2409期对）见 2026366-index.html 与 2026365-settlement.md。</p>
<ul><li><a href="2026365-settlement.md">365复盘与366分析</a> · <a href="2026365-settlement.json">机器结算</a> · <a href="2026366-source-365.json">365来源记录</a> · <a href="2026366-source-crosscheck.json">第三方核对</a> · <a href="2026365-candidate.json">365候选（保留）</a></li></ul>
</section>'''
html = html[:sec_start] + new_cards + html[sec_end:]
p.write_text(html, encoding='utf-8')
print('patched observations/index.html')

# ============================================================ observations/README.md
old_h = '## 2026365条件候选（当前展示；非预注册；规则集不变，修订8 K4分支休眠）'
new_block = f'''## 2026366条件候选（当前展示；非预注册；规则集不变，修订8 K4分支休眠）

- 六肖池馬、牛、虎、蛇、鼠、狗；Top馬；A=牛、B=虎、C=蛇、D=鼠；二肖馬＋牛；三肖馬＋虎＋蛇；展示馬、牛、虎、蛇、鼠；狗替补。展示21码／池25码。
- **规则集不变（本轮无新修订）**：修订7统一排序（五码缺席按缺席长拆分、gap≥3降并列档）＋修订8 K=4分支（上期K=4时启用）。366截点上期365为K=6，统一排序启用、K4分支休眠；本轮发布前专门探针K6截点：统一排序K6后回放（n={rp_k6['n']}）样本内高于均匀、探针双半程同正，身份持续率不低于缺席率，未见K4式机制伪影，故不设新分支；事后跨半程降权探针为负，已拒绝。362–365单期方向不一致，均不作改规则依据，分支取舍依据分层回放（K4后统一排序 {rp_k4['mean']:.4f} vs 均匀 {rp_k4_null:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}，样本内描述）。市面维度复测（2409期对）仍全平坦、只审计不进键。事后、探索性、不声称预测优势。
- 触发：365 K=6 → 馬（五码缺席1·fiveabs_gap1）Top、牛/虎/蛇（连2·单球）A/B/C、鼠（s1ret1）D、狗（gap1）替补；猴/羊（s1ret2p）、兔/鷄（gap2）、龍/豬（gap3）殿后。展示与365重合4个身份（牛虎蛇鼠）已披露，系K6截点排序输出并经探针检验；池外猴羊再现将落空，此为排序已知代价。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2409个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（修订6 {rp_all6['mean']:.4f}，差在噪声内），**不构成预测优势**。共因全是 Top：馬不开则二三肖同空。
- [说明页](2026366-index.html) · [365复盘与366完整分析](2026365-settlement.md) · [候选JSON](2026366-candidate.json) · [机器审计](2026366-analysis-audit.json) · [冻结记录（非预注册）](2026366-freeze-record.json)。

## 2026365已按365结算（展示2/5；Top未中、零完整栏，历史记录）

- 结果 `38蛇 07鼠 35猴 19鼠 42牛 36羊 + 41虎`（K=6；鼠占两球；用户截图，第三方年度接口同源，非官方认证）。365候选（统一排序）：Top馬未中、二肖馬＋狗 0/2、三肖馬＋牛＋鼠 2/3、展示 **2/5**（牛、鼠；21码中3个，期望3.00）、六肖池 **2/6**（25码中3个，期望3.57）、替补鷄未中；D位兔未中；池外开猴、羊、虎、蛇；完整栏零。
- 51期（2026309–2026365）量化：展示均值{tr['display_identity_hits_mean']:.3f} vs 均匀{tr['uniform_null_mean']:.3f}；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}；51期反事实 旧布局完整栏{lc0['completed_columns_total']}/全空{lc0['zero_column_lists']} → 现布局{lc2['completed_columns_total']}/{lc2['zero_column_lists']}。

## 2026365条件候选（历史记录；规则集不变，K5截点）'''
repf(OBS / 'README.md', 'obs readme current section', old_h, new_block)

# ============================================================ root README.md
p = ROOT / 'README.md'
h = p.read_text(encoding='utf-8')
i = h.find('这是GitHub Pages静态站点。')
assert i != -1
j = h.find('\n\n', i)
new_lead = ('这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · '
            '[观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · '
            '[2026366候选与365复盘](https://fffsw.github.io/zodiac-trend/observations/2026366-index.html)。'
            '走势图已追加用户截图提供的365结果（38蛇、07鼠、35猴、19鼠、42牛、36羊 + 41虎；只有6个不同身份 → K=6，'
            '鼠占两球；第三方年度历史接口在期号、顺序、生肖与时间 2026-12-31 21:32:32 上一致，与2416期历史文件同源，非官方认证），日期标作手工未核验；'
            '原始CSV不覆盖。365候选（统一排序，K=5截点）Top馬未中（零完整栏，展示2/5），多维审计在2409期对上复测后规则集不变：'
            '366上期为K=6启用修订7统一排序，修订8的K4分支休眠（本轮K6探针确认无机制伪影；2026-12-31；分类排序无样本外优势已披露），不保证命中，也不是可信赛前时间戳。')
assert h.count(h[i:j]) == 1, 'root lead count'
h = h.replace(h[i:j], new_lead, 1)

old_hist = '## 历史数据（2415期，2020130–2026364）'
if h.count(old_hist) == 1:
    h = h.replace(old_hist, '## 历史数据（2416期，2020130–2026365）', 1)
    print('patched root hist head')
else:
    print(f'root hist head count={h.count(old_hist)} (skipped)')

lines = h.split('\n')
for idx, ln in enumerate(lines):
    if 'macaujc2-history-2020130-2026364.csv' in ln and ln.startswith('- '):
        lines[idx] = ('- [observations/macaujc2-history-2020130-2026365.csv](observations/macaujc2-history-2020130-2026365.csv)：'
                      '**2416 期**（2020130–2026365，含365追加行；365来自用户截图）；此前 2415 期版本 '
                      '[macaujc2-history-2020130-2026364.csv](observations/macaujc2-history-2020130-2026364.csv) 及更早版本保留不覆盖。')
        print('patched root csv bullet')
        break
h = '\n'.join(lines)

import csv as _csv
rows = list(_csv.DictReader(open(OBS / 'macaujc2-history-2020130-2026365.csv', encoding='utf-8')))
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
new_stat = (f'- 统计口径（2416 期）：每期不同生肖均值 {mean_k:.4f}；相邻期重肖均值 {mean_rep:.4f}；四码肖上一期出现→次期再现约 46~47%、'
            f'缺席→出现约 45~47%，五码肖出现约 57%；上期恰为4个身份（K=4）占 {share4:.2f}%、其后 K=4 连锁概率 {p44*100:.2f}%，'
            f'恰为7个身份（K=7）占 {share7:.2f}%、其后 K=7 连锁概率 {p77*100:.2f}%（均为样本内观察，见复盘）。')
done = False
lines = h.split('\n')
for idx, ln in enumerate(lines):
    if ln.startswith('- 统计口径（2415 期）'):
        lines[idx] = new_stat
        done = True
        print('patched root stat bullet')
        break
assert done, 'root stat bullet not found'
h = '\n'.join(lines)

old_sec = '## 2026365条件候选（当前展示；规则集不变，K4分支休眠）'
new_sec = f'''## 2026366条件候选（当前展示；规则集不变，K4分支休眠）

- 六肖池**馬、牛、虎、蛇、鼠、狗**；Top**馬**；A牛/B虎/C蛇/D鼠；二肖**馬＋牛**；三肖**馬＋虎＋蛇**；展示五肖**馬、牛、虎、蛇、鼠**；**狗**替补。
- 展示21码：`{codes(sel['display_codes_sorted'])}`；六肖池25码：`{codes(sel['pool_codes_sorted'])}`。
- **规则集不变（无新修订）**：修订7统一排序（五码缺席按缺席长拆分、gap≥3降并列档）＋修订8 K=4分支；366上期为K=6，统一排序启用、K4分支休眠（本轮探针K6截点：统一排序K6后回放样本内高于均匀、双半程同正，无K4式伪影；跨半程降权探针为负已拒绝），pair=Top+A、triple=Top+B+C 不变。362–365四期单期方向并存，不作改规则依据；folk分区与频次三窗口在2409期对上复测仍平坦，不进排序。事后、探索性、不声称预测优势。
- 与365相比：保留馬、牛、鼠；狗由A降替补；兔掉出展示；新增虎、蛇；替补鷄→狗；二肖馬狗→馬牛；三肖馬牛鼠→馬虎蛇。
- 期望命中身份数（均匀7/49按码数精确）：展示{exp_disp:.2f}、池{exp_pool:.2f}；走前向回放2409个期对：修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（修订6 {rp_all6['mean']:.4f}；K7后 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K6后 {rp_k6['mean']:.4f} vs {rp_k6['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}）——**不构成预测优势**。
- 集中风险（明示）：二三肖共因全是 馬（Top），馬 不开则二三肖同空；展示与365开奖重合 4 个身份（牛虎蛇鼠）系K6截点状态排序的输出并经本轮K6探针检验，已完整披露，不包装成重号优势。
- [366说明页](observations/2026366-index.html) · [365复盘与366完整分析](observations/2026365-settlement.md) · [候选JSON](observations/2026366-candidate.json) · [机器审计](observations/2026366-analysis-audit.json) · [冻结记录（非预注册）](observations/2026366-freeze-record.json) · [SHA清单](observations/2026366.sha256)。

## 2026365已按365结算（展示2/5；Top未中、零完整栏，历史记录）

- 用户截图结果：`38蛇、07鼠、35猴、19鼠、42牛、36羊 + 41虎`（图上只有号码与生肖；第三方年度接口给出期号2026365与 2026-12-31 21:32:32，与仓库历史同源，非官方认证）。六个不同身份 → **K=6**；鼠占两球（07、19）；与364重复 牛、虎、蛇；特码41虎。
- 365候选结算：Top馬 未中（二肖馬＋狗 0/2、三肖馬＋牛＋鼠 2/3，完整栏零）；展示五肖 **2/5**（牛、鼠）、21码中3个（期望3.00）；六肖池 **2/6**、25码中3个（期望3.57）；替补鷄未中；D位兔未中——开出的 猴、羊、虎、蛇 全在池外。
- 51期（2026309–2026365）量化：展示均值 {tr['display_identity_hits_mean']:.3f} vs 均匀 {tr['uniform_null_mean']:.3f}；槽位——五码位 {ts['five_code']['hits']}/{ts['five_code']['present']}、连≥2单球位 {ts['streak2p_single']['hits']}/{ts['streak2p_single']['present']} 撑住，并列位 {ts['tie_present']['hits']}/{ts['tie_present']['present']}、缺席≥4位 {ts['gap4p']['hits']}/{ts['gap4p']['present']}、D位 {d_hits}/{d_n}（365未中）；51期反事实：旧布局完整栏 {lc0['completed_columns_total']}/全空 {lc0['zero_column_lists']}，现布局 {lc2['completed_columns_total']}/{lc2['zero_column_lists']}。分层回放更新（含K6探针）与多维审计复测（2409期对）见 [observations/2026365-settlement.md](observations/2026365-settlement.md)。

## 2026365条件候选（历史记录；规则集不变，K5截点）'''
assert h.count(old_sec) == 1, 'root current section'
h = h.replace(old_sec, new_sec, 1)
p.write_text(h, encoding='utf-8')
print('patched README.md')

# ============================================================ pre-registration README
old_pr = '## 2026365条件候选登记（非预注册；规则集不变）'
new_pr = f'''## 2026366条件候选登记（非预注册；规则集不变）

- 截点2026365，目标2026366；六肖馬、牛、虎、蛇、鼠、狗；Top馬；二馬＋牛；三馬＋虎＋蛇；展示馬、牛、虎、蛇、鼠；狗替补；展示21码／池25码。
- 未创建2026366方法预注册：规则集不变（修订7统一排序＋修订8 K=4分支；366上期K=6，分支休眠、统一排序启用，无新修订；本轮K6探针确认无机制伪影；记录于 2026361-strategy-correction.json 与 2026361-revision8-correction.json），属365结果公布后的条件候选，无样本外地位；整体回放修订7 {rp_all['mean']:.4f} vs 均匀 {rp_null:.4f}（与修订6差噪声内）、K7后样本内 {rp_k7['mean']:.4f} vs {rp_k7['null']:.4f}、K6后 {rp_k6['mean']:.4f} vs {rp_k6['null']:.4f}、K4后 {rp_k4['mean']:.4f} vs {rp_k4_null:.4f}，明确不声称预测优势；市面维度（频次三窗口/遗漏追冷/家禽野兽/五行/六冲/号码结构/folk十分区）复测平坦，不进排序。[候选](../observations/2026366-candidate.json) · [机器审计](../observations/2026366-analysis-audit.json) · [365复盘与366分析](../observations/2026365-settlement.md)。
- 365及更早的候选、结算、冻结记录与SHA清单均未覆盖。

## 2026365条件候选登记（非预注册；规则集不变；已按365结算）'''
repf(ROOT / 'pre-registration' / 'README.md', 'pr current head', old_pr, new_pr)

# ============================================================ archive release README
arc_dir = OBS / 'archive' / '2026366-release'
arc_dir.mkdir(parents=True, exist_ok=True)
arc_readme = f'''# 2026366 发布快照（2026365 关闭时刻的线上文件）

本目录存放 **2026365 关闭时刻**（2026-12-31，2026365 发布后、2026366 未上线前读取）的线上关键文件副本，供回溯核对；文件未被 2026366 覆盖（2026366 是新的追加发布）。

## 快照内容

- `live-files-at-365-close/`：2026365 发布后的 zodiac_trend.html、observations/index.html、observations/README.md、README.md、pre-registration/README.md。
- `live-files-at-365-close.sha256`：快照文件的 sha256（生成后全量校验通过）。

## 2026365 结果与 2026366 候选（本发布）

- 2026365：`38蛇 07鼠 35猴 19鼠 42牛 36羊 + 41虎`（K=6，鼠占两球；用户截图转录，第三方年度接口同源，非官方认证）。365候选（统一排序，K=5截点）：Top馬未中、二肖馬＋狗 0/2、三肖馬＋牛＋鼠 2/3、展示 2/5、六肖池 2/6、替补鷄未中；完整栏零。
- 按上期K分层回放更新（含K6探针）、多维市面审计复测（2409期对：遗漏单调衰减，folk十分区与频次三窗口仍平坦、只审计不进键）与规则集确认（无新修订；K6截点统一排序、K4分支休眠、K6探针未见伪影） → [../../2026365-settlement.md](../../2026365-settlement.md)。
- 2026366 候选：Top馬；展示 馬、牛、虎、蛇、鼠；狗替补；二肖馬＋牛；三肖馬＋虎＋蛇；六肖池 馬、牛、虎、蛇、鼠、狗。详见 [../../2026366-index.html](../../2026366-index.html)。

## 边界

- 快照非官方认证；2026366 为事后探索性候选（非预注册），不声称预测优势。
'''
(arc_dir / 'README.md').write_text(arc_readme, encoding='utf-8')
print('wrote observations/archive/2026366-release/README.md')

# ================================================================== verify
h = CHART.read_text(encoding='utf-8')
assert h.count('[2026365,') >= 1
assert '新澳门 2026096–2026365 · 270期数据' in h
assert '366条件候选（依据365）' in h
# 2026365 decision entry: pool indices 馬=6,牛=1,虎=2,蛇=5,鼠=0,狗=10
assert '"2026365":{"U":[6,1,2,5,0,10],"top":6,"A":1,"B":2,"C":5,"D":0,"pair":[6,1],"triple":[6,2,5]' in h
print('verified chart')

print('render ok')
