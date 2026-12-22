#!/usr/bin/env python3
"""Append the user-supplied 2026355 result, settle the published 2026355 candidate
(revision 2), attribute the miss, and build the 2026356 candidate with the
strategy that was corrected in revision 2 (Chinese-New-Year code-map eras,
draw-clustered class tests, five evidence tiers).

Nothing from an earlier release is rewritten.

Data口径: 2026355 is appended to the 1085-row all-7-draws file (-> 1086 rows) and
to the 2405-row long history (-> 2406 rows).  Transition rates are estimated on
the long history (2406 rows, 2399 same-era transitions).
"""
import csv, io, json, math, statistics, hashlib, itertools, re, shutil
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE_CSV = OBS / '2026355-all7-draws.csv'
DERIVED_CSV = OBS / '2026356-all7-draws.csv'
BASE_HIST = OBS / 'macaujc2-history-2020130-2026354.csv'
DERIVED_HIST = OBS / 'macaujc2-history-2020130-2026355.csv'
TARGET, CUTOFF = 2026356, 2026355

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZN = {z: i for i, z in enumerate(Z)}
CODE = {'鼠': [7, 19, 31, 43], '牛': [6, 18, 30, 42], '虎': [5, 17, 29, 41], '兔': [4, 16, 28, 40],
        '龍': [3, 15, 27, 39], '蛇': [2, 14, 26, 38], '馬': [1, 13, 25, 37, 49], '羊': [12, 24, 36, 48],
        '猴': [11, 23, 35, 47], '鷄': [10, 22, 34, 46], '狗': [9, 21, 33, 45], '豬': [8, 20, 32, 44]}
KL = {z: len(v) for z, v in CODE.items()}
N2Z26 = {n: z for z, ns in CODE.items() for n in ns}
P4 = 1 - comb(45, 7) / comb(49, 7)
P5 = 1 - comb(44, 7) / comb(49, 7)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dumpj(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def zfix(s):
    return '鷄' if s == '雞' else s


# ------------------------------------------------------------------ 355 result rows
nums = [5, 12, 21, 20, 42, 1, 6]
zods_in = ['虎', '羊', '狗', '豬', '牛', '馬', '牛']
assert len(nums) == 7 and all(1 <= n <= 49 for n in nums)
assert zods_in == [N2Z26[n] for n in nums], 'number-zodiac pairs disagree with the 2026 map'
assert len(set(nums)) == 7 and len(set(zods_in)) == 6

shot = OBS / 'archive' / '2026356-sources' / '2026355-result-user-screenshot.png'
shot.parent.mkdir(parents=True, exist_ok=True)
if not shot.exists():
    shutil.copyfile('/home/user/uploads/image-4.png', shot)
assert shot.exists()

raw = list(csv.DictReader(BASE_CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(raw) == 1085 and raw[-1]['period'] == '2026354'
fn = list(raw[0].keys())
row = {'period': '2026355', 'date': '2026-12-21',
       'source': 'user_provided_screenshot_third_party_history_agreed',
       **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
       **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
       'distinct_zodiacs': '6', 'repeat_extra_balls': '1'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=fn, lineterminator='\n')
w.writeheader()
for r in raw + [row]:
    w.writerow({k: r.get(k, '') for k in fn})
DERIVED_CSV.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines()))) == 1086

hraw = list(csv.DictReader(BASE_HIST.read_text(encoding='utf-8-sig').splitlines()))
assert len(hraw) == 2405 and hraw[-1]['period'] == '2026354'
hfn = list(hraw[0].keys())
hrow = {'period': '2026355', 'draw_time': '2026-12-21 21:32:32',
        **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
        **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
        'distinct_zodiacs': '6', 'repeat_extra_balls': '1'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=hfn, lineterminator='\n')
w.writeheader()
for r in hraw + [hrow]:
    w.writerow({k: r.get(k, '') for k in hfn})
DERIVED_HIST.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))) == 2406

dumpj(OBS / '2026356-source-355.json', {
    'schema_version': '2026356-user-source-record-v1',
    'record_type': 'user_provided_draw_screenshot_transcription',
    'period': CUTOFF, 'date': '2026-12-21',
    'draw_datetime_from_third_party_endpoint': '2026-12-21 21:32:32',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'six_main_numbers': nums[:6], 'special_number': nums[6],
    'distinct_zodiacs': sorted(set(zods_in)), 'distinct_zodiac_count': 6,
    'repeat_note': '牛 appears twice (42 in the six main numbers, 06 as the special number), so K=6.',
    'screenshot_path': 'observations/archive/2026356-sources/2026355-result-user-screenshot.png',
    'screenshot_sha256': sha(shot),
    'independent_verification': ('not an official or regulatory certification. The third-party yearly history '
                                 'endpoint (history.macaumarksix.com/history/macaujc2/y/2026) lists issue 2026355 with '
                                 'openTime 2026-12-21 21:32:32 and openCode 05,12,21,20,42,01,06; see '
                                 '2026356-source-crosscheck.json. Same third-party lineage as the repository history '
                                 'file, so this is agreement inside one lineage, not two independent confirmations.'),
    'notes': ('User screenshot shows seven number/zodiac pairs 05虎 12羊 21狗 20豬 42牛 01馬 + 06牛. The image has '
              'no visible issue number or draw time; the issue is taken from the request context and the endpoint. '
              'All seven number-zodiac pairs match the project 2026 map.'),
})
dumpj(OBS / '2026356-source-crosscheck.json', {
    'schema_version': '2026356-source-crosscheck-v1', 'period': CUTOFF, 'checked_on_utc': '2026-12-22',
    'screenshot_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': zods_in},
    'endpoints': [{'name': 'history.macaumarksix.com macaujc2 yearly history (2026)',
                   'url': 'https://history.macaumarksix.com/history/macaujc2/y/2026',
                   'observed_issue': 2026355, 'observed_datetime': '2026-12-21 21:32:32',
                   'observed_open_code': '05,12,21,20,42,01,06', 'observed_zodiacs': '虎,羊,狗,豬,牛,馬,牛',
                   'matches_screenshot': True}],
    'conclusion': ('Screenshot and the third-party yearly endpoint agree on ordered numbers and zodiac labels; the '
                   'endpoint also supplies the issue number and draw time, which the screenshot does not show. Same '
                   'lineage as the repository history file; not official/regulatory certification.'),
    'not_used_for_selection': True,
})
(OBS / '2026356-user-input-audit.csv').write_text(
    'period,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
    '2026355,no (issue from request context and endpoint),no (endpoint gives 2026-12-21 21:32:32),'
    '"05虎,12羊,21狗,20豬,42牛,01馬 + 06牛",all seven number-zodiac pairs match the project 2026 map,'
    '"third-party yearly history endpoint agrees; same lineage as repository history, not official"\n',
    encoding='utf-8')


# ------------------------------------------------------------------ datasets
def load(path):
    P, B, ID, CNT = [], [], [], []
    for r in csv.DictReader(Path(path).read_text(encoding='utf-8-sig').splitlines()):
        zs = [zfix(r[f'zodiac_{i}']) for i in range(1, 8)]
        assert len(set(zs)) == int(r['distinct_zodiacs']), r['period']
        P.append(int(r['period']))
        B.append([int(r[f'ball_{i}']) for i in range(1, 8)])
        ID.append(frozenset(zs))
        CNT.append(Counter(zs))
    return P, B, ID, CNT


P, B, IDS, CNTS = load(DERIVED_CSV)        # 2026 slice, 1086 rows
LP, LB, LIDS, LCNTS = load(DERIVED_HIST)   # long history, 2406 rows
N, NL = len(IDS), len(LIDS)
T, LT = N - 1, NL - 1
assert P[T] == CUTOFF and LP[LT] == CUTOFF and len(IDS[T]) == 6
assert all(a == b for a, b in zip(P, LP[-N:])), 'short file must be the tail of the long file'

# ------------------------------------------------------------------ code-map eras (Chinese New Year rotation)
_hrows = list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))
_LAB = [[zfix(r[f'zodiac_{i}']) for i in range(1, 8)] for r in _hrows]
_BAL = [[int(r[f'ball_{i}']) for i in range(1, 8)] for r in _hrows]
map_now, eras, start = {}, [], 0
for t in range(NL):
    bad = sum(1 for i in range(7) if _BAL[t][i] in map_now and map_now[_BAL[t][i]] != _LAB[t][i])
    if bad >= 4:
        eras.append({'rows': list(range(start, t)), 'map': dict(map_now)})
        map_now, start = {}, t
    for i in range(7):
        map_now[_BAL[t][i]] = _LAB[t][i]
eras.append({'rows': list(range(start, NL)), 'map': dict(map_now)})

FIVE, ERA, CODE_BY_ERA = [None] * NL, [None] * NL, {}
for k, e in enumerate(eras):
    c = Counter(e['map'].values())
    five = [z for z, v in c.items() if v == 5][0]
    e['five_code_zodiac'] = five
    for t in e['rows']:
        FIVE[t], ERA[t] = five, k
    cm = defaultdict(list)
    for n, z in e['map'].items():
        cm[z].append(n)
    CODE_BY_ERA[k] = {z: sorted(v) for z, v in sorted(cm.items())}
assert CODE_BY_ERA[len(eras) - 1] == CODE, 'era-6 code map must equal the 2026 map'
SAME = [t for t in range(NL - 1) if ERA[t] == ERA[t + 1]]


def streak(z, t):
    s, k = 0, ERA[t]
    while t >= 0 and ERA[t] == k and z in LIDS[t]:
        s += 1
        t -= 1
    return s


def gap(z, t):
    g, k = 0, ERA[t]
    while t >= 0 and ERA[t] == k and z not in LIDS[t]:
        g += 1
        t -= 1
    return g


def klass(z, t):
    if z == FIVE[t]:
        return 'five_present' if z in LIDS[t] else 'five_absent'
    if z in LIDS[t]:
        return '4present_streak2p_single' if (streak(z, t) >= 2 and LCNTS[t][z] == 1) else '4present_other'
    g = gap(z, t)
    return '4absent_gap1' if g == 1 else ('4absent_gap2-3' if g <= 3 else '4absent_gap4p')


CLS = ['five_present', 'five_absent', '4present_streak2p_single', '4present_other',
       '4absent_gap1', '4absent_gap2-3', '4absent_gap4p']
STRUCT = {'five_present': P5, 'five_absent': P5, '4present_streak2p_single': P4, '4present_other': P4,
          '4absent_gap1': P4, '4absent_gap2-3': P4, '4absent_gap4p': P4}
TIER = {'five_present': 0, 'five_absent': 0, '4present_streak2p_single': 1, '4absent_gap1': 2,
        '4present_other': 2, '4absent_gap2-3': 3, '4absent_gap4p': 4}
TIER_NAME = {0: '五码肖档', 1: '连≥2·单球档', 2: '并列档（缺席1期 / 上期出现但不在前两档）',
             3: '缺席2–3期档', 4: '缺席≥4期档'}

# class table with draw-clustered standard errors
per = []
for t in SAME:
    d = defaultdict(lambda: [0, 0])
    for z in Z:
        c = klass(z, t)
        d[c][0] += 1 if z in LIDS[t + 1] else 0
        d[c][1] += 1
    per.append(d)
nd = len(SAME)
table = {}
for c in CLS:
    h = sum(d[c][0] for d in per)
    n = sum(d[c][1] for d in per)
    r = h / n
    res = [d[c][0] - r * d[c][1] for d in per]
    se = math.sqrt(nd * (sum(x * x for x in res) - sum(res) ** 2 / nd) / (nd - 1)) / n
    table[c] = {'rate': r, 'hits': h, 'trials': n, 'structural_uniform': STRUCT[c],
                'excess_pp': 100 * (r - STRUCT[c]), 'clustered_t_vs_structural': (r - STRUCT[c]) / se}
_f = [d['five_present'][0] + d['five_absent'][0] for d in per]
_fn = [d['five_present'][1] + d['five_absent'][1] for d in per]
_r5 = sum(_f) / sum(_fn)
_res5 = [a - _r5 * b for a, b in zip(_f, _fn)]
_se5 = math.sqrt(nd * (sum(x * x for x in _res5) - sum(_res5) ** 2 / nd) / (nd - 1)) / sum(_fn)
five_pooled = {'rate': _r5, 'hits': sum(_f), 'trials': sum(_fn), 'structural_uniform': P5,
               'excess_pp': 100 * (_r5 - P5), 'clustered_t_vs_structural': (_r5 - P5) / _se5}

# own four-code base rate (expanding, non-five-code draws only)
def own(z, t):
    tt = [u for u in range(t) if FIVE[u] != z]
    return (sum(1 for u in tt if z in LIDS[u]) / len(tt)) if tt else P4


def own_all(z):
    tt = [u for u in range(NL) if FIVE[u] != z]
    return {'rate': sum(1 for u in tt if z in LIDS[u]) / len(tt), 'rows': len(tt)}


def rule(t, k=5):
    r = sorted(Z, key=lambda z: (TIER[klass(z, t)], -own(z, t), ZN[z]))
    return r[:k]


# walk-forward replay of the same rule (tier + own-base tie-break), expansion-expanding
_h = [sum(1 for z in rule(t) if z in LIDS[t + 1]) for t in SAME]
_walk = {'transitions': len(SAME), 'rule_mean': statistics.mean(_h), 'rule_last300': statistics.mean(_h[-300:]),
         'uniform_null_mean': statistics.mean(5 * len(LIDS[t + 1]) / 12 for t in SAME)}
_wk = [sum(1 for z in sorted(Z, key=lambda z: (TIER[klass(z, t)], ZN[z]))[:5] if z in LIDS[t + 1]) for t in SAME]
_walk['rule_page_tiebreak_mean'] = statistics.mean(_wk)


# ------------------------------------------------------------------ 355 settlement (revision 2 scored)
prev_ids = IDS[T - 1]
rep_from_354 = sorted(IDS[T] & prev_ids)
cand355 = json.loads((OBS / '2026355-candidate.json').read_text(encoding='utf-8'))
s355 = cand355['selection']
rev1 = s355['revision1_published_before_correction']
hit = set(nums)
bz = CNTS[T]


def score(sel):
    d = sel['display_zodiacs']
    pc = sel['universe_codes_sorted']
    dc = sel['display_codes_sorted']
    return {
        'top_zodiac': sel['top_zodiac'], 'top_hit': sel['top_zodiac'] in IDS[T],
        'top_ball_hits': bz.get(sel['top_zodiac'], 0),
        'top_number_hits': sorted(set(CODE[sel['top_zodiac']]) & hit),
        'pair_zodiacs': sel['pair_zodiacs'],
        'pair_identity_hits': [z for z in sel['pair_zodiacs'] if z in IDS[T]],
        'pair_identity_hit_count': sum(z in IDS[T] for z in sel['pair_zodiacs']),
        'pair_ball_hits': sum(bz.get(z, 0) for z in sel['pair_zodiacs']),
        'triple_zodiacs': sel['triple_zodiacs'],
        'triple_identity_hits': [z for z in sel['triple_zodiacs'] if z in IDS[T]],
        'triple_identity_hit_count': sum(z in IDS[T] for z in sel['triple_zodiacs']),
        'triple_ball_hits': sum(bz.get(z, 0) for z in sel['triple_zodiacs']),
        'display_zodiacs': d,
        'display_identity_hits': [z for z in d if z in IDS[T]],
        'display_identity_hit_count': sum(z in IDS[T] for z in d),
        'display_number_hits': sorted(set(dc) & hit),
        'display_number_hit_count': len(set(dc) & hit),
        'display_code_count': len(dc),
        'display_number_hit_expectation_uniform': round(7 * len(dc) / 49, 4),
        'pool_zodiacs': sel['universe_zodiacs'],
        'pool_identity_hits': [z for z in sel['universe_zodiacs'] if z in IDS[T]],
        'pool_identity_hit_count': sum(z in IDS[T] for z in sel['universe_zodiacs']),
        'pool_number_hits': sorted(set(pc) & hit),
        'pool_number_hit_count': len(set(pc) & hit),
        'pool_code_count': len(pc),
        'pool_number_hit_expectation_uniform': round(7 * len(pc) / 49, 4),
        'reserve_zodiacs': sel['reserve_zodiacs'],
        'reserve_identity_hits': [z for z in sel['reserve_zodiacs'] if z in IDS[T]],
        'reserve_number_hits': sorted(set().union(*[set(CODE[z]) for z in sel['reserve_zodiacs']]) & hit),
        'missed_identities': sorted(IDS[T] - set(sel['universe_zodiacs'])),
    }


settlement = {
    'schema_version': '2026355-postdraw-settlement-v1',
    'target_period': CUTOFF, 'record_type': 'append-only settlement of the published 2026355 candidate (revision 2)',
    'source_record_path': 'observations/2026356-source-355.json',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'distinct_identities': sorted(IDS[T]), 'distinct_identity_count': len(IDS[T]),
    'K': 6, 'repeat_extra_balls': 1,
    'previous_2026354_distinct_identities': sorted(prev_ids),
    'actual_repeated_identities_from_354': rep_from_354,
    'actual_repeated_identity_count_from_354': len(rep_from_354),
    'candidate_version_scored': 'observations/2026355-candidate.json (revision 2)',
    'settlement': score(s355),
    'revision1_superseded_same_day': {
        'path': 'observations/2026355-candidate.json selection.revision1_published_before_correction',
        'display_zodiacs': rev1['display_zodiacs'], 'pair_zodiacs': rev1['pair_zodiacs'],
        'triple_zodiacs': rev1['triple_zodiacs'], 'reserve_zodiacs': rev1['reserve_zodiacs'],
        'note': ('Revision 1 and revision 2 scored identically on this draw: same Top 馬 (hit), same pair 狗＋牛 '
                 '(2/2), same 3/5 display identities and 4/21 display codes, same 3/6 pool identities and 4/25 pool '
                 'codes. Revision 2 changed C 鷄→兔, the triple and the reserve; neither reserve 猴 nor 兔 appeared. '
                 'Revision 1 is scored here only for the record; revision 2 is the version that was live at the draw.'),
        'score': score({'display_zodiacs': rev1['display_zodiacs'], 'top_zodiac': rev1['top_zodiac'],
                        'pair_zodiacs': rev1['pair_zodiacs'], 'triple_zodiacs': rev1['triple_zodiacs'],
                        'universe_zodiacs': ['馬', '狗', '牛', '鷄', '鼠', '兔'],
                        'universe_codes_sorted': sorted(n for z in ['馬', '狗', '牛', '鷄', '鼠', '兔'] for n in CODE[z]),
                        'display_codes_sorted': sorted(n for z in rev1['display_zodiacs'] for n in CODE[z]),
                        'reserve_zodiacs': rev1['reserve_zodiacs']}),
    },
    'version_boundary': {
        'candidate_version_scored': 'observations/2026355-candidate.json (revision 2)',
        'original_preregistration_for_355': 'none created; the list was exploratory and post hoc',
        'note': 'No 355 candidate, correction record, freeze record, audit, report or SHA list is rewritten here.',
    },
    'interpretation': ('Top 馬 hit again (1 ball, 01). Pair 狗＋牛 was complete (2/2) for the first time in the recent '
                       'stretch — 狗 21 and 牛 42+06. Triple 狗＋兔＋鼠 got only 狗. Display 3/5 identities (馬, 狗, 牛) '
                       'and 4/21 codes (01, 06, 21, 42) against a uniform expectation of 3.00; pool 3/6 identities and '
                       '4/25 codes against 3.57 (the reserve 猴 did not appear, so the pool added no hit). 355 was K=6 '
                       'with 牛 drawn twice (42 main, 06 special); from 354 it repeated 虎, 羊, 狗, 馬, 牛 = 5 identities.'),
    'source_caveat': ('User screenshot (numbers and zodiac labels only; no issue number or time visible) plus one '
                      'third-party yearly history endpoint of the same lineage as the repository history file; '
                      'neither is official certification.'),
}
dumpj(OBS / '2026355-settlement.json', settlement)

# ------------------------------------------------------------------ 356 state & ranking
state = {}
for z in Z:
    k = klass(z, LT)
    state[z] = {'class': k, 'class_rate': table[k]['rate'], 'tier': TIER[k], 'tier_name': TIER_NAME[TIER[k]],
                'own_4code_base_rate': own(z, LT), 'streak': streak(z, LT), 'gap': gap(z, LT),
                'balls_in_2026355': LCNTS[LT][z], 'code_count_2026': KL[z], 'in_2026355': z in IDS[T]}
order = sorted(Z, key=lambda z: (TIER[klass(z, LT)], -own(z, LT), ZN[z]))
display = order[:5]
reserve = [order[5]]
pool = display + reserve
top, A, B_, C, D = display
pair = [A, B_]
triple = [A, C, D]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert order[:6] == ['馬', '虎', '羊', '狗', '猴', '豬'], order
assert (top, A, B_, C, D) == ('馬', '虎', '羊', '狗', '猴')
assert (pair, triple) == (['虎', '羊'], ['虎', '狗', '猴'])
assert display_codes == [1, 5, 9, 11, 12, 13, 17, 21, 23, 24, 25, 29, 33, 35, 36, 37, 41, 45, 47, 48, 49]
assert len(display_codes) == 21 and len(pool_codes) == 25


def p_all(S):
    S = list(dict.fromkeys(S))
    cs = [KL[z] for z in S]
    r = 0.0
    for i in range(len(cs) + 1):
        for idx in itertools.combinations(range(len(cs)), i):
            r += (-1) ** i * comb(49 - sum(cs[j] for j in idx), 7) / comb(49, 7)
    return r


cols = [{top}, set(pair), set(triple)]
p_any = 0.0
for i in range(1, 4):
    for idx in itertools.combinations(range(3), i):
        p_any += (-1) ** (i + 1) * p_all(list(set().union(*[set(cols[j]) for j in idx])))
layout_cur = {'label': 'coverage: Top 馬 separate; pair 虎＋羊; triple 虎＋狗＋猴（2026356 实际布局）',
              'P_top': round(p_all([top]), 4), 'P_pair': round(p_all(pair), 4), 'P_triple': round(p_all(triple), 4),
              'expected_complete_columns': round(p_all([top]) + p_all(pair) + p_all(triple), 4),
              'P_any_column': round(p_any, 4), 'P_all_three': round(p_all(list(set().union(*cols))), 4)}
layout_conc = {'label': 'concentrated: Top = A = 馬; pair 馬＋虎; triple 馬＋虎＋狗',
               'P_top': round(p_all([top]), 4), 'P_pair': round(p_all([top, A]), 4),
               'P_triple': round(p_all([top, A, B_]), 4),
               'expected_complete_columns': round(p_all([top]) + p_all([top, A]) + p_all([top, A, B_]), 4),
               'P_any_column': None, 'P_all_three': round(p_all([top, A, B_]), 4)}
_cols2 = [{top}, {top, A}, {top, A, B_}]
p_any2 = 0.0
for i in range(1, 4):
    for idx in itertools.combinations(range(3), i):
        p_any2 += (-1) ** (i + 1) * p_all(list(set().union(*[set(_cols2[j]) for j in idx])))
layout_conc['P_any_column'] = round(p_any2, 4)
e_ids = {'display': sum(P5 if z == FIVE[LT] else P4 for z in display),
         'pool': sum(P5 if z == FIVE[LT] else P4 for z in pool + [])}

sel = {
    'universe_zodiacs': pool, 'top_zodiac': top,
    'A_zodiac': A, 'B_zodiac': B_, 'C_zodiac': C, 'D_zodiac': D,
    'pair_zodiacs': pair, 'triple_zodiacs': triple,
    'display_zodiacs': display, 'reserve_zodiacs': reserve,
    'display_previous_identity_overlap': [z for z in display if z in IDS[T]],
    'display_previous_identity_count': sum(1 for z in display if z in IDS[T]),
    'display_new_identities': [z for z in display if z not in IDS[T]],
    'display_new_identity_count': sum(1 for z in display if z not in IDS[T]),
    'pool_previous_identity_count': sum(1 for z in pool if z in IDS[T]),
    'pool_new_identity_count': sum(1 for z in pool if z not in IDS[T]),
    'display_codes_sorted': display_codes, 'display_code_count': len(display_codes),
    'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
    'top_overlap_mode': 'coverage', 'top_separate_from_A_to_D': True,
    'shared_A_risk': ('虎 is A and sits in both pair and triple: if 虎 is absent, both combination columns stay '
                      'incomplete. 狗 和 猴 are triple-only, 羊 is pair-only, 馬 is Top only.'),
    'selection_rule': ('Revision-2 rule, re-run on the 2406-row history (2399 same-era transitions): universe = '
                       '2406 rows; code map rebuilt per Chinese-New-Year era from the data; five-code sign 馬 in era 6 '
                       '(2026048 onward). Tier by draw-clustered class evidence: T1 five-code sign (five_present '
                       '57.74%, five_absent 55.89%; the edge is the 5/49 vs 4/49 code count, clustered t +1.76); '
                       'T2 streak>=2 with a single ball in the previous draw (49.41%, t +3.24); T3 tie tier = absent 1 '
                       'draw (46.89%) or present but not T1/T2 (46.31%), difference 0.58pp so they are NOT ordered; '
                       'T4 absent 2-3 draws (45.16%, t -3.11); T5 absent >=4 draws (42.41%, t -4.86). Ties inside a '
                       'tier are ordered by each identity own four-code long-run base rate (deterministic tie-break, '
                       'no measured edge), then page order. No 3-old/2-new convention, no 30/50-draw rate. '
                       'Exploratory, post hoc, not preregistered.'),
    'structure_note': ('Display = 馬 (five-code sign, present in 355, streak 2, one ball), 虎 and 羊 (present, '
                       'streak 2, one ball each in 355), 狗 (present, streak 3, one ball) and 猴 (tie tier, absent '
                       '1 draw). Reserve 豬 (tie tier, present in 355). 虎 / 羊 / 狗 are the three T2 identities; '
                       'all three were drawn in 355, and 狗 has now appeared three draws in a row.'),
    'slot_note': ('Top 馬 is separate from A-D. A=虎, B=羊, C=狗, D=猴; pair = A+B = 虎＋羊; triple = A+C+D = '
                  '虎＋狗＋猴. 馬 is Top because it is the five-code sign in era 6 (5 codes: 01/13/25/37/49).'),
    'why_this_differs_from_355': ('The 355 result put 虎, 羊, 狗 into T2 (streak>=2 with a single ball), pushed 兔, 鼠, '
                                  '鷄 and 龍 down to gap 2 and gap 5 (T4/T5), and left 猴 as the best tie-tier identity. '
                                  'So 鷄, 兔, 鼠, 龍 all leave the display and 虎, 羊, 猴 enter; 牛 leaves the display '
                                  'because it drew two balls in 355 and is therefore 4present_other (tie tier) with a '
                                  'lower own base rate than 猴.'),
    'changes_vs_2026355': {
        'basis': 'Same revision-2 rule; only the state after the 2026355 draw changed.',
        'kept_in_display': ['馬', '狗'],
        'dropped_from_display': ['牛', '兔', '鼠'],
        'added_to_display': ['虎', '羊', '猴'],
        'pair_changed_from': s355['pair_zodiacs'], 'pair_changed_to': pair,
        'triple_changed_from': s355['triple_zodiacs'], 'triple_changed_to': triple,
        'reserve_changed_from': s355['reserve_zodiacs'], 'reserve_changed_to': reserve,
    },
}

candidate = {
    'schema_version': '2026356-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026355-all7-draws.csv', 'base_sha256': sha(BASE_CSV), 'base_rows': 1085,
        'derived_path': 'observations/2026356-all7-draws.csv', 'derived_sha256': sha(DERIVED_CSV),
        'derived_rows': 1086,
        'long_history_base_path': 'observations/macaujc2-history-2020130-2026354.csv',
        'long_history_base_sha256': sha(BASE_HIST), 'long_history_base_rows': 2405,
        'long_history_path': 'observations/macaujc2-history-2020130-2026355.csv',
        'long_history_sha256': sha(DERIVED_HIST), 'long_history_rows': 2406, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2026356-source-355.json',
        'prior_candidate_path': 'observations/2026355-candidate.json',
        'prior_candidate_sha256': sha(OBS / '2026355-candidate.json'),
    },
    'source_status': {
        'latest_draw': ('user screenshot (05虎 12羊 21狗 20豬 42牛 01馬 + 06牛) cross-checked against one third-party '
                        'yearly history endpoint of the same lineage as the repository history file, which also gives '
                        'issue 2026355 and 2026-12-21 21:32:32'),
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn at publication time',
    },
    'selection': sel,
    'universe_number_map_2026': CODE,
    'layout_uniform': {'current': layout_cur, 'concentrated_alternative': layout_conc},
    'expected_identity_hits_uniform': e_ids,
    'limitations': [
        'Exploratory list, not a probability claim, not a guarantee, and not a preregistered model.',
        'Class rates are estimated in-sample on the same 2406-row history that produces the ranking; they carry no out-of-sample status.',
        'The tier ordering is statistically distinguishable only for T2 (streak>=2 single ball) and the absent tiers T4/T5; the tie tier T3 is an unordered set and 猴 was taken from it by a tie-break whose own-baseline persistence is weak (early-vs-late correlation about 0.5).',
        'The five-code top slot is a structural 5/49 vs 4/49 code-count advantage (57.74% vs 55.39% uneven; clustered t +1.76); the present/absent split of the five-code sign is noise.',
        'Walk-forward replay over 2399 transitions: tier rule with own-base tie-break 2.4837, page-order tie-break 2.488, uniform null 2.364. Any ordering rule is worth about +0.1 identity of 5 over uniform.',
        'The 2026355 result comes from a user screenshot (no issue number or time visible) and one third-party endpoint of the same lineage as the repository history file; neither is official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule.',
    ],
    'tier_table_after_2026355': {z: {'class': state[z]['class'], 'tier': state[z]['tier'],
                                      'tier_name': state[z]['tier_name'],
                                      'own_4code_base_rate': state[z]['own_4code_base_rate']} for z in order},
}
dumpj(OBS / '2026356-candidate.json', candidate)
dumpj(OBS / '2026356-freeze-record.json', {
    'schema_version': '2026356-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'pre-result candidate freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial', 'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': ('User asked, after the 2026355 result, to analyse why the 2026355 candidate '
                                      'failed and to publish the next candidate'),
    'target_draw_status': 'Assumed not yet drawn at publication time; not a trusted timestamp.',
    'candidate_path': 'observations/2026356-candidate.json',
    'input_sha256': sha(DERIVED_CSV), 'selection': sel,
})

# ------------------------------------------------------------------ track record (published lists)
html_text = (ROOT / 'zodiac_trend.html').read_text(encoding='utf-8')
dec = json.loads(re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS', html_text, re.S).group(1))
recs = []
for k in sorted(dec, key=int):
    d = dec[k]
    tgt = int(k) + 1
    if tgt not in P:
        continue
    t = P.index(tgt)
    dn = lambda x: Z[x] if isinstance(x, int) else x
    if d.get('mode') in ('disjoint6', 'overlap5'):
        top_z = dn(d['top']); pr = [dn(x) for x in d['pair']]; tr3 = [dn(x) for x in d['triple']]
        U = [dn(x) for x in d['U']]
        disp = list(dict.fromkeys([top_z, *pr, *tr3]))
    else:
        top_z = dn(d['top']); A2, B2, C2, D2 = dn(d['A']), dn(d['B']), dn(d['C']), dn(d['D'])
        U = [dn(x) for x in d['U']]
        disp = list(dict.fromkeys([top_z, A2, B2, C2, D2]))
        pr = [A2, B2]; tr3 = [A2, C2, D2]
    dc = sorted(n for z in disp for n in CODE[z])
    pc = sorted(n for z in U for n in CODE[z])
    recs.append({'target': tgt, 'top': top_z, 'top_hit': top_z in IDS[t],
                 'display': disp, 'display_hits': sorted(set(disp) & IDS[t]),
                 'display_hit_count': sum(z in IDS[t] for z in disp), 'display_size': len(disp),
                 'display_number_hits': len(set(dc) & set(B[t])), 'display_code_count': len(dc),
                 'pool_hits': sum(z in IDS[t] for z in U), 'pool_size': len(U),
                 'pool_number_hits': len(set(pc) & set(B[t])), 'pool_code_count': len(pc),
                 'pair_hits': sum(z in IDS[t] for z in pr), 'triple_hits': sum(z in IDS[t] for z in tr3),
                 'K': len(IDS[t]), 'actual': sorted(IDS[t]),
                 'null_display_hits': 5 * len(IDS[t]) / 12, 'null_display_numbers': 7 * len(dc) / 49})
n_tr = len(recs)
obs_h = [r['display_hit_count'] for r in recs]
null_h = [r['null_display_hits'] for r in recs]


def blk(a, b):
    sl = [r for r in recs if a <= r['target'] <= b]
    o = statistics.mean(r['display_hit_count'] for r in sl)
    nn = statistics.mean(r['null_display_hits'] for r in sl)
    return {'from': a, 'to': b, 'n': len(sl), 'published_display_hits_mean': round(o, 3),
            'uniform_null_mean': round(nn, 3), 'published_minus_null': round(o - nn, 3),
            'top_hits': sum(1 for r in sl if r['top_hit']), 'pair_full': sum(1 for r in sl if r['pair_hits'] == 2),
            'triple_full': sum(1 for r in sl if r['triple_hits'] == 3),
            'triple_zero': sum(1 for r in sl if r['triple_hits'] == 0)}


blocks = [blk(2026309, 2026316), blk(2026317, 2026327), blk(2026328, 2026335),
          blk(2026336, 2026346), blk(2026347, 2026355)]


def paired(oh, nh):
    d = [a - b for a, b in zip(oh, nh)]
    m = statistics.mean(d)
    se = statistics.stdev(d) / math.sqrt(len(d))
    return {'n': len(d), 'obs_mean': round(statistics.mean(oh), 3), 'null_mean': round(statistics.mean(nh), 3),
            'diff': round(m, 3), 'se': round(se, 3), 't': round(m / se, 2)}


assert sum(b['n'] for b in blocks) == n_tr, (sum(b['n'] for b in blocks), n_tr)
audit = {
    'schema_version': '2026356-analysis-audit-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'is_original_preregistration': False,
    'conditioning_note': 'All rates are conditional descriptions of the same history that produced the selection; they are not out-of-sample evidence.',
    'datasets': {
        'short_2026': {'path': 'observations/2026356-all7-draws.csv', 'rows': N, 'sha256': sha(DERIVED_CSV)},
        'long_history': {'path': 'observations/macaujc2-history-2020130-2026355.csv', 'rows': NL,
                         'sha256': sha(DERIVED_HIST), 'same_era_transitions': len(SAME)},
    },
    'era_map_from_data': [{'era': k, 'first_period': LP[e['rows'][0]], 'last_period': LP[e['rows'][-1]],
                           'rows': len(e['rows']), 'five_code_zodiac': e['five_code_zodiac'],
                           'code_map': CODE_BY_ERA[k]} for k, e in enumerate(eras)],
    'class_table_era_corrected': {c: {k: (round(v, 4) if isinstance(v, float) else v)
                                       for k, v in table[c].items()} for c in CLS},
    'five_code_pooled': {k: (round(v, 4) if isinstance(v, float) else v) for k, v in five_pooled.items()},
    'own_4code_base_rate': {z: {'rate': round(own_all(z)['rate'], 4), 'rows': own_all(z)['rows']} for z in Z},
    'state_after_2026355': {z: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in state[z].items()}
                            for z in Z},
    'ranking_at_2026356': [{'rank': i + 1, 'zodiac': z, 'tier': state[z]['tier'],
                            'tier_name': state[z]['tier_name'], 'class': state[z]['class'],
                            'class_rate': round(state[z]['class_rate'], 4),
                            'own_4code_base_rate': round(state[z]['own_4code_base_rate'], 4),
                            'code_count_2026': KL[z]} for i, z in enumerate(order)],
    'walk_forward': {'transitions': len(SAME), 'rule_mean_ownbase_tiebreak': round(_walk['rule_mean'], 4),
                     'rule_last300': round(_walk['rule_last300'], 4),
                     'rule_mean_page_tiebreak': round(_walk['rule_page_tiebreak_mean'], 4),
                     'uniform_null_mean': round(_walk['uniform_null_mean'], 4),
                     'note': ('Rebuilt forward from the 2406-row history. Own-base tie-break and page-order tie-break '
                              'differ in the fourth decimal; neither is a measured edge.')},
    'K_and_repeat_history': {
        'mean_distinct_identities_K_long': round(statistics.mean(len(s) for s in LIDS), 3),
        'share_K7_long': round(sum(1 for s in LIDS if len(s) == 7) / NL, 4),
        'share_K7_last60_long': round(sum(1 for s in LIDS[-60:] if len(s) == 7) / 60, 4),
        'last10_K_short': [len(s) for s in IDS[-10:]],
        'repeat_count_mean_same_era': round(statistics.mean(len(LIDS[t] & LIDS[t + 1]) for t in SAME), 3),
        'repeat_count_distribution': dict(sorted(Counter(len(LIDS[t] & LIDS[t + 1]) for t in SAME).items())),
        'repeat_count_mean_when_K6': round(statistics.mean(
            len(LIDS[t] & LIDS[t + 1]) for t in SAME if len(LIDS[t + 1]) == 6), 3),
        'K6_share_long': round(sum(1 for s in LIDS if len(s) == 6) / NL, 4),
    },
    'track_record_published_lists': {
        'periods': [recs[0]['target'], recs[-1]['target']], 'n': n_tr,
        'display_identity_hits_mean': round(statistics.mean(obs_h), 3),
        'display_identity_hits_sd': round(statistics.stdev(obs_h), 3),
        'uniform_null_mean': round(statistics.mean(null_h), 3),
        'mean_K': round(statistics.mean(r['K'] for r in recs), 3),
        'distribution_display_hits': dict(sorted(Counter(obs_h).items())),
        'top_hit_rate': round(sum(1 for r in recs if r['top_hit']) / n_tr, 3),
        'top_hit_rate_last10': round(sum(1 for r in recs[-10:] if r['top_hit']) / 10, 3),
        'pair_full_rate': round(sum(1 for r in recs if r['pair_hits'] == 2) / n_tr, 3),
        'triple_full_rate': round(sum(1 for r in recs if r['triple_hits'] == 3) / n_tr, 3),
        'triple_zero_rate': round(sum(1 for r in recs if r['triple_hits'] == 0) / n_tr, 3),
        'pair_expected_full_uniform': 0.2052, 'triple_expected_full_uniform': 0.0805,
        'pool_identity_hits_mean': round(statistics.mean(r['pool_hits'] for r in recs), 3),
        'pool_uniform_mean': round(statistics.mean(6 * r['K'] / 12 for r in recs), 3),
        'display_number_hits_mean': round(statistics.mean(r['display_number_hits'] for r in recs), 3),
        'display_number_uniform_mean': round(statistics.mean(r['null_display_numbers'] for r in recs), 3),
        'blocks': blocks,
        'paired_diff_vs_null_all': paired(obs_h, null_h),
        'paired_diff_vs_null_last10': paired(obs_h[-10:], null_h[-10:]),
        'paired_diff_vs_null_last8': paired(obs_h[-8:], null_h[-8:]),
        'paired_diff_vs_null_last6': paired(obs_h[-6:], null_h[-6:]),
        'per_period': [{'target': r['target'], 'display': r['display'], 'hits': r['display_hit_count'],
                        'K': r['K'], 'null': round(r['null_display_hits'], 2), 'top_hit': r['top_hit'],
                        'pair_hits': r['pair_hits'], 'triple_hits': r['triple_hits']} for r in recs[-10:]],
    },
    'layout_baselines': [layout_cur, layout_conc],
    'expected_identities_hit_2026356': {
        'display_uniform_7_of_49_by_code_count': round(e_ids['display'], 4),
        'pool_uniform_7_of_49_by_code_count': round(e_ids['pool'], 4),
        'display_uniform_K_over_12_at_K6': round(5 * 6 / 12, 4),
        'pool_uniform_K_over_12_at_K6': round(6 * 6 / 12, 4),
        'note': 'Uniform expectation uses the exact code counts (5 for 馬, 4 for the rest) with 7 of 49 drawn; the K/12 rows are the coarse approximation for a K=6 draw.',
    },
    'limitations': [
        'In-sample rates; the walk-forward replay is the only partially honest check and shows no edge over a random order.',
        'Any ordering rule is worth about +0.1 identity of 5 over the uniform baseline, far below the sampling noise of a few periods.',
        'The tie tier T3 is not ordered by evidence; the identity chosen from it (猴) depends on a weak own-base tie-break.',
    ],
}
dumpj(OBS / '2026356-analysis-audit.json', audit)
print('reanalysis ok; eras', len(eras), 'transitions', len(SAME))
print('360 order', order)
print('display', display, 'reserve', reserve)
print('display codes', display_codes)
print('pool codes', pool_codes)
print('settlement', json.dumps({k: settlement['settlement'][k] for k in
      ['top_hit', 'pair_identity_hit_count', 'triple_identity_hit_count', 'display_identity_hit_count',
       'display_number_hit_count', 'pool_identity_hit_count', 'pool_number_hit_count']}, ensure_ascii=False))
