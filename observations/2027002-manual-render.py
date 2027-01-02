#!/usr/bin/env python3
"""Manual-selection release for 2027002 (standing user instruction:
需要人工挑选，而不是机器）.

The machine candidate produced by 2027002-reanalysis.py (revision-7 unified
ordering: display 馬、鼠、牛、虎、蛇， reserve 羊） is superseded pre-draw
and retained unmodified, exactly as at 366. This script:
  - writes observations/2027002-manual-revision.json (record + rationale)
  - appends the 2027001 row to zodiac_trend.html and adds the manual
    2027001 decision key (271 rows)
  - writes observations/2027002-index.html (manual picks page)
  - writes observations/2027001-settlement.md (draw, manual settlement,
    machine counterfactual, miss-cause analysis, strategy update v2,
    state table, replay summary)
  - replaces the current-candidate sections/cards in observations/index.html,
    observations/README.md, README.md and pre-registration/README.md
Nothing from earlier releases is rewritten; the machine candidate, freeze
record and audit stay as published.
"""
import json
from itertools import combinations
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OBS = ROOT / 'observations'

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZN = {z: i for i, z in enumerate(Z)}
CODE = {'鼠': [7, 19, 31, 43], '牛': [6, 18, 30, 42], '虎': [5, 17, 29, 41], '兔': [4, 16, 28, 40],
        '龍': [3, 15, 27, 39], '蛇': [2, 14, 26, 38], '馬': [1, 13, 25, 37, 49], '羊': [12, 24, 36, 48],
        '猴': [11, 23, 35, 47], '鷄': [10, 22, 34, 46], '狗': [9, 21, 33, 45], '豬': [8, 20, 32, 44]}

# ---- manual selection v2 (human judgment after 2027001; standing instruction)
top = '鼠'; A = '牛'; B = '馬'; C = '龍'; D = '虎'; reserve = ['鷄']
display = [top, A, B, C, D]
pool = display + reserve
pair = [top, A]
triple = [top, B, C]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
prev001 = {'鼠', '鷄', '龍', '馬', '兔'}
machine = json.loads((OBS / '2027002-candidate.json').read_text(encoding='utf-8'))['selection']
assert display_codes == [1, 3, 5, 6, 7, 13, 15, 17, 18, 19, 25, 27, 29, 30, 31, 37, 39, 41, 42, 43, 49], display_codes
assert len(display_codes) == 21 and len(pool_codes) == 25
assert [z for z in display if z in prev001] == ['鼠', '馬', '龍']
# machine reference (retained, superseded)
assert machine['top_zodiac'] == '馬' and machine['display_zodiacs'] == ['馬', '鼠', '牛', '虎', '蛇']
assert machine['reserve_zodiacs'] == ['羊'] and machine['pair_zodiacs'] == ['馬', '鼠'] and machine['triple_zodiacs'] == ['馬', '牛', '虎']


def p_all(idents):
    cs = [len(CODE[z]) for z in dict.fromkeys(idents)]
    r = 0.0
    for i in range(len(cs) + 1):
        for idx in combinations(range(len(cs)), i):
            r += (-1) ** i * comb(49 - sum(cs[j] for j in idx), 7) / comb(49, 7)
    return r


p_top, p_pair, p_triple = p_all([top]), p_all(pair), p_all(triple)
exp_cols = p_top + p_pair + p_triple
U = [ZN[z] for z in pool]
dec = {'U': U, 'top': ZN[top], 'A': ZN[A], 'B': ZN[B], 'C': ZN[C], 'D': ZN[D],
       'pair': [ZN[z] for z in pair], 'triple': [ZN[z] for z in triple],
       'top_overlap_mode': 'coverage'}
assert dec == {'U': [0, 1, 6, 4, 2, 9], 'top': 0, 'A': 1, 'B': 6, 'C': 4, 'D': 2,
               'pair': [0, 1], 'triple': [0, 6, 4], 'top_overlap_mode': 'coverage'}, dec


def codes(cs):
    return ' '.join(f'{n:02d}' for n in cs)


audit = json.loads((OBS / '2027002-analysis-audit.json').read_text(encoding='utf-8'))
state_rows = ''
for z in Z:
    sv = audit['state_after_2027001'][z]
    state_rows += (f"| {z} | {sv['subklass']} | {sv['tier']} | {sv['gap']} | {sv['streak']} "
                   f"| {sv['balls_in_2027001']} | {sv['freq20']} |\n")

# ---- record
record = {
    'schema_version': '2027002-manual-revision-v1',
    'record_type': 'pre-draw manual selection superseding the machine candidate (standing user instruction)',
    'target_period': 2027002, 'analysis_cutoff_period': 2027001,
    'instructed_on': '2027-01-01 (standing instruction, first applied at the manual 366 list)',
    'user_instruction': '需要人工挑选，而不是机器 (manual selection required, not the machine rule); reaffirmed implicitly by every cycle since the manual 366 list. Slot semantics retained: Top, A-D display, one reserve; pair=Top+A, triple=Top+B+C.',
    'method_version': 'manual method v2',
    'strategy_update_from_366_misses': [
        'Keep the rebound weighting that worked at 366: short-rest hot identities （鷄 gap-2 Top hit; 龍 gap-3 C hit with two balls) and the gap-2 reserve （兔 hit).',
        'Cap momentum/continuity bets at ONE identity (the D slot): at 366 both continuity bets failed (A=狗 missed for the second straight period; D=虎 momentum missed).',
        'Distinguish just-drawn identities by type instead of blanket exclusion: at 366 the blanket exclusion of all 365 identities threw out 鼠， the only pool-outside identity drawn (two balls). Just-returned double-ball identities are evaluated on their own profile.',
        'Do not chase back-to-back special-ball heat: 牛 drew the 364 and 365 specials back to back and was then absent.',
        'Five-code sign: keep in display while it is present (five_present is the highest in-sample class) but not by mechanical default at Top; at 366 馬 sat at B and hit.',
    ],
    'supersedes': {
        'machine_candidate_path': 'observations/2027002-candidate.json',
        'machine_rule': 'revision-7 unified ordering (observations/2027002-reanalysis.py)',
        'machine_selection': {'display_zodiacs': machine['display_zodiacs'], 'reserve_zodiacs': machine['reserve_zodiacs'],
                              'top_zodiac': machine['top_zodiac'], 'pair_zodiacs': machine['pair_zodiacs'],
                              'triple_zodiacs': machine['triple_zodiacs']},
        'status': 'superseded before the 2027002 draw under the standing manual-selection instruction; retained unmodified for audit; not scored as the 002 list',
    },
    'selection': {
        'method': 'manual human-style judgment over the post-2027001 state (manual method v2; not the revision-7 mechanical ordering); same slot semantics: Top, A-D display, one reserve; pair=Top+A, triple=Top+B+C',
        'top_zodiac': top, 'A_zodiac': A, 'B_zodiac': B, 'C_zodiac': C, 'D_zodiac': D,
        'reserve_zodiacs': reserve, 'display_zodiacs': display, 'universe_zodiacs': pool,
        'pair_zodiacs': pair, 'triple_zodiacs': triple,
        'display_codes_sorted': display_codes, 'display_code_count': len(display_codes),
        'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
        'display_previous_identity_overlap': [z for z in display if z in prev001],
        'display_previous_identity_count': sum(1 for z in display if z in prev001),
        'site_decision_U': U,
    },
    'rationale': [
        f'Top {top}: two balls at 365 (07, 19) and two balls again at 2027001 (19 main + 43 special) - the only identity with back-to-back double-ball draws; freq20=12. At 366 it was thrown out by blanket just-drawn exclusion and returned as the sole pool-outside miss; v2 evaluates just-returned double-ball profiles on their own merit. One momentum slot only: 鼠 carries the continuity risk alone at Top.',
        f'A {A}: absent at 2027001 after back-to-back draws (42牛 special at 364, 42牛 main at 365) - gap-1 rebound; freq20=11.',
        f'B {B}: the five-code sign (13馬） returned at 2027001, so five_present (in-sample rate 0.5777, the highest class) - kept in display at B, where it hit at 366, and not mechanically promoted to Top (machine reference tops it again; manual v2 does not default).',
        f'C {C}: returned at 2027001 after three absences with two balls (39, 27) - newly-returned double, hot short-rest profile; a 366 triple member retained for one more period.',
        f'D {D}: absent at 2027001 (gap-1), freq20=12 joint-hottest; the single permitted momentum bet at the weakest slot (366 D pick missed, so no second continuity bet is stacked beside it).',
        f'Reserve {reserve[0]}: returned at 2027001 after two absences (34鷄， the manual 366 Top hit); same s1ret2p class as 兔， chosen over 兔 because at 366 it was the Top pick and 兔 just served as the hitting reserve - rotation, not repetition.',
        'Left out deliberately: 蛇/羊/猴 (gap-1 like 牛/虎 but colder on freq20 - class-internal heat taken instead), 兔 (see reserve), 狗 (gap-2; missed as A at both 365-machine and 366-manual - continuity now falsified twice, parked outside the pool under watch), 豬 (gap-4, coldest).',
        'Overlap honesty: the manual display repeats THREE identities from 2027001 （鼠，馬，龍）, versus one for the manual 366 list. This is not diversification for its own sake: the three repeats are the double-ball streak （鼠）, the five-code return （馬） and the newly-returned double （龍） - the three profiles v2 rates above a plain gap-1 identity. The machine reference repeats two （馬，鼠）. The risk is disclosed, not hidden.',
    ],
    'layout_uniform_probabilities': {'P_top': round(p_top, 4), 'P_pair': round(p_pair, 4),
                                     'P_triple': round(p_triple, 4), 'expected_complete_columns': round(exp_cols, 4)},
    'caveats': [
        'Manual judgment, exploratory and post hoc; not preregistered and no predictive edge claimed. The machine candidate remains the auditable rule-based record; 2027002 will be settled against THIS manual list.',
        '2027001 result per user screenshot + third-party endpoint (same lineage), not official certification. Issue numbering rolled over to 2027; the code map is still the 2026 CNY map （馬 five-code) per the era map in the audit data.',
    ],
}
(OBS / '2027002-manual-revision.json').write_text(
    json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('wrote observations/2027002-manual-revision.json')

# ---- chart patch: append 2027001 row + manual decision key (271 rows)
CHART = ROOT / 'zodiac_trend.html'
html = CHART.read_text(encoding='utf-8')


def rep(tag, old, new):
    global html
    n = html.count(old)
    assert n == 1, f'{tag}: expected 1 match of {old[:80]!r}, got {n}'
    html = html.replace(old, new, 1)
    print(f'patched {tag}')


old_row = '[2026365,"12/31",[38,7,35,19,42,36],[5,0,8,0,1,7],41,2]'
assert '[2027001,' not in html, 'chart already has 2027001 row'
rep('chart row 2027001', old_row,
    old_row + ',[2027001,"01/01",[19,34,39,27,13,28],[0,9,4,4,6,3],43,0]')
rep('chart header', '新澳门 2026096–2026365 · 270期数据', '新澳门 2026096–2027001 · 271期数据')
rep('chart banner', '人工方案展示 · 366条件候选（依据365）·六肖含替补·无摇号',
    '人工方案展示 · 2027002条件候选（依据2027001）·六肖含替补·无摇号')
old_tail = ('"2026365":{"U":[9,10,6,4,2,3],"top":9,"A":10,"B":6,"C":4,"D":2,'
            '"pair":[9,10],"triple":[9,6,4],"top_overlap_mode":"coverage"}}; let COLS=100')
new_tail = ('"2026365":{"U":[9,10,6,4,2,3],"top":9,"A":10,"B":6,"C":4,"D":2,'
            '"pair":[9,10],"triple":[9,6,4],"top_overlap_mode":"coverage"},\n'
            '  "2027001":{"U":[0,1,6,4,2,9],"top":0,"A":1,"B":6,"C":4,"D":2,'
            '"pair":[0,1],"triple":[0,6,4],"top_overlap_mode":"coverage"}}; let COLS=100')
rep('site decision 2027001 (manual)', old_tail, new_tail)
rep('decision ledger comment',
    'const MANUAL_SITE_DECISIONS_V50={',
    '// 2027001键：2027002条件候选（2027-01-01），人工挑选v2（用户既定指示「需要人工挑选，而不是机器」，366起沿用；槽位语义不变：pair=Top+A、triple=Top+B+C）。\n'
    '// Top鼠，A牛，B馬，C龍，D虎，鷄替补；二肖鼠＋牛，三肖鼠＋馬＋龍。依据见observations/2027001-settlement.md（2027001结算：人工366名单Top鷄中、三肖鷄＋馬＋龍全、展示3/5、替补兔中；未中归因与策略更新v2同文）。同轮机器修订7名单（馬鼠牛虎蛇＋羊替补）开奖前废止留档。2027001结果由用户截图转录、第三方年度接口相符，非官方认证；号码图仍为2026年图（13馬五码）。\n'
    'const MANUAL_SITE_DECISIONS_V50={')
rep('userProvidedManual', '|| r[0]===2026365;', '|| r[0]===2026365 || r[0]===2027001;')
rep('rowDateShown', "|| r[0]===2026365) ? '手工未核验'", "|| r[0]===2026365 || r[0]===2027001) ? '手工未核验'")
CHART.write_text(html, encoding='utf-8')
print('patched chart (271 rows, manual decision 2027001)')

# ---- settlement.md (2027001 review + miss analysis + strategy v2 + 002 picks)
md = f"""# 2027001复盘 · 人工366名单结算（Top＋三肖双中） · 未命中归因 · 策略更新v2 · 2027002人工挑选

## 1. 2027001开奖

`19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠`（期号 2027001，2027年首期、顺次第366期；号码与生肖转录自用户截图，第三方年度接口 `history.macaumarksix.com/history/macaujc2/y/2027` 给出时间 2027-01-01 21:32:32、号码与生肖一致，与仓库历史文件同源，非官方或监管认证）。五个不同身份（鼠、鷄、龍、馬、兔）→ **K=5**；龍占两球（39、27），特码 43鼠与首球同身份。与365重复的身份为 **鼠**（1 个）。

## 2. 366人工名单逐项结算（机器档 `2027001-settlement.json`）

被结算的是人工366名单（`2026366-manual-revision.json`）：Top鷄；A狗、B馬、C龍、D虎；替补兔；二肖鷄＋狗；三肖鷄＋馬＋龍。

| 项目 | 结果 |
|---|---|
| Top 鷄 | **命中**（34鷄 正选） |
| 二肖 鷄＋狗 | 1/2（鷄中、狗未中） |
| 三肖 鷄＋馬＋龍 | **3/3 完整**（13馬、27/39龍、34鷄） |
| 展示五肖 | **3/5**（鷄、馬、龍）；21码中 4 个 `13 27 34 39`（均匀期望 3.00 码 / 2.4408 身份） |
| 六肖池 | 4/6 身份（+兔）；25码中 5 个（均匀期望 3.57） |
| 替补 兔 | **命中**（28兔） |
| D位 虎 | 未中（D位累计 21/46，仍为最弱位） |
| 池外开出 | 鼠（19 主球 + 43 特码，双球）；池内未开：狗、虎 |

完整栏 2 个（Top、三肖）——人工名单发布以来首次双栏。注：结构均匀概率（按码数精确枚举，366名单口径）P_top={p_top:.4f}、P_pair、P_triple 见366人工记录；样本内描述，不声称优势。

**被废止机器名单的反事实结算（仅诊断）：** 修订7机器名单（Top馬，展示馬牛虎蛇鼠，替补狗）同开奖结果为 Top馬 命中、二肖 1/2、三肖 1/3、展示 2/5、六肖池 2/6、替补未中，完整栏 1 个（Top）。两单差：人工赢在三肖完整与替补命中；机器赢在把鼠（双球）留在池内。

## 3. 未命中归因（2027001）

命中侧机制（人工v1的回补逻辑成立）：鷄（缺2期回补）Top 命中；龍（缺3期）双球回归补满三肖；兔（缺2期）替补命中；馬（五码、缺1期）B位命中。四选四回补全兑现。

未命中侧机制（两类连续性押注全部落空）：

1. **A位狗（连续性）**：365机器名单A位、366人工名单A位连续两期落空，現缺2期。教训：单球连2后的「只歇1期」惯性在本窗口已被证伪两次，不再默认保留。
2. **D位虎（动量）**：364三球＋365特码全场最热，2027001缺席。教训：最热身份的动量延续在该形态下不可靠；动量仓限一位（v2）。
3. **池外鼠（唯一池外开出）**：366以「整批排除365开出身份」处理，鼠（365双球回归型）被误杀。教训：刚开出身份须按类型区分，不得一刀切——双球回归型的再现概率（样本内 streak2p_multi 0.4704）与缺1类同级，但形态信息更多。
4. **结构面**：K=5（继365的K=6），五身份中四池内一池外（鼠双球占两球位）— 池外双球是本期展示3/5而非4/5的主因，属单期方差，不据此改排序键。

## 4. 策略更新 v2（人工法，2027002起执行）

1. **保留回补加权**：缺2–3期的热身份回补（鷄/龍/兔本期全中）仍是人工第一信号。
2. **动量仓上限一位**：连续性/动量押注只允许一个身份，放在D位（最弱位）或Top（二选一，不叠加）。366双押双空为戒。
3. **刚开出身份按类型分拣**：双球回归型（just-returned double）可留一位（本期留鼠于Top）；单球型与特码连热型不追。
4. **不追连热特码**：牛364/365特码连二后2027001缺席即为样本内证伪形态。
5. **五码肖在榜但不机械居首**：366馬在B位命中、机器名单Top馬亦命中——五码留在展示（B位）保留结构性5码池，同时避免单点共担全部三栏。

## 5. 状态表（截至 2027001，行为页序；机器审计同文）

| 生肖 | 子类 | 层 | 缺期 | 连期 | 2027001球数 | 近20期次数 |
|---|---|---|---|---|---|---|
{state_rows}
## 6. 分层回放与轨道（样本内诊断，2410期对；不声称样本外优势）

- 子类基率（样本内）：five_present 0.5777、fiveabs_gap1 0.6028、gap1 0.4683、gap2_3 0.4527、gap4p 0.4236、s1ret2p 0.4560、streak2p_multi 0.4704。
- 修订7统一排序全程回放 2.4992 vs 均匀零假设 2.3639（样本内差 +0.1352）；按上期K分层：K7后 2.5610 vs 2.4047（n=328）、K4后 2.2552 vs 2.2989（n=145，低于零假设——修订8的K4分支正是为此存在，本期K=5分支休眠）。
- 分层槽位命中（52张已发布名单）：five_code 31/46、streak2p_single 36/67、tie_present 17/44、gap1 33/56、gap2_3 16/33、gap4p 0/10、streak2p_multi 7/10（缺4类槽位样本内0命中）。
- 已发布名单轨道（52 张，2026309–2027001）：展示身份均值 2.654 vs 均匀 2.444，Top 命中 33/52；近8张差值转正（+0.104）。布局反事实（修订3布局，52张）：完整栏 60、零栏名单 19。
- 完整分层/多维审计：`2027002-analysis-audit.json`。

## 7. 2027002人工名单（人工v2；探索性、事后、非预注册）

**当前候选（人工挑选）：** 六肖池鼠、牛、馬、龍、虎、鷄；Top鼠；A牛、B馬、C龍、D虎；替补鷄；二肖鼠＋牛；三肖鼠＋馬＋龍；展示鼠、牛、馬、龍、虎。

**展示21码：** `{codes(display_codes)}`
**六肖池25码：** `{codes(pool_codes)}`

逐位理由：

- **Top 鼠**：365双球后2027001再双球（主＋特），连续双球唯一形态、近20期12次；366整批排除的教训本期不重演，双球回归型留一位首位，连续性风险自担已明示。
- **A 牛**：364特码＋365主球连2后缺1期，缺1回补；近20期11次。
- **B 馬**：五码13馬2027001回归（five_present类样本内最高档），留B位（366同位命中），不机械升Top。
- **C 龍**：缺3期后双球回归（39、27），新回归双球型；366三肖成员保留一位。
- **D 虎**：缺1期、近20期12次并列最热；v2唯一动量仓，置最弱D位。
- **替补 鷄**：缺2期后单球回归（34鷄，366 Top正选）；与兔同子类，取轮换（兔366已作命中替补）。
- **不入池**：蛇/羊/猴（缺1同类但近20热度次之，类内取热）；兔（同子类轮换）；狗（缺2，连两期A位落空，连续性证伪，池外观察）；豬（缺4最冷）。
- **重合明示**：展示与2027001重合3个（鼠、馬、龍）——三者分别为连续双球、五码回归、新回归双球，是v2按类型分拣的结果，非分散纪律的退让；机器参考名单重合2个（馬、鼠）。

被废止的机器参考：修订7统一排序（Top馬，展示馬鼠牛虎蛇，替补羊，二肖馬＋鼠，三肖馬＋牛＋虎）于2027002开奖前按既定人工指示废止，机器档（`2027002-candidate.json` / 冻结 / 审计）保留原文，2027002改按本人工名单结算。

## 8. 口径与免责

探索性、事后、非预注册分析；所有费率与回放为样本内诊断，**不声称预测优势**。2027001数据来源为用户截图＋同源第三方年度接口，非官方认证。号码→生肖图按审计数据中的纪元映射（2027001仍用2026年图，13馬五码；新纪元自2027-02-06起）。
"""
(OBS / '2027001-settlement.md').write_text(md, encoding='utf-8')
print('wrote observations/2027001-settlement.md')

# ---- 2027002 index page (manual)
page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>2027001复盘 · 2027002人工挑选v2（取代机器参考）</title>
<style>
body{{font-family:system-ui,'PingFang SC','Microsoft YaHei',sans-serif;max-width:900px;margin:24px auto;padding:0 16px;line-height:1.75;color:#222}}
table{{border-collapse:collapse;margin:10px 0}}td,th{{border:1px solid #bbb;padding:4px 10px;text-align:center}}
code{{background:#f0f0f0;padding:1px 5px}} .note{{color:#555;font-size:.92em}}
</style></head><body>
<h1>2027002人工挑选（v2；机器名单废止留档）</h1>
<p>2027001 开奖（2027-01-01，2027年首期）：19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠，五个身份 <b>K=5</b>，龍占两球、特码43鼠与首球同身份，与365仅重复鼠。号码与生肖转录自用户截图，第三方年度接口时间 2027-01-01 21:32:32 相符，非官方认证。366人工名单结算：Top鷄 <b>命中</b>、三肖鷄＋馬＋龍 <b>完整</b>、二肖鷄＋狗 1/2、展示 <b>3/5</b>、替补兔命中，完整栏 2 个；未中：A狗、D虎（两项连续性押注全空），池外仅鼠（双球）。详见 <a href="2027001-settlement.md">2027001复盘完整分析</a>。</p>
<h2>2027002人工名单（探索性、事后、非预注册；人工法v2）</h2>
<p><strong>当前候选（人工挑选）：</strong>六肖池鼠、牛、馬、龍、虎、鷄；Top鼠；A牛、B馬、C龍、D虎；替补鷄；二肖鼠＋牛；三肖鼠＋馬＋龍；展示鼠、牛、馬、龍、虎。</p>
<p><strong>展示21码：</strong><code>{codes(display_codes)}</code><br><strong>六肖池25码：</strong><code>{codes(pool_codes)}</code></p>
<h3>逐位理由（人工判断v2，非排序键输出）</h3>
<ul>
<li><b>Top 鼠</b>：365双球＋2027001主球与特码再双球——连续双球唯一形态；366整批排除刚开出身份误杀鼠，本期按类型分拣留一位首位（唯一动量/连续仓，风险明示）。</li>
<li><b>A 牛</b>：364特码＋365主球连2后缺1期，缺1回补。</li>
<li><b>B 馬</b>：五码13馬2027001回归（样本内最高档 five_present），留B位不机械居首（366同位命中）。</li>
<li><b>C 龍</b>：缺3期后双球回归（39、27），新回归双球型入三肖。</li>
<li><b>D 虎</b>：缺1期、近20期12次最热梯队；v2唯一动量仓置最弱位（366双押双空为戒）。</li>
<li><b>替补 鷄</b>：缺2期后单球回归（366 Top正选）；与兔同子类，轮换取鷄。</li>
<li><b>不入池</b>：蛇/羊/猴（缺1同类热度次之）、兔（轮换）、狗（缺2且连两期A位落空，连续性证伪）、豬（缺4最冷）。</li>
</ul>
<p class="note">集中度明示：展示与2027001重合3个（鼠、馬、龍）——分别为连续双球、五码回归、新回归双球三类形态，非一刀切分散；机器参考名单重合2个。二三肖共因仍是 Top鼠（结构均匀概率：P_top {p_top:.4f}、P_pair {p_pair:.4f}、P_triple {p_triple:.4f}，样本内、不声称优势）。</p>
<p><strong>被废止的机器参考（留档）：</strong>修订7统一排序名单為馬、鼠、牛、虎、蛇（Top馬，替补羊，二肖馬＋鼠，三肖馬＋牛＋虎）。按既定人工挑选指示于开奖前废止，机器档保留原文供审计，2027002按本页人工名单结算。分层回放与多维审计复测（2410期对）见复盘。</p>
<ul><li><a href="2027002-manual-revision.json">人工修订记录</a> · <a href="2027002-candidate.json">机器候选（已废止·留档）</a> · <a href="2027002-freeze-record.json">机器冻结记录</a> · <a href="2027002-analysis-audit.json">机器审计</a> · <a href="2027001-settlement.md">2027001复盘完整分析</a> · <a href="2027001-settlement.json">2027001结算</a></li></ul>
</body></html>
"""
(OBS / '2027002-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2027002-index.html (manual v2)')


def replace_between(path, start_marker, end_marker, new_text, tag):
    text = Path(path).read_text(encoding='utf-8')
    i = text.index(start_marker)
    j = text.index(end_marker, i)
    Path(path).write_text(text[:i] + new_text + text[j:], encoding='utf-8')
    print(f'patched {tag}')


# ---- observations/index.html current card
obs_idx = OBS / 'index.html'
text = obs_idx.read_text(encoding='utf-8')
si = text.index('<h2>2026366条件候选（人工挑选')
sec_start = text.rfind('<section class="card">', 0, si)
sec_end = text.index('</section>', si) + len('</section>')
new_card = f'''<section class="card">
<h2>2027002条件候选（人工挑选v2；非官方；机器参考废止留档）</h2>
<p><strong>当前候选（人工）：</strong>六肖池鼠、牛、馬、龍、虎、鷄；Top鼠；A牛、B馬、C龍、D虎；替补鷄；二肖鼠＋牛；三肖鼠＋馬＋龍；展示鼠、牛、馬、龍、虎。人工v2依据：366回补四选四全中（鷄/龍/兔/馬），两项连续性押注全空（狗、虎）——本期动量仓只留一位（鼠Top，连双球形态），剛开出身份按类型分拣不再整批排除；牛缺1回补A；馬五码回归留B不居首；龍新回归双球留C；虎缺1热度留D；鷄替补轮换。展示与2027001重合3个，已在说明页明示。</p>
<p><strong>展示21码：</strong><code>{codes(display_codes)}</code><br><strong>六肖池25码：</strong><code>{codes(pool_codes)}</code></p>
<p class="muted">触发：2027001开奖后按既定人工挑选指示结算366并更新策略（v2）。原修订7机器参考名单（馬、鼠、牛、虎、蛇，替补羊）于开奖前废止，机器档保留原文供审计，2027002改按人工名单结算（见 2027002-manual-revision.json）。366结算见下卡；分层回放与多维审计复测（2410期对）见复盘。</p>
<ul><li><a href="2027002-index.html">2027002人工说明页</a> · <a href="2027002-manual-revision.json">人工修订记录</a> · <a href="2027001-settlement.md">2027001复盘与分析</a> · <a href="2027002-candidate.json">机器候选（已废止·留档）</a></li></ul>
</section>'''
obs_idx.write_text(text[:sec_start] + new_card + text[sec_end:], encoding='utf-8')
print('patched observations/index.html card')

# ---- observations/README.md sections
replace_between(OBS / 'README.md',
                '## 2026366条件候选（当前展示', '\n## 2026365已按365结算',
                f'''## 2027002条件候选（当前展示；人工挑选v2；非官方；机器参考废止留档）

- 六肖池鼠、牛、馬、龍、虎、鷄；Top鼠；A=牛、B=馬、C=龍、D=虎；替补鷄；二肖鼠＋牛；三肖鼠＋馬＋龍；展示鼠、牛、馬、龍、虎。展示21码／池25码。
- **人工v2（既定指示「需要人工挑选，而不是机器」沿用）**：由366未命中归因更新——回补加权保留（鷄/龍/兔/馬366四选四命中）；动量/连续押注限一位（366狗、虎双押双空）；刚开出身份按类型分拣（366整批排除误杀双球鼠，本期鼠以连续双球形态留Top）；不追连热特码（牛样本内证伪）；五码馬在榜B位、不机械居首。逐位：鼠（连两期双球、近20期12次）Top；牛（连2后缺1）A；馬（五码2027001回归，five_present样本内最高档）B；龍（缺3后双球回归）C；虎（缺1、近20期12次）D为唯一动量仓；鷄（缺2单球回归，与兔同类轮换）替补。不入池：蛇羊猴（缺1同类较冷）、兔（轮换）、狗（缺2且连两期A落空）、豬（缺4）。展示与2027001重合3个已明示。原修订7机器参考（馬鼠牛虎蛇＋羊替补）开奖前废止，机器候选/冻结/审计原文留档，记录见 `2027002-manual-revision.json`。探索性、事后、不声称预测优势。
- [说明页](2027002-index.html) · [人工修订记录](2027002-manual-revision.json) · [2027001复盘与分析](2027001-settlement.md) · [机器候选（已废止·留档）](2027002-candidate.json) · [机器审计](2027002-analysis-audit.json)。

## 2027001已按人工366名单结算

- 2027001（2027-01-01）：19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠，K=5。人工366名单：Top鷄命中、二肖鷄＋狗1/2、三肖鷄＋馬＋龍完整、展示3/5、六肖池4/6、替补兔命中，完整栏2个；D位虎未中（累计21/46），池外仅鼠（双球）。被废止机器名单反事实：完整栏1个（Top馬）。未命中归因与策略v2见 `2027001-settlement.md` 第3–4节。\n''', 'observations/README.md 2027002 section')

# ---- root README.md sections
replace_between(ROOT / 'README.md',
                '## 2026366条件候选（当前展示', '\n## 2026365已按365结算',
                f'''## 2027002条件候选（当前展示；人工挑选v2，机器参考废止留档）

- 六肖池**鼠、牛、馬、龍、虎、鷄**；Top**鼠**；A牛/B馬/C龍/D虎；二肖**鼠＋牛**；三肖**鼠＋馬＋龍**；展示五肖**鼠、牛、馬、龍、虎**；**鷄**替补。
- 展示21码：`{codes(display_codes)}`；六肖池25码：`{codes(pool_codes)}`。
- **人工v2（2027-01-01，366归因后更新）**：366人工名单结算Top鷄中、三肖全、展示3/5、替补兔中（完整栏2）；未中归因：回补逻辑四选四成立，两项连续性押注（A狗、D虎）全空，整批排除误杀双球鼠。v2规则：回补加权保留、动量仓限一位、刚开出身份按类型分拣、不追连热特码、五码在榜不居首。原修订7机器参考（馬、鼠、牛、虎、蛇，Top馬，替补羊）开奖前废止留档，2027002改按本人工名单结算。展示与2027001重合鼠馬龍3个（形态分拣结果，已明示）。期望命中身份数（均匀7/49按码数精确枚举）：展示2.44、池2.91；分层回放2410期对样本内诊断见复盘——**不构成预测优势**。
- [2027002人工说明页](observations/2027002-index.html) · [人工修订记录](observations/2027002-manual-revision.json) · [2027001复盘与分析](observations/2027001-settlement.md) · [机器候选（已废止·留档）](observations/2027002-candidate.json) · [SHA清单](observations/2027002.sha256)。

## 2027001已按人工366名单结算

- 2027001：19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠（K=5）。Top鷄命中、三肖鷄＋馬＋龍完整、展示3/5、替补兔命中；狗、虎连续性押注落空，池外双球鼠。归因与策略v2详见 `observations/2027001-settlement.md`。\n''', 'README.md 2027002 section')

# ---- pre-registration/README.md blocks
replace_between(ROOT / 'pre-registration' / 'README.md',
                '## 2026366条件候选登记', '\n## 2026365条件候选登记',
                '''## 2027002条件候选登记（非预注册；人工挑选v2）

- 截点2027001，目标2027002；**人工名单v2**：六肖鼠、牛、馬、龍、虎、鷄；Top鼠；二鼠＋牛；三鼠＋馬＋龍；展示鼠、牛、馬、龍、虎；鷄替补；展示21码／池25码。
- 未创建2027002方法预注册。既定指示「需要人工挑选，而不是机器」沿用：修订7统一排序机器参考（Top馬，展示馬鼠牛虎蛇，替补羊）于开奖前废止，机器档原文留存供审计；2027002结算对象为人工名单（方法v2，含366归因更新：动量限一位、刚开出按类型分拣），记录与逐位理由见 `2027002-manual-revision.json`。人工判断无样本外地位；既有分层回放（2410期对，修订7样本内）与市面维度复测见2027001复盘，不声称预测优势。[人工说明页](../observations/2027002-index.html) · [人工修订记录](../observations/2027002-manual-revision.json) · [2027001复盘](../observations/2027001-settlement.md) · [机器候选（已废止·留档）](../observations/2027002-candidate.json)。

## 2026366条件候选登记（非预注册；人工挑选取代机器名单；已按2027001结算）

- 截点2026365，目标2026366（开奖为2027001）；**人工名单**：六肖鷄、狗、馬、龍、虎、兔；Top鷄；二鷄＋狗；三鷄＋馬＋龍；展示鷄、狗、馬、龍、虎；兔替补；展示21码／池25码。结算：Top命中、三肖完整、展示3/5、替补命中、完整栏2个（归因与v2更新见2027001复盘）。
''', 'pre-registration README 2027002 block')

# ---- verify chart
html = CHART.read_text(encoding='utf-8')
assert '[2027001,"01/01",[19,34,39,27,13,28],[0,9,4,4,6,3],43,0]' in html
assert '"2027001":{"U":[0,1,6,4,2,9],"top":0,"A":1,"B":6,"C":4,"D":2,"pair":[0,1],"triple":[0,6,4]' in html
assert '271期数据' in html
print('verified chart 271 rows + manual decision 2027001')
print('manual render ok')
