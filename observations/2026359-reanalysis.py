#!/usr/bin/env python3
"""Append the user-supplied 2026358 result (K=4), settle the published 2026358
candidate, run the K=4 aftermath analysis the user asked for, CORRECT the
selection scheme to revision 4 (K=4 contingency: the tier ordering measures no
edge after a 4-identity draw, so those periods take page order instead), and
build the 2026359 candidate.

Nothing from an earlier release is rewritten.

Data口径: 2026358 is appended to the 1088-row all-7-draws file (-> 1089 rows) and
to the 2408-row long history (-> 2409 rows).  Transition rates are estimated on
the long history (2409 rows, 2402 same-era transitions).
"""
import csv, io, json, math, statistics, hashlib, itertools, re, shutil
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE_CSV = OBS / '2026358-all7-draws.csv'
DERIVED_CSV = OBS / '2026359-all7-draws.csv'
BASE_HIST = OBS / 'macaujc2-history-2020130-2026357.csv'
DERIVED_HIST = OBS / 'macaujc2-history-2020130-2026358.csv'
TARGET, CUTOFF = 2026359, 2026358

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


# ------------------------------------------------------------------ 358 result rows
nums = [23, 47, 46, 20, 2, 44, 11]
zods_in = ['猴', '猴', '鷄', '豬', '蛇', '豬', '猴']
assert len(nums) == 7 and all(1 <= n <= 49 for n in nums)
assert zods_in == [N2Z26[n] for n in nums], 'number-zodiac pairs disagree with the 2026 map'
assert len(set(nums)) == 7 and len(set(zods_in)) == 4

shot = OBS / 'archive' / '2026359-sources' / '2026358-result-user-screenshot.png'
shot.parent.mkdir(parents=True, exist_ok=True)
assert shot.exists(), 'archive the user screenshot first'

raw = list(csv.DictReader(BASE_CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(raw) == 1088 and raw[-1]['period'] == '2026357'
fn = list(raw[0].keys())
row = {'period': '2026358', 'date': '2026-12-24',
       'source': 'user_provided_screenshot_third_party_history_agreed',
       **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
       **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
       'distinct_zodiacs': '4', 'repeat_extra_balls': '3'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=fn, lineterminator='\n')
w.writeheader()
for r in raw + [row]:
    w.writerow({k: r.get(k, '') for k in fn})
DERIVED_CSV.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines()))) == 1089

hraw = list(csv.DictReader(BASE_HIST.read_text(encoding='utf-8-sig').splitlines()))
assert len(hraw) == 2408 and hraw[-1]['period'] == '2026357'
hfn = list(hraw[0].keys())
hrow = {'period': '2026358', 'draw_time': '2026-12-24 21:32:32',
        **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
        **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
        'distinct_zodiacs': '4', 'repeat_extra_balls': '3'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=hfn, lineterminator='\n')
w.writeheader()
for r in hraw + [hrow]:
    w.writerow({k: r.get(k, '') for k in hfn})
DERIVED_HIST.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))) == 2409

dumpj(OBS / '2026359-source-358.json', {
    'schema_version': '2026359-user-source-record-v1',
    'record_type': 'user_provided_draw_screenshot_transcription',
    'period': CUTOFF, 'date': '2026-12-24',
    'draw_datetime_from_third_party_endpoint': '2026-12-24 21:32:32',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'six_main_numbers': nums[:6], 'special_number': nums[6],
    'distinct_zodiacs': sorted(set(zods_in)), 'distinct_identity_count': 4,
    'repeat_note': '猴 appears three times (23, 47 among the mains and 11 as the special) and 豬 twice (20, 44); only 4 distinct identities, so K=4 and repeat_extra_balls=3.',
    'screenshot_path': 'observations/archive/2026359-sources/2026358-result-user-screenshot.png',
    'screenshot_sha256': sha(shot),
    'independent_verification': ('not an official or regulatory certification. The third-party yearly history '
                                 'endpoint (history.macaumarksix.com/history/macaujc2/y/2026) lists issue 2026358 with '
                                 'openTime 2026-12-24 21:32:32 and openCode 23,47,46,20,02,44,11; see '
                                 '2026359-source-crosscheck.json. Same third-party lineage as the repository history '
                                 'file, so this is agreement inside one lineage, not two independent confirmations.'),
    'notes': ('User screenshot shows seven number/zodiac pairs 23猴 47猴 46雞 20豬 02蛇 44豬 + 11猴; the project '
              'map writes the chicken zodiac as 鷄. The image has no visible issue number or draw time; the issue is '
              'taken from the request context and the endpoint. All seven number-zodiac pairs match the project 2026 map.'),
})
dumpj(OBS / '2026359-source-crosscheck.json', {
    'schema_version': '2026359-source-crosscheck-v1', 'period': CUTOFF, 'checked_on_utc': '2026-12-24',
    'screenshot_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': ['猴', '猴', '雞', '豬', '蛇', '豬', '猴']},
    'endpoints': [{'name': 'history.macaumarksix.com macaujc2 yearly history (2026)',
                   'url': 'https://history.macaumarksix.com/history/macaujc2/y/2026',
                   'observed_issue': 2026358, 'observed_datetime': '2026-12-24 21:32:32',
                   'observed_open_code': '23,47,46,20,02,44,11', 'observed_zodiacs': '猴,猴,雞,豬,蛇,豬,猴',
                   'matches_screenshot': True}],
    'conclusion': ('Screenshot and the third-party yearly endpoint agree on ordered numbers and zodiac labels (the '
                   'endpoint writes 雞, the project map writes 鷄, same zodiac); the endpoint also supplies the issue '
                   'number and draw time, which the screenshot does not show. Same lineage as the repository history '
                   'file; not official/regulatory certification.'),
    'not_used_for_selection': True,
})
(OBS / '2026359-user-input-audit.csv').write_text(
    'period,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
    '2026358,no (issue from request context and endpoint),no (endpoint gives 2026-12-24 21:32:32),'
    '"23猴,47猴,46雞,20豬,02蛇,44豬 + 11猴",all seven number-zodiac pairs match the project 2026 map,'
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
assert P[T] == CUTOFF and LP[LT] == CUTOFF and len(IDS[T]) == 4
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
rep_from_357 = sorted(IDS[T] & prev_ids)
cand358 = json.loads((OBS / '2026358-candidate.json').read_text(encoding='utf-8'))
s358 = cand358['selection']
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
    'schema_version': '2026358-postdraw-settlement-v1',
    'target_period': CUTOFF, 'record_type': 'append-only settlement of the published 2026358 candidate',
    'source_record_path': 'observations/2026359-source-358.json',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'distinct_identities': sorted(IDS[T]), 'distinct_identity_count': len(IDS[T]),
    'K': 4, 'repeat_extra_balls': 3,
    'previous_2026357_distinct_identities': sorted(prev_ids),
    'actual_repeated_identities_from_357': rep_from_357,
    'actual_repeated_identity_count_from_357': len(rep_from_357),
    'candidate_version_scored': 'observations/2026358-candidate.json',
    'settlement': score(s358),
    'version_boundary': {
        'candidate_version_scored': 'observations/2026358-candidate.json',
        'original_preregistration_for_358': 'none created; the list was exploratory and post hoc',
        'note': 'No 358 candidate, freeze record, audit, report or SHA list is rewritten here.',
    },
    'interpretation': ('Top 馬 missed (0 balls), so all three columns - pair 馬＋龍 and triple 馬＋羊＋狗 both '
                       'contain the shared Top - completed nothing at once; this is the seventh total-zero among '
                       'published lists (43 -> 44). Display 0/5 identities and 0/21 codes against a uniform '
                       'expectation of 3.00; pool 0/6 identities and 0/25 codes against 3.57; the reserve 兔 '
                       'missed as well. All four drawn identities (猴, 鷄, 豬, 蛇) sat OUTSIDE the six-member pool: '
                       '蛇 and 豬 were tie-tier members the page-order cut (D=虎, reserve 兔) excluded, 猴 was T4 '
                       'and 鷄 was T5 at selection time. The result was K=4 - 猴 three times (23, 47 among the '
                       'mains and 11 as the special), 豬 twice (20, 44), plus 鷄 and 蛇 once each - and from 357 '
                       'it repeated 蛇, 豬 = 2 identities while introducing 猴, 鷄. This wipeout triggers the K=4 '
                       'aftermath analysis the user requested and the revision-4 correction recorded in '
                       '2026358-strategy-correction.json.'),
    'source_caveat': ('User screenshot (numbers and zodiac labels only; no issue number or time visible) plus one '
                      'third-party yearly history endpoint of the same lineage as the repository history file; '
                      'neither is official certification.'),
}
dumpj(OBS / '2026358-settlement.json', settlement)

# ------------------------------------------------------------------ 359 state & ranking (revision 4)
state = {}
for z in Z:
    k = klass(z, LT)
    state[z] = {'class': k, 'class_rate': table[k]['rate'], 'tier': TIER[k], 'tier_name': TIER_NAME[TIER[k]],
                'own_4code_base_rate': own(z, LT), 'streak': streak(z, LT), 'gap': gap(z, LT),
                'balls_in_2026358': LCNTS[LT][z], 'code_count_2026': KL[z], 'in_2026358': z in IDS[T]}
# revision 4: K=4 contingency. The previous draw (2026358) produced only 4
# identities; on such states the tier ordering measures no edge at all
# (page-order-tie replay 2.273 vs uniform 2.290, early/late halves flip sign),
# so this period takes PAGE ORDER over everything except the five-code Top
# (kept for structure) and the >=4-absence tier (kept last on full-history
# evidence, t -4.84). Non-K4 periods continue to use revision 3.
assert len(LIDS[LT]) == 4, 'revision-4 K4 branch requires the previous draw to be K=4'
fill_order = [z for z in sorted(Z, key=lambda z: ZN[z]) if z != FIVE[LT]]
t5_last = [z for z in fill_order if TIER[klass(z, LT)] == 4]
fill = [z for z in fill_order if TIER[klass(z, LT)] != 4]
order = [FIVE[LT]] + fill + t5_last
display = order[:5]
reserve = [order[5]]
pool = display + reserve
top, A, B_, C, D = display
# revision-4 layout (unchanged from revision 3): pair = Top+A, triple = Top+B+C
pair = [top, A]
triple = [top, B_, C]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert order[:6] == ['馬', '牛', '虎', '兔', '龍', '蛇'], order
assert (top, A, B_, C, D) == ('馬', '牛', '虎', '兔', '龍')
assert (pair, triple) == (['馬', '牛'], ['馬', '虎', '兔'])
assert display_codes == [1, 3, 4, 5, 6, 13, 15, 16, 17, 18, 25, 27, 28, 29, 30, 37, 39, 40, 41, 42, 49]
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


layout_cur = layout_pack('revision-4 K4 branch: Top 单肖; pair 馬＋牛; triple 馬＋虎＋兔（2026359 实际布局）',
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
    'shared_A_risk': ('revision-4 layout (unchanged from revision 3): pair 馬＋牛 and triple 馬＋虎＋兔 both '
                      'contain the Top 馬, so a 馬 miss empties all three columns (P(zero)=0.4461 vs 0.3076 '
                      'under the revision-2 coverage layout) - kept deliberately, because revision 3 removed the '
                      'shared four-code A and the 358 wipeout came from a Top miss plus a pool miss, not from '
                      'shared-A. Under revision 4 the three column members are Top + the first three page-order '
                      'fill identities; D=龍 is display-only.'),
    'selection_rule': ('Revision-4 K4 contingency (strategy correction recorded in '
                       '2026358-strategy-correction.json), run on the 2409-row history (2402 same-era '
                       'transitions): code map rebuilt per Chinese-New-Year era from the data; five-code sign '
                       '馬 in era 6 (2026048 onward). Because the immediately previous draw (2026358) produced '
                       'only K=4 distinct identities, the K4 branch applies: replay of the revision-3 tier '
                       'ordering on the 143 historical K4 transitions measures 2.273 display hits vs uniform '
                       '2.290 (early half 2.183 vs 2.289, late half 2.361 vs 2.292 - the sign flips), i.e. no '
                       'measurable ordering edge on this state; therefore this period does NOT rank by tier and '
                       'takes page order (zodiac table order) over the 11 non-Top identities, with the '
                       '>=4-absence tier still last (full-history t -4.84, and still the lowest point estimate '
                       'after K4 at 42.0%). The five-code Top is kept for its unconditional structural edge '
                       '(five-code 5/49 vs 4/49; after K4 the five-absent state reads 56.6% and the '
                       'five-present state 49.3%, n small and unstable across halves, so no Top change is '
                       'claimed). Layout stays revision 3 (pair = Top+A, triple = Top+B+C): across 44 lists the '
                       'revision-3 layout completes 51 columns vs 41 for revision 2 while zeroing 17 vs 12 - '
                       'the tradeoff did not move, so it is not flipped again. Non-K4 periods continue with the '
                       'revision-3 tier ordering. No 3-old/2-new convention, no 30/50-draw rate. Exploratory, '
                       'post hoc, not preregistered; walk-forward shows no predictive edge over uniform.'),
    'structure_note': ('Display = 馬 (five-code Top, present in 355-357 then absent in 358, five_absent state) '
                       'plus the first four page-order fill identities 牛, 虎, 兔, 龍. Reserve 蛇 is the fifth '
                       'fill identity (it was the K4 draw\'s only T2-single member, but the K4 branch does not '
                       'rank tiers). The other three K4-drawn identities 猴, 鷄, 豬 and the gap>=4 鼠 sit at '
                       'the end of the page order. Because the K4 set is exactly the set of identities present '
                       'in the previous draw, the K4 branch pushes every present identity behind every absent '
                       'one - display overlap with the previous draw is 0, the pool keeps 蛇 only via the '
                       'reserve, and this is stated explicitly rather than dressed up as a forecast feature.'),
    'slot_note': ('Top 馬 is separate from A-D. A=牛, B=虎, C=兔, D=龍; revision-4 columns: pair = Top+A = '
                  '馬＋牛; triple = Top+B+C = 馬＋虎＋兔. The D slot 龍 is display-only.'),
    'why_this_differs_from_2026358': ('The 358 result was a total wipeout: Top, pair, triple, display 0/5, pool '
                                      '0/6, reserve - and all four drawn identities were outside the pool, two '
                                      'of them tie-tier members that the page-order cut excluded (D=虎, reserve '
                                      '兔) while 猴 was T4 and 鷄 was T5. The K=4 state also coincides with the '
                                      'only state where the tier ordering measures no advantage at all '
                                      '(2.273 vs 2.290 uniform, halves flip). Revision 4 therefore drops tier '
                                      'ranking for this period and takes page order: 牛, 虎, 兔, 龍 enter the '
                                      'display and 蛇 takes the reserve, replacing 龍, 羊, 狗, 虎 from the 358 '
                                      'display while 虎 and 馬 stay.'),
    'changes_vs_2026358': {
        'basis': 'Revision-4 K4 branch: Top + page order over non-Top non->=4-absence identities, T5 last.',
        'kept_in_display': ['馬', '虎'],
        'dropped_from_display': ['龍', '羊', '狗'],
        'added_to_display': ['牛', '兔'],
        'pair_changed_from': s358['pair_zodiacs'], 'pair_changed_to': pair,
        'triple_changed_from': s358['triple_zodiacs'], 'triple_changed_to': triple,
        'reserve_changed_from': s358['reserve_zodiacs'], 'reserve_changed_to': reserve,
        'layout_changed_from': 'pair=Top+A, triple=Top+B+C (revision-3, kept)',
        'layout_changed_to': 'pair=Top+A, triple=Top+B+C (revision-4 K4 branch, unchanged)',
    },
}


candidate = {
    'schema_version': '2026359-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026358-all7-draws.csv', 'base_sha256': sha(BASE_CSV), 'base_rows': 1088,
        'derived_path': 'observations/2026359-all7-draws.csv', 'derived_sha256': sha(DERIVED_CSV),
        'derived_rows': 1089,
        'long_history_base_path': 'observations/macaujc2-history-2020130-2026357.csv',
        'long_history_base_sha256': sha(BASE_HIST), 'long_history_base_rows': 2408,
        'long_history_path': 'observations/macaujc2-history-2020130-2026358.csv',
        'long_history_sha256': sha(DERIVED_HIST), 'long_history_rows': 2409, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2026359-source-358.json',
        'prior_candidate_path': 'observations/2026358-candidate.json',
        'prior_candidate_sha256': sha(OBS / '2026358-candidate.json'),
    },
    'source_status': {
        'latest_draw': ('user screenshot (23猴 47猴 46雞 20豬 02蛇 44豬 + 11猴) cross-checked against one third-party '
                        'yearly history endpoint of the same lineage as the repository history file, which also gives '
                        'issue 2026358 and 2026-12-24 21:32:32'),
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn at publication time',
    },
    'selection': sel,
    'universe_number_map_2026': CODE,
    'layout_uniform': {'current': layout_cur, 'prior_coverage_layout': layout_prior},
    'expected_identity_hits_uniform': e_ids,
    'limitations': [
        'Exploratory list, not a probability claim, not a guarantee, and not a preregistered model.',
        'Class rates are estimated in-sample on the same 2409-row history that produces the ranking; they carry no out-of-sample status.',
        'Revision 4 applies ONLY because the previous draw was K=4: on the 143 historical K4 transitions the revision-3 tier ordering measures 2.273 hits vs uniform 2.290 with the sign flipping between halves, so no ordering edge is claimed for this period; page order is a numbering convention, not a ranking claim.',
        'The five-code top slot is a structural 5/49 vs 4/49 code-count advantage (57.74% vs 55.39% uneven; clustered t +1.76); after a K4 draw the five-present state reads 49.3% (n 67, unstable across halves) and the five-absent state 56.6% (n 76), so no Top change is claimed.',
        'Walk-forward replay over 2402 transitions: revision-2 rule with own-base tie-break 2.4848, revision-3 page-order tie-break 2.4890, uniform null 2.3641. Any ordering rule is worth about +0.12 identity of 5 over uniform; revision 4 claims structure and honesty about the K4 null result, not predictive gain.',
        'The 2026358 result comes from a user screenshot (no issue number or time visible) and one third-party endpoint of the same lineage as the repository history file; neither is official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule.',
    ],
    'tier_table_after_2026358': {z: {'class': state[z]['class'], 'tier': state[z]['tier'],
                                      'tier_name': state[z]['tier_name'],
                                      'own_4code_base_rate': state[z]['own_4code_base_rate']} for z in order},
}
dumpj(OBS / '2026359-candidate.json', candidate)
dumpj(OBS / '2026359-freeze-record.json', {
    'schema_version': '2026359-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'pre-result candidate freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial', 'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': ('User asked, after the 2026358 K=4 wipeout, to keep analysing the failure '
                                      'causes, analyse the historical aftermath of 4-identity draws, CORRECT the '
                                      'selection scheme (revision 4, K4 contingency), and publish the next candidate'),
    'target_draw_status': 'Assumed not yet drawn at publication time; not a trusted timestamp.',
    'candidate_path': 'observations/2026359-candidate.json',
    'input_sha256': sha(DERIVED_CSV), 'selection': sel,
})

dumpj(OBS / '2026358-strategy-correction.json', {
    'schema_version': '2026358-strategy-correction-v1',
    'supersedes': 'revision 3 (observations/2026357-strategy-correction.json)',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF, 'recorded_on': '2026-12-24',
    'trigger': ('User instruction after the 2026358 result (K=4 wipeout: display 0/5, pool 0/6, all four drawn '
                'identities outside the pool): continue analysing the failure causes, analyse what historically '
                'follows 4-identity draws, and correct the zodiac-selection scheme.'),
    'changes': [
        {'change': 'ranking on K=4 states (new conditional branch)',
         'from': 'revision-3 tier ordering (T1 five-code, T2 streak>=2 single, tie tier, T4 gap2-3, T5 gap>=4, page order inside tiers) on every period',
         'to': 'when the immediately previous draw has only K=4 distinct identities: NO tier ranking; fill by page order over the 11 non-Top identities, five-code Top kept for structure, >=4-absence tier still last; non-K4 periods continue with revision 3',
         'evidence': {'k4_events': 143, 'k4_share': 0.0594,
                      'rule_replay_after_k4_display_hits': 2.273, 'uniform_null_after_k4': 2.290,
                      'rule_replay_after_k4_early_half': [2.183, 2.289],
                      'rule_replay_after_k4_late_half': [2.361, 2.292],
                      'rule_replay_all_transitions': [2.489, 2.364],
                      'note': ('The revision-3 ordering has a measurable advantage only on non-K4 transitions; '
                               'after K4 it measures none and the sign flips between halves. Removing a ranking '
                               'that measures nothing on this state is the correction; it does not claim a '
                               'hit-rate gain, and page order is explicitly a numbering convention.')}},
        {'change': 'combination columns (pair/triple)',
         'from': 'revision-3 layout pair = Top+A, triple = Top+B+C',
         'to': 'UNCHANGED (still pair = Top+A, triple = Top+B+C); only the member selection changes with the K4 branch',
         'evidence': {'structural_uniform_7_of_49': {
                          'pair_full': 0.2427, 'triple_full': 0.0959,
                          'expected_complete_columns': 0.8925, 'P_zero_columns': 0.4461},
                      'counterfactual_44_published_lists_completed_columns': {
                          'single_top': {'revision2': 27, 'revision3': 27},
                          'pair': {'revision2': 12, 'revision3': 16},
                          'triple': {'revision2': 2, 'revision3': 8},
                          'total': {'revision2': 41, 'revision3': 51},
                          'zero_column_lists': {'revision2': 12, 'revision3': 17}},
                      'failure_trigger': ('358 was a Top miss (馬 absent): all three revision-3 columns share the '
                                          'Top, so they zeroed together (seventh total-zero list, 43 -> 44). The '
                                          '357 trigger (shared four-code A) is unchanged as a structural fact; the '
                                          'tradeoff (more completions, more total zeros) did not move on one more '
                                          'list, so the layout is not flipped again - flip-flopping on noise would '
                                          'be a worse error.')}},
    ],
    'unchanged': [
        'five tiers and the draw-clustered class evidence; non-K4 periods keep the full revision-3 ordering',
        'Chinese-New-Year code-map eras rebuilt from data; five-code sign 馬 in era 6',
        'display five + one reserve, Top separate from A-D, >=4-absence tier last',
        'page-order tie-break inside tiers (revision 3, kept on non-K4 periods)',
        'exploratory, post hoc, not preregistered; no claim of predictive edge (walk-forward page-order 2.4890 vs uniform 2.3641)',
    ],
    'k4_aftermath_summary': ('After a K=4 draw the next draw averages K 5.497 vs 5.674 overall, repeats the '
                             'four drawn identities at 45.1% vs 48.5% baseline (n.s.), brings 3.69 new faces vs '
                             '2.92 (largely mechanical: 8 absent identities at the 46.2% appear-rate), and K=4 '
                             'itself recurs at 10.5% vs 5.9%. Class shifts after K4 are directional but inside '
                             'noise; the ranking edge is absent. Full tables in '
                             'observations/2026359-analysis-audit.json (k4_aftermath_analysis).'),
})

# ------------------------------------------------------------------ failure audit (multi-period)
# Quantifies where the published lists actually lost, to justify the revision-4 changes.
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
          blk(2026336, 2026346), blk(2026347, 2026355), blk(2026356, 2026356), blk(2026357, 2026357),
          blk(2026358, 2026358)]


def paired(oh, nh):
    d = [a - b for a, b in zip(oh, nh)]
    m = statistics.mean(d)
    se = statistics.stdev(d) / math.sqrt(len(d))
    return {'n': len(d), 'obs_mean': round(statistics.mean(oh), 3), 'null_mean': round(statistics.mean(nh), 3),
            'diff': round(m, 3), 'se': round(se, 3), 't': round(m / se, 2)}


assert sum(b['n'] for b in blocks) == n_tr, (sum(b['n'] for b in blocks), n_tr)
# ------------------------------------------- K=4 aftermath analysis (user request)
# What historically follows a draw with only 4 distinct zodiacs. All figures are
# descriptive of this same history; halves are shown because a single pooled
# number can hide sign instability.
Ks_hist = [len(s) for s in LIDS]
k4_idx = [t for t in range(NL) if Ks_hist[t] == 4]


def _k4_cls_rates(evts):
    acc = {}
    for t in evts:
        if t + 1 >= NL:
            continue
        for z in Z:
            k = klass(z, t)
            v = acc.setdefault(k, [0, 0])
            v[1] += 1
            v[0] += int(z in LIDS[t + 1])
    return {k: {'hits': v[0], 'trials': v[1], 'rate': round(v[0] / v[1], 4)} for k, v in sorted(acc.items())}


def _k4_rule_hits(evts):
    h = n = 0
    null = 0.0
    for t in evts:
        if t + 1 >= NL:
            continue
        disp = sorted(Z, key=lambda z: (TIER[klass(z, t)], ZN[z]))[:5]
        L = LIDS[t + 1]
        h += sum(z in L for z in disp)
        n += 1
        null += 5 * len(L) / 12
    return {'transitions': n, 'rule_display_hits_mean': round(h / n, 4),
            'uniform_null_mean': round(null / n, 4)}


def _k4_next_stats(evts, horizon):
    ks, ovs, news = [], [], []
    for t in evts:
        if t + horizon >= NL:
            continue
        ks.append(len(LIDS[t + horizon]))
        ovs.append(len(LIDS[t] & LIDS[t + horizon]))
        news.append(len(LIDS[t + horizon] - LIDS[t]))
    return {'n': len(ks), 'next_K_mean': round(statistics.mean(ks), 4),
            'overlap_with_K4_set_mean': round(statistics.mean(ovs), 4),
            'new_faces_mean': round(statistics.mean(news), 4)}


def _k4_presence(evts, which):
    hit = n = 0
    for t in evts:
        if t + 1 >= NL:
            continue
        ids = sorted(LIDS[t]) if which == 'drawn' else sorted(set(Z) - LIDS[t])
        for z in ids:
            n += 1
            hit += int(z in LIDS[t + 1])
    return {'hits': hit, 'trials': n, 'rate': round(hit / n, 4)}


_k4_half = k4_idx[:len(k4_idx) // 2]
_k4_late = k4_idx[len(k4_idx) // 2:]
_k4_next_dist = Counter(len(LIDS[t + 1]) for t in k4_idx if t + 1 < NL)
_all_next_dist = Counter(len(LIDS[t + 1]) for t in range(NL - 1))
_k4_L2 = Counter()
for t in k4_idx:
    if t + 1 >= NL:
        continue
    _disp = sorted(Z, key=lambda z: (TIER[klass(z, t)], ZN[z]))[:5]
    _L = LIDS[t + 1]
    _k4_L2[int(_disp[0] in _L) + int(all(z in _L for z in _disp[1:3])) + int(all(z in _L for z in _disp[1:4]))] += 1

k4_analysis = {
    'events': len(k4_idx), 'share_of_history': round(len(k4_idx) / NL, 4),
    'period_sample_first5': [LP[t] for t in k4_idx[:5]], 'period_sample_last5': [LP[t] for t in k4_idx[-5:]],
    'next_draw_h1': _k4_next_stats(k4_idx, 1),
    'next_draw_h2': _k4_next_stats(k4_idx, 2),
    'next_draw_h3': _k4_next_stats(k4_idx, 3),
    'baseline_h1_all_draws': _k4_next_stats(list(range(NL - 1)), 1),
    'next_K_distribution_after_K4': dict(sorted(_k4_next_dist.items())),
    'next_K_distribution_overall': dict(sorted(_all_next_dist.items())),
    'P_next_is_K4_after_K4': round(_k4_next_dist[4] / sum(_k4_next_dist.values()), 4),
    'P_next_is_K4_overall': round(_all_next_dist[4] / sum(_all_next_dist.values()), 4),
    'presence_after_K4': {'drawn_identities_next': _k4_presence(k4_idx, 'drawn'),
                          'absent_identities_next': _k4_presence(k4_idx, 'absent'),
                          'baseline_drawn_next': _k4_presence(list(range(NL - 1)), 'drawn'),
                          'baseline_absent_next': _k4_presence(list(range(NL - 1)), 'absent')},
    'class_rates_after_K4': _k4_cls_rates(k4_idx),
    'class_rates_after_K4_early_half': _k4_cls_rates(_k4_half),
    'class_rates_after_K4_late_half': _k4_cls_rates(_k4_late),
    'rule_replay_after_K4': _k4_rule_hits(k4_idx),
    'rule_replay_after_K4_early_half': _k4_rule_hits(_k4_half),
    'rule_replay_after_K4_late_half': _k4_rule_hits(_k4_late),
    'rule_replay_all_same_era': _k4_rule_hits(SAME),
    'L2_completed_columns_after_K4': dict(sorted(_k4_L2.items())),
    'mechanical_notes': (
        'Overlap and new-face counts after K4 are largely mechanical: a K4 draw offers only 4 identities to '
        'repeat (expected overlap about 4 x 0.485 = 1.94 vs observed 1.80) and 8 absent identities to fill from '
        '(8 x 0.462 = 3.69 exactly the observed new-face mean). The identity-level rates are the honest test: '
        'drawn 45.1% vs baseline 48.5% (difference inside noise), absent 46.2% vs 46.2% (identical).'),
    'interpretation': (
        'After a K=4 draw: (1) concentration partly persists - next K averages 5.497 vs 5.674 and K=4 itself '
        'recurs at 10.5% vs 5.9%; (2) the four drawn identities do not cool measurably (45.1% vs 48.5%, and the '
        'overlap drop is almost entirely mechanical); (3) class-level shifts are directional but unstable - '
        'gap2-3 firms (46.2%/50.8% halves vs 45.1% baseline) while tie-present, streak2-single and five-present '
        'soften, yet each gap is inside noise at n=143; (4) decisively, the revision-3 tier ordering has NO edge '
        'on these transitions: 2.273 vs uniform 2.290, with early half 2.183 vs 2.289 and late half 2.361 vs '
        '2.292 - the sign flips. The published lists therefore stop ranking on K4 states (revision 4) and take '
        'page order; this is a removal of a falsified pretence, not a new edge claim.'),
}

_audit_conclusion = (
    f'Published lists lose where the structure says they should: the five-code sign slot hit '
    f'{tier_counts.get("five_code", [0, 1])[0]}/{tier_counts.get("five_code", [0, 1])[1]} and T2 single-ball slots '
    f'{tier_counts.get("streak2p_single", [0, 1])[0]}/{tier_counts.get("streak2p_single", [0, 1])[1]}, but '
    f'tie-present slots only {tier_counts.get("tie_present", [0, 1])[0]}/{tier_counts.get("tie_present", [0, 1])[1]}, '
    f'gap1 slots {tier_counts.get("gap1", [0, 1])[0]}/{tier_counts.get("gap1", [0, 1])[1]}, absent>=4 slots '
    f'{tier_counts.get("gap4p", [0, 1])[0]}/{tier_counts.get("gap4p", [0, 1])[1]}, gap2-3 slots '
    f'{tier_counts.get("gap2_3", [0, 1])[0]}/{tier_counts.get("gap2_3", [0, 1])[1]}, and the revision-2 D-slot '
    f'pick missed {sum(1 for r in d_records if not r["D_in_next"])}/{len(d_records)} (355/356/357 all missed; '
    f'358 D=虎 missed too). 358 was a total wipeout - all four drawn identities outside the pool - so the 44-list '
    f'counterfactual now shows revision 3 completing 51 columns vs 41 for revision 2 while zeroing 17 vs 12: the '
    f'tradeoff held. Revision 4 does not reverse layout; it only stops ranking on K4 states, where the ordering '
    f'measures no edge (2.273 vs 2.290 uniform, halves flip).')

audit = {
    'schema_version': '2026359-analysis-audit-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'is_original_preregistration': False,
    'conditioning_note': 'All rates are conditional descriptions of the same history that produced the selection; they are not out-of-sample evidence.',
    'datasets': {
        'short_2026': {'path': 'observations/2026358-all7-draws.csv', 'rows': N, 'sha256': sha(DERIVED_CSV)},
        'long_history': {'path': 'observations/macaujc2-history-2020130-2026358.csv', 'rows': NL,
                         'sha256': sha(DERIVED_HIST), 'same_era_transitions': len(SAME)},
    },
    'era_map_from_data': [{'era': k, 'first_period': LP[e['rows'][0]], 'last_period': LP[e['rows'][-1]],
                           'rows': len(e['rows']), 'five_code_zodiac': e['five_code_zodiac'],
                           'code_map': CODE_BY_ERA[k]} for k, e in enumerate(eras)],
    'class_table_era_corrected': {c: {k: (round(v, 4) if isinstance(v, float) else v)
                                       for k, v in table[c].items()} for c in CLS},
    'five_code_pooled': {k: (round(v, 4) if isinstance(v, float) else v) for k, v in five_pooled.items()},
    'own_4code_base_rate': {z: {'rate': round(own_all(z)['rate'], 4), 'rows': own_all(z)['rows']} for z in Z},
    'state_after_2026358': {z: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in state[z].items()}
                            for z in Z},
    'ranking_at_2026359': [{'rank': i + 1, 'zodiac': z, 'tier': state[z]['tier'],
                            'tier_name': state[z]['tier_name'], 'class': state[z]['class'],
                            'class_rate': round(state[z]['class_rate'], 4),
                            'own_4code_base_rate': round(state[z]['own_4code_base_rate'], 4),
                            'code_count_2026': KL[z]} for i, z in enumerate(order)],
    'walk_forward': {'transitions': len(SAME), 'rule_mean_ownbase_tiebreak': round(_walk['rule_mean'], 4),
                     'rule_last300': round(_walk['rule_last300'], 4),
                     'rule_mean_page_tiebreak': round(_walk['rule_page_tiebreak_mean'], 4),
                     'uniform_null_mean': round(_walk['uniform_null_mean'], 4),
                     'note': ('Rebuilt forward from the 2409-row history. Own-base tie-break (revision 2, retired) 2.4848 vs '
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
    'expected_identities_hit_2026358': {
        'display_uniform_7_of_49_by_code_count': round(e_ids['display'], 4),
        'pool_uniform_7_of_49_by_code_count': round(e_ids['pool'], 4),
        'display_uniform_K_over_12_at_K7': round(5 * 7 / 12, 4),
        'pool_uniform_K_over_12_at_K7': round(6 * 7 / 12, 4),
        'note': 'Uniform expectation uses the exact code counts (5 for 馬, 4 for the rest) with 7 of 49 drawn; the K/12 rows are the coarse approximation for a K=7 draw.',
    },
    'k4_aftermath_analysis': k4_analysis,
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
        'conclusion': _audit_conclusion,
    },
    'limitations': [
        'In-sample rates; the walk-forward replay is the only partially honest check and shows no edge over a random order.',
        'Any ordering rule is worth about +0.1 identity of 5 over the uniform baseline, far below the sampling noise of a few periods.',
        'The tie tier T3 is not ordered by evidence; revision 3 takes its slots by page order (a numbering convention) and removes the tie tier from the combination columns. The three revision-2 own-base tie-break display picks (355 鼠, 356 猴, 357 兔) all missed.',
    ],
}
dumpj(OBS / '2026359-analysis-audit.json', audit)
print('reanalysis ok; eras', len(eras), 'transitions', len(SAME))
print('358 result ZN', zods_in, 'K', settlement['K'])
print('358 settlement', json.dumps({k: settlement['settlement'][k] for k in
      ['top_hit', 'display_identity_hit_count', 'pair_identity_hit_count', 'triple_identity_hit_count',
       'display_number_hit_count', 'pool_identity_hit_count', 'pool_number_hit_count',
       'reserve_identity_hits', 'missed_identities']}, ensure_ascii=False))
print('358 tier slots', {k: (v[0], v[1]) for k, v in sorted(tier_counts.items())})
print('358 display slots', {k: (v[0], v[1]) for k, v in sorted(disp_slot_tiers.items())})
print('358 D-slot misses', [r['period'] for r in d_records if not r['D_in_next']])
print('finer splits', sub_table)
print('layout counterfactual', layout_counter)
print('359 order', order)
print('359 display', display, 'reserve', reserve, 'pair', pair, 'triple', triple, 'U', [ZN[z] for z in pool])
print('359 display codes', display_codes)
print('359 pool codes', pool_codes)
