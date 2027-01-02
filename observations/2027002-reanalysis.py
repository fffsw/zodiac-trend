#!/usr/bin/env python3
"""Append the user-supplied 2027001 result (K=5; the first 2027-numbered
issue, 366th in sequence, still on the 2026 CNY code map), settle the
published MANUAL 366 list (manual picks of 2026-12-30/2027-01-01: Top hit,
triple complete, display 3/5, reserve hit; the revision-7 machine candidate
for that draw was superseded pre-draw and is scored here only as a
counterfactual diagnostic), audit many dimensions on the long history
(own finer state classes plus market methods: omission/gap, ball counts,
streaks, frequency windows 10/20/30, pet/wild and five-element categories,
clash pairs, previous-draw odd/big/wave structure, and the folk zodiac
partitions 天肖/地肖， 阴阳肖， 单笔/双笔， 红蓝绿肖， 吉美/凶丑，
黑中白边， 男女肖， 季节组， 三合/六合 with market-source definitions),
and build the 2027002 machine candidate under the standing rule set
(revision-7 unified tier ordering; revision-8 K=4 branch dormant because
the previous draw is K=5) as the auditable reference list. Per the user's
standing instruction the published 2027002 list is the MANUAL selection
recorded separately in 2027002-manual-revision.json; this machine candidate
is retained unmodified for audit and expected to be superseded pre-draw
exactly as at 366. No new machine revision is introduced.

Nothing from an earlier release is rewritten.

Data口径： 2027001 is appended to the 1096-row all-7-draws file (-> 1097 rows)
and to the 2416-row long history (-> 2417 rows).  Transition rates are
estimated on the long history (2417 rows, 2410 same-era transitions).
"""
import csv, io, json, math, statistics, hashlib, itertools, re, shutil
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE_CSV = OBS / '2026366-all7-draws.csv'
DERIVED_CSV = OBS / '2027002-all7-draws.csv'
BASE_HIST = OBS / 'macaujc2-history-2020130-2026365.csv'
DERIVED_HIST = OBS / 'macaujc2-history-2020130-2027001.csv'
TARGET, CUTOFF = 2027002, 2027001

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


# ------------------------------------------------------------------ 2027001 result rows
nums = [19, 34, 39, 27, 13, 28, 43]
zods_in = ['鼠', '鷄', '龍', '龍', '馬', '兔', '鼠']
assert len(nums) == 7 and all(1 <= n <= 49 for n in nums)
assert zods_in == [N2Z26[n] for n in nums], 'number-zodiac pairs disagree with the 2026 map'
assert len(set(nums)) == 7 and len(set(zods_in)) == 5, '2027001 is K=5: identities 鼠/鷄/龍/馬/兔, 龍 on two balls (39, 27), special 43鼠 (same identity as ball 1)'

shot = OBS / 'archive' / '2027002-sources' / '2027001-result-user-screenshot.png'
shot.parent.mkdir(parents=True, exist_ok=True)
assert shot.exists(), 'archive the user screenshot first'

raw = list(csv.DictReader(BASE_CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(raw) == 1096 and raw[-1]['period'] == '2026365'
fn = list(raw[0].keys())
row = {'period': '2027001', 'date': '2027-01-01',
       'source': 'user_provided_screenshot_third_party_history_agreed',
       **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
       **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
       'distinct_zodiacs': '5', 'repeat_extra_balls': '2'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=fn, lineterminator='\n')
w.writeheader()
for r in raw + [row]:
    w.writerow({k: r.get(k, '') for k in fn})
DERIVED_CSV.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines()))) == 1097

hraw = list(csv.DictReader(BASE_HIST.read_text(encoding='utf-8-sig').splitlines()))
assert len(hraw) == 2416 and hraw[-1]['period'] == '2026365'
hfn = list(hraw[0].keys())
hrow = {'period': '2027001', 'draw_time': '2027-01-01 21:32:32',
        **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
        **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
        'distinct_zodiacs': '5', 'repeat_extra_balls': '2'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=hfn, lineterminator='\n')
w.writeheader()
for r in hraw + [hrow]:
    w.writerow({k: r.get(k, '') for k in hfn})
DERIVED_HIST.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))) == 2417

dumpj(OBS / '2027002-source-001.json', {
    'schema_version': '2027002-user-source-record-v1',
    'record_type': 'user_provided_draw_screenshot_transcription',
    'period': CUTOFF, 'date': '2027-01-01',
    'draw_datetime_from_third_party_endpoint': '2027-01-01 21:32:32',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'six_main_numbers': nums[:6], 'special_number': nums[6],
    'distinct_zodiacs': sorted(set(zods_in)), 'distinct_identity_count': 5,
    'repeat_note': 'Seven balls carry five distinct identities (鼠，鷄，龍，馬，兔）, so K=5 and repeat_extra_balls=2; 龍 occupies two main balls (39, 27) and the special 43鼠 repeats ball 1. This is the first 2027-numbered issue (366th in sequence) and still uses the 2026 CNY code map (13馬）. 2027001 follows the K=6 draw at 365.',
    'screenshot_path': 'observations/archive/2027002-sources/2027001-result-user-screenshot.png',
    'screenshot_sha256': sha(shot),
    'independent_verification': ('not an official or regulatory certification. The third-party yearly history '
                                 'endpoint (history.macaumarksix.com/history/macaujc2/y/2027) lists issue 2027001 with '
                                 'openTime 2027-01-01 21:32:32 and openCode 19,34,39,27,13,28,43; see '
                                 '2027002-source-crosscheck.json. Same third-party lineage as the repository history '
                                 'file, so this is agreement inside one lineage, not two independent confirmations.'),
    'notes': ('User screenshot shows issue 2027001 and seven number/zodiac pairs 19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠; '
              'the image has no visible draw time; the time is taken from the endpoint. All seven number-zodiac pairs match the project 2026 map.'),
})
dumpj(OBS / '2027002-source-crosscheck.json', {
    'schema_version': '2027002-source-crosscheck-v1', 'period': CUTOFF, 'checked_on_utc': '2027-01-01',
    'screenshot_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': ['鼠', '鷄', '龍', '龍', '馬', '兔', '鼠']},
    'endpoints': [{'name': 'history.macaumarksix.com macaujc2 yearly history (2026)',
                   'url': 'https://history.macaumarksix.com/history/macaujc2/y/2027',
                   'observed_issue': 2027001, 'observed_datetime': '2027-01-01 21:32:32',
                   'observed_open_code': '19,34,39,27,13,28,43', 'observed_zodiacs': '鼠,鷄,龍,龍,馬,兔,鼠',
                   'matches_screenshot': True}],
    'conclusion': ('Screenshot and the third-party yearly endpoint agree on ordered numbers and zodiac labels; the '
                   'endpoint also supplies the draw time, which the screenshot does not show. Same lineage as the '
                   'repository history file; not official/regulatory certification.'),
    'not_used_for_selection': True,
})
(OBS / '2027002-user-input-audit.csv').write_text(
    'period,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
    '2027001,yes (2027001 printed on the image),no (endpoint gives 2027-01-01 21:32:32),'
    '"19鼠,34鷄,39龍,27龍,13馬,28兔 + 43鼠",all seven number-zodiac pairs match the project 2026 map,'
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


P, B, IDS, CNTS = load(DERIVED_CSV)        # 2026 slice, 1094 rows
LP, LB, LIDS, LCNTS = load(DERIVED_HIST)   # long history, 2414 rows
N, NL = len(IDS), len(LIDS)
T, LT = N - 1, NL - 1
assert P[T] == CUTOFF and LP[LT] == CUTOFF and len(IDS[T]) == 5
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


# ------------------------------------------------------------------ manual 366 settlement (drawn as 2027001; machine candidate superseded pre-draw)
prev_ids = IDS[T - 1]
rep_from_prev = sorted(IDS[T] & prev_ids)
man366 = json.loads((OBS / '2026366-manual-revision.json').read_text(encoding='utf-8'))
sprev = man366['selection']
machine366 = json.loads((OBS / '2026366-candidate.json').read_text(encoding='utf-8'))['selection']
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
    'schema_version': '2027001-manual-settlement-v1',
    'target_period': CUTOFF, 'record_type': 'append-only settlement of the manual 366 list (drawn as issue 2027001)',
    'source_record_path': 'observations/2027002-source-001.json',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'distinct_identities': sorted(IDS[T]), 'distinct_identity_count': len(IDS[T]),
    'K': 5, 'repeat_extra_balls': 2,
    'previous_2026365_distinct_identities': sorted(prev_ids),
    'actual_repeated_identities_from_365': rep_from_prev,
    'actual_repeated_identity_count_from_365': len(rep_from_prev),
    'candidate_version_scored': 'observations/2026366-manual-revision.json (manual selection)',
    'settlement': score(sprev),
    'machine_counterfactual_superseded_list': score(machine366),
    'version_boundary': {
        'candidate_version_scored': 'observations/2026366-manual-revision.json (manual selection; the revision-7 machine candidate in 2026366-candidate.json was superseded before the draw and retained for audit)',
        'original_preregistration_for_2027001': 'none created; the manual list was exploratory, post hoc and pre-draw by instruction of 2027-01-01',
        'note': 'No 366 manual revision record, machine candidate, freeze record, audit, report or SHA list is rewritten here. Earlier settlements stand as published.',
    },
    'interpretation': ('Manual Top 鷄 HIT (34鷄 main), pair 鷄＋狗 1/2, triple 鷄＋馬＋龍 COMPLETE 3/3. '
                       'Display 3/5 identities （鷄，馬，龍） and 4/21 codes [13, 27, 34, 39] against uniform '
                       'expectations of 3.00 codes and 2.4408 identities; pool 4/6 identities and 5/25 codes '
                       'against 3.57; reserve 兔 HIT (28兔）. D=虎 missed, so the D slot stands at 21 hits in '
                       '46 lists. The only identity drawn entirely outside the pool was 鼠 (19 main + 43 '
                       'special). Miss analysis: the three rebound picks worked （鷄 gap-2 Top hit; 龍 after '
                       'three absences drew two balls as the triple member; 兔 gap-2 reserve hit; plus '
                       'five-code 馬 returning after one absence at B); the two continuity bets failed (A=狗， '
                       'already missed at 365 as the machine A, missed again and is now gap-2; D=虎， the '
                       'momentum pick after three balls plus the 365 special, was absent). 鼠， the sole '
                       'pool-outside identity, was excluded by a blanket just-drawn exclusion even though its '
                       'profile (just-returned double-ball at 365) argued for repetition more than the other '
                       'just-drawn identities. Machine counterfactual (the superseded revision-7 list '
                       '馬牛虎蛇鼠＋狗 scored on the same draw, diagnostic only): Top馬 hit, pair 1/2, triple '
                       '1/3, display 2/5, pool 2/6 - one column against the manual list\'s two (Top + triple). '
                       'Strategy update (manual method v2, recorded in 2027002-manual-revision.json): keep '
                       'the rebound weighting; cap momentum bets at one identity in the D slot; distinguish '
                       'just-drawn identities by type instead of blanket exclusion; do not chase '
                       'back-to-back special-ball heat. The result is K=5 after the K=6 draw at 365.'),
    'source_caveat': ('User screenshot (issue printed; numbers and zodiac labels; no draw time visible) plus one '
                      'third-party yearly history endpoint of the same lineage as the repository history file; '
                      'neither is official certification.'),
}
dumpj(OBS / '2027001-settlement.json', settlement)

# ------------------------------------------------------------------ 2027002 state & ranking (machine reference; manual selection supersedes pre-draw)
# Standing rule set: revision-7 unified tier ordering on every previous-K state,
# EXCEPT that on a K=4 previous draw revision 8 substitutes the after-K4
# broad-class ordering (see observations/2026361-revision8-correction.json).
# The previous draw here (2027001) is K=5, so the unified ordering applies and the
# K4 branch is dormant. No new machine revision this cycle. Per the user's
# standing instruction the published list is manual; this machine candidate
# is the auditable reference, superseded pre-draw by 2027002-manual-revision.json.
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
K6ev = [t for t in SAME if len(LIDS[t]) == 6]
K7ev = [t for t in SAME if len(LIDS[t]) == 7]
REPLAYS = {}
for _nm, _ev in (('all', SAME), ('after_K4', K4ev), ('after_K6', K6ev), ('after_K7', K7ev)):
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

# Implementation check retained from earlier cycles: revision-6 order at the
# 360 cutoff reproduces the published 2026361 display exactly.
_t360 = LP.index(2026360)
_cf_disp = rev6_order(_t360)[:5]
assert _cf_disp == ['馬', '猴', '鼠', '牛', '蛇'], _cf_disp

state = {}
for z in Z:
    k = klass(z, LT)
    state[z] = {'class': k, 'subklass': subklass(z, LT), 'subklass2': subklass2(z, LT), 'subklass3': subklass3(z, LT),
                'class_rate': table[k]['rate'],
                'tier': tier_eff(z, LT), 'tier_name': TIER_NAME[tier_eff(z, LT)],
                'own_4code_base_rate': own(z, LT), 'streak': streak(z, LT), 'gap': gap(z, LT),
                'absence_len': absence_len(z, LT), 'retgap': retgap(z, LT),
                'freq10': freq(z, LT, 10), 'freq20': freq(z, LT, 20), 'freq30': freq(z, LT, 30),
                'balls_in_2027001': LCNTS[LT][z], 'code_count_2026': KL[z], 'in_2027001': z in IDS[T]}
assert len(LIDS[LT]) == 5, 'previous draw is K=5; revision-7 unified ordering applies (revision-8 K4 branch dormant at this cutoff)'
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
assert order[:6] == ['馬', '鼠', '牛', '虎', '蛇', '羊'], order
assert (top, A, B_, C, D) == ('馬', '鼠', '牛', '虎', '蛇')
assert (pair, triple) == (['馬', '鼠'], ['馬', '牛', '虎'])
assert display_codes == [1, 2, 5, 6, 7, 13, 14, 17, 18, 19, 25, 26, 29, 30, 31, 37, 38, 41, 42, 43, 49]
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


layout_cur = layout_pack('revision-7 unified sub-order: Top 单肖; pair 馬＋鼠; triple 馬＋牛＋虎（2027002 机器参考布局）',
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
    'shared_A_risk': ('Standing layout (revisions 3-8): pair 馬＋鼠 and triple 馬＋牛＋虎 both '
                      'contain the Top 馬, so a 馬 miss empties all three columns (layout P(zero) in the '
                      'layout baselines) - kept deliberately in the machine reference: across 52 published '
                      'lists the revision-3 layout completes more columns than revision 2 while zeroing '
                      'more lists. A=鼠 is the tier-2 streak2p_multi head (streak 2, two balls at 2027001). '
                      'B=牛 and C=虎 are tier-2 gap1 (absent at 2027001 after streaks). D=蛇 is tier-2 gap1. '
                      'NOTE: per standing user instruction the published 2027002 list is manual; this '
                      'machine candidate is superseded pre-draw (see 2027002-manual-revision.json).'),
    'selection_rule': (f'Standing rule set (revision 7 unified ordering; revision-8 K=4 branch dormant '
                       f'because the previous draw is K=5; records in 2026361-strategy-correction.json and '
                       f'2026361-revision8-correction.json), run on the 2417-row history (2410 same-era '
                       f'transitions): code map rebuilt per Chinese-New-Year era from the data; five-code '
                       f'sign 馬 in era 6. UNIFIED tier ordering: (tier, subklass3 rate desc, streak>=3-capped '
                       f'desc, previous balls asc, absence length asc, page order), with five_absent gap>=3 '
                       f'placed in tier 2. Subklass3 rates now: five_present {sub3_rates["five_present"]:.4f}, '
                       f'fiveabs_gap1 {sub3_rates["fiveabs_gap1"]:.4f}, streak2p_single '
                       f'{sub3_rates["streak2p_single"]:.4f} > streak2p_multi {sub3_rates["streak2p_multi"]:.4f} > '
                       f's1ret1 {sub3_rates["s1ret1"]:.4f} > gap1 {sub3_rates["gap1"]:.4f} > s1ret2p '
                       f'{sub3_rates["s1ret2p"]:.4f} > gap2_3 {sub3_rates["gap2_3"]:.4f} > gap4p '
                       f'{sub3_rates["gap4p"]:.4f} (in-sample). At this cutoff 馬 is five_present ( tier 0, streak 1), '
                       f'tier 2 is headed by streak2p_multi 鼠， then the gap1 group in page order （牛，虎，蛇，羊，猴）, '
                       f'then s1ret2p 兔/鷄/龍； tier 3 holds 狗 (gap2) and tier 4 豬 (gap4). '
                       f'Replay honesty: revision-7 measures '
                       f'{REPLAYS["all"]["rev7"]["mean"]:.4f} vs revision-6 {REPLAYS["all"]["rev6"]["mean"]:.4f} vs '
                       f'uniform {REPLAYS["all"]["rev7"]["null"]:.4f} over {len(SAME)} transitions; after K7 '
                       f'{REPLAYS["after_K7"]["rev7"]["mean"]:.4f} vs uniform '
                       f'{REPLAYS["after_K7"]["rev7"]["null"]:.4f} (halves '
                       f'{REPLAYS["after_K7_halves"]["rev7_early"]["diff"]:+.4f}/'
                       f'{REPLAYS["after_K7_halves"]["rev7_late"]["diff"]:+.4f}, in-sample descriptive); after '
                       f'K4 the unified ordering remains below the null '
                       f'({REPLAYS["after_K4"]["rev7"]["mean"]:.4f} vs {REPLAYS["after_K4"]["rev7"]["null"]:.4f}) '
                       f'which is why the revision-8 K4 branch exists - dormant here. After K6 the unified ordering '
                       f'measures {REPLAYS["after_K6"]["rev7"]["mean"]:.4f} vs uniform {REPLAYS["after_K6"]["rev7"]["null"]:.4f} '
                       f'on {REPLAYS["after_K6"]["rev7"]["n"]} transitions, and identity persistence after K6 is not below '
                       f'the absent rate, so no K4-style artifact branch applies at this K=6 cutoff (the '
                       f'post-hoc cross-half demotion measures negative after K6 and was rejected in the probe). '
                       f'Market dimensions '
                       f'audited and NOT used (freq windows, pet/wild, five-element, clash pairs, number '
                       f'structure, folk partitions), retested on 2410 transitions this cycle; see the audit. '
                       f'Layout pair=Top+A, triple=Top+B+C (52-list counterfactual in the audit). '
                       f'Exploratory, post hoc, not preregistered; no predictive edge claimed.'),
    'structure_note': ('Machine reference display = 馬 (five_present, tier 0) plus 鼠 (tier-2 '
                       'streak2p_multi head: two balls in both 365 and 2027001), 牛/虎/蛇 (tier-2 gap1). '
                       'Reserve 羊 (gap1). Overlap with the previous draw (2027001) is two identities '
                       '（馬，鼠）. This machine candidate is retained for audit only; the published '
                       '2027002 list is the manual selection (2027002-manual-revision.json) per the '
                       'standing user instruction. Category mix (disclosed, machine reference): display '
                       '家禽 馬/牛， 野兽 鼠/虎/蛇； reserve 羊 is 家禽.'),
    'slot_note': ('Top 馬 is separate from A-D. A=鼠, B=牛, C=虎, D=蛇; columns: pair = Top+A = '
                  '馬＋鼠; triple = Top+B+C = 馬＋牛＋虎. The D slot 蛇 is display-only. (Machine reference; '
                  'the published list is manual.)'),
    'why_this_differs_from_manual366': ('The manual 366 list (drawn as 2027001) completed Top + triple: '
                                     'Top 鷄 hit, display 3/5, reserve 兔 hit. This machine reference for '
                                     '2027002 differs by construction (revision-7 unified ordering at a '
                                     'K=5 cutoff): vs the manual 366 display it keeps 馬，虎； drops 鷄，狗，龍； '
                                     'adds 鼠，牛，蛇； reserve 羊 vs 兔. The published 2027002 list is manual '
                                     '(see 2027002-manual-revision.json); this candidate is the reference.'),
    'changes_vs_manual366': {
        'basis': 'Machine reference: revision-7 unified ordering (previous draw K=5; revision-8 K4 branch dormant). Compared with the manual 366 list scored above; the published 2027002 list is manual.',
        'kept_in_display': ['馬', '虎'],
        'dropped_from_display': ['鷄', '狗', '龍'],
        'added_to_display': ['鼠', '牛', '蛇'],
        'pair_changed_from': sprev['pair_zodiacs'], 'pair_changed_to': pair,
        'triple_changed_from': sprev['triple_zodiacs'], 'triple_changed_to': triple,
        'reserve_changed_from': sprev['reserve_zodiacs'], 'reserve_changed_to': reserve,
        'layout_changed_from': 'pair=Top+A, triple=Top+B+C (manual 366 list, kept as slot semantics)',
        'layout_changed_to': 'pair=Top+A, triple=Top+B+C (unchanged layout; machine reference on this K5 cutoff)'
    },
}


candidate = {
    'schema_version': '2027002-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026366-all7-draws.csv', 'base_sha256': sha(BASE_CSV), 'base_rows': 1096,
        'derived_path': 'observations/2027002-all7-draws.csv', 'derived_sha256': sha(DERIVED_CSV),
        'derived_rows': 1097,
        'long_history_base_path': 'observations/macaujc2-history-2020130-2026365.csv',
        'long_history_base_sha256': sha(BASE_HIST), 'long_history_base_rows': 2416,
        'long_history_path': 'observations/macaujc2-history-2020130-2027001.csv',
        'long_history_sha256': sha(DERIVED_HIST), 'long_history_rows': 2417, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2027002-source-001.json',
        'prior_candidate_path': 'observations/2026366-manual-revision.json',
        'prior_candidate_sha256': sha(OBS / '2026366-manual-revision.json'),
    },
    'source_status': {
        'latest_draw': ('user screenshot (19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠; issue 2027001 printed, no draw time) '
                        'cross-checked against one third-party yearly history endpoint of the same lineage as the '
                        'repository history file, which gives 2027-01-01 21:32:32'),
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn at publication time',
    },
    'selection': sel,
    'universe_number_map_2026': CODE,
    'layout_uniform': {'current': layout_cur, 'prior_coverage_layout': layout_prior},
    'expected_identity_hits_uniform': e_ids,
    'limitations': [
        'Exploratory list, not a probability claim, not a guarantee, and not a preregistered model.',
        f'Class and subklass3 rates are estimated in-sample on the same 2417-row history that produces the ranking; they carry no out-of-sample status. Revision-7 replay over {len(SAME)} transitions measures {REPLAYS["all"]["rev7"]["mean"]:.4f} vs revision-6 {REPLAYS["all"]["rev6"]["mean"]:.4f} vs rev3-page {_walk["rule_page_tiebreak_mean"]:.4f} vs own-base {_walk["rule_mean"]:.4f} vs uniform {REPLAYS["all"]["rev7"]["null"]:.4f}; all ordering differences are inside noise and no predictive edge is claimed.',
        f'This cutoff is a K=5 state (2027001 drew five identities), so the revision-7 unified ordering applies to this machine reference and the revision-8 K4 branch is dormant; per standing user instruction the published 2027002 list is manual (method v2) and this machine candidate is superseded pre-draw. For reference, after K4 the unified ordering still measures below the null ({REPLAYS["after_K4"]["rev7"]["mean"]:.4f} vs uniform {REPLAYS["after_K4"]["rev7"]["null"]:.4f} on {REPLAYS["after_K4"]["rev7"]["n"]} transitions) - that is precisely why the revision-8 branch exists for K4 states.',
        f'After K7 the revision-7 replay measures {REPLAYS["after_K7"]["rev7"]["mean"]:.4f} vs uniform {REPLAYS["after_K7"]["rev7"]["null"]:.4f} (halves {REPLAYS["after_K7_halves"]["rev7_early"]["diff"]:+.4f}/{REPLAYS["after_K7_halves"]["rev7_late"]["diff"]:+.4f}) - in-sample descriptive only (class rates estimated on the replayed history), not an out-of-sample edge. The five-code top slot is a structural 5/49 vs 4/49 code-count advantage (pooled five-code presence {five_pooled["rate"]:.4f} vs structural {P5:.4f}).',
        'Market dimensions (frequency windows 10/20/30, omission chasing, pet/wild, five-element, clash pairs, previous-draw odd/big/wave structure, and the folk partitions 天肖/地肖， 阴阳肖， 单笔/双笔， 红蓝绿肖， 吉美/凶丑， 黑中白边， 男女肖， 季节组， 三合/六合 with market-source definitions) were audited on the same history (retested on 2410 transitions this cycle) and measure flat (see multi_dim_market_audit in the audit file); they are disclosed, not used for ordering. Category mix is stated, not optimized.',
        'The 2027001 result comes from a user screenshot (issue printed, no draw time visible) and one third-party endpoint of the same lineage as the repository history file; neither is official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule: the manual 366 list completed Top+triple at 2027001 (display 3/5) after the machine Top miss at 365, and no method change follows from any one period alone; manual method v2 was adopted from the 366 miss analysis, not from the hit alone.',
    ],
    'tier_table_after_2027001': {z: {'class': state[z]['class'], 'subklass': state[z]['subklass'],
                                     'subklass2': state[z]['subklass2'], 'subklass3': state[z]['subklass3'],
                                     'retgap': state[z]['retgap'],
                                     'tier': state[z]['tier'], 'tier_name': state[z]['tier_name'],
                                     'streak': state[z]['streak'], 'absence_len': state[z]['absence_len'],
                                     'balls_in_2027001': state[z]['balls_in_2027001'],
                                     'own_4code_base_rate': state[z]['own_4code_base_rate']} for z in order},
}
dumpj(OBS / '2027002-candidate.json', candidate)
dumpj(OBS / '2027002-freeze-record.json', {
    'schema_version': '2027002-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'pre-result candidate freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial', 'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': ('User supplied the 2027001 result (K=5) and asked for miss analysis, '
                                      'strategy update and the next prediction. Machine reference built under '
                                      'the standing rule set (revision-7 unified ordering; revision-8 K4 '
                                      'branch dormant on this K5 cutoff); the published list is the manual '
                                      'selection in 2027002-manual-revision.json (method v2), which '
                                      'supersedes this machine candidate pre-draw.'),
    'target_draw_status': 'Assumed not yet drawn at publication time; not a trusted timestamp.',
    'candidate_path': 'observations/2027002-candidate.json',
    'input_sha256': sha(DERIVED_CSV), 'selection': sel,
})

# No new strategy correction this cycle: the standing rule set (revision 7
# unified ordering + revision-8 K=4 branch) is unchanged. The governing
# correction records are observations/2026361-strategy-correction.json
# (revision 7) and observations/2026361-revision8-correction.json (revision 8).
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
    _k0 = int(k)
    if _k0 not in LP or LP.index(_k0) + 1 >= len(LP):
        continue
    t5 = LP[LP.index(_k0) + 1]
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
    tp = LP.index(d['period']) - 1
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
    tp = LP.index(d['period']) - 1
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
    _k0 = int(k)
    if _k0 not in LP or LP.index(_k0) + 1 >= len(LP):
        continue
    tgt = LP[LP.index(_k0) + 1]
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
          blk(2026358, 2026358), blk(2026359, 2026359), blk(2026360, 2026360), blk(2026361, 2026361), blk(2026362, 2026362), blk(2026363, 2026363), blk(2026364, 2026364), blk(2026365, 2026365), blk(2027001, 2027001)]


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
    'interpretation': ('Market dimensions measured on the same 2410 same-era transitions: (1) omission - presence '
                       'rates decline with gap (continuous rates in continuous_omission); (2) frequency '
                       'windows (freq10/20/30) measure flat once the state is accounted for; (3) pet/wild and '
                       'five-element categories carry no signal beyond state; (4) clash pairs anti-correlate '
                       'only through absence itself; (5) previous-draw odd/big/wave structure does not predict '
                       'identity presence beyond state; (6) the ten folk partitions (天肖/地肖， 阴阳肖， '
                       '单笔/双笔， 红蓝绿肖， 吉美/凶丑， 黑中白边， 男女肖， 季节组， 三合/六合） measure flat - '
                       'all spreads within noise and unchanged in kind from earlier cycles. None of these is '
                       'used for ordering; they are disclosed as audit dimensions.'),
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
    f'misses, broken at 360 when D=蛇 hit, missed at 361, hit at 362 when D=牛 drew, hit at 363 when D=鼠 '
    f'drew as the special, hit again at 364 when D=牛 drew as the special, missed at 365 when D=兔 was '
    f'absent, missed again at 366 (drawn as 2027001) when D=虎 was absent). 361 (revision-6 first period) '
    f'completed NO column (Top 馬 missed). 362 (revision-8 first period) completed TWO columns (Top and pair '
    f'馬＋鷄）. 363 and 364 (revision-7 unified) completed ONE column each (Top 馬 hit; 363 on three balls, '
    f'364 on one; displays 2/5 both periods, reserves missed, pools outside 兔/鷄/狗 and 虎/蛇/狗 '
    f'respectively). 365 (revision-7 unified) completed NO column (Top 馬 missed; pair 馬＋狗 0/2; triple '
    f'馬＋牛＋鼠 2/3; display 2/5 ［牛，鼠］, reserve 鷄 missed, pool outside 猴/羊/虎/蛇）. 366 (manual selection, '
    f'drawn as 2027001) completed TWO columns (Top 鷄 and triple 鷄＋馬＋龍； pair 1/2; display 3/5, reserve 兔 '
    f'hit, pool outside 鼠 only; 狗 and 虎 missed as continuity bets; the superseded machine list would have '
    f'completed one column (Top馬） on the same draw). The 2027001 result was K=5 after the K=6 draw at 365. '
    f'The 52-list counterfactual shows the revision-3 layout keeping its tradeoff (see layout_counterfactual). '
    f'The machine rule set (revision-7 unified ordering + revision-8 K4 branch) is unchanged as the audit '
    f'reference and the K4 branch is dormant on this K=5 cutoff; the published list is manual (method v2, '
    f'see 2027002-manual-revision.json); folk partitions and freq windows stay audit-only.')
audit = {
    'schema_version': '2027002-analysis-audit-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'is_original_preregistration': False,
    'conditioning_note': 'All rates are conditional descriptions of the same history that produced the selection; they are not out-of-sample evidence.',
    'datasets': {
        'short_2026': {'path': 'observations/2026366-all7-draws.csv', 'rows': N, 'sha256': sha(DERIVED_CSV)},
        'long_history': {'path': 'observations/macaujc2-history-2020130-2027001.csv', 'rows': NL,
                         'sha256': sha(DERIVED_HIST), 'same_era_transitions': len(SAME)},
    },
    'era_map_from_data': [{'era': k, 'first_period': LP[e['rows'][0]], 'last_period': LP[e['rows'][-1]],
                           'rows': len(e['rows']), 'five_code_zodiac': e['five_code_zodiac'],
                           'code_map': CODE_BY_ERA[k]} for k, e in enumerate(eras)],
    'class_table_era_corrected': {c: {k: (round(v, 4) if isinstance(v, float) else v)
                                       for k, v in table[c].items()} for c in CLS},
    'five_code_pooled': {k: (round(v, 4) if isinstance(v, float) else v) for k, v in five_pooled.items()},
    'own_4code_base_rate': {z: {'rate': round(own_all(z)['rate'], 4), 'rows': own_all(z)['rows']} for z in Z},
    'state_after_2027001': {z: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in state[z].items()}
                            for z in Z},
    'ranking_at_2027002': [{'rank': i + 1, 'zodiac': z, 'tier': state[z]['tier'],
                            'tier_name': state[z]['tier_name'], 'class': state[z]['class'],
                            'subklass': state[z]['subklass'], 'subklass_rate': round(sub_rates[state[z]['subklass']], 4),
                            'subklass2': state[z]['subklass2'], 'subklass2_rate': round(sub2_rates[state[z]['subklass2']], 4),
                            'subklass3': state[z]['subklass3'], 'subklass3_rate': round(sub3_rates[state[z]['subklass3']], 4),
                            'retgap': state[z]['retgap'],
                            'class_rate': round(state[z]['class_rate'], 4),
                            'streak': state[z]['streak'], 'absence_len': state[z]['absence_len'],
                            'balls_in_2027001': state[z]['balls_in_2027001'],
                            'freq10': state[z]['freq10'], 'freq20': state[z]['freq20'], 'freq30': state[z]['freq30'],
                            'own_4code_base_rate': round(state[z]['own_4code_base_rate'], 4),
                            'code_count_2026': KL[z]} for i, z in enumerate(order)],
    'walk_forward': {'transitions': len(SAME), 'rule_mean_ownbase_tiebreak': round(_walk['rule_mean'], 4),
                     'rule_last300': round(_walk['rule_last300'], 4),
                     'rule_mean_page_tiebreak': round(_walk['rule_page_tiebreak_mean'], 4),
                     'uniform_null_mean': round(_walk['uniform_null_mean'], 4),
                     'note': (f'Rebuilt forward from the 2417-row history ({len(SAME)} same-era transitions). '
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
    'expected_identities_hit_2027001': {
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
        'After K=4 no ordering measures anything (rev7/rev6/rev5/rev3page/pagefill/own-base all on the uniform null, halves flip); this cutoff is a K=5 state and the published list is manual (method v2), so no ordering edge is claimed for the 2027002 list beyond descriptive rates; the revision-4 pagefill branch stays retired.',
        'Market dimensions (freq10/20/30 windows, pet/wild, five-element, clash pairs, previous-draw number structure, folk partitions 天肖/地肖/阴阳/单笔双笔/红蓝绿/吉美凶丑/黑中白边/男女/季节/三合/六合） measure flat on this history (retested on 2410 transitions) and are audit dimensions only, not ordering inputs (multi_dim_market_audit).',
        f'The revision-2 D-slot record missed {sum(1 for r in d_records if not r["D_in_next"])}/{len(d_records)} lists (354-359 six straight misses, broken at 360, missed at 361, hit at 362, hit at 363, hit again at 364, missed at 365, missed at 366/2027001); slot-position audit: D remains the weakest displayed position.',
    ],
}
dumpj(OBS / '2027002-analysis-audit.json', audit)
print('reanalysis ok; eras', len(eras), 'transitions', len(SAME))
print('2027001 result ZN', zods_in, 'K', settlement['K'])
print('2027001 manual settlement', json.dumps({k: settlement['settlement'][k] for k in
      ['top_hit', 'display_identity_hit_count', 'pair_identity_hit_count', 'triple_identity_hit_count',
       'display_number_hit_count', 'pool_identity_hit_count', 'pool_number_hit_count',
       'reserve_identity_hits', 'missed_identities']}, ensure_ascii=False))
print(f'tier slots ({len(recs5)} lists)', {k: (v[0], v[1]) for k, v in sorted(tier_counts.items())})
print('display slots', {k: (v[0], v[1]) for k, v in sorted(disp_slot_tiers.items())})
print('D-slot misses', [r['period'] for r in d_records if not r['D_in_next']], 'D hits', sum(1 for r in d_records if r['D_in_next']), '/', len(d_records))
print('finer splits', sub_table)
print('layout counterfactual', layout_counter)
print('REPLAYS K4', REPLAYS['after_K4'])
print('REPLAYS K7', REPLAYS['after_K7'])
print('2027002 rev7 order', order)
print('2027002 display', display, 'reserve', reserve, 'pair', pair, 'triple', triple, 'U', [ZN[z] for z in pool])
print('2027002 display codes', display_codes)
print('2027002 pool codes', pool_codes)
