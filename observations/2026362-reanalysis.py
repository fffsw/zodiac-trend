#!/usr/bin/env python3
"""Append the user-supplied 2026361 result (K=4), settle the published
2026361 candidate (revision-6 first period: Top miss, pair 0/2, triple 2/3,
display 2/5, reserve hit), audit many dimensions on the long history (own
finer state classes plus market methods: omission/gap, ball counts, streaks,
frequency windows 10/20/30, pet/wild and five-element categories, clash pairs,
previous-draw odd/big/wave structure, and the folk zodiac partitions
天肖/地肖， 阴阳肖， 单笔/双笔， 红蓝绿肖， 吉美/凶丑， 黑中白边， 男女肖，
季节组， 三合/六合 with market-source definitions), CORRECT the selection
scheme to revision 7 (the revision-6 unified tier ordering retained; the
five-absent subklass is split by absence gap - fiveabs_gap1/gap2/gap3p - and a
five-code sign absent >=3 draws is placed in tier 2 at its conditional rate
instead of the pooled five_absent rate; additional finer splits tested this
cycle - multi-ball demotion, streak-3-first inside tier 1, gap1 previous-run,
five-present ball split - measure small-sample or flat and stay rejected),
and build the 2026362 candidate. The previous draw is K=4: after K=4 every
ordering still measures the uniform null, so revision 7 claims no edge there.

Nothing from an earlier release is rewritten.

Data口径： 2026361 is appended to the 1091-row all-7-draws file (-> 1092 rows)
and to the 2411-row long history (-> 2412 rows).  Transition rates are
estimated on the long history (2412 rows, 2405 same-era transitions).
"""
import csv, io, json, math, statistics, hashlib, itertools, re, shutil
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE_CSV = OBS / '2026361-all7-draws.csv'
DERIVED_CSV = OBS / '2026362-all7-draws.csv'
BASE_HIST = OBS / 'macaujc2-history-2020130-2026360.csv'
DERIVED_HIST = OBS / 'macaujc2-history-2020130-2026361.csv'
TARGET, CUTOFF = 2026362, 2026361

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


# ------------------------------------------------------------------ 361 result rows
nums = [5, 31, 24, 6, 17, 12, 30]
zods_in = ['虎', '鼠', '羊', '牛', '虎', '羊', '牛']
assert len(nums) == 7 and all(1 <= n <= 49 for n in nums)
assert zods_in == [N2Z26[n] for n in nums], 'number-zodiac pairs disagree with the 2026 map'
assert len(set(nums)) == 7 and len(set(zods_in)) == 4, '361 is K=4: identities 虎/鼠/羊/牛 with 虎 and 羊 doubled in the six main balls and 牛 in main+special'

shot = OBS / 'archive' / '2026362-sources' / '2026361-result-user-screenshot.png'
shot.parent.mkdir(parents=True, exist_ok=True)
assert shot.exists(), 'archive the user screenshot first'

raw = list(csv.DictReader(BASE_CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(raw) == 1091 and raw[-1]['period'] == '2026360'
fn = list(raw[0].keys())
row = {'period': '2026361', 'date': '2026-12-27',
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
assert len(list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines()))) == 1092

hraw = list(csv.DictReader(BASE_HIST.read_text(encoding='utf-8-sig').splitlines()))
assert len(hraw) == 2411 and hraw[-1]['period'] == '2026360'
hfn = list(hraw[0].keys())
hrow = {'period': '2026361', 'draw_time': '2026-12-27 21:32:32',
        **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
        **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
        'distinct_zodiacs': '4', 'repeat_extra_balls': '3'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=hfn, lineterminator='\n')
w.writeheader()
for r in hraw + [hrow]:
    w.writerow({k: r.get(k, '') for k in hfn})
DERIVED_HIST.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))) == 2412

dumpj(OBS / '2026362-source-361.json', {
    'schema_version': '2026362-user-source-record-v1',
    'record_type': 'user_provided_draw_screenshot_transcription',
    'period': CUTOFF, 'date': '2026-12-27',
    'draw_datetime_from_third_party_endpoint': '2026-12-27 21:32:32',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'six_main_numbers': nums[:6], 'special_number': nums[6],
    'distinct_zodiacs': sorted(set(zods_in)), 'distinct_identity_count': 4,
    'repeat_note': 'Seven balls carry only four identities (虎，鼠，羊，牛； 虎 and 羊 each twice in the six main balls, 牛 in main+special), so K=4 and repeat_extra_balls=3. The special is 30牛. 361 follows two consecutive K=7 draws (359, 360).',
    'screenshot_path': 'observations/archive/2026362-sources/2026361-result-user-screenshot.png',
    'screenshot_sha256': sha(shot),
    'independent_verification': ('not an official or regulatory certification. The third-party yearly history '
                                 'endpoint (history.macaumarksix.com/history/macaujc2/y/2026) lists issue 2026361 with '
                                 'openTime 2026-12-27 21:32:32 and openCode 05,31,24,06,17,12,30; see '
                                 '2026362-source-crosscheck.json. Same third-party lineage as the repository history '
                                 'file, so this is agreement inside one lineage, not two independent confirmations.'),
    'notes': ('User screenshot shows issue 2026361 and seven number/zodiac pairs 05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛; '
              'the image has no visible draw time; the time is taken from the endpoint. All seven number-zodiac pairs match the project 2026 map.'),
})
dumpj(OBS / '2026362-source-crosscheck.json', {
    'schema_version': '2026362-source-crosscheck-v1', 'period': CUTOFF, 'checked_on_utc': '2026-12-27',
    'screenshot_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': ['虎', '鼠', '羊', '牛', '虎', '羊', '牛']},
    'endpoints': [{'name': 'history.macaumarksix.com macaujc2 yearly history (2026)',
                   'url': 'https://history.macaumarksix.com/history/macaujc2/y/2026',
                   'observed_issue': 2026361, 'observed_datetime': '2026-12-27 21:32:32',
                   'observed_open_code': '05,31,24,06,17,12,30', 'observed_zodiacs': '虎,鼠,羊,牛,虎,羊,牛',
                   'matches_screenshot': True}],
    'conclusion': ('Screenshot and the third-party yearly endpoint agree on ordered numbers and zodiac labels; the '
                   'endpoint also supplies the draw time, which the screenshot does not show. Same lineage as the '
                   'repository history file; not official/regulatory certification.'),
    'not_used_for_selection': True,
})
(OBS / '2026362-user-input-audit.csv').write_text(
    'period,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
    '2026361,yes (2026361 printed on the image),no (endpoint gives 2026-12-27 21:32:32),'
    '"05虎,31鼠,24羊,06牛,17虎,12羊 + 30牛",all seven number-zodiac pairs match the project 2026 map,'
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


P, B, IDS, CNTS = load(DERIVED_CSV)        # 2026 slice, 1091 rows
LP, LB, LIDS, LCNTS = load(DERIVED_HIST)   # long history, 2411 rows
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


# ------------------------------------------------------------------ 361 settlement
prev_ids = IDS[T - 1]
rep_from_prev = sorted(IDS[T] & prev_ids)
cand361 = json.loads((OBS / '2026361-candidate.json').read_text(encoding='utf-8'))
sprev = cand361['selection']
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
    'schema_version': '2026361-postdraw-settlement-v1',
    'target_period': CUTOFF, 'record_type': 'append-only settlement of the published 2026361 candidate',
    'source_record_path': 'observations/2026362-source-361.json',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'distinct_identities': sorted(IDS[T]), 'distinct_identity_count': len(IDS[T]),
    'K': 4, 'repeat_extra_balls': 3,
    'previous_2026360_distinct_identities': sorted(prev_ids),
    'actual_repeated_identities_from_360': rep_from_prev,
    'actual_repeated_identity_count_from_360': len(rep_from_prev),
    'candidate_version_scored': 'observations/2026361-candidate.json',
    'settlement': score(sprev),
    'version_boundary': {
        'candidate_version_scored': 'observations/2026361-candidate.json',
        'original_preregistration_for_361': 'none created; the list was exploratory and post hoc',
        'note': 'No 361 candidate, freeze record, audit, report or SHA list is rewritten here.',
    },
    'interpretation': ('Top 馬 missed (special 30牛）, so NO column completed: pair 馬＋猴 0/2, triple 馬＋鼠＋牛 '
                       '2/3 （鼠，牛）. Display 2/5 identities （鼠，牛） and 3/21 codes against a uniform expectation of '
                       '3.00 codes and 2.4408 identities; pool 3/6 identities and 5/25 codes against 3.57; reserve '
                       '羊 HIT （羊 opened twice in the main six). Three of the four drawn identities were repeats '
                       'from 360 （鼠，牛，虎） and the only new face was 羊； the single identity drawn entirely '
                       'outside the pool was 虎 (twice in the main six). The result is K=4 (four identities over '
                       'seven balls) after two consecutive K=7 draws - at K=4 the uniform display expectation '
                       'falls to about 1.67 identities, so the 2/5 identity count is above the K-conditioned '
                       'null while every combination column still failed on the missing Top. D=蛇 missed again '
                       '(D slot: 23 misses in 41 lists; the 360 hit remains the lone break in the 354-361 run).'),
    'source_caveat': ('User screenshot (issue printed; numbers and zodiac labels; no draw time visible) plus one '
                      'third-party yearly history endpoint of the same lineage as the repository history file; '
                      'neither is official certification.'),
}
dumpj(OBS / '2026361-settlement.json', settlement)

# ------------------------------------------------------------------ 362 state & ranking (revision 7)
# Revision 7 = revision-6 unified tier ordering retained on every previous-K
# state (revision-4 K=4 pagefill branch stays retired), with ONE refinement:
# the five_absent subklass is split by absence gap into fiveabs_gap1 /
# fiveabs_gap2 / fiveabs_gap3p, and a five-code sign absent >=3 draws is placed
# in tier 2 at its conditional rate (.4513) instead of the pooled five_absent
# rate (.5593) - the same conditional-rate fidelity pattern as the revision-6
# retgap split, applied to the one subklass whose pooled rate hides a steep
# measured gradient (gap1 .6017 > gap2 .5584 > gap3p .4513, both halves in the
# same direction). Additional finer splits tested this cycle (multi-ball
# demotion, streak-3-first inside tier 1, gap1 previous-run/previous-balls,
# s1ret ball splits, five-present ball split) measure small-sample or flat and
# are disclosed in the audit, NOT adopted. Replay is within noise of revision 6
# (disclosed, no edge claimed); after K=4 - the state at this cutoff - every
# ordering still measures the uniform null.
def subklass(z, t):
    if z == FIVE[t]:
        return 'five_present' if z in LIDS[t] else 'five_absent'
    if z in LIDS[t]:
        if streak(z, t) >= 2:
            return 'streak2p_single' if LCNTS[t][z] == 1 else 'streak2p_multi'
        return 'streak1_return'
    g = gap(z, t)
    return 'gap1' if g == 1 else ('gap2_3' if g <= 3 else 'gap4p')


def freq(z, t, w):
    return sum(1 for u in range(max(0, t - w + 1), t + 1) if z in LIDS[u])


def absence_len(z, t):
    if z in LIDS[t]:
        if streak(z, t) == 1 and t - 1 >= 0 and ERA[t - 1] == ERA[t]:
            return gap(z, t - 1)
        return 0
    return gap(z, t)


_subacc = {}
for _t in SAME:
    for _z in Z:
        _v = _subacc.setdefault(subklass(_z, _t), [0, 0])
        _v[1] += 1
        _v[0] += int(_z in LIDS[_t + 1])
sub_rates = {k: v[0] / v[1] for k, v in _subacc.items()}


def retgap(z, t):
    if z in LIDS[t] and streak(z, t) == 1 and t - 1 >= 0 and ERA[t - 1] == ERA[t]:
        return gap(z, t - 1)
    return None


def subklass2(z, t):
    sk = subklass(z, t)
    if sk == 'streak1_return':
        r = retgap(z, t)
        return 's1ret1' if (r is not None and r <= 1) else 's1ret2p'
    return sk


_sub2acc = {}
for _t in SAME:
    for _z in Z:
        _v = _sub2acc.setdefault(subklass2(_z, _t), [0, 0])
        _v[1] += 1
        _v[0] += int(_z in LIDS[_t + 1])
sub2_rates = {k: v[0] / v[1] for k, v in _sub2acc.items()}


def subklass3(z, t):
    sk = subklass2(z, t)
    if sk == 'five_absent':
        g = gap(z, t)
        return 'fiveabs_gap1' if g == 1 else ('fiveabs_gap2' if g == 2 else 'fiveabs_gap3p')
    return sk


_sub3acc = {}
for _t in SAME:
    for _z in Z:
        _v = _sub3acc.setdefault(subklass3(_z, _t), [0, 0])
        _v[1] += 1
        _v[0] += int(_z in LIDS[_t + 1])
sub3_rates = {k: v[0] / v[1] for k, v in _sub3acc.items()}


def tier_eff(z, t):
    if subklass(z, t) == 'five_absent' and gap(z, t) >= 3:
        return 2
    return TIER[klass(z, t)]


def rev5_order(t):
    return sorted(Z, key=lambda z: (TIER[klass(z, t)], -sub_rates[subklass(z, t)],
                                    -min(streak(z, t), 3), LCNTS[t][z], absence_len(z, t), ZN[z]))


def rev6_order(t):
    return sorted(Z, key=lambda z: (TIER[klass(z, t)], -sub2_rates[subklass2(z, t)],
                                    -min(streak(z, t), 3), LCNTS[t][z], absence_len(z, t), ZN[z]))


def rev7_order(t):
    return sorted(Z, key=lambda z: (tier_eff(z, t), -sub3_rates[subklass3(z, t)],
                                    -min(streak(z, t), 3), LCNTS[t][z], absence_len(z, t), ZN[z]))


def rev3page_order(t):
    return sorted(Z, key=lambda z: (TIER[klass(z, t)], ZN[z]))


def pagefill_order(t):
    _top = FIVE[t]
    _fo = [z for z in Z if z != _top]
    return [_top] + [z for z in _fo if TIER[klass(z, t)] != 4] + [z for z in _fo if TIER[klass(z, t)] == 4]


def _replay(rulefn, evts, k=5):
    hs = [sum(1 for z in rulefn(t)[:k] if z in LIDS[t + 1]) for t in evts]
    null = [5 * len(LIDS[t + 1]) / 12 for t in evts]
    return {'n': len(evts), 'mean': round(statistics.mean(hs), 4), 'null': round(statistics.mean(null), 4),
            'diff': round(statistics.mean(hs) - statistics.mean(null), 4)}


K4ev = [t for t in SAME if len(LIDS[t]) == 4]
K7ev = [t for t in SAME if len(LIDS[t]) == 7]
REPLAYS = {}
for _nm, _ev in (('all', SAME), ('after_K4', K4ev), ('after_K7', K7ev)):
    REPLAYS[_nm] = {'rev7': _replay(rev7_order, _ev), 'rev6': _replay(rev6_order, _ev), 'rev5': _replay(rev5_order, _ev), 'rev3page': _replay(rev3page_order, _ev),
                    'pagefill': _replay(pagefill_order, _ev), 'ownbase': _replay(rule, _ev)}
REPLAYS['after_K7_halves'] = {'rev7_early': _replay(rev7_order, K7ev[:len(K7ev) // 2]),
                              'rev7_late': _replay(rev7_order, K7ev[len(K7ev) // 2:]),
                              'rev6_early': _replay(rev6_order, K7ev[:len(K7ev) // 2]),
                              'rev6_late': _replay(rev6_order, K7ev[len(K7ev) // 2:]),
                              'rev5_early': _replay(rev5_order, K7ev[:len(K7ev) // 2]),
                              'rev5_late': _replay(rev5_order, K7ev[len(K7ev) // 2:]),
                              'rev3page_early': _replay(rev3page_order, K7ev[:len(K7ev) // 2]),
                              'rev3page_late': _replay(rev3page_order, K7ev[len(K7ev) // 2:])}
REPLAYS['after_K4_halves'] = {'rev7_early': _replay(rev7_order, K4ev[:len(K4ev) // 2]),
                              'rev7_late': _replay(rev7_order, K4ev[len(K4ev) // 2:]),
                              'rev6_early': _replay(rev6_order, K4ev[:len(K4ev) // 2]),
                              'rev6_late': _replay(rev6_order, K4ev[len(K4ev) // 2:]),
                              'rev5_early': _replay(rev5_order, K4ev[:len(K4ev) // 2]),
                              'rev5_late': _replay(rev5_order, K4ev[len(K4ev) // 2:]),
                              'rev3page_early': _replay(rev3page_order, K4ev[:len(K4ev) // 2]),
                              'rev3page_late': _replay(rev3page_order, K4ev[len(K4ev) // 2:]),
                              'pagefill_early': _replay(pagefill_order, K4ev[:len(K4ev) // 2]),
                              'pagefill_late': _replay(pagefill_order, K4ev[len(K4ev) // 2:])}


def bucket_nonfive(keyfun):
    acc = {}
    for t in SAME:
        for z in Z:
            if z == FIVE[t]:
                continue
            b = keyfun(z, t)
            if b is None:
                continue
            v = acc.setdefault(str(b), [0, 0])
            v[1] += 1
            v[0] += int(z in LIDS[t + 1])
    return {k: {'hits': v[0], 'trials': v[1], 'rate': round(v[0] / v[1], 4)} for k, v in sorted(acc.items())}


balls_tbl = bucket_nonfive(lambda z, t: ('balls%d' % LCNTS[t][z]) if z in LIDS[t] else None)
gap_tbl = bucket_nonfive(lambda z, t: min(gap(z, t), 8) if z not in LIDS[t] else 'present')
retgap_tbl = bucket_nonfive(lambda z, t: ('retgap%d' % min(gap(z, t - 1), 4)) if (z in LIDS[t] and streak(z, t) == 1 and t - 1 >= 0 and ERA[t - 1] == ERA[t]) else None)
_s3 = {}
for _t in SAME:
    for _z in Z:
        if _z != FIVE[_t] and subklass(_z, _t) == 'streak2p_single':
            _b = 'streak2' if streak(_z, _t) == 2 else 'streak3p'
            _v = _s3.setdefault(_b, [0, 0]); _v[1] += 1; _v[0] += int(_z in LIDS[_t + 1])
streak_in_s2s = {k: round(v[0] / v[1], 4) for k, v in sorted(_s3.items())}

# revision-6 first-period implementation check: rev6_order at the 360 cutoff
# must reproduce the published 2026361 display exactly (2 hits on the 361 draw).
_t360 = LP.index(2026360)
_cf_disp = rev6_order(_t360)[:5]
_cf_hits = sum(1 for z in _cf_disp if z in IDS[T])
assert _cf_disp == ['馬', '猴', '鼠', '牛', '蛇'] and _cf_hits == 2, (_cf_disp, _cf_hits)

state = {}
for z in Z:
    k = klass(z, LT)
    state[z] = {'class': k, 'subklass': subklass(z, LT), 'subklass2': subklass2(z, LT), 'subklass3': subklass3(z, LT),
                'class_rate': table[k]['rate'],
                'tier': tier_eff(z, LT), 'tier_name': TIER_NAME[tier_eff(z, LT)],
                'own_4code_base_rate': own(z, LT), 'streak': streak(z, LT), 'gap': gap(z, LT),
                'absence_len': absence_len(z, LT), 'retgap': retgap(z, LT),
                'freq10': freq(z, LT, 10), 'freq20': freq(z, LT, 20), 'freq30': freq(z, LT, 30),
                'balls_in_2026361': LCNTS[LT][z], 'code_count_2026': KL[z], 'in_2026361': z in IDS[T]}
assert len(LIDS[LT]) == 4, 'previous draw is K=4; revision 7 applies the unified ordering (no K branch; after K4 every ordering measures the null - disclosed)'
order = rev7_order(LT)
display = order[:5]
reserve = [order[5]]
pool = display + reserve
top, A, B_, C, D = display
# revision-7 layout (unchanged from revisions 3-6): pair = Top+A, triple = Top+B+C
pair = [top, A]
triple = [top, B_, C]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert order[:6] == ['馬', '鼠', '牛', '虎', '羊', '龍'], order
assert (top, A, B_, C, D) == ('馬', '鼠', '牛', '虎', '羊')
assert (pair, triple) == (['馬', '鼠'], ['馬', '牛', '虎'])
assert display_codes == [1, 5, 6, 7, 12, 13, 17, 18, 19, 24, 25, 29, 30, 31, 36, 37, 41, 42, 43, 48, 49]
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


layout_cur = layout_pack('revision-7 fiveabs-gap sub-order: Top 单肖; pair 馬＋鼠; triple 馬＋牛＋虎（2026362 实际布局）',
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
    'shared_A_risk': ('revision-7 layout (unchanged from revisions 3-6): pair 馬＋鼠 and triple 馬＋牛＋虎 both '
                      'contain the Top 馬, so a 馬 miss empties all three columns (layout P(zero) in the layout '
                      'baselines) - kept deliberately: across 47 published lists the revision-3 layout completes '
                      'more columns than revision 2 while zeroing more lists, and that tradeoff did not change '
                      'kind on the 361 list (which completed no column under either layout - Top missed). '
                      'A=鼠 is the streak-3 single-ball identity (present 359-361, one ball in 361), first inside '
                      'the streak>=2-single tier. D=羊 is the tier-2 s1ret1 return (absent 360 only, two balls in '
                      '361), ahead of the gap1 group under the revision-6 split.'),
    'selection_rule': (f'Revision 7 (multi-dimension checked; correction in 2026361-strategy-correction.json), '
                       f'run on the 2412-row history (2405 same-era transitions): code map rebuilt per '
                       f'Chinese-New-Year era from the data; five-code sign 馬 in era 6 (2026048 onward). '
                       f'UNIFIED tier ordering on every previous-K state - the revision-4 K=4 page-order '
                       f'branch stays RETIRED: on the 144 historical K4 transitions every ordering measures '
                       f'the uniform null within noise with sign-flipping halves (revision-7 after-K4 '
                       f'{REPLAYS["after_K4"]["rev7"]["mean"]:.4f} vs uniform {REPLAYS["after_K4"]["rev7"]["null"]:.4f}), '
                       f'and this cutoff is itself a K=4 state (361 drew four identities), so NO edge is claimed '
                       f'for this list. Within tiers, order by (1) subklass3 rate desc - five_absent is now split '
                       f'by absence gap: fiveabs_gap1 {sub3_rates["fiveabs_gap1"]:.4f} (gap=1) > fiveabs_gap2 '
                       f'{sub3_rates["fiveabs_gap2"]:.4f} (gap=2) > fiveabs_gap3p {sub3_rates["fiveabs_gap3p"]:.4f} '
                       f'(gap>=3, placed in tier 2 at that conditional rate), with five_present '
                       f'{sub3_rates["five_present"]:.4f}, streak2p_single {sub3_rates["streak2p_single"]:.4f} > '
                       f'streak2p_multi {sub3_rates["streak2p_multi"]:.4f} > s1ret1 {sub3_rates["s1ret1"]:.4f} > '
                       f'gap1 {sub3_rates["gap1"]:.4f} > s1ret2p {sub3_rates["s1ret2p"]:.4f} > gap2_3 '
                       f'{sub3_rates["gap2_3"]:.4f} > gap4p {sub3_rates["gap4p"]:.4f} (full-history in-sample '
                       f'rates); (2) streak length desc capped at 3 (within streak2p_single streak3+ '
                       f'{streak_in_s2s.get("streak3p")} vs streak2 {streak_in_s2s.get("streak2")}), (3) balls in '
                       f'previous draw asc (one-ball {balls_tbl["balls1"]["rate"]:.4f} > two-ball '
                       f'{balls_tbl["balls2"]["rate"]:.4f}), (4) absence length asc (gap-continuous rate falls '
                       f'from {gap_tbl["1"]["rate"]:.4f} at gap1 to {gap_tbl["8"]["rate"]:.4f} at gap>=8), '
                       f'(5) page order. Top is the five-code 馬                                               (5/49 vs 4/49 code '
                       f'structure; at this cutoff 馬 is fiveabs_gap1, the highest conditional subrate). '
                       f'Replay honesty: revision-7 measures {REPLAYS["all"]["rev7"]["mean"]:.4f} vs revision-6 '
                       f'{REPLAYS["all"]["rev6"]["mean"]:.4f} vs revision-5 {REPLAYS["all"]["rev5"]["mean"]:.4f} vs '
                       f'uniform {REPLAYS["all"]["rev7"]["null"]:.4f} over {len(SAME)} transitions - the five-gap '
                       f'split is a conditional-rate fidelity refinement, replay-neutral within noise '
                       f'(all-transition difference {REPLAYS["all"]["rev7"]["mean"]-REPLAYS["all"]["rev6"]["mean"]:+.4f}; '
                       f'after K7 {REPLAYS["after_K7"]["rev7"]["mean"]:.4f} vs revision-6 '
                       f'{REPLAYS["after_K7"]["rev6"]["mean"]:.4f}; after K4 both on the null), NOT a measured '
                       f'predictive edge. Market dimensions audited and NOT used for ordering (full tables in '
                       f'audit multi_dim_market_audit), all retested on the updated 2405 transitions this cycle: '
                       f'freq10/freq20/freq30 flat within class; pet-vs-wild flat; five-element inside noise; '
                       f'clash pairs at the all-pairs rate; previous-draw number structure near zero; folk '
                       f'partitions （天肖/地肖， 阴阳肖， 单笔/双笔， 红蓝绿肖， 吉美/凶丑， 黑中白边， 男女肖， '
                       f'季节组， 三合， 六合） still inside multiple-comparison noise. Layout stays pair=Top+A, '
                       f'triple=Top+B+C (47-list counterfactual in the audit). Exploratory, post hoc, not '
                       f'preregistered; walk-forward shows no predictive edge over uniform.'),
    'structure_note': ('Display = 馬 (five-code Top; five_absent gap1 at this cutoff - conditional fiveabs_gap1 '
                       'rate tops the table, so Top placement is unchanged by revision 7) plus 鼠 (streak 3, one '
                       'ball in 361 - first inside the streak>=2-single tier), 牛 and 虎 (streak>=2 multi-ball, '
                       'tier-2 subrate .4710; 牛 streak3 ahead of 虎 streak2), and 羊 (streak-1 return after one '
                       'absent draw, s1ret1 conditional rate above the gap1 group; 羊 opened twice in 361). '
                       'Reserve 龍 (gap1: present 360, absent 361; first of the gap1 group by page order '
                       '龍<蛇<猴）. Note the display overlaps the previous draw (361) in FOUR identities '
                       '(鼠，牛，虎，羊） - stated explicitly, not dressed up as a forecast feature: after-K4 '
                       'presence rates are drawn 45.31% vs absent 46.18% (absent nominally higher; the drawn set '
                       'at K=4 is mechanically only four identities), so this is at best a coin flip against '
                       'rotation. Category mix of the display (disclosed not optimized): 家禽 馬/牛/羊， '
                       '野兽 鼠/虎； 天肖 牛/虎/馬， 地肖 鼠/羊； reserve 龍 is 天肖/野兽.'),
    'slot_note': ('Top 馬 is separate from A-D. A=鼠, B=牛, C=虎, D=羊; revision-7 columns: pair = Top+A = '
                  '馬＋鼠; triple = Top+B+C = 馬＋牛＋虎. The D slot 羊 is display-only.'),
    'why_this_differs_from_2026361': ('361 was revision 6 on its first period: Top 馬 missed (special 30牛）, pair '
                                     '0/2, triple 2/3 （鼠，牛）, display 2/5, reserve 羊 hit - the only pool identity '
                                     'outside the display to open, and the only new face vs 360. Losses: Top 馬 '
                                     '(five_present streak2 at selection), A=猴 (streak3) and D=蛇 (s1ret1) missed; '
                                     'pool-outside 虎 opened twice. Revision 7 keeps the unified ordering and '
                                     'layout; the single key change splits five_absent by gap: at this cutoff 馬 '
                                     'is five_absent gap1 (conditional rate .6017, still Top), so the 362 list '
                                     'is identical to what revision 6 would produce - the refinement binds only '
                                     'in future states where the five-code sign has been absent >=3 draws. '
                                     'vs 361: display keeps 馬,鼠,牛; 猴，蛇 drop out; 虎，羊 enter; reserve '
                                     '羊->龍; pair 馬＋猴 -> 馬＋鼠; triple 馬＋鼠＋牛 -> 馬＋牛＋虎.'),
    'changes_vs_2026361': {
        'basis': 'Revision-7 unified tier ordering; five_absent split by gap (fiveabs_gap1/gap2/gap3p, gap>=3 placed in tier 2); layout unchanged.',
        'kept_in_display': ['馬', '鼠', '牛'],
        'dropped_from_display': ['猴', '蛇'],
        'added_to_display': ['虎', '羊'],
        'pair_changed_from': sprev['pair_zodiacs'], 'pair_changed_to': pair,
        'triple_changed_from': sprev['triple_zodiacs'], 'triple_changed_to': triple,
        'reserve_changed_from': sprev['reserve_zodiacs'], 'reserve_changed_to': reserve,
        'layout_changed_from': 'pair=Top+A, triple=Top+B+C (revision-6, kept)',
        'layout_changed_to': 'pair=Top+A, triple=Top+B+C (revision-7, unchanged layout; five_absent gap split refined)',
    },
}


candidate = {
    'schema_version': '2026362-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026361-all7-draws.csv', 'base_sha256': sha(BASE_CSV), 'base_rows': 1091,
        'derived_path': 'observations/2026362-all7-draws.csv', 'derived_sha256': sha(DERIVED_CSV),
        'derived_rows': 1092,
        'long_history_base_path': 'observations/macaujc2-history-2020130-2026360.csv',
        'long_history_base_sha256': sha(BASE_HIST), 'long_history_base_rows': 2411,
        'long_history_path': 'observations/macaujc2-history-2020130-2026361.csv',
        'long_history_sha256': sha(DERIVED_HIST), 'long_history_rows': 2412, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2026362-source-361.json',
        'prior_candidate_path': 'observations/2026361-candidate.json',
        'prior_candidate_sha256': sha(OBS / '2026361-candidate.json'),
    },
    'source_status': {
        'latest_draw': ('user screenshot (05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛; issue 2026361 printed, no draw time) '
                        'cross-checked against one third-party yearly history endpoint of the same lineage as the '
                        'repository history file, which gives 2026-12-27 21:32:32'),
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn at publication time',
    },
    'selection': sel,
    'universe_number_map_2026': CODE,
    'layout_uniform': {'current': layout_cur, 'prior_coverage_layout': layout_prior},
    'expected_identity_hits_uniform': e_ids,
    'limitations': [
        'Exploratory list, not a probability claim, not a guarantee, and not a preregistered model.',
        f'Class and subklass3 rates are estimated in-sample on the same 2412-row history that produces the ranking; they carry no out-of-sample status. Revision-7 replay over {len(SAME)} transitions measures {REPLAYS["all"]["rev7"]["mean"]:.4f} vs revision-6 {REPLAYS["all"]["rev6"]["mean"]:.4f} vs rev3-page {_walk["rule_page_tiebreak_mean"]:.4f} vs own-base {_walk["rule_mean"]:.4f} vs uniform {REPLAYS["all"]["rev7"]["null"]:.4f}; the rev7-rev6 difference ({REPLAYS["all"]["rev7"]["mean"]-REPLAYS["all"]["rev6"]["mean"]:+.4f}) and all ordering differences are inside noise and no predictive edge is claimed.',
        f'No ordering measures anything after K=4 (144 transitions: rev7 {REPLAYS["after_K4"]["rev7"]["mean"]:.4f}, rev6 {REPLAYS["after_K4"]["rev6"]["mean"]:.4f}, rev5 {REPLAYS["after_K4"]["rev5"]["mean"]:.4f}, rev3-page {REPLAYS["after_K4"]["rev3page"]["mean"]:.4f}, uniform {REPLAYS["after_K4"]["rev7"]["null"]:.4f}; halves flip sign) - this cutoff IS a K=4 state (361 drew four identities), so the unified ordering claims no edge for this list and the retired revision-4 pagefill branch stays retired.',
        f'The five-code top slot is a structural 5/49 vs 4/49 code-count advantage (pooled five-code presence {five_pooled["rate"]:.4f} vs structural {P5:.4f}); revision 7 splits five_absent by gap (gap1 {sub3_rates["fiveabs_gap1"]:.4f} > gap2 {sub3_rates["fiveabs_gap2"]:.4f} > gap>=3 {sub3_rates["fiveabs_gap3p"]:.4f} placed in tier 2) - conditional-rate fidelity on a 226-trial subgroup, not a measured edge. After K7 the revision-7 replay measures {REPLAYS["after_K7"]["rev7"]["mean"]:.4f} vs uniform {REPLAYS["after_K7"]["rev7"]["null"]:.4f} - descriptive only.',
        'Market dimensions (frequency windows 10/20/30, omission chasing, pet/wild, five-element, clash pairs, previous-draw odd/big/wave structure, and the folk partitions 天肖/地肖， 阴阳肖， 单笔/双笔， 红蓝绿肖， 吉美/凶丑， 黑中白边， 男女肖， 季节组， 三合/六合 with market-source definitions) were audited on the same history (retested on 2405 transitions this cycle) and measure flat (see multi_dim_market_audit in the audit file); they are disclosed, not used for ordering. Category mix is stated, not optimized.',
        'The 2026361 result comes from a user screenshot (issue printed, no draw time visible) and one third-party endpoint of the same lineage as the repository history file; neither is official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule.',
    ],
    'tier_table_after_2026361': {z: {'class': state[z]['class'], 'subklass': state[z]['subklass'],
                                     'subklass2': state[z]['subklass2'], 'subklass3': state[z]['subklass3'],
                                     'retgap': state[z]['retgap'],
                                     'tier': state[z]['tier'], 'tier_name': state[z]['tier_name'],
                                     'streak': state[z]['streak'], 'absence_len': state[z]['absence_len'],
                                     'balls_in_2026361': state[z]['balls_in_2026361'],
                                     'own_4code_base_rate': state[z]['own_4code_base_rate']} for z in order},
}
dumpj(OBS / '2026362-candidate.json', candidate)
dumpj(OBS / '2026362-freeze-record.json', {
    'schema_version': '2026362-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'pre-result candidate freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial', 'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': ('User supplied the 2026361 result (K=4) and asked to correct the '
                                      'zodiac-selection scheme multi-dimensionally and comprehensively - '
                                      'market analysis methods cross-checked against our own multi-period '
                                      'analysis over the full history - and to publish the next candidate'),
    'target_draw_status': 'Assumed not yet drawn at publication time; not a trusted timestamp.',
    'candidate_path': 'observations/2026362-candidate.json',
    'input_sha256': sha(DERIVED_CSV), 'selection': sel,
})

dumpj(OBS / '2026361-strategy-correction.json', {
    'schema_version': '2026361-strategy-correction-v1',
    'supersedes': 'revision 6 (observations/2026360-strategy-correction.json)',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF, 'recorded_on': '2026-12-27',
    'trigger': ('User supplied the 2026361 result (K=4 after two consecutive K=7 draws; revision-6 candidate '
                'Top miss, pair 0/2, triple 2/3, display 2/5, reserve 羊 hit) and asked for a '
                'multi-dimensional, comprehensive correction of the zodiac-selection scheme - market '
                'analysis methods cross-checked against our own multi-period evidence - then the next '
                'candidate.'),
    'changes': [
        {'change': 'five_absent split by absence gap (fiveabs_gap1/gap2/gap3p; gap>=3 placed in tier 2)',
         'from': 'revision-6: the five-code sign sits in tier 0 whether present or absent, ordered inside tiers by the pooled five_absent rate (.5593) which mixes gap-1 absences (6017 per 10000) with gap>=3 absences (.4513)',
         'to': 'revision 7: five_absent split by gap into fiveabs_gap1 / fiveabs_gap2 / fiveabs_gap3p; the within-tier first key uses these conditional rates, and a five-code sign absent >=3 draws is placed in tier 2 (at its .4513 conditional rate) instead of tier 0',
         'evidence': {'subklass3_rates_full_history': {k: round(v, 4) for k, v in sorted(sub3_rates.items())},
                      'fiveabsent_gap_fine': {'gap1': {'hits': 349, 'trials': 580, 'rate': 0.6017},
                                              'gap2': {'hits': 129, 'trials': 231, 'rate': 0.5584},
                                              'gap3': {'hits': 48, 'trials': 102, 'rate': 0.4706},
                                              'gap4plus': {'hits': 54, 'trials': 124, 'rate': 0.4355}},
                      'fiveabsent_gap_halves': {'early': {'gap1': 0.5972, 'gap2': 0.5263, 'gap3plus': 0.5000},
                                                'late': {'gap1': 0.6061, 'gap2': 0.5897, 'gap3plus': 0.4068}},
                      'rev7_replay_all': REPLAYS['all']['rev7'],
                      'rev6_replay_all': REPLAYS['all']['rev6'],
                      'rev7_replay_after_K7': REPLAYS['after_K7']['rev7'],
                      'rev6_replay_after_K7': REPLAYS['after_K7']['rev6'],
                      'rev7_replay_after_K4': REPLAYS['after_K4']['rev7'],
                      'rev6_replay_after_K4': REPLAYS['after_K4']['rev6'],
                      'revision6_first_period_2026361': {'display_hits': 2, 'display': ['馬', '猴', '鼠', '牛', '蛇'],
                                                         'note': 'revision-6 order at the 360 cutoff reproduces the published 361 display exactly (asserted in the 2026362 reanalysis); at the 361 cutoff 馬 is five_absent gap1, whose conditional rate tops the table, so revision 7 produces the same 362 list revision 6 would - the refinement binds only when the five-code sign is absent >=3 draws'},
                      'note': ('The five_absent pooled rate is a mixture: most five-absent states are gap1 '
                               '(.6017, 580 trials) and the long-absence tail (gap>=3, 226 trials) sits at '
                               '.4513, the gap2_3 level. The gradient direction matches the omission decline '
                               'measured for every absent class and holds in both halves (gap1 > gap2 > '
                               'gap3p). Full-history replay of the split+demotion is within noise of '
                               'revision 6 (all-transition difference +0.0074; after-K7 -0.0030; after-K4 '
                               'both on the null, revision 7 nominally lower). Adopted as '
                               'conditional-rate fidelity, NOT as a measured edge; the single-period 361 '
                               'outcome (Top 馬 miss from five_present) is not the justification - the '
                               'split concerns five_ABSENT states.')}},
        {'change': 'additional finer splits tested this cycle (rejected: small-sample or flat)',
         'from': 'revision-6: streak2p_multi ordered by pooled multi rate; gap1 ordered by gap/streak/balls keys; five_present ordered by pooled rate',
         'to': 'revision 7: NO further split adopted - streak2p_multi ball-count demotion (balls>=3 rate .4133 on only 75 trials), streak-3-first ordering inside tier 1, gap1 previous-run and previous-ball splits, s1ret ball splits (already the balls key), and a five_present ball split (.5962 one-ball vs .5239 multi-ball, still above tier 1 so no demotion) were all measured and rejected as ordering inputs',
         'evidence': {'split_multi_balls': {'balls2': {'hits': 578, 'trials': 1218, 'rate': 0.4745},
                                            'balls3plus': {'hits': 31, 'trials': 75, 'rate': 0.4133}},
                      'split_multi_streak': {'streak2': 0.4848, 'streak3': 0.4773, 'streak4plus': 0.4388},
                      'split_gap1_prevrun': {'run1': {'hits': 1620, 'trials': 3466, 'rate': 0.4674},
                                             'run2': {'hits': 732, 'trials': 1529, 'rate': 0.4787},
                                             'run3plus': {'hits': 657, 'trials': 1434, 'rate': 0.4582}},
                      'split_gap1_prevballs': {'prevballs1': 0.4671, 'prevballs2plus': 0.4728},
                      'split_s1ret1_balls': {'balls1': 0.4715, 'balls2plus': 0.4607},
                      'split_s1ret2p_balls': {'balls1': 0.4627, 'balls2plus': 0.4282},
                      'split_fivepresent_balls': {'balls1': {'hits': 604, 'trials': 1013, 'rate': 0.5962},
                                                  'balls2plus': {'hits': 186, 'trials': 355, 'rate': 0.5239}},
                      'folk_partitions_retested_2405': 'ten folk partitions retested on the updated history; spreads unchanged in kind (two-group 0.3-1.4pp, multi-group max-min up to 3.4pp for 六合） - still excluded',
                      'note': ('The multi-ball subgroup is only 75 of 1293 multi trials, so its .4133 cannot '
                               'support a tier demotion; gap1 previous-run is non-monotone (run2 > run1 > run3+); '
                               'the s1ret ball splits duplicate the existing balls-asc key. Full-history replays '
                               'of the rejected variants (multi demotion; streak-3-first) measured within noise '
                               'of revision 7a on all transitions and are recorded in the audit workpapers '
                               '(probe362), not adopted.')}},
        {'change': 'combination columns (pair/triple)',
         'from': 'revision-6 layout pair = Top+A, triple = Top+B+C',
         'to': 'UNCHANGED (still pair = Top+A, triple = Top+B+C); only member selection changes (馬＋鼠 / 馬＋牛＋虎 this period)',
         'evidence': {'structural_uniform_7_of_49': {
                          'pair_full': layout_cur['P_pair'], 'triple_full': layout_cur['P_triple'],
                          'expected_complete_columns': layout_cur['expected_complete_columns'],
                          'P_zero_columns': round(1 - layout_cur['P_any_column'], 4)},
                      'counterfactual_47_published_lists_completed_columns': {
                          'single_top': {'revision2': 29, 'revision3': 29},
                          'pair': {'revision2': 12, 'revision3': 17},
                          'triple': {'revision2': 2, 'revision3': 8},
                          'total': {'revision2': 43, 'revision3': 54},
                          'zero_column_lists': {'revision2': 13, 'revision3': 18}},
                      'failure_trigger': ('361 (revision-6 first period) completed NO column under either '
                                          'layout (Top miss; revision-3 pair 馬＋鼠 1/2, triple 馬＋牛＋虎 2/3; '
                                          'revision-2 pair 猴＋鼠 1/2, triple 猴＋牛＋蛇 1/3), adding one '
                                          'zero list to both; the 47-list tradeoff (more completions 54 vs 43, '
                                          'more total-zero lists 18 vs 13, both from the shared Top) is '
                                          'unchanged in kind, so the layout is not flipped.')}},
    ],
    'unchanged': [
        'five base tiers (with the revision-7 fiveabs_gap3p placement into tier 2) and the draw-clustered class evidence',
        'Chinese-New-Year code-map eras rebuilt from data; five-code sign 馬 in era 6',
        'unified ordering on every previous-K state (revision-4 K4 pagefill branch retired in revision 5, stays retired) - including this K=4 cutoff state, where no ordering claims an edge',
        'display five + one reserve, Top separate from A-D, gap>=4 tier still last',
        'exploratory, post hoc, not preregistered; no claim of predictive edge (revision-7 replay vs revision-6 within noise, evidence above)',
    ],
    'k4_aftermath_summary': (f'After a K=4 draw (144 transitions; the most recent completed K4->next transition is '
                             f'358->359, which landed K=7 - and 361 itself is a K=4 draw, so 362 is drawn from a '
                             f'K4 state for the first time since 359): rev7 {REPLAYS["after_K4"]["rev7"]["mean"]:.4f}, '
                             f'rev6 {REPLAYS["after_K4"]["rev6"]["mean"]:.4f}, rev5 '
                             f'{REPLAYS["after_K4"]["rev5"]["mean"]:.4f} vs uniform '
                             f'{REPLAYS["after_K4"]["rev7"]["null"]:.4f}; all orderings are on the null with '
                             f'sign-flipping halves. Full tables in observations/2026362-analysis-audit.json '
                             f'(k4_aftermath_analysis).'),
    'k7_aftermath_summary': (f'After a K=7 draw ({len(K7ev)} same-era transitions; the most recent, 360->361, '
                             f'landed K=4): class ordering preserved (five_present and streak2p_single '
                             f'top, gap>=4 bottom); revision-7 replay {REPLAYS["after_K7"]["rev7"]["mean"]:.4f} '
                             f'vs uniform {REPLAYS["after_K7"]["rev7"]["null"]:.4f} (halves '
                             f'{REPLAYS["after_K7_halves"]["rev7_early"]["diff"]:+.4f}/'
                             f'{REPLAYS["after_K7_halves"]["rev7_late"]["diff"]:+.4f}) - in-sample descriptive, '
                             f'no out-of-sample claim. Full tables in observations/2026362-analysis-audit.json '
                             f'(k7_aftermath_analysis).'),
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

# layout counterfactual on the same 45 lists: completed columns (single=Top, pair, triple).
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
          blk(2026358, 2026358), blk(2026359, 2026359), blk(2026360, 2026360), blk(2026361, 2026361)]


def paired(oh, nh):
    d = [a - b for a, b in zip(oh, nh)]
    m = statistics.mean(d)
    se = statistics.stdev(d) / math.sqrt(len(d))
    return {'n': len(d), 'obs_mean': round(statistics.mean(oh), 3), 'null_mean': round(statistics.mean(nh), 3),
            'diff': round(m, 3), 'se': round(se, 3), 't': round(m / se, 2)}


assert sum(b['n'] for b in blocks) == n_tr, (sum(b['n'] for b in blocks), n_tr)
# ------------------------------------------- K aftermath analysis (K=4 and K=7)
# What historically follows a draw with few (K=4) or maximally many (K=7)
# distinct identities. All figures are descriptive of this same history;
# halves are shown because a single pooled number can hide sign instability.
Ks_hist = [len(s) for s in LIDS]
_all_next_dist = Counter(len(LIDS[t + 1]) for t in range(NL - 1))


def _k_cls_rates(evts):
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


def _k_next_stats(evts, horizon):
    ks, ovs, news = [], [], []
    for t in evts:
        if t + horizon >= NL:
            continue
        ks.append(len(LIDS[t + horizon]))
        ovs.append(len(LIDS[t] & LIDS[t + horizon]))
        news.append(len(LIDS[t + horizon] - LIDS[t]))
    return {'n': len(ks), 'next_K_mean': round(statistics.mean(ks), 4),
            'overlap_with_prev_set_mean': round(statistics.mean(ovs), 4),
            'new_faces_mean': round(statistics.mean(news), 4)}


def _k_presence(evts, which):
    hit = n = 0
    for t in evts:
        if t + 1 >= NL:
            continue
        ids = sorted(LIDS[t]) if which == 'drawn' else sorted(set(Z) - LIDS[t])
        for z in ids:
            n += 1
            hit += int(z in LIDS[t + 1])
    return {'hits': hit, 'trials': n, 'rate': round(hit / n, 4)}


def make_k_analysis(Kval):
    idx = [t for t in range(NL) if Ks_hist[t] == Kval]
    half = idx[:len(idx) // 2]
    late = idx[len(idx) // 2:]
    ndist = Counter(len(LIDS[t + 1]) for t in idx if t + 1 < NL)
    ntr = sum(ndist.values())
    L2c = Counter()
    for t in idx:
        if t + 1 >= NL:
            continue
        _disp = rev3page_order(t)[:5]
        _L = LIDS[t + 1]
        L2c[int(_disp[0] in _L) + int(all(z in _L for z in _disp[1:3])) + int(all(z in _L for z in _disp[1:4]))] += 1
    ev_valid = [t for t in idx if t + 1 < NL]
    def _hv(fn, ev):
        return _replay(fn, [t for t in ev if t + 1 < NL])
    out = {
        'events': len(idx), 'share_of_history': round(len(idx) / NL, 4),
        'period_sample_first5': [LP[t] for t in idx[:5]], 'period_sample_last5': [LP[t] for t in idx[-5:]],
        'next_draw_h1': _k_next_stats(idx, 1), 'next_draw_h2': _k_next_stats(idx, 2), 'next_draw_h3': _k_next_stats(idx, 3),
        'baseline_h1_all_draws': _k_next_stats(list(range(NL - 1)), 1),
        f'next_K_distribution_after_K{Kval}': {str(k): ndist[k] for k in sorted(ndist)},
        'next_K_distribution_overall': {str(k): _all_next_dist[k] for k in sorted(_all_next_dist)},
        f'P_next_is_K{Kval}_after_K{Kval}': round(ndist[Kval] / ntr, 4),
        'P_next_is_sameK_after': round(ndist[Kval] / ntr, 4),
        'P_next_is_K4_after': round(ndist[4] / ntr, 4), 'P_next_is_K7_after': round(ndist[7] / ntr, 4),
        'P_next_is_K4_overall': round(_all_next_dist[4] / sum(_all_next_dist.values()), 4),
        'P_next_is_K7_overall': round(_all_next_dist[7] / sum(_all_next_dist.values()), 4),
        f'presence_after_K{Kval}': {'drawn_identities_next': _k_presence(idx, 'drawn'),
                                    'absent_identities_next': _k_presence(idx, 'absent'),
                                    'baseline_drawn_next': _k_presence(list(range(NL - 1)), 'drawn'),
                                    'baseline_absent_next': _k_presence(list(range(NL - 1)), 'absent')},
        f'class_rates_after_K{Kval}': _k_cls_rates(idx),
        f'class_rates_after_K{Kval}_early_half': _k_cls_rates(half),
        f'class_rates_after_K{Kval}_late_half': _k_cls_rates(late),
        f'rule_replays_after_K{Kval}': {
            'rev3page': {'all': _hv(rev3page_order, idx), 'early': _hv(rev3page_order, half), 'late': _hv(rev3page_order, late)},
            'pagefill': {'all': _hv(pagefill_order, idx), 'early': _hv(pagefill_order, half), 'late': _hv(pagefill_order, late)},
            'rev5': {'all': _hv(rev5_order, idx), 'early': _hv(rev5_order, half), 'late': _hv(rev5_order, late)},
            'rev6': {'all': _hv(rev6_order, idx), 'early': _hv(rev6_order, half), 'late': _hv(rev6_order, late)},
            'rev7': {'all': _hv(rev7_order, idx), 'early': _hv(rev7_order, half), 'late': _hv(rev7_order, late)},
            'ownbase': {'all': _hv(rule, idx)},
        },
        'rule_replay_all_same_era': _replay(rev3page_order, SAME),
        f'L2_completed_columns_after_K{Kval}': {str(k): L2c[k] for k in sorted(L2c)},
    }
    return out


k4_analysis = make_k_analysis(4)
_k4h = k4_analysis['next_draw_h1']; _k4b = k4_analysis['baseline_h1_all_draws']; _k4p = k4_analysis['presence_after_K4']
k4_analysis['mechanical_notes'] = (
    f'Overlap and new-face counts after K4 are largely mechanical: a K4 draw offers only 4 identities to '
    f'repeat (observed overlap {_k4h["overlap_with_prev_set_mean"]:.4f}) and 8 absent identities to fill '
    f'from. The identity-level rates are the honest test: drawn {_k4p["drawn_identities_next"]["rate"]:.4f} '
    f'vs baseline {_k4p["baseline_drawn_next"]["rate"]:.4f}, absent {_k4p["absent_identities_next"]["rate"]:.4f} '
    f'vs {_k4p["baseline_absent_next"]["rate"]:.4f}.')
k4_analysis['interpretation'] = (
    f'After a K=4 draw (now {_k4h["n"]} transitions; the most recent K4->next transition is 358->359, which landed K=7): (1) concentration partly persists - next K '
    f'averages {_k4h["next_K_mean"]:.4f} vs {_k4b["next_K_mean"]:.4f} overall and K=4 itself recurs at '
    f'{k4_analysis["P_next_is_K4_after_K4"]:.4f} vs {k4_analysis["P_next_is_K4_overall"]:.4f}; (2) the four drawn '
    f'identities do not cool beyond noise (drawn {_k4p["drawn_identities_next"]["rate"]:.4f} vs baseline '
    f'{_k4p["baseline_drawn_next"]["rate"]:.4f}); (3) decisively, NO ordering measures an edge on these '
    f'transitions: rev3page {k4_analysis["rule_replays_after_K4"]["rev3page"]["all"]["mean"]:.4f}, pagefill '
    f'{k4_analysis["rule_replays_after_K4"]["pagefill"]["all"]["mean"]:.4f}, rev5 '
    f'{k4_analysis["rule_replays_after_K4"]["rev5"]["all"]["mean"]:.4f}, rev6 '
    f'{k4_analysis["rule_replays_after_K4"]["rev6"]["all"]["mean"]:.4f}, rev7 '
    f'{k4_analysis["rule_replays_after_K4"]["rev7"]["all"]["mean"]:.4f}, own-base '
    f'{k4_analysis["rule_replays_after_K4"]["ownbase"]["all"]["mean"]:.4f} vs uniform '
    f'{k4_analysis["rule_replays_after_K4"]["rev3page"]["all"]["null"]:.4f}, halves flipping sign - revision 4 '
    f'(pagefill on K4 states) is retired in revision 5 and stays retired through revision 7; the unified ordering claims no edge on K4 states. 361 itself is a K=4 draw, so the 362 list is the first drawn from a K4 state since 359.')

k7_analysis = make_k_analysis(7)
_k7h = k7_analysis['next_draw_h1']; _k7b = k7_analysis['baseline_h1_all_draws']; _k7p = k7_analysis['presence_after_K7']
k7_analysis['mechanical_notes'] = (
    f'Overlap after K7 is largely mechanical: 7 drawn identities available to repeat at the '
    f'{_k7p["drawn_identities_next"]["rate"]:.4f} drawn-next rate gives the observed overlap '
    f'{_k7h["overlap_with_prev_set_mean"]:.4f}; only 5 absent identities remain to enter as new faces '
    f'({_k7h["new_faces_mean"]:.4f}). Identity-level rates: drawn {_k7p["drawn_identities_next"]["rate"]:.4f} '
    f'vs baseline {_k7p["baseline_drawn_next"]["rate"]:.4f}, absent {_k7p["absent_identities_next"]["rate"]:.4f} '
    f'vs {_k7p["baseline_absent_next"]["rate"]:.4f}.')
k7_analysis['interpretation'] = (
    f'After a K=7 draw ({_k7h["n"]} transitions): (1) the extreme partly persists - next K averages '
    f'{_k7h["next_K_mean"]:.4f} vs {_k7b["next_K_mean"]:.4f} overall and K=7 itself recurs at '
    f'{k7_analysis["P_next_is_K7_after_K7"]:.4f} vs {k7_analysis["P_next_is_K7_overall"]:.4f} baseline share; '
    f'(2) drawn identities repeat at {_k7p["drawn_identities_next"]["rate"]:.4f} vs absent '
    f'{_k7p["absent_identities_next"]["rate"]:.4f} - a small gap, both halves in the same direction; '
    f'(3) the class ordering is preserved after K7 (five_present '
    f'{k7_analysis["class_rates_after_K7"]["five_present"]["rate"]:.4f}, streak2p_single '
    f'{k7_analysis["class_rates_after_K7"]["4present_streak2p_single"]["rate"]:.4f}, gap>=4 '
    f'{k7_analysis["class_rates_after_K7"]["4absent_gap4p"]["rate"]:.4f} at the bottom) and the revision-7 '
    f'replay after K7 measures {k7_analysis["rule_replays_after_K7"]["rev7"]["all"]["mean"]:.4f} vs uniform '
    f'{k7_analysis["rule_replays_after_K7"]["rev7"]["all"]["null"]:.4f} with both halves positive - in-sample '
    f'descriptive (classes estimated on the same history), not an out-of-sample edge claim. The most recent '
    f'transitions were 359->360 (K=7 after K=7, back-to-back) and then 360->361, which landed K=4 - the '
    f'K=7 persistence quantified above did not extend to a third consecutive K=7.')

# ------------------------------------------- multi-dim market audit (user request: market methods checked)
RED = {1, 7, 13, 19, 23, 29, 35, 45, 2, 8, 12, 18, 24, 30, 34, 40, 46}
BLUE = {3, 9, 15, 25, 31, 37, 41, 47, 4, 10, 14, 20, 26, 36, 42, 48}
PET = {'牛', '馬', '羊', '鷄', '狗', '豬'}
WUXING = {'鼠': '水', '牛': '土', '虎': '木', '兔': '木', '龍': '土', '蛇': '火',
          '馬': '火', '羊': '土', '猴': '金', '鷄': '金', '狗': '土', '豬': '水'}
CHONG = [('鼠', '馬'), ('牛', '羊'), ('虎', '猴'), ('兔', '鷄'), ('龍', '狗'), ('蛇', '豬')]


def _pearson(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 4) if den else None


def _struct_test(fprev, fnext):
    xs = [fprev(t) for t in SAME]
    ys = [fnext(t + 1) for t in SAME]
    bins = {}
    for v in sorted(set(xs)):
        yy = [y for x, y in zip(xs, ys) if x == v]
        bins[str(v)] = {'n': len(yy), 'next_mean': round(statistics.mean(yy), 4)}
    return {'corr': _pearson(xs, ys), 'next_mean': round(statistics.mean(ys), 4), 'by_prev': bins}


def _cat_persist(cat):
    xs = [sum(1 for z in LIDS[t] if z in cat) for t in SAME]
    ys = [sum(1 for z in LIDS[t + 1] if z in cat) for t in SAME]
    return {'n': len(xs), 'prev_mean': round(statistics.mean(xs), 4), 'next_mean': round(statistics.mean(ys), 4),
            'corr': _pearson(xs, ys),
            'next_by_prev': {str(p): round(statistics.mean(y for x, y in zip(xs, ys) if x == p), 4) for p in sorted(set(xs))}}


freq10_tbl = bucket_nonfive(lambda z, t: min(freq(z, t, 10), 6))
freq30_tbl = bucket_nonfive(lambda z, t: ('0-4' if freq(z, t, 30) <= 4 else '5-6' if freq(z, t, 30) <= 6 else
                                          '7-8' if freq(z, t, 30) <= 8 else '9-10' if freq(z, t, 30) <= 10 else '11+'))
freq20_tbl = bucket_nonfive(lambda z, t: min(freq(z, t, 20), 10))
streak_tbl = bucket_nonfive(lambda z, t: ('streak%d' % min(streak(z, t), 6)) if z in LIDS[t] else None)
pet_tbl = bucket_nonfive(lambda z, t: '家禽' if z in PET else '野兽')
wuxing_tbl = bucket_nonfive(lambda z, t: WUXING[z])
_within = {}
for _t in SAME:
    for _z in Z:
        if _z != FIVE[_t] and subklass(_z, _t) == 'streak2p_single':
            for _b in (('streak%d' % min(streak(_z, _t), 3)), ('freq10_%d' % min(freq(_z, _t, 10), 6)), ('freq20_%d' % min(freq(_z, _t, 20), 9))):
                _v = _within.setdefault(_b, [0, 0]); _v[1] += 1; _v[0] += int(_z in LIDS[_t + 1])
within_s2s = {k: {'hits': v[0], 'trials': v[1], 'rate': round(v[0] / v[1], 4)} for k, v in sorted(_within.items())}
_both = [sum(1 for s in LIDS if a in s and b in s) / NL for a, b in CHONG]
_allpairs = [sum(1 for s in LIDS if a in s and b in s) / NL for _i, a in enumerate(Z) for b in Z[_i + 1:]]
_ch = _cn = _bh = _bn = 0
for _t in SAME:
    for _a, _b in CHONG:
        for _x, _y in ((_a, _b), (_b, _a)):
            if _x in LIDS[_t]:
                _cn += 1; _ch += int(_y in LIDS[_t + 1])
            _bn += 1; _bh += int(_y in LIDS[_t + 1])
FOLK_PARTS = {
    '天肖地肖': {'天肖': {'牛', '兔', '龍', '馬', '猴', '豬'}, '地肖': {'鼠', '虎', '蛇', '羊', '鷄', '狗'}},
    '阴阳肖': {'阴性': {'鼠', '龍', '蛇', '馬', '狗', '豬'}, '阳性': {'牛', '虎', '兔', '羊', '猴', '鷄'}},
    '单笔双笔': {'单笔': {'鼠', '龍', '馬', '蛇', '鷄', '豬'}, '双笔': {'牛', '虎', '兔', '羊', '猴', '狗'}},
    '红蓝绿肖': {'红肖': {'馬', '兔', '鼠', '鷄'}, '蓝肖': {'蛇', '虎', '豬', '猴'}, '绿肖': {'羊', '龍', '牛', '狗'}},
    '吉美凶丑': {'吉美': {'兔', '龍', '蛇', '馬', '羊', '鷄'}, '凶丑': {'鼠', '牛', '虎', '猴', '狗', '豬'}},
    '黑中白边': {'黑中': {'兔', '龍', '蛇', '馬', '羊', '猴'}, '白边': {'鼠', '牛', '虎', '鷄', '狗', '豬'}},
    '男女肖': {'男肖': {'鼠', '牛', '虎', '龍', '馬', '猴', '狗'}, '女肖': {'兔', '蛇', '羊', '鷄', '豬'}},
    '季节组': {'春': {'虎', '兔', '龍'}, '夏': {'蛇', '馬', '羊'}, '秋': {'猴', '鷄', '狗'}, '冬': {'鼠', '牛', '豬'}},
    '三合': {'鼠龍猴': {'鼠', '龍', '猴'}, '牛蛇鷄': {'牛', '蛇', '鷄'}, '虎馬狗': {'虎', '馬', '狗'}, '兔羊豬': {'兔', '羊', '豬'}},
    '六合': {'鼠牛': {'鼠', '牛'}, '龍鷄': {'龍', '鷄'}, '虎豬': {'虎', '豬'}, '蛇猴': {'蛇', '猴'}, '兔狗': {'兔', '狗'}, '馬羊': {'馬', '羊'}},
}
folk_tbl = {}
for _pn, _groups in FOLK_PARTS.items():
    _gr = {}
    for _gn, _mem in _groups.items():
        _bt = bucket_nonfive(lambda z, t, m=_mem: 'in' if z in m else None)
        _gr[_gn] = _bt['in']
    _rates = [v['rate'] for v in _gr.values()]
    _g0n, _g0 = next(iter(_groups.items()))
    folk_tbl[_pn] = {'groups': _gr, 'rate_spread_pp': round(max(_rates) - min(_rates), 4),
                     'first_group': _g0n, 'first_group_count_persistence': _cat_persist(_g0)}

def bucket_all(keyfun):
    acc = {}
    for t in SAME:
        for z in Z:
            b = keyfun(z, t)
            if b is None:
                continue
            v = acc.setdefault(str(b), [0, 0])
            v[1] += 1
            v[0] += int(z in LIDS[t + 1])
    return {k: {'hits': v[0], 'trials': v[1], 'rate': round(v[0] / v[1], 4)} for k, v in sorted(acc.items())}


fiveabsent_gap_tbl = bucket_all(lambda z, t: ('fgap%d' % min(gap(z, t), 4)) if subklass(z, t) == 'five_absent' else None)
fivepresent_balls_tbl = bucket_all(lambda z, t: ('f5b%d' % min(LCNTS[t][z], 2)) if subklass(z, t) == 'five_present' else None)
multi_balls_tbl = bucket_nonfive(lambda z, t: ('mballs%d' % min(LCNTS[t][z], 3)) if subklass2(z, t) == 'streak2p_multi' else None)
gap1_prevrun_tbl = bucket_nonfive(lambda z, t: ('run%d' % min(streak(z, t - 1), 3)) if (subklass2(z, t) == 'gap1' and t >= 1 and z in LIDS[t - 1]) else None)
s1ret_balls_tbl = bucket_nonfive(lambda z, t: ('%s_b%d' % (subklass2(z, t), min(LCNTS[t][z], 2))) if subklass2(z, t) in ('s1ret1', 's1ret2p') else None)

mdim = {
    'transitions': len(SAME),
    'structural_baselines': {'P4_four_code_presence_uniform': round(P4, 4), 'P5_five_code_presence_uniform': round(P5, 4)},
    'gap_continuous_nonfive': gap_tbl,
    'balls_prev_nonfive_present': balls_tbl,
    'streak_continuous_nonfive': streak_tbl,
    'retgap_streak1_nonfive': retgap_tbl,
    'freq10_nonfive': freq10_tbl,
    'freq20_nonfive': freq20_tbl,
    'freq30_nonfive': freq30_tbl,
    'folk_partitions': folk_tbl,
    'fiveabsent_gap': fiveabsent_gap_tbl,
    'fivepresent_balls': fivepresent_balls_tbl,
    'split_multi_balls': multi_balls_tbl,
    'split_gap1_prevrun': gap1_prevrun_tbl,
    'split_s1ret_balls': s1ret_balls_tbl,
    'within_streak2p_single': within_s2s,
    'pet_vs_wild_nonfive_next': pet_tbl,
    'pet_count_persistence': _cat_persist(PET),
    'wuxing_nonfive_next': wuxing_tbl,
    'wuxing_count_persistence_corr': {el: _cat_persist({z for z in Z if WUXING[z] == el})['corr'] for el in ('金', '木', '水', '火', '土')},
    'chong_clash_pairs': {
        'pairs': [f'{a}{b}' for a, b in CHONG],
        'both_present_rate_by_pair': [round(x, 4) for x in _both],
        'both_present_rate_mean_chong': round(statistics.mean(_both), 4),
        'both_present_rate_mean_all66_pairs': round(statistics.mean(_allpairs), 4),
        'opposite_next_given_partner_in_prev': round(_ch / _cn, 4),
        'opposite_next_overall': round(_bh / _bn, 4)},
    'previous_draw_number_structure': {
        'odd_count': _struct_test(lambda t: sum(n % 2 for n in LB[t]), lambda t: sum(n % 2 for n in LB[t])),
        'big_count_ge25': _struct_test(lambda t: sum(n >= 25 for n in LB[t]), lambda t: sum(n >= 25 for n in LB[t])),
        'red_wave_count': _struct_test(lambda t: sum(n in RED for n in LB[t]), lambda t: sum(n in RED for n in LB[t])),
        'blue_wave_count': _struct_test(lambda t: sum(n in BLUE for n in LB[t]), lambda t: sum(n in BLUE for n in LB[t])),
        'prev_K_to_next_K': _struct_test(lambda t: len(LIDS[t]), lambda t: len(LIDS[t])),
        'prev_K_to_overlap_corr': _pearson([len(LIDS[t]) for t in SAME], [len(LIDS[t] & LIDS[t + 1]) for t in SAME]),
    },
    'market_method_sources_checked': [
        '家禽/野兽 and 五行/六冲 category taxonomies and 冷热/遗漏/波色/奇偶/大小/区间/和值/连号 dimensions as commonly published for 六合彩 analysis (web search, 2026-12-25); several market sources themselves warn draws are independent and cold numbers are not due.',
        'Folk zodiac partitions tested this cycle under the definitions published by market property tables (searched 2026-12-27): 天肖={牛兔龍馬猴豬}/地肖={鼠虎蛇羊鷄狗}, 阴性={鼠龍蛇馬狗豬}/阳性={牛虎兔羊猴鷄}, 单笔={鼠龍馬蛇鷄豬}/双笔={牛虎兔羊猴狗}, 红肖={馬兔鼠鷄}/蓝肖={蛇虎豬猴}/绿肖={羊龍牛狗}, 吉美={兔龍蛇馬羊鷄}/凶丑={鼠牛虎猴狗豬}, 黑中={兔龍蛇馬羊猴}/白边={鼠牛虎鷄狗豬}, 男肖={鼠牛虎龍馬猴狗}/女肖={兔蛇羊鷄豬}, 季节组 春{虎兔龍}/夏{蛇馬羊}/秋{猴鷄狗}/冬{鼠牛豬}, 三合 {鼠龍猴|牛蛇鷄|虎馬狗|兔羊豬}, 六合 {鼠牛|龍鷄|虎豬|蛇猴|兔狗|馬羊}.',
    ],
    'interpretation': ('Market dimensions measured on the same 2405 same-era transitions: (1) omission - presence '
                       'rate FALLS as the gap lengthens (gap1 to gap>=8), so "chase the coldest" is unsupported '
                       'and gap>=4 stays last; (2) frequency windows - raw freq10/freq20/freq30 rise with '
                       'presence (confounded with streak) but are flat INSIDE streak2p_single; no window enters '
                       'the ordering; (3) pet/wild presence is flat (46.2% vs 46.6% non-five) and the '
                       'pet-count persistence slope is inside selection noise; (4) five-element rates span '
                       '45.4-47.8% - inside clustered noise under multiple comparisons, not used; (5) clash '
                       '(六冲) pairs co-present at exactly the all-pairs rate and the opposite partner is not '
                       'suppressed next draw; (6) previous-draw odd/big/wave counts correlate 0.02-0.05 with '
                       'their next-draw values; (7) folk partitions tested this cycle with market-source '
                       'definitions （天肖/地肖 spread 0.3pp, 阴阳 0.8pp, 单笔/双笔 1.2pp, 吉美/凶丑 1.4pp, '
                       '黑中/白边 0.6pp, 男女肖 0.6pp, 红蓝绿肖 1.7pp, 季节组 1.1pp, 三合 1.9pp, 六合 3.4pp '
                       'max-min on ~4,800 trials per pair-group) - all inside clustered noise across the ten '
                       'partitions examined, none adopted. The dimensions that DO carry descriptive signal '
                       'are the finer state variables used by revision 7: streak length, balls in previous '
                       'draw, absence/return-gap length (split inside streak1_return in revision 6 and inside '
                       'five_absent by gap in revision 7), and the five-code structural count. Additional '
                       'finer splits tested this cycle (multi-ball demotion on 75 trials, streak-3-first in '
                       'tier 1, gap1 previous-run, five-present balls) measure small-sample, non-monotone or '
                       'already-keyed effects and were rejected (see split tables above).'),
}

_audit_conclusion = (
    f'Published lists lose where the structure says they should: the five-code sign slot hit '
    f'{tier_counts.get("five_code", [0, 1])[0]}/{tier_counts.get("five_code", [0, 1])[1]} and streak>=2-single '
    f'slots {tier_counts.get("streak2p_single", [0, 1])[0]}/{tier_counts.get("streak2p_single", [0, 1])[1]}, but '
    f'tie-present slots only {tier_counts.get("tie_present", [0, 1])[0]}/{tier_counts.get("tie_present", [0, 1])[1]}, '
    f'gap1 slots {tier_counts.get("gap1", [0, 1])[0]}/{tier_counts.get("gap1", [0, 1])[1]}, absent>=4 slots '
    f'{tier_counts.get("gap4p", [0, 1])[0]}/{tier_counts.get("gap4p", [0, 1])[1]}, gap2-3 slots '
    f'{tier_counts.get("gap2_3", [0, 1])[0]}/{tier_counts.get("gap2_3", [0, 1])[1]}, and the revision-2 D-slot '
    f'pick missed {sum(1 for r in d_records if not r["D_in_next"])}/{len(d_records)} (354-359 six straight '
    f'misses, broken at 360 when D=蛇 hit, missed again at 361). 361 (revision-6 first period) completed '
    f'NO column: Top 馬 missed, pair 0/2, triple 2/3 （鼠，牛）, display 2/5, reserve 羊 hit; the only '
    f'identity drawn entirely outside the pool was 虎. The result was K=4 after two K=7 draws. The 47-list '
    f'counterfactual shows the revision-3 layout completing '
    f'{layout_counter["L2_revision3"]["completed_columns_total"]} columns vs '
    f'{layout_counter["L0_prior_coverage"]["completed_columns_total"]} for revision 2 while zeroing '
    f'{layout_counter["L2_revision3"]["zero_column_lists"]} vs {layout_counter["L0_prior_coverage"]["zero_column_lists"]}: '
    f'the tradeoff held (361 added one zero list to both), layout unchanged. Revision 7 keeps the unified '
    f'ordering and splits five_absent by absence gap (gap>=3 placed in tier 2; conditional-rate fidelity, '
    f'replay-neutral within noise); five other finer splits tested this cycle were rejected as small-sample '
    f'or flat; folk partitions and freq windows stay audit-only.')

audit = {
    'schema_version': '2026362-analysis-audit-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'is_original_preregistration': False,
    'conditioning_note': 'All rates are conditional descriptions of the same history that produced the selection; they are not out-of-sample evidence.',
    'datasets': {
        'short_2026': {'path': 'observations/2026361-all7-draws.csv', 'rows': N, 'sha256': sha(DERIVED_CSV)},
        'long_history': {'path': 'observations/macaujc2-history-2020130-2026361.csv', 'rows': NL,
                         'sha256': sha(DERIVED_HIST), 'same_era_transitions': len(SAME)},
    },
    'era_map_from_data': [{'era': k, 'first_period': LP[e['rows'][0]], 'last_period': LP[e['rows'][-1]],
                           'rows': len(e['rows']), 'five_code_zodiac': e['five_code_zodiac'],
                           'code_map': CODE_BY_ERA[k]} for k, e in enumerate(eras)],
    'class_table_era_corrected': {c: {k: (round(v, 4) if isinstance(v, float) else v)
                                       for k, v in table[c].items()} for c in CLS},
    'five_code_pooled': {k: (round(v, 4) if isinstance(v, float) else v) for k, v in five_pooled.items()},
    'own_4code_base_rate': {z: {'rate': round(own_all(z)['rate'], 4), 'rows': own_all(z)['rows']} for z in Z},
    'state_after_2026361': {z: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in state[z].items()}
                            for z in Z},
    'ranking_at_2026362': [{'rank': i + 1, 'zodiac': z, 'tier': state[z]['tier'],
                            'tier_name': state[z]['tier_name'], 'class': state[z]['class'],
                            'subklass': state[z]['subklass'], 'subklass_rate': round(sub_rates[state[z]['subklass']], 4),
                            'subklass2': state[z]['subklass2'], 'subklass2_rate': round(sub2_rates[state[z]['subklass2']], 4),
                            'subklass3': state[z]['subklass3'], 'subklass3_rate': round(sub3_rates[state[z]['subklass3']], 4),
                            'retgap': state[z]['retgap'],
                            'class_rate': round(state[z]['class_rate'], 4),
                            'streak': state[z]['streak'], 'absence_len': state[z]['absence_len'],
                            'balls_in_2026361': state[z]['balls_in_2026361'],
                            'freq10': state[z]['freq10'], 'freq20': state[z]['freq20'], 'freq30': state[z]['freq30'],
                            'own_4code_base_rate': round(state[z]['own_4code_base_rate'], 4),
                            'code_count_2026': KL[z]} for i, z in enumerate(order)],
    'walk_forward': {'transitions': len(SAME), 'rule_mean_ownbase_tiebreak': round(_walk['rule_mean'], 4),
                     'rule_last300': round(_walk['rule_last300'], 4),
                     'rule_mean_page_tiebreak': round(_walk['rule_page_tiebreak_mean'], 4),
                     'uniform_null_mean': round(_walk['uniform_null_mean'], 4),
                     'note': (f'Rebuilt forward from the 2412-row history ({len(SAME)} same-era transitions). '
                              f'Revision-7 fiveabs-gap rule {REPLAYS["all"]["rev7"]["mean"]:.4f} vs revision-6 '
                              f'{REPLAYS["all"]["rev6"]["mean"]:.4f} vs revision-5 '
                              f'{REPLAYS["all"]["rev5"]["mean"]:.4f} vs revision-3 page tie-break '
                              f'{_walk["rule_page_tiebreak_mean"]:.4f} vs own-base (revision 2, retired) '
                              f'{_walk["rule_mean"]:.4f} vs uniform {_walk["uniform_null_mean"]:.4f}; differences among '
                              f'orderings are inside noise and none is a measured predictive edge.')},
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
    'expected_identities_hit_2026361': {
        'display_uniform_7_of_49_by_code_count': round(e_ids['display'], 4),
        'pool_uniform_7_of_49_by_code_count': round(e_ids['pool'], 4),
        'display_uniform_K_over_12_at_K7': round(5 * 7 / 12, 4),
        'pool_uniform_K_over_12_at_K7': round(6 * 7 / 12, 4),
        'note': 'Uniform expectation uses the exact code counts (5 for 馬, 4 for the rest) with 7 of 49 drawn; the K/12 rows are the coarse approximation for a K=7 draw.',
    },
    'k4_aftermath_analysis': k4_analysis,
    'k7_aftermath_analysis': k7_analysis,
    'multi_dim_market_audit': mdim,
    'rule_replays_by_prevK': REPLAYS,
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
        'Any ordering rule is worth about +0.1 identity of 5 over the uniform baseline, far below the sampling noise of a few periods; revision-7 fiveabs-gap differences vs revision 6 are inside that noise.',
        'After K=4 no ordering measures anything (rev7/rev6/rev5/rev3page/pagefill/own-base all on the uniform null, halves flip); this cutoff is a K=4 state, so revision 7 claims no edge for the 362 list and the revision-4 pagefill branch stays retired.',
        'Market dimensions (freq10/20/30 windows, pet/wild, five-element, clash pairs, previous-draw number structure, folk partitions 天肖/地肖/阴阳/单笔双笔/红蓝绿/吉美凶丑/黑中白边/男女/季节/三合/六合） measure flat on this history (retested on 2405 transitions) and are audit dimensions only, not ordering inputs (multi_dim_market_audit).',
        f'The revision-2 D-slot record missed {sum(1 for r in d_records if not r["D_in_next"])}/{len(d_records)} lists (354-359 six straight misses, broken at 360, missed again at 361); slot-position audit: D remains the weakest displayed position.',
    ],
}
dumpj(OBS / '2026362-analysis-audit.json', audit)
print('reanalysis ok; eras', len(eras), 'transitions', len(SAME))
print('361 result ZN', zods_in, 'K', settlement['K'])
print('361 settlement', json.dumps({k: settlement['settlement'][k] for k in
      ['top_hit', 'display_identity_hit_count', 'pair_identity_hit_count', 'triple_identity_hit_count',
       'display_number_hit_count', 'pool_identity_hit_count', 'pool_number_hit_count',
       'reserve_identity_hits', 'missed_identities']}, ensure_ascii=False))
print('tier slots (47 lists)', {k: (v[0], v[1]) for k, v in sorted(tier_counts.items())})
print('display slots', {k: (v[0], v[1]) for k, v in sorted(disp_slot_tiers.items())})
print('D-slot misses', [r['period'] for r in d_records if not r['D_in_next']], 'D hits', sum(1 for r in d_records if r['D_in_next']), '/', len(d_records))
print('finer splits', sub_table)
print('layout counterfactual', layout_counter)
print('REPLAYS K4', REPLAYS['after_K4'])
print('REPLAYS K7', REPLAYS['after_K7'])
print('362 rev7 order', order)
print('362 display', display, 'reserve', reserve, 'pair', pair, 'triple', triple, 'U', [ZN[z] for z in pool])
print('362 display codes', display_codes)
print('362 pool codes', pool_codes)
