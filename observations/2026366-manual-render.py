#!/usr/bin/env python3
"""Manual-selection revision for 2026366 (user instruction 2027-01-01:
需要人工挑选，而不是机器）.

The machine candidate produced by 2026366-reanalysis.py (revision-7 unified
ordering: display 馬、牛、虎、蛇、鼠， reserve 狗） is SUPERSEDED before the
2026366 draw and retained unmodified. This script:
  - writes observations/2026366-manual-revision.json (record + rationale)
  - patches the 2026365 chart decision key to the manual picks + ledger note
  - rewrites observations/2026366-index.html as the manual-picks page
  - replaces the 366 sections/cards in observations/index.html,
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

# ---- manual selection (human judgment applied 2027-01-01, before the draw)
top = '鷄'; A = '狗'; B = '馬'; C = '龍'; D = '虎'; reserve = ['兔']
display = [top, A, B, C, D]
pool = display + reserve
pair = [top, A]
triple = [top, B, C]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
prev365 = {'蛇', '鼠', '猴', '牛', '羊', '虎'}
machine = json.loads((OBS / '2026366-candidate.json').read_text(encoding='utf-8'))['selection']
assert display_codes == [1, 3, 5, 9, 10, 13, 15, 17, 21, 22, 25, 27, 29, 33, 34, 37, 39, 41, 45, 46, 49]
assert len(display_codes) == 21 and len(pool_codes) == 25
assert [z for z in display if z in prev365] == ['虎']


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
assert dec == {'U': [9, 10, 6, 4, 2, 3], 'top': 9, 'A': 10, 'B': 6, 'C': 4, 'D': 2,
               'pair': [9, 10], 'triple': [9, 6, 4], 'top_overlap_mode': 'coverage'}, dec


def codes(cs):
    return ' '.join(f'{n:02d}' for n in cs)


# ---- record
record = {
    'schema_version': '2026366-manual-revision-v1',
    'record_type': 'pre-draw manual replacement of the machine candidate (user instruction)',
    'target_period': 2026366, 'analysis_cutoff_period': 2026365,
    'instructed_on': '2027-01-01',
    'user_instruction': '需要人工挑选，而不是机器 (manual selection required, not the machine rule); preceded by the user questioning the machine Top pick （还马呢？).',
    'supersedes': {
        'machine_candidate_path': 'observations/2026366-candidate.json',
        'machine_rule': 'revision-7 unified ordering (observations/2026366-reanalysis.py)',
        'machine_selection': {'display_zodiacs': machine['display_zodiacs'], 'reserve_zodiacs': machine['reserve_zodiacs'],
                              'top_zodiac': machine['top_zodiac'], 'pair_zodiacs': machine['pair_zodiacs'],
                              'triple_zodiacs': machine['triple_zodiacs']},
        'status': 'superseded before the 2026366 draw (2027-01-01 evening); retained unmodified for audit; not scored as the 366 list',
    },
    'selection': {
        'method': 'manual human-style judgment over the post-365 state (not the revision-7 mechanical ordering); same slot semantics: Top, A-D display, one reserve; pair=Top+A, triple=Top+B+C',
        'top_zodiac': top, 'A_zodiac': A, 'B_zodiac': B, 'C_zodiac': C, 'D_zodiac': D,
        'reserve_zodiacs': reserve, 'display_zodiacs': display, 'universe_zodiacs': pool,
        'pair_zodiacs': pair, 'triple_zodiacs': triple,
        'display_codes_sorted': display_codes, 'display_code_count': len(display_codes),
        'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
        'display_previous_identity_overlap': [z for z in display if z in prev365],
        'display_previous_identity_count': sum(1 for z in display if z in prev365),
        'site_decision_U': U,
    },
    'rationale': [
        f'Top {top}: drawn in 362 and 363, then absent two periods (364-365) - a hot identity on a short rest; manual first pick for the rebound, instead of the machine default five-code top.',
        f'A {A}: drawn 363-364 (single ball each), absent only 365 - near-term continuity kept at A.',
        f'B {B}: the five-code sign stays in the display (structural 5-code pool) but is demoted from the automatic top slot after missing 365; the user explicitly questioned another machine 馬 top （还马呢？), and 2026 was the horse year - manual judgment no longer defaults to it.',
        f'C {C}: absent since 362 (three periods, joint-coldest with 豬）; manual cold-rebound pick into the triple.',
        f'D {D}: the hottest recent identity (three balls in 364, the 365 special) - retained for momentum at the weakest display slot rather than stacked at the front.',
        f'Reserve {reserve[0]}: same 362-363-then-rest trajectory as 鷄， but it just missed as D at 365; held as reserve.',
        'Left out deliberately: 牛 (special in both 364 and 365 - two straight hot specials, avoided as a chase), 蛇/鼠/猴/羊 (all drawn at 365), 豬 (joint-coldest with 龍； one cold slot was taken by 龍， 豬 stays under watch).',
        'Overlap discipline: the manual display repeats only ONE identity from the just-drawn 365 （虎 at D), versus FOUR in the machine list （牛虎蛇鼠） - the diversification the user asked manual picking to provide.',
    ],
    'layout_uniform_probabilities': {'P_top': round(p_top, 4), 'P_pair': round(p_pair, 4),
                                     'P_triple': round(p_triple, 4), 'expected_complete_columns': round(exp_cols, 4)},
    'caveats': [
        'Manual judgment, exploratory and post hoc; not preregistered and no predictive edge claimed. The machine candidate remains the auditable rule-based record; 366 will be settled against THIS manual list.',
        '365 result per user screenshot + third-party endpoint (same lineage), not official certification.',
    ],
}
(OBS / '2026366-manual-revision.json').write_text(
    json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('wrote observations/2026366-manual-revision.json')

# ---- chart decision patch
CHART = ROOT / 'zodiac_trend.html'
html = CHART.read_text(encoding='utf-8')
old_dec = '"2026365":{"U":[6,1,2,5,0,10],"top":6,"A":1,"B":2,"C":5,"D":0,"pair":[6,1],"triple":[6,2,5],"top_overlap_mode":"coverage"}'
new_dec = '"2026365":{"U":[9,10,6,4,2,3],"top":9,"A":10,"B":6,"C":4,"D":2,"pair":[9,10],"triple":[9,6,4],"top_overlap_mode":"coverage"}'
assert html.count(old_dec) == 1, 'chart 2026365 decision not found once'
html = html.replace(old_dec, new_dec, 1)
note = ('// 2027-01-01用户要求人工挑选：366改用人工名单（Top鷄，A狗，B馬，C龍，D虎，兔替补；二肖鷄＋狗，三肖鷄＋馬＋龍），'
        '开奖前废止修订7机器候选（馬牛虎蛇鼠＋狗替补，留档不删），见observations/2026366-manual-revision.json。\n')
anchor = 'const MANUAL_SITE_DECISIONS_V50={'
assert html.count(anchor) == 1, 'decision anchor'
html = html.replace(anchor, note + anchor, 1)
CHART.write_text(html, encoding='utf-8')
print('patched chart decision 2026365 -> manual picks')

# ---- 366 index page (manual)
page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>2026365复盘 · 2026366人工挑选（取代机器候选）</title>
<style>
body{{font-family:system-ui,'PingFang SC','Microsoft YaHei',sans-serif;max-width:900px;margin:24px auto;padding:0 16px;line-height:1.75;color:#222}}
table{{border-collapse:collapse;margin:10px 0}}td,th{{border:1px solid #bbb;padding:4px 10px;text-align:center}}
code{{background:#f0f0f0;padding:1px 5px}} .note{{color:#555;font-size:.92em}}
</style></head><body>
<h1>2026366人工挑选（用户要求改人工、废止机器候选）</h1>
<p>2026365 开奖（2026-12-31）：38蛇 07鼠 35猴 19鼠 42牛 36羊 + 41虎，六个身份 <b>K=6</b>，鼠占两球，与364重复 牛、虎、蛇。号码与生肖转录自用户截图，第三方年度接口时间 2026-12-31 21:32:32 相符，非官方认证。365 结算：Top馬 <b>未中</b>（三连命中后断）、二肖馬＋狗 0/2、三肖馬＋牛＋鼠 2/3、展示 <b>2/5</b>（牛、鼠）、21码中3个、六肖池2/6、替补鷄未中；D位兔未中，池外开出猴、羊、虎、蛇。完整栏 0 个。详见 <a href="2026365-settlement.md">365复盘完整分析</a>。</p>
<h2>2026366人工名单（探索性、事后、非预注册；上期K=6之后的状态上人工判断）</h2>
<p><strong>当前候选（人工挑选）：</strong>六肖池鷄、狗、馬、龍、虎、兔；Top鷄；A狗、B馬、C龍、D虎；替补兔；二肖鷄＋狗；三肖鷄＋馬＋龍；展示鷄、狗、馬、龍、虎。</p>
<p><strong>展示21码：</strong><code>{codes(display_codes)}</code><br><strong>六肖池25码：</strong><code>{codes(pool_codes)}</code></p>
<h3>逐位理由（人工判断，非排序键输出）</h3>
<ul>
<li><b>Top 鷄</b>：362、363连出后歇2期（364–365），热身份短歇后的人工回补位，不再机械默认五码居首。</li>
<li><b>A 狗</b>：363–364连2单球、365只歇1期，近期连续性尚在。</li>
<li><b>B 馬</b>：五码肖保留在展示（结构上5个号码），但降位不居首——刚断三连热、且用户明确质疑继续押馬首位（「还马呢？」），人工不再默认。</li>
<li><b>C 龍</b>：362之后已缺3期（与豬并列最冷），冷位回补入三肖。</li>
<li><b>D 虎</b>：364三球＋365特码，全场最热；留展示末位看延续性，不重押前排。</li>
<li><b>替补 兔</b>：与鷄同轨迹（362–363连出后歇2期），但365刚作D位落空，降替补。</li>
<li><b>不入池</b>：牛（364、365特码连二，不追连热特码）、蛇/鼠/猴/羊（365刚开）、豬（与龍同缺3期，冷位二选一取龍）。</li>
</ul>
<p class="note">集中度：展示与365开奖仅重合1个身份（虎，D位），机器名单曾重合4个（牛虎蛇鼠）——人工分散是本次更换的目的之一。二三肖共因仍是 Top鷄（结构均匀概率：P_top {p_top:.4f}、P_pair {p_pair:.4f}、P_triple {p_triple:.4f}，样本内、不声称优势）。</p>
<p><strong>被废止的机器候选（留档）：</strong>修订7统一排序原名单为馬、牛、虎、蛇、鼠（Top馬，替补狗，二肖馬＋牛，三肖馬＋虎＋蛇）。2027-01-01用户要求人工挑选，该机器名单于366开奖前废止、不再作为366的结算对象，机器档（候选/冻结/审计）保留原文供审计。366将按本页人工名单结算。分层回放与多维审计复测（2409期对）见365复盘 §4–§5。</p>
<ul><li><a href="2026366-manual-revision.json">人工修订记录</a> · <a href="2026366-candidate.json">机器候选（已废止·留档）</a> · <a href="2026366-freeze-record.json">机器冻结记录</a> · <a href="2026366-analysis-audit.json">机器审计</a> · <a href="2026365-settlement.md">365复盘完整分析</a> · <a href="2026365-settlement.json">365结算</a></li></ul>
</body></html>
"""
(OBS / '2026366-index.html').write_text(page, encoding='utf-8')
print('wrote observations/2026366-index.html (manual)')


def replace_between(path, start_marker, end_marker, new_text, tag):
    text = Path(path).read_text(encoding='utf-8')
    i = text.index(start_marker)
    j = text.index(end_marker, i)
    Path(path).write_text(text[:i] + new_text + text[j:], encoding='utf-8')
    print(f'patched {tag}')


# ---- observations/index.html current card
obs_idx = OBS / 'index.html'
text = obs_idx.read_text(encoding='utf-8')
si = text.index('<h2>2026366条件候选（探索性人工方案')
sec_start = text.rfind('<section class="card">', 0, si)
sec_end = text.index('</section>', si) + len('</section>')
new_card = f'''<section class="card">
<h2>2026366条件候选（人工挑选；非官方；2027-01-01改人工，机器名单废止留档）</h2>
<p><strong>当前候选（人工）：</strong>六肖池鷄、狗、馬、龍、虎、兔；Top鷄；A狗、B馬、C龍、D虎；替补兔；二肖鷄＋狗；三肖鷄＋馬＋龍；展示鷄、狗、馬、龍、虎。人工理由：鷄热后短歇回补居首；馬五码保留展示中位但不再机械居首（用户质疑「还马呢？」）；龍缺3期冷位回补；虎最热留D位；兔降替补——刻意避开机器名单的4个刚开重复（牛蛇鼠不入池，仅虎留D位）。</p>
<p><strong>展示21码：</strong><code>{codes(display_codes)}</code><br><strong>六肖池25码：</strong><code>{codes(pool_codes)}</code></p>
<p class="muted">触发：用户2027-01-01指示「需要人工挑选，而不是机器」。原修订7机器名单（馬、牛、虎、蛇、鼠，替补狗）于366开奖前废止，机器档保留原文供审计，366改按人工名单结算（见 2026366-manual-revision.json）。365结算见下卡；分层回放（含K6探针）与多维审计复测（2409期对）见365复盘。</p>
<ul><li><a href="2026366-index.html">366人工说明页</a> · <a href="2026366-manual-revision.json">人工修订记录</a> · <a href="2026365-settlement.md">365复盘与分析</a> · <a href="2026366-candidate.json">机器候选（已废止·留档）</a></li></ul>
</section>'''
obs_idx.write_text(text[:sec_start] + new_card + text[sec_end:], encoding='utf-8')
print('patched observations/index.html card')

# ---- observations/README.md 366 section
replace_between(OBS / 'README.md',
                '## 2026366条件候选（当前展示', '\n## 2026365已按365结算',
                f'''## 2026366条件候选（当前展示；人工挑选；非官方；机器名单于开奖前废止留档）

- 六肖池鷄、狗、馬、龍、虎、兔；Top鷄；A=狗、B=馬、C=龍、D=虎；替补兔；二肖鷄＋狗；三肖鷄＋馬＋龍；展示鷄、狗、馬、龍、虎。展示21码／池25码。
- **人工修订（2027-01-01用户指示「需要人工挑选，而不是机器」）**：原修订7统一排序机器名单（馬、牛、虎、蛇、鼠，替补狗，Top馬）于366开奖前废止，机器候选/冻结/审计原文留档，366改按本人工名单结算，记录见 `2026366-manual-revision.json`。逐位理由：鷄（362–363连出后歇2期）人工回补Top；狗（363–364连2、只歇365一期）A；馬（五码，刚断三连热）留展示B位不再默认居首；龍（362后缺3期）冷位回补C；虎（364三球＋365特码最热）D位看延续；兔与鷄同轨迹但365落空降替补。不入池：牛（特码连二不追）、蛇鼠猴羊（365刚开）、豬（与龍同冷二选一）。展示与365仅重合虎1个（机器名单为4个），人工分散已明示。探索性、事后、不声称预测优势。
- [说明页](2026366-index.html) · [人工修订记录](2026366-manual-revision.json) · [365复盘与分析](2026365-settlement.md) · [机器候选（已废止·留档）](2026366-candidate.json) · [机器审计](2026366-analysis-audit.json)。
''', 'observations/README.md 366 section')

# ---- root README.md 366 section
replace_between(ROOT / 'README.md',
                '## 2026366条件候选（当前展示', '\n## 2026365已按365结算',
                f'''## 2026366条件候选（当前展示；人工挑选，机器名单废止留档）

- 六肖池**鷄、狗、馬、龍、虎、兔**；Top**鷄**；A狗/B馬/C龍/D虎；二肖**鷄＋狗**；三肖**鷄＋馬＋龍**；展示五肖**鷄、狗、馬、龍、虎**；**兔**替补。
- 展示21码：`{codes(display_codes)}`；六肖池25码：`{codes(pool_codes)}`。
- **人工修订（2027-01-01）**：用户指示人工挑选、弃用机器。原修订7统一排序机器名单（馬、牛、虎、蛇、鼠，Top馬，替补狗）于开奖前废止留档（`2026366-candidate.json` 原文保留），366改按本人工名单结算。理由：鷄连出后歇2期回补居首；狗连2惯性居A；馬五码留展示B位但不机械居首（「还马呢？」）；龍缺3期冷补；虎最热留D；兔降替补。展示与365仅重合虎1个（机器为4个）。期望命中身份数（均匀7/49按码数精确）：展示2.44、池2.90；分层回放2409期对样本内描述见365复盘——**不构成预测优势**。
- [366人工说明页](observations/2026366-index.html) · [人工修订记录](observations/2026366-manual-revision.json) · [365复盘与分析](observations/2026365-settlement.md) · [机器候选（已废止·留档）](observations/2026366-candidate.json) · [SHA清单](observations/2026366.sha256)。
''', 'README.md 366 section')

# ---- pre-registration/README.md 366 block
replace_between(ROOT / 'pre-registration' / 'README.md',
                '## 2026366条件候选登记', '\n## 2026365条件候选登记',
                '''## 2026366条件候选登记（非预注册；人工挑选取代机器名单）

- 截点2026365，目标2026366；**人工名单**：六肖鷄、狗、馬、龍、虎、兔；Top鷄；二鷄＋狗；三鷄＋馬＋龍；展示鷄、狗、馬、龍、虎；兔替补；展示21码／池25码。
- 未创建2026366方法预注册。2027-01-01用户指示人工挑选弃用机器：修订7统一排序机器候选（Top馬，展示馬牛虎蛇鼠）于开奖前废止，机器档原文留存供审计；366结算对象改为人工名单，记录与逐位理由见 `2026366-manual-revision.json`。人工判断无样本外地位；既有分层回放（2409期对，修订7样本内）与市面维度复测见365复盘，不声称预测优势。[人工说明页](../observations/2026366-index.html) · [人工修订记录](../observations/2026366-manual-revision.json) · [365复盘](../observations/2026365-settlement.md) · [机器候选（已废止·留档）](../observations/2026366-candidate.json)。
''', 'pre-registration README 366 block')

# ---- verify chart
html = CHART.read_text(encoding='utf-8')
assert '"2026365":{"U":[9,10,6,4,2,3],"top":9,"A":10,"B":6,"C":4,"D":2,"pair":[9,10],"triple":[9,6,4]' in html
assert '2027-01-01用户要求人工挑选' in html
print('verified chart manual decision')
print('manual render ok')
