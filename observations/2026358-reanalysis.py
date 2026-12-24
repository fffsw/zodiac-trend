#!/usr/bin/env python3
"""Append the user-supplied 2026357 result, settle the published 2026357 candidate,
run the multi-period failure audit the user asked for, CORRECT the selection
scheme to revision 3 (drop the own-base tie-break; rebuild the pair/triple
columns around Top), and build the 2026358 candidate.

Nothing from an earlier release is rewritten.

Data口径: 2026357 is appended to the 1087-row all-7-draws file (-> 1088 rows) and
to the 2407-row long history (-> 2408 rows).  Transition rates are estimated on
the long history (2408 rows, 2401 same-era transitions).
"""
import csv, io, json, math, statistics, hashlib, itertools, re, shutil
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE_CSV = OBS / '2026357-all7-draws.csv'
DERIVED_CSV = OBS / '2026358-all7-draws.csv'
BASE_HIST = OBS / 'macaujc2-history-2020130-2026356.csv'
DERIVED_HIST = OBS / 'macaujc2-history-2020130-2026357.csv'
TARGET, CUTOFF = 2026358, 2026357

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


# ------------------------------------------------------------------ 357 result rows
nums = [2, 24, 25, 27, 14, 44, 45]
zods_in = ['蛇', '羊', '馬', '龍', '蛇', '豬', '狗']
assert len(nums) == 7 and all(1 <= n <= 49 for n in nums)
assert zods_in == [N2Z26[n] for n in nums], 'number-zodiac pairs disagree with the 2026 map'
assert len(set(nums)) == 7 and len(set(zods_in)) == 6

shot = OBS / 'archive' / '2026358-sources' / '2026357-result-user-screenshot.png'
shot.parent.mkdir(parents=True, exist_ok=True)
if not shot.exists():
    shutil.copyfile('/home/user/uploads/image-6.png', shot)
assert shot.exists()

raw = list(csv.DictReader(BASE_CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(raw) == 1087 and raw[-1]['period'] == '2026356'
fn = list(raw[0].keys())
row = {'period': '2026357', 'date': '2026-12-23',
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
assert len(list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines()))) == 1088

hraw = list(csv.DictReader(BASE_HIST.read_text(encoding='utf-8-sig').splitlines()))
assert len(hraw) == 2407 and hraw[-1]['period'] == '2026356'
hfn = list(hraw[0].keys())
hrow = {'period': '2026357', 'draw_time': '2026-12-23 21:32:32',
        **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
        **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
        'distinct_zodiacs': '6', 'repeat_extra_balls': '1'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=hfn, lineterminator='\n')
w.writeheader()
for r in hraw + [hrow]:
    w.writerow({k: r.get(k, '') for k in hfn})
DERIVED_HIST.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))) == 2408

dumpj(OBS / '2026358-source-357.json', {
    'schema_version': '2026358-user-source-record-v1',
    'record_type': 'user_provided_draw_screenshot_transcription',
    'period': CUTOFF, 'date': '2026-12-23',
    'draw_datetime_from_third_party_endpoint': '2026-12-23 21:32:32',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'six_main_numbers': nums[:6], 'special_number': nums[6],
    'distinct_zodiacs': sorted(set(zods_in)), 'distinct_identity_count': 6,
    'repeat_note': '蛇 appears twice (02 and 14, both among the six main numbers), so K=6.',
    'screenshot_path': 'observations/archive/2026358-sources/2026357-result-user-screenshot.png',
    'screenshot_sha256': sha(shot),
    'independent_verification': ('not an official or regulatory certification. The third-party yearly history '
                                 'endpoint (history.macaumarksix.com/history/macaujc2/y/2026) lists issue 2026357 with '
                                 'openTime 2026-12-23 21:32:32 and openCode 02,24,25,27,14,44,45; see '
                                 '2026358-source-crosscheck.json. Same third-party lineage as the repository history '
                                 'file, so this is agreement inside one lineage, not two independent confirmations.'),
    'notes': ('User screenshot shows seven number/zodiac pairs 02蛇 24羊 25馬 27龍 14蛇 44豬 + 45狗. The image has '
              'no visible issue number or draw time; the issue is taken from the request context and the endpoint. '
              'All seven number-zodiac pairs match the project 2026 map.'),
})
dumpj(OBS / '2026358-source-crosscheck.json', {
    'schema_version': '2026358-source-crosscheck-v1', 'period': CUTOFF, 'checked_on_utc': '2026-12-23',
    'screenshot_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': zods_in},
    'endpoints': [{'name': 'history.macaumarksix.com macaujc2 yearly history (2026)',
                   'url': 'https://history.macaumarksix.com/history/macaujc2/y/2026',
                   'observed_issue': 2026357, 'observed_datetime': '2026-12-23 21:32:32',
                   'observed_open_code': '02,24,25,27,14,44,45', 'observed_zodiacs': '蛇,羊,馬,龍,蛇,豬,狗',
                   'matches_screenshot': True}],
    'conclusion': ('Screenshot and the third-party yearly endpoint agree on ordered numbers and zodiac labels; the '
                   'endpoint also supplies the issue number and draw time, which the screenshot does not show. Same '
                   'lineage as the repository history file; not official/regulatory certification.'),
    'not_used_for_selection': True,
})
(OBS / '2026358-user-input-audit.csv').write_text(
    'period,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
    '2026357,no (issue from request context and endpoint),no (endpoint gives 2026-12-23 21:32:32),'
    '"02蛇,24羊,25馬,27龍,14蛇,44豬 + 45狗",all seven number-zodiac pairs match the project 2026 map,'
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


# walk-forward replay of rule variants (display-5 hit counts), same-era transitions
def tier_t2any(z, t):
    if z == FIVE[t]:
        return 0
    if z in LIDS[t] and streak(z, t) >= 2:
        return 1
    if z in LIDS[t]:
        return 2
    g = gap(z, t)
    return 2 if g == 1 else (3 if g <= 3 else 4)


_h = [sum(1 for z in rule(t) if z in LIDS[t + 1]) for t in SAME]
_walk = {'transitions': len(SAME), 'rule_mean': statistics.mean(_h), 'rule_last300': statistics.mean(_h[-300:]),
         'uniform_null_mean': statistics.mean(5 * len(LIDS[t + 1]) / 12 for t in SAME)}
_wk = [sum(1 for z in sorted(Z, key=lambda z: (TIER[klass(z, t)], ZN[z]))[:5] if z in LIDS[t + 1]) for t in SAME]
_walk['rule_page_tiebreak_mean'] = statistics.mean(_wk)
_wk2 = [sum(1 for z in sorted(Z, key=lambda z: (tier_t2any(z, t), ZN[z]))[:5] if z in LIDS[t + 1]) for t in SAME]
_walk['rule_t2anystreak_page_mean'] = statistics.mean(_wk2)


# ------------------------------------------------------------------ 357 settlement
prev_ids = IDS[T - 1]
rep_from_356 = sorted(IDS[T] & prev_ids)
cand357 = json.loads((OBS / '2026357-candidate.json').read_text(encoding='utf-8'))
s357 = cand357['selection']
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
        'pool_absent_identities': sorted(set(sel['universe_zodiacs']) - IDS[T]),
    }


settlement = {
    'schema_version': '2026357-postdraw-settlement-v1',
    'target_period': CUTOFF, 'record_type': 'append-only settlement of the published 2026357 candidate',
    'source_record_path': 'observations/2026358-source-357.json',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'distinct_identities': sorted(IDS[T]), 'distinct_identity_count': len(IDS[T]),
    'K': 6, 'repeat_extra_balls': 1,
    'previous_2026356_distinct_identities': sorted(prev_ids),
    'actual_repeated_identities_from_356': rep_from_356,
    'actual_repeated_identity_count_from_356': len(rep_from_356),
    'candidate_version_scored': 'observations/2026357-candidate.json',
    'settlement': score(s357),
    'version_boundary': {
        'candidate_version_scored': 'observations/2026357-candidate.json',
        'original_preregistration_for_357': 'none created; the list was exploratory and post hoc',
        'note': 'No 357 candidate, freeze record, audit, report or SHA list is rewritten here.',
    },
    'interpretation': ('Top 馬 hit for the third draw in a row (25). Pair 虎＋羊 got only 羊 (1/2); triple '
                       '虎＋狗＋兔 got only 狗 (1/3): A=虎 was absent, so the shared-A risk flagged in the 357 '
                       'candidate killed BOTH combination columns at once. Display 3/5 identities (馬, 羊, 狗) and '
                       '3/21 codes (24, 25, 45) against a uniform expectation of 3.00; pool 4/6 identities '
                       '(the reserve 豬 hit with 44) and 4/25 codes against 3.57. 357 was K=6 with 蛇 drawn twice '
                       '(02 and 14); from 356 it repeated 羊, 馬, 龍, 蛇 = 4 identities; the two identities outside '
                       'the pool (蛇, 龍) both hit. This miss triggers the multi-period audit and the revision-3 '
                       'correction recorded in 2026357-strategy-correction.json.'),
    'source_caveat': ('User screenshot (numbers and zodiac labels only; no issue number or time visible) plus one '
                      'third-party yearly history endpoint of the same lineage as the repository history file; '
                      'neither is official certification.'),
}
dumpj(OBS / '2026357-settlement.json', settlement)

# ------------------------------------------------------------------ 358 state & ranking (revision 3)
state = {}
for z in Z:
    k = klass(z, LT)
    state[z] = {'class': k, 'class_rate': table[k]['rate'], 'tier': TIER[k], 'tier_name': TIER_NAME[TIER[k]],
                'own_4code_base_rate': own(z, LT), 'streak': streak(z, LT), 'gap': gap(z, LT),
                'balls_in_2026357': LCNTS[LT][z], 'code_count_2026': KL[z], 'in_2026357': z in IDS[T]}
# revision 3: ties inside a tier are broken by PAGE ORDER (zodiac table order) only;
# the own-four-code base tie-break is removed (no walk-forward gain, weak persistence).
order = sorted(Z, key=lambda z: (TIER[klass(z, LT)], ZN[z]))
display = order[:5]
reserve = [order[5]]
pool = display + reserve
top, A, B_, C, D = display
# revision 3 layout: pair = Top+A, triple = Top+B+C (tie-tier D slot leaves the columns)
pair = [top, A]
triple = [top, B_, C]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert order[:6] == ['馬', '龍', '羊', '狗', '虎', '兔'], order
assert (top, A, B_, C, D) == ('馬', '龍', '羊', '狗', '虎')
assert (pair, triple) == (['馬', '龍'], ['馬', '羊', '狗'])
assert display_codes == [1, 3, 5, 9, 12, 13, 15, 17, 21, 24, 25, 27, 29, 33, 36, 37, 39, 41, 45, 48, 49]
assert len(display_codes) == 21 and len(pool_codes) == 25


def p_all(S):
    S = list(dict.fromkeys(S))
    cs = [KL[z] for z in S]
    r = 0.0
    for i in range(len(cs) + 1):
        for idx in itertools.combinations(range(len(cs)), i):
            r += (-1) ** i * comb(49 - sum(cs[j] for j in idx), 7) / comb(49, 7)
    return r


def layout_pack(label, top_z, pair_z, triple_z):
    cols = [{top_z}, set(pair_z), set(triple_z)]
    p_any = 0.0
    for i in range(1, 4):
        for idx in itertools.combinations(range(3), i):
            p_any += (-1) ** (i + 1) * p_all(list(set().union(*[set(cols[j]) for j in idx])))
    return {'label': label,
            'P_top': round(p_all([top_z]), 4), 'P_pair': round(p_all(pair_z), 4),
            'P_triple': round(p_all(triple_z), 4),
            'expected_complete_columns': round(p_all([top_z]) + p_all(pair_z) + p_all(triple_z), 4),
            'P_any_column': round(p_any, 4),
            'P_all_three': round(p_all(list(set().union(*cols))), 4)}


layout_cur = layout_pack('revision-3: Top 单肖; pair 馬＋龍; triple 馬＋羊＋狗（2026358 实际布局）',
                         top, pair, triple)
layout_prior = layout_pack('prior coverage (revision-2): Top 单肖; pair A＋B; triple A＋C＋D（357 及以前）',
                           top, [A, B_], [A, C, D])
lay = [layout_cur, layout_prior]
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
    'shared_A_risk': ('revision-3 layout: pair 馬＋龍 and triple 馬＋羊＋狗 both contain the Top 馬, so a 馬 miss '
                      'empties all three columns (P(zero)=0.4461 vs 0.3076 under the prior layout) - stated as the '
                      'explicit cost of the change. The tie-tier D slot (虎) now sits only in the five-zodiac display '
                      'and no longer drags the combination columns; 龍 is pair-only, 羊/狗 are triple-only.'),
    'selection_rule': ('Revision-3 rule (strategy correction recorded in 2026357-strategy-correction.json), run on '
                       'the 2408-row history (2401 same-era transitions): code map rebuilt per Chinese-New-Year era '
                       'from the data; five-code sign 馬 in era 6 (2026048 onward). Tiers unchanged from revision 2 '
                       'and re-validated on the finer split: T1 five-code sign (five_present 57.80%, five_absent '
                       '55.89%; the edge is the 5/49 vs 4/49 code count); T2 streak>=2 with a single ball in the '
                       'previous draw (49.46%, clustered t +3.31) - the multi-ball streak>=2 split is only 47.02% '
                       '(t -0.11), so the single-ball condition stays; T3 tie tier = absent 1 draw (46.89%) or '
                       'present but not T1/T2 (46.31%), NOT ordered; T4 absent 2-3 draws (45.13%, t -3.16); T5 '
                       'absent >=4 draws (42.43%, t -4.84). CHANGED vs revision 2: (1) ties inside a tier are '
                       'broken by page order (zodiac table order) only - the own-four-code base tie-break is removed '
                       'because walk-forward shows no gain (own 2.4848 vs page 2.4890), early-vs-late persistence is '
                       'about 0.5, and its three revision-2 display picks (355 鼠, 356 猴, 357 兔) all missed; '
                       '(2) combination columns rebuilt: pair = Top+A, triple = Top+B+C, so columns use only the '
                       'five-code Top and the streak tier, the tie-tier D slot leaves the columns, and the shared '
                       'cause becomes the highest-probability member (Top) instead of a four-code member. '
                       'No 3-old/2-new convention, no 30/50-draw rate. Exploratory, post hoc, not preregistered; '
                       'walk-forward shows no predictive edge over uniform.'),
    'structure_note': ('Display = 馬 (five-code sign, present in 357, streak 4, one ball) plus the three T2 '
                       'identities 龍 (streak 2, one ball), 羊 (streak 4, one ball), 狗 (streak 5, one ball), plus '
                       '虎 from the tie tier (absent 1 draw, taken as D by page order). Reserve 兔 (tie tier, '
                       'absent 1 draw, next in page order). 蛇 (present, streak 2 but two balls) and 豬 (returned '
                       'after one absence) stay in the unordered tie tier; 牛, 猴 are T4 and 鼠, 鷄 are T5.'),
    'slot_note': ('Top 馬 is separate from A-D. A=龍, B=羊, C=狗, D=虎; revision-3 columns: pair = Top+A = '
                  '馬＋龍; triple = Top+B+C = 馬＋羊＋狗. The D slot 虎 is display-only under revision 3.'),
    'why_this_differs_from_2026357': ('The 357 result missed 虎 (a T2 slot) and 兔 (the tie-tier D slot) while the '
                                      'two pool-outsiders 蛇 and 龍 both hit, and it completed a three-period run of '
                                      'own-base D-slot misses (355 鼠, 356 猴, 357 兔 - 0/3). Revision 3 therefore '
                                      'drops the own-base tie-break and removes the tie tier from the combination '
                                      'columns. Under page-order ties the T2 slots sort 龍, 羊, 狗 and the tie tier '
                                      'sorts 虎, 兔, 蛇, 豬, so 虎 takes D and 兔 the reserve; own-base would have '
                                      'kept 兔 in display and 豬 as reserve and put 龍 last in T2.'),
    'changes_vs_2026357': {
        'basis': 'Revision-3 rule: page-order tie-break inside tiers, pair = Top+A, triple = Top+B+C.',
        'kept_in_display': ['馬', '虎', '羊', '狗'],
        'dropped_from_display': ['兔'],
        'added_to_display': ['龍'],
        'pair_changed_from': s357['pair_zodiacs'], 'pair_changed_to': pair,
        'triple_changed_from': s357['triple_zodiacs'], 'triple_changed_to': triple,
        'reserve_changed_from': s357['reserve_zodiacs'], 'reserve_changed_to': reserve,
        'layout_changed_from': 'pair=A+B, triple=A+C+D (revision-2 coverage)',
        'layout_changed_to': 'pair=Top+A, triple=Top+B+C (revision-3)',
    },
}

candidate = {
    'schema_version': '2026358-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026357-all7-draws.csv', 'base_sha256': sha(BASE_CSV), 'base_rows': 1087,
        'derived_path': 'observations/2026358-all7-draws.csv', 'derived_sha256': sha(DERIVED_CSV),
        'derived_rows': 1088,
        'long_history_base_path': 'observations/macaujc2-history-2020130-2026356.csv',
        'long_history_base_sha256': sha(BASE_HIST), 'long_history_base_rows': 2407,
        'long_history_path': 'observations/macaujc2-history-2020130-2026357.csv',
        'long_history_sha256': sha(DERIVED_HIST), 'long_history_rows': 2408, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2026358-source-357.json',
        'prior_candidate_path': 'observations/2026357-candidate.json',
        'prior_candidate_sha256': sha(OBS / '2026357-candidate.json'),
    },
    'source_status': {
        'latest_draw': ('user screenshot (02蛇 24羊 25馬 27龍 14蛇 44豬 + 45狗) cross-checked against one third-party '
                        'yearly history endpoint of the same lineage as the repository history file, which also gives '
                        'issue 2026357 and 2026-12-23 21:32:32'),
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn at publication time',
    },
    'selection': sel,
    'universe_number_map_2026': CODE,
    'layout_uniform': {'current': layout_cur, 'prior_coverage_layout': layout_prior},
    'expected_identity_hits_uniform': e_ids,
    'limitations': [
        'Exploratory list, not a probability claim, not a guarantee, and not a preregistered model.',
        'Class rates are estimated in-sample on the same 2408-row history that produces the ranking; they carry no out-of-sample status.',
        'The tier ordering is statistically distinguishable only for T2 (streak>=2 single ball) and the absent tiers T4/T5; the tie tier T3 is an unordered set. Revision 3 removed the own-base tie-break entirely (walk-forward 2.4848 own vs 2.4890 page order, persistence about 0.5, delivered picks 0/3) and now takes tie slots by page order, which is a numbering convention, not a ranking claim.',
        'The five-code top slot is a structural 5/49 vs 4/49 code-count advantage (57.74% vs 55.39% uneven; clustered t +1.76); the present/absent split of the five-code sign is noise.',
        'Walk-forward replay over 2401 transitions: revision-2 rule with own-base tie-break 2.4848, revision-3 page-order tie-break 2.4890, uniform null 2.3641. Any ordering rule is worth about +0.12 identity of 5 over uniform; revision 3 claims structure and de-noising, not predictive gain.',
        'The 2026357 result comes from a user screenshot (no issue number or time visible) and one third-party endpoint of the same lineage as the repository history file; neither is official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule.',
    ],
    'tier_table_after_2026357': {z: {'class': state[z]['class'], 'tier': state[z]['tier'],
                                      'tier_name': state[z]['tier_name'],
                                      'own_4code_base_rate': state[z]['own_4code_base_rate']} for z in order},
}
dumpj(OBS / '2026358-candidate.json', candidate)
dumpj(OBS / '2026358-freeze-record.json', {
    'schema_version': '2026358-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'pre-result candidate freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial', 'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': ('User asked, after the 2026357 result, to keep analysing the failures, '
                                      'summarise the multi-period losing causes, CORRECT the selection scheme '
                                      '(revision 3), and publish the next candidate'),
    'target_draw_status': 'Assumed not yet drawn at publication time; not a trusted timestamp.',
    'candidate_path': 'observations/2026358-candidate.json',
    'input_sha256': sha(DERIVED_CSV), 'selection': sel,
})

dumpj(OBS / '2026357-strategy-correction.json', {
    'schema_version': '2026357-strategy-correction-v1',
    'supersedes': 'revision 2 (observations/2026355-strategy-correction.json)',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF, 'recorded_on': '2026-12-23',
    'trigger': ('User instruction after the 2026357 result: summarise the multi-period losing causes and correct '
                'the zodiac-selection scheme.'),
    'changes': [
        {'change': 'tie-break inside a tier',
         'from': 'own four-code long-run base rate, then page order',
         'to': 'page order (zodiac table order) only; the own-base rate is no longer used for ranking',
         'evidence': {'walk_forward_ownbase': round(_walk['rule_mean'], 4),
                      'walk_forward_page_order': round(_walk['rule_page_tiebreak_mean'], 4),
                      'own_base_early_vs_late_persistence': 'about 0.5',
                      'revision2_delivered_d_slot_picks': '355 鼠 miss, 356 猴 miss, 357 兔 miss (0/3)',
                      'note': 'walk-forward difference is inside noise; the change removes a falsified pretence of ranking, it does not claim a hit-rate gain'}},
        {'change': 'combination columns (pair/triple)',
         'from': 'pair = A+B, triple = A+C+D (shared four-code A; tie-tier D inside the triple)',
         'to': 'pair = Top+A, triple = Top+B+C (shared cause = the five-code Top; tie-tier D display-only)',
         'evidence': {'structural_uniform_7_of_49': {
                         'pair_full': {'prior': 0.2052, 'revision3': 0.2427},
                         'triple_full': {'prior': 0.0805, 'revision3': 0.0959},
                         'expected_complete_columns': {'prior': 0.8395, 'revision3': 0.8925},
                         'P_zero_columns': {'prior': 0.3076, 'revision3': 0.4461}},
                      'counterfactual_43_published_lists_completed_columns': {
                          'single_top': {'prior': 27, 'revision3': 27},
                          'pair': {'prior': 12, 'revision3': 16},
                          'triple': {'prior': 2, 'revision3': 8},
                          'total': {'prior': 41, 'revision3': 51},
                          'zero_column_lists': {'prior': 11, 'revision3': 16}},
                      'failure_trigger': ('357: A=虎 absent killed pair and triple together (shared-A risk '
                                          'materialised); triple A+C+D completed only 2/43 lists vs a structural '
                                          'expectation of about 3.5')}},
    ],
    'unchanged': [
        'five tiers and the draw-clustered class evidence (T2 single-ball condition re-validated: 49.46% t +3.31; multi-ball streak>=2 only 47.02% t -0.11, so no promotion)',
        'Chinese-New-Year code-map eras rebuilt from data; five-code sign 馬 in era 6',
        'display five + one reserve, Top separate from A-D, 3-prior-identity display convention',
        'exploratory, post hoc, not preregistered; no claim of predictive edge (walk-forward page-order 2.4890 vs uniform 2.3641)',
    ],
})

# ------------------------------------------------------------------ failure audit (multi-period)
# Quantifies where the published lists actually lost, to justify the revision-3 changes.
# Slot semantics: a "column slot" is every pool member except the reserve, classified by its
# state at selection time. Default decisions expose Top+A+B+C+D; disjoint6/overlap5 decisions
# expose Top + their explicit pair/triple members (no D).
html_text = (ROOT / 'zodiac_trend.html').read_text(encoding='utf-8')
dec = json.loads(re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS', html_text, re.S).group(1))


def _zname(idx):
    return Z[idx] if isinstance(idx, int) else idx


recs5 = []
for k in sorted(dec, key=int):
    d = dec[k]
    t5 = int(k) + 1
    if t5 not in P:
        continue
    if d.get('mode') in ('disjoint6', 'overlap5'):
        members = [_zname(d['top'])] + [_zname(x) for x in d['pair']] + [_zname(x) for x in d['triple']]
        pr_pub = [_zname(x) for x in d['pair']]
        tr_pub = [_zname(x) for x in d['triple']]
        disp = list(dict.fromkeys(members))
    else:
        members = [_zname(d[k2]) for k2 in ('top', 'A', 'B', 'C', 'D')]
        pr_pub = [_zname(d['A']), _zname(d['B'])]
        tr_pub = [_zname(d['A']), _zname(d['C']), _zname(d['D'])]
        disp = members[:]
    recs5.append({'period': t5, 'members': members, 'disp': disp, 'pair_pub': pr_pub, 'triple_pub': tr_pub,
                  'slots': {'top': _zname(d['top']), 'A': _zname(d.get('A')), 'B': _zname(d.get('B')),
                            'C': _zname(d.get('C')), 'D': _zname(d.get('D'))},
                  'U': [_zname(x) for x in d['U']],
                  'zero': d.get('zero') is True or (isinstance(d.get('zero'), int) and d['zero'] > 0)})


def slot_class(z, tp):
    if z == FIVE[tp]:
        return 'five_code'
    if z in LIDS[tp]:
        if streak(z, tp) >= 2:
            return 'streak2p_single' if LCNTS[tp][z] == 1 else 'streak2p_multi'
        return 'tie_present'
    g = gap(z, tp)
    return 'gap1' if g == 1 else ('gap2_3' if g <= 3 else 'gap4p')


tier_counts = {}
d_records = []
for d in recs5:
    L = LIDS[LP.index(d['period'])]
    tp = LP.index(d['period'] - 1)
    for z in d['members']:
        c = slot_class(z, tp)
        v = tier_counts.setdefault(c, [0, 0])
        v[1] += 1
        v[0] += int(z in L)
    Dv = d['slots']['D']
    if Dv is not None:
        d_records.append({'period': d['period'], 'top': d['slots']['top'], 'A': d['slots']['A'],
                          'D': Dv, 'D_class': slot_class(Dv, tp), 'D_in_next': Dv in L, 'zero': d['zero']})

# finer splits of the class evidence (all 8 classes the tiers rest on, present and absent)
def subklass(z, t):
    if z == FIVE[t]:
        return 'five_present' if z in LIDS[t] else 'five_absent'
    if z in LIDS[t]:
        if streak(z, t) >= 2:
            return 'streak2p_single' if LCNTS[t][z] == 1 else 'streak2p_multi'
        return 'streak1_return'
    g = gap(z, t)
    return 'gap1' if g == 1 else ('gap2_3' if g <= 3 else 'gap4p')


_sub = {}
for t in SAME:
    for z in ZN:
        _s = _sub.setdefault(subklass(z, t), [0, 0])
        _s[0] += 1
        _s[1] += int(z in LIDS[t + 1])
sub_table = {k: {'present': v[0], 'hits': v[1], 'rate': round(v[1] / v[0], 4)} for k, v in sorted(_sub.items())}

# layout counterfactual on the same 43 lists: completed columns (single=Top, pair, triple).
# L0 = as published (pair A+B, triple A+C+D); L3 = revision 3 (pair Top+A, triple Top+B+C),
# with A/B/C taken as the first three non-Top pool slots in pool order.
layout_counter = {}
for _tag, _new in (('L0_prior_coverage', False), ('L2_revision3', True)):
    _single = _pf = _tf = _zero = 0
    _zero_periods = []
    for d in recs5:
        L = LIDS[LP.index(d['period'])]
        _Top = d['slots']['top']
        _A, _B, _C = d['U'][1], d['U'][2], d['U'][3]
        if _new:
            _pr = [_Top, _A]
            _tr3 = [_Top, _B, _C]
        else:
            _pr = d['pair_pub']
            _tr3 = d['triple_pub']
        _s = int(_Top in L)
        _p = int(all(z in L for z in _pr))
        _t = int(all(z in L for z in _tr3))
        _single += _s
        _pf += _p
        _tf += _t
        if _s + _p + _t == 0:
            _zero += 1
            _zero_periods.append(d['period'])
    layout_counter[_tag] = {'lists': len(recs5), 'completed_single_top': _single, 'completed_pair': _pf,
                            'completed_triple': _tf, 'completed_columns_total': _single + _pf + _tf,
                            'zero_column_lists': _zero, 'zero_periods': _zero_periods}

# display-slot tier audit (the 5 displayed identities per list, as published)
disp_slot_tiers = {}
for d in recs5:
    L = LIDS[LP.index(d['period'])]
    tp = LP.index(d['period'] - 1)
    for z in d['disp'][:5]:
        c = slot_class(z, tp)
        v = disp_slot_tiers.setdefault(c, [0, 0])
        v[1] += 1
        v[0] += int(z in L)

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
    elif 'A' in d and isinstance(d.get('pair'), list) and len(d['pair']) == 2:
        top_z = dn(d['top']); pr = [dn(x) for x in d['pair']]; tr3 = [dn(x) for x in d['triple']]
        U = [dn(x) for x in d['U']]
        A2, B2, C2, D2 = dn(d['A']), dn(d['B']), dn(d['C']), dn(d['D'])
        disp = list(dict.fromkeys([top_z, A2, B2, C2, D2]))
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
          blk(2026336, 2026346), blk(2026347, 2026355), blk(2026356, 2026356), blk(2026357, 2026357)]


def paired(oh, nh):
    d = [a - b for a, b in zip(oh, nh)]
    m = statistics.mean(d)
    se = statistics.stdev(d) / math.sqrt(len(d))
    return {'n': len(d), 'obs_mean': round(statistics.mean(oh), 3), 'null_mean': round(statistics.mean(nh), 3),
            'diff': round(m, 3), 'se': round(se, 3), 't': round(m / se, 2)}


assert sum(b['n'] for b in blocks) == n_tr, (sum(b['n'] for b in blocks), n_tr)
audit = {
    'schema_version': '2026358-analysis-audit-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'is_original_preregistration': False,
    'conditioning_note': 'All rates are conditional descriptions of the same history that produced the selection; they are not out-of-sample evidence.',
    'datasets': {
        'short_2026': {'path': 'observations/2026357-all7-draws.csv', 'rows': N, 'sha256': sha(DERIVED_CSV)},
        'long_history': {'path': 'observations/macaujc2-history-2020130-2026357.csv', 'rows': NL,
                         'sha256': sha(DERIVED_HIST), 'same_era_transitions': len(SAME)},
    },
    'era_map_from_data': [{'era': k, 'first_period': LP[e['rows'][0]], 'last_period': LP[e['rows'][-1]],
                           'rows': len(e['rows']), 'five_code_zodiac': e['five_code_zodiac'],
                           'code_map': CODE_BY_ERA[k]} for k, e in enumerate(eras)],
    'class_table_era_corrected': {c: {k: (round(v, 4) if isinstance(v, float) else v)
                                       for k, v in table[c].items()} for c in CLS},
    'five_code_pooled': {k: (round(v, 4) if isinstance(v, float) else v) for k, v in five_pooled.items()},
    'own_4code_base_rate': {z: {'rate': round(own_all(z)['rate'], 4), 'rows': own_all(z)['rows']} for z in Z},
    'state_after_2026357': {z: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in state[z].items()}
                            for z in Z},
    'ranking_at_2026358': [{'rank': i + 1, 'zodiac': z, 'tier': state[z]['tier'],
                            'tier_name': state[z]['tier_name'], 'class': state[z]['class'],
                            'class_rate': round(state[z]['class_rate'], 4),
                            'own_4code_base_rate': round(state[z]['own_4code_base_rate'], 4),
                            'code_count_2026': KL[z]} for i, z in enumerate(order)],
    'walk_forward': {'transitions': len(SAME), 'rule_mean_ownbase_tiebreak': round(_walk['rule_mean'], 4),
                     'rule_last300': round(_walk['rule_last300'], 4),
                     'rule_mean_page_tiebreak': round(_walk['rule_page_tiebreak_mean'], 4),
                     'uniform_null_mean': round(_walk['uniform_null_mean'], 4),
                     'note': ('Rebuilt forward from the 2408-row history. Own-base tie-break (revision 2, retired) 2.4848 vs '
                              'page-order tie-break (revision 3) 2.4890 vs uniform 2.3641; the own-vs-page difference '
                              'is inside noise and neither is a measured edge.')},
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
    'layout_baselines': [layout_cur, layout_prior],
    'expected_identities_hit_2026357': {
        'display_uniform_7_of_49_by_code_count': round(e_ids['display'], 4),
        'pool_uniform_7_of_49_by_code_count': round(e_ids['pool'], 4),
        'display_uniform_K_over_12_at_K7': round(5 * 7 / 12, 4),
        'pool_uniform_K_over_12_at_K7': round(6 * 7 / 12, 4),
        'note': 'Uniform expectation uses the exact code counts (5 for 馬, 4 for the rest) with 7 of 49 drawn; the K/12 rows are the coarse approximation for a K=7 draw.',
    },
    'failure_audit_multi_period': {
        'lists': len(recs5), 'period_range': [recs5[0]['period'], recs5[-1]['period']],
        'slot_semantics': ('every pool member except the reserve, classed at selection time; default decisions '
                           'Top+A+B+C+D, disjoint6/overlap5 decisions Top + explicit pair/triple members'),
        'tier_slots_of_published_columns': {k: {'hits': v[0], 'present': v[1], 'rate': round(v[0] / v[1], 4)}
                                            for k, v in sorted(tier_counts.items())},
        'display_slot_tiers': {k: {'hits': v[0], 'present': v[1], 'rate': round(v[0] / v[1], 4)}
                               for k, v in sorted(disp_slot_tiers.items())},
        'finer_class_splits': sub_table,
        'layout_counterfactual': layout_counter,
        'zero_pool_lists': [{'period': d['period'], 'zero': d['zero']} for d in recs5 if d['zero']],
        'd_slot_revision2': {'record': d_records,
                             'miss_periods': [r['period'] for r in d_records if not r['D_in_next']]},
        'conclusion': ('Published lists lose where the structure says they should: the five-code sign slot hit '
                       '25/37 (67.6%) and T2 single-ball slots 33/52 (63.5%), but tie-present slots only 16/39 '
                       '(41.0%), absent>=4 slots 0/10, gap2-3 slots 11/26 (42.3%), and the revision-2 D-slot '
                       'pick missed 20/37 (the own-base tie-break picks 355/356/357 all missed). The published '
                       'triple A+C+D completed only 2/43 lists against a structural expectation near 3.5, and the '
                       'shared-A collapse hit in 357 (pair 1/2, triple 1/3). Revision 3 removes the tie tier from '
                       'the combination columns and the own-base tie-break from the ranking; it does not (and '
                       'cannot) promise a hit-rate gain.'),
    },
    'limitations': [
        'In-sample rates; the walk-forward replay is the only partially honest check and shows no edge over a random order.',
        'Any ordering rule is worth about +0.1 identity of 5 over the uniform baseline, far below the sampling noise of a few periods.',
        'The tie tier T3 is not ordered by evidence; revision 3 takes its slots by page order (a numbering convention) and removes the tie tier from the combination columns. The three revision-2 own-base tie-break display picks (355 鼠, 356 猴, 357 兔) all missed.',
    ],
}
dumpj(OBS / '2026358-analysis-audit.json', audit)
print('reanalysis ok; eras', len(eras), 'transitions', len(SAME))
print('357 result ZN', zods_in, 'K', settlement['K'])
print('357 settlement', json.dumps({k: settlement['settlement'][k] for k in
      ['top_hit', 'display_identity_hit_count', 'pair_identity_hit_count', 'triple_identity_hit_count',
       'display_number_hit_count', 'pool_identity_hit_count', 'pool_number_hit_count',
       'reserve_identity_hits', 'missed_identities']}, ensure_ascii=False))
print('357 tier slots', {k: (v[0], v[1]) for k, v in sorted(tier_counts.items())})
print('357 display slots', {k: (v[0], v[1]) for k, v in sorted(disp_slot_tiers.items())})
print('357 D-slot misses', [r['period'] for r in d_records if not r['D_in_next']])
print('finer splits', sub_table)
print('layout counterfactual', layout_counter)
print('358 order', order)
print('358 display', display, 'reserve', reserve, 'pair', pair, 'triple', triple, 'U', U)
print('358 display codes', display_codes)
print('358 pool codes', pool_codes)
