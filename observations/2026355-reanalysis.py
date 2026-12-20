#!/usr/bin/env python3
"""Append the user-supplied 2026354 result, settle the published 2026354
candidate, audit why the recent hit rate has been low, and build the 2026355
candidate.  Nothing from an earlier release is rewritten.

Data口径: 2026354 is appended to the 1084-row all-7-draws file (-> 1085 rows)
and to the 2404-row long history (-> 2405 rows).  Same-year transition rates
are estimated on the long history (2405 rows, 2398 same-year transitions);
the short file is the 2026 slice used for the track record.
"""
import csv, io, json, math, statistics, hashlib, itertools
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE_CSV = OBS / '2026354-all7-draws.csv'
DERIVED_CSV = OBS / '2026355-all7-draws.csv'
BASE_HIST = OBS / 'macaujc2-history-2020130-2026353.csv'
DERIVED_HIST = OBS / 'macaujc2-history-2020130-2026354.csv'
TARGET, CUTOFF = 2026355, 2026354

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZN = {z: i for i, z in enumerate(Z)}
CODE = {'鼠': [7, 19, 31, 43], '牛': [6, 18, 30, 42], '虎': [5, 17, 29, 41], '兔': [4, 16, 28, 40],
        '龍': [3, 15, 27, 39], '蛇': [2, 14, 26, 38], '馬': [1, 13, 25, 37, 49], '羊': [12, 24, 36, 48],
        '猴': [11, 23, 35, 47], '鷄': [10, 22, 34, 46], '狗': [9, 21, 33, 45], '豬': [8, 20, 32, 44]}
KL = {z: len(v) for z, v in CODE.items()}
YF = {2020: '鼠', 2021: '牛', 2022: '虎', 2023: '兔', 2024: '龍', 2025: '蛇', 2026: '馬'}
N2Z26 = {n: z for z, ns in CODE.items() for n in ns}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dumpj(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def zfix(s):
    return '鷄' if s == '雞' else s


# ------------------------------------------------------------------ 354 result rows
nums = [6, 41, 2, 49, 23, 45, 24]
zods_in = ['牛', '虎', '蛇', '馬', '猴', '狗', '羊']
assert len(set(nums)) == 7 and all(1 <= n <= 49 for n in nums)
assert zods_in == [N2Z26[n] for n in nums]
assert len(set(zods_in)) == 7

raw = list(csv.DictReader(BASE_CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(raw) == 1084 and raw[-1]['period'] == '2026353'
fn = list(raw[0].keys())
assert all(f'ball_{i}' in fn and f'zodiac_{i}' in fn for i in range(1, 8))
row = {'period': '2026354', 'date': '2026-12-20',
       **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
       **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
       'distinct_zodiacs': '7', 'repeat_extra_balls': '0'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=fn, lineterminator='\n')
w.writeheader()
for r in raw + [row]:
    w.writerow({k: r.get(k, '') for k in fn})
DERIVED_CSV.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines()))) == 1085

hraw = list(csv.DictReader(BASE_HIST.read_text(encoding='utf-8-sig').splitlines()))
assert len(hraw) == 2404 and hraw[-1]['period'] == '2026353'
hfn = list(hraw[0].keys())
hrow = {'period': '2026354', 'draw_time': '2026-12-20 21:32:32',
        **{f'ball_{i}': str(nums[i - 1]) for i in range(1, 8)},
        **{f'zodiac_{i}': zods_in[i - 1] for i in range(1, 8)},
        'distinct_zodiacs': '7', 'repeat_extra_balls': '0'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=hfn, lineterminator='\n')
w.writeheader()
for r in hraw + [hrow]:
    w.writerow({k: r.get(k, '') for k in hfn})
DERIVED_HIST.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))) == 2405

SHOT = 'archive/2026355-sources/2026354-result-user-screenshot.png'
assert (OBS / SHOT).exists()
dumpj(OBS / '2026355-source-354.json', {
    'schema_version': '2026355-user-source-record-v1',
    'record_type': 'user_provided_draw_screenshot_transcription',
    'period': CUTOFF, 'date': '2026-12-20', 'draw_datetime_visible_in_image': '2026-12-20 21:32:32',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'six_main_numbers': nums[:6], 'special_number': nums[6],
    'distinct_zodiacs': sorted(zods_in), 'distinct_zodiac_count': 7,
    'screenshot_path': 'observations/' + SHOT, 'screenshot_sha256': sha(OBS / SHOT),
    'independent_verification': ('not an official or regulatory certification. The third-party yearly history '
                                 'endpoint (history.macaumarksix.com/history/macaujc2/y/2026) lists issue 2026354 with '
                                 'openTime 2026-12-20 21:32:32 and openCode 06,41,02,49,23,45,24; see '
                                 '2026355-source-crosscheck.json. Same third-party lineage as the repository history '
                                 'file, so this is agreement inside one lineage, not two independent confirmations.'),
    'notes': ('User screenshot visibly shows 第2026354期, 2026-12-20 21:32:32 and seven number/zodiac pairs '
              '06牛 41虎 02蛇 49馬 23猴 45狗 + 24羊. The 2026 code map was applied only as a consistency check.'),
})
dumpj(OBS / '2026355-source-crosscheck.json', {
    'schema_version': '2026355-source-crosscheck-v1', 'period': CUTOFF, 'checked_on_utc': '2026-12-20',
    'screenshot_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': zods_in},
    'endpoints': [{'name': 'history.macaumarksix.com macaujc2 yearly history (2026)',
                   'url': 'https://history.macaumarksix.com/history/macaujc2/y/2026',
                   'observed_issue': 2026354, 'observed_datetime': '2026-12-20 21:32:32',
                   'observed_open_code': '06,41,02,49,23,45,24', 'observed_zodiacs': '牛,虎,蛇,馬,猴,狗,羊',
                   'matches_screenshot': True}],
    'conclusion': ('Screenshot and the third-party yearly endpoint agree on issue, ordered numbers, zodiac labels '
                   'and draw time. Same lineage as the repository history file; not official/regulatory certification.'),
    'not_used_for_selection': True,
})
(OBS / '2026355-user-input-audit.csv').write_text(
    'period,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
    '2026354,yes,yes (2026-12-20 21:32:32),"06牛,41虎,02蛇,49馬,23猴,45狗 + 24羊",'
    'all seven number-zodiac pairs match the project 2026 map,'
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
        ID.append(set(zs))
        CNT.append(Counter(zs))
    return P, B, ID, CNT


P, B, IDS, CNTS = load(DERIVED_CSV)        # 2026 slice, 1085 rows
LP, LB, LIDS, LCNTS = load(DERIVED_HIST)   # long history, 2405 rows
N, NL = len(IDS), len(LIDS)
T, LT = N - 1, NL - 1
assert P[T] == CUTOFF and LP[LT] == CUTOFF and len(IDS[T]) == 7
assert all(a == b for a, b in zip(P, LP[-N:])), 'short file must be the tail of the long file'
SAME = [t for t in range(NL - 1) if LP[t] // 1000 == LP[t + 1] // 1000]
SAME26 = [t for t in range(N - 1) if P[t] // 1000 == P[t + 1] // 1000]


# ------------------------------------------------------------------ class machinery (long history)
def streak(z, t):
    s = 0
    while t >= 0 and z in LIDS[t]:
        s += 1
        t -= 1
    return s


def gap(z, t):
    g = 0
    while t >= 0 and z not in LIDS[t]:
        g += 1
        t -= 1
    return g


def rate(z, t, w):
    lo = max(0, t - w + 1)
    return sum(z in LIDS[u] for u in range(lo, t + 1)) / min(w, t + 1)


def klass(z, t):
    if z == YF[LP[t] // 1000]:
        return 'five_present' if z in LIDS[t] else 'five_absent'
    if z in LIDS[t]:
        return ('old4_streak2p' if streak(z, t) >= 2 else 'old4_streak1') + \
               ('_single' if LCNTS[t][z] == 1 else '_multi')
    g = gap(z, t)
    return 'new4_gap1' if g == 1 else ('new4_gap2_3' if g <= 3 else 'new4_gap4p')


cls_tab = defaultdict(lambda: [0, 0])
for t in SAME:
    for z in Z:
        cls_tab[klass(z, t)][0] += z in LIDS[t + 1]
        cls_tab[klass(z, t)][1] += 1
RATE = {k: v[0] / v[1] for k, v in cls_tab.items()}
half = {k: [[0, 0], [0, 0]] for k in cls_tab}
for t in SAME:
    h = 0 if t < SAME[len(SAME) // 2] else 1
    for z in Z:
        k = klass(z, t)
        half[k][h][0] += z in LIDS[t + 1]
        half[k][h][1] += 1
last100_t = SAME[-100:]
cls100 = defaultdict(lambda: [0, 0])
for t in last100_t:
    for z in Z:
        cls100[klass(z, t)][0] += z in LIDS[t + 1]
        cls100[klass(z, t)][1] += 1

# class rule order at any long index
def order_at(t):
    return sorted(Z, key=lambda z: (-RATE[klass(z, t)], -rate(z, t, 30), -rate(z, t, 50), ZN[z]))


# ------------------------------------------------------------------ structural joint probabilities
def uni_joint(S):
    codes = [KL[z] for z in S]
    n = len(codes)
    res = 0.0
    for r in range(n + 1):
        for idx in itertools.combinations(range(n), r):
            res += (-1) ** r * comb(49 - sum(codes[i] for i in idx), 7) / comb(49, 7)
    return res


def emp_joint(S):
    S = set(S)
    return sum(1 for t in SAME if S <= LIDS[t + 1]) / len(SAME)


# ------------------------------------------------------------------ 354 settlement
prev_ids = IDS[T - 1]
rep_from_353 = sorted(IDS[T] & prev_ids)
cand354 = json.loads((OBS / '2026354-candidate.json').read_text(encoding='utf-8'))
s354 = cand354['selection']
hit = set(nums)
bz = CNTS[T]


def score(sel):
    d = sel['display_zodiacs']; pc = sel['universe_codes_sorted']; dc = sel['display_codes_sorted']
    return {
        'top_zodiac': sel['top_zodiac'], 'top_hit': sel['top_zodiac'] in IDS[T],
        'top_ball_hits': bz.get(sel['top_zodiac'], 0),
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
    }


settlement354 = {
    'schema_version': '2026354-postdraw-settlement-v1',
    'target_period': CUTOFF, 'record_type': 'append-only settlement of the published 2026354 candidate',
    'source_record_path': 'observations/2026355-source-354.json',
    'numbers_ordered': nums, 'zodiacs_ordered': zods_in,
    'distinct_identities': sorted(IDS[T]), 'distinct_identity_count': len(IDS[T]),
    'previous_2026353_distinct_identities': sorted(prev_ids),
    'actual_repeated_identities_from_353': rep_from_353,
    'actual_repeated_identity_count_from_353': len(rep_from_353),
    'candidate_version_scored': 'observations/2026354-candidate.json',
    'settlement': score(s354),
    'version_boundary': {
        'candidate_version_scored': 'observations/2026354-candidate.json',
        'original_preregistration_for_354': 'none created; the 354 list was exploratory and post hoc',
        'note': 'No 354 candidate, freeze record, audit, report or SHA list is rewritten by this settlement.',
    },
    'interpretation': ('Top 馬 hit (1 ball, 49). Pair 鷄＋鼠 missed both. Triple 鷄＋羊＋兔 got only 羊. Display 2/5 '
                       'identities (馬, 羊) and 2/21 codes (24, 49) against a uniform expectation of 3.00; pool 3/6 '
                       'identities (馬, 羊, 蛇) and 3/25 codes against 3.57. 354 was K=7 with no repeated ball and '
                       'repeated only 牛 and 狗 from 353, so the 3-old/2-new display convention again did not match '
                       'the actual repeat count (third consecutive period at 2).'),
    'source_caveat': ('User screenshot with visible issue and datetime, plus one third-party yearly history endpoint '
                      'of the same lineage as the repository history file; neither is official certification.'),
}
dumpj(OBS / '2026354-settlement.json', settlement354)

# ------------------------------------------------------------------ 355 state & ranking
state = {}
for z in Z:
    k = klass(z, LT)
    state[z] = {'class': k, 'class_rate': RATE[k], 'streak': streak(z, LT), 'gap': gap(z, LT),
                'rate30': rate(z, LT, 30), 'rate50': rate(z, LT, 50), 'rate100': rate(z, LT, 100),
                'code_count_2026': KL[z], 'in_2026354': z in IDS[T]}
order = order_at(LT)
display = order[:5]
reserve = [order[5]]
pool = display + reserve
top, A, B_, C, D = display
pair = [A, B_]
triple = [A, C, D]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert order[:6] == ['馬', '狗', '牛', '鷄', '鼠', '兔'], order
assert (top, A, B_, C, D) == ('馬', '狗', '牛', '鷄', '鼠')
assert (pair, triple) == (['狗', '牛'], ['狗', '鷄', '鼠'])
assert len(display_codes) == 21 and len(pool_codes) == 25
assert display_codes == [1, 6, 7, 9, 10, 13, 18, 19, 21, 22, 25, 30, 31, 33, 34, 37, 42, 43, 45, 46, 49]
assert pool_codes == [1, 4, 6, 7, 9, 10, 13, 16, 18, 19, 21, 22, 25, 28, 30, 31, 33, 34, 37, 40, 42, 43, 45, 46, 49]


def layout(top_z, pair_z, triple_z, label):
    cols = [{top_z}, set(pair_z), set(triple_z)]
    dp = {(0, 0): 1}
    for idx, z in enumerate(Z):
        k = KL[z]
        nxt = {}
        for (used, mask), ways in dp.items():
            for take in range(min(k, 7 - used) + 1):
                key = (used + take, mask | ((1 << idx) if take else 0))
                nxt[key] = nxt.get(key, 0) + ways * comb(k, take)
        dp = nxt
    hist = {i: 0 for i in range(4)}
    for (used, mask), ways in dp.items():
        if used != 7:
            continue
        done = [(mask & sum(1 << ZN[z] for z in c)) == sum(1 << ZN[z] for z in c) for c in cols]
        hist[sum(done)] += ways
    den = comb(49, 7)
    return {'label': label, 'top': top_z, 'pair': pair_z, 'triple': triple_z,
            'uniform_complete_columns_distribution': {str(k): round(v / den, 6) for k, v in hist.items()},
            'uniform_expected_columns': round(sum(k * v for k, v in hist.items()) / den, 4),
            'uniform_P_any_column': round(1 - hist[0] / den, 4),
            'uniform_P_all_three': round(hist[3] / den, 4),
            'empirical_P_top': round(emp_joint([top_z]), 4), 'empirical_P_pair': round(emp_joint(pair_z), 4),
            'empirical_P_triple': round(emp_joint(triple_z), 4),
            'empirical_expected_columns': round(emp_joint([top_z]) + emp_joint(pair_z) + emp_joint(triple_z), 4),
            'uniform_P_top': round(uni_joint([top_z]), 4), 'uniform_P_pair': round(uni_joint(pair_z), 4),
            'uniform_P_triple': round(uni_joint(triple_z), 4)}


layouts = [
    layout(top, pair, triple, 'coverage: Top 馬 separate; pair 狗＋牛; triple 狗＋鷄＋鼠'),
    layout(top, [top, '狗'], [top, '狗', '牛'], 'concentrated: Top = A = 馬; pair 馬＋狗; triple 馬＋狗＋牛'),
    layout(top, [top, '狗'], [top, '鷄', '鼠'], 'concentrated: Top = A = 馬; pair 馬＋狗; triple 馬＋鷄＋鼠'),
]

sel = {
    'universe_zodiacs': pool, 'top_zodiac': top,
    'A_zodiac': A, 'B_zodiac': B_, 'C_zodiac': C, 'D_zodiac': D,
    'pair_zodiacs': pair, 'triple_zodiacs': triple,
    'display_zodiacs': display, 'reserve_zodiacs': reserve,
    'display_previous_identity_overlap': sorted(set(display) & IDS[T]),
    'display_previous_identity_count': len(set(display) & IDS[T]),
    'display_new_identities': sorted(set(display) - IDS[T]),
    'display_new_identity_count': len(set(display) - IDS[T]),
    'pool_previous_identity_count': len(set(pool) & IDS[T]),
    'pool_new_identity_count': len(set(pool) - IDS[T]),
    'display_codes_sorted': display_codes, 'display_code_count': len(display_codes),
    'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
    'top_overlap_mode': 'coverage', 'top_separate_from_A_to_D': True,
    'shared_A_risk': ('狗 is A and sits in both pair and triple: if 狗 is absent, both combination columns stay '
                      'incomplete. 馬 is Top only, so it can only complete the Top column.'),
    'selection_rule': ('Class-rate ranking on the 2405-row history (2398 same-year transitions). Every identity '
                       'is put in one state class at the 2026354 cutoff and the five highest class rates are '
                       'displayed: five_present 57.3% > old4_streak2p_single 49.4% > old4_streak1_single / '
                       'new4_gap1 46.8-47.0% > new4_gap2_3 45.2% > old4_streak1_multi 44.4% > new4_gap4p 42.3%; '
                       'ties broken by 30-draw rate, then 50-draw rate, then page order. No fixed 3-old/2-new split, '
                       'no separate "new side", no separate five-code rule. Exploratory, post hoc, not preregistered.'),
    'structure_note': ('Display = 馬 (five-code, present in 354, streak 1), 狗 and 牛 (present, streak 2, single '
                       'ball in 354), 鷄 and 鼠 (absent, gap 1); reserve 兔 (absent, gap 1). The list happens to '
                       'contain 3 of the 7 previous-draw identities, but that split is now an outcome of the '
                       'ranking, not a rule — 353->354 repeated only 2 identities.'),
    'slot_note': ('Top 馬 is separate from A-D. A=狗, B=牛, C=鷄, D=鼠; pair = A+B = 狗＋牛; triple = A+C+D = '
                  '狗＋鷄＋鼠. 馬 stays Top because its class rate is highest (57.3%), not because it is the '
                  'five-code sign.'),
    'changes_vs_2026354': {
        'basis': 'Class-rate ranking replaces the 3-old/2-new convention.',
        'kept_in_display': sorted(set(display) & set(s354['display_zodiacs'])),
        'dropped_from_display': sorted(set(s354['display_zodiacs']) - set(display)),
        'added_to_display': sorted(set(display) - set(s354['display_zodiacs'])),
        'pair_changed_from': s354['pair_zodiacs'], 'pair_changed_to': pair,
        'triple_changed_from': s354['triple_zodiacs'], 'triple_changed_to': triple,
    },
}

candidate = {
    'schema_version': '2026355-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026354-all7-draws.csv', 'base_sha256': sha(BASE_CSV), 'base_rows': 1084,
        'derived_path': 'observations/2026355-all7-draws.csv', 'derived_sha256': sha(DERIVED_CSV),
        'derived_rows': 1085,
        'long_history_base_path': 'observations/macaujc2-history-2020130-2026353.csv',
        'long_history_base_sha256': sha(BASE_HIST), 'long_history_base_rows': 2404,
        'long_history_path': 'observations/macaujc2-history-2020130-2026354.csv',
        'long_history_sha256': sha(DERIVED_HIST), 'long_history_rows': 2405, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2026355-source-354.json',
        'prior_candidate_path': 'observations/2026354-candidate.json',
        'prior_candidate_sha256': sha(OBS / '2026354-candidate.json'),
    },
    'source_status': {
        'latest_draw': ('user screenshot (第2026354期, 2026-12-20 21:32:32, 06牛 41虎 02蛇 49馬 23猴 45狗 + 24羊) '
                        'cross-checked against one third-party yearly history endpoint of the same lineage as the '
                        'repository history file'),
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn at publication time',
    },
    'selection': sel,
    'universe_number_map_2026': CODE,
    'limitations': [
        'Exploratory list, not a probability claim, not a guarantee, and not a preregistered model.',
        'The class rates are estimated in-sample on the same history that produced the ranking; the walk-forward replay is the only partially honest check and it shows no edge over the previous convention.',
        'State-class rate differences are small (42-57 points) and the five-code rate is largely a structural property of a 5-code zodiac, not a forecast.',
        'The list no longer follows the 3-old/2-new convention; the 3-old/2-new split is now an outcome.',
        'The 2026354 result comes from a user screenshot and one third-party endpoint of the same lineage as the repository history file; neither is official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule.',
    ],
}
dumpj(OBS / '2026355-candidate.json', candidate)
dumpj(OBS / '2026355-freeze-record.json', {
    'schema_version': '2026355-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'pre-result candidate freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial', 'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': ('User asked for a multi-period failure audit and the next candidate before '
                                      'publishing (2026354 result supplied by screenshot)'),
    'target_draw_status': 'Assumed not yet drawn at publication time; not a trusted timestamp.',
    'candidate_path': 'observations/2026355-candidate.json',
    'input_sha256': sha(DERIVED_CSV), 'selection': sel,
})

# ------------------------------------------------------------------ track record (published lists)
import re
html = (ROOT / 'zodiac_trend.html').read_text(encoding='utf-8')
dec = json.loads(re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS', html, re.S).group(1))
recs = []
for k in sorted(dec, key=int):
    d = dec[k]
    tgt = int(k) + 1
    if tgt not in P:
        continue  # candidate key for a period whose result is not in yet
    t = P.index(tgt)
    dn = lambda x: Z[x] if isinstance(x, int) else x
    if d.get('mode') in ('disjoint6', 'overlap5'):
        top_z = dn(d['top']); pair = [dn(x) for x in d['pair']]; triple = [dn(x) for x in d['triple']]
        U = [dn(x) for x in d['U']]
        disp = list(dict.fromkeys([top_z, *pair, *triple]))
    else:
        top_z = dn(d['top']); A_, B2, C2, D2 = dn(d['A']), dn(d['B']), dn(d['C']), dn(d['D'])
        U = [dn(x) for x in d['U']]
        disp = list(dict.fromkeys([top_z, A_, B2, C2, D2]))
        pair = [A_, B2]; triple = [A_, C2, D2]
    dc = sorted(n for z in disp for n in CODE[z])
    pc = sorted(n for z in U for n in CODE[z])
    recs.append({'target': tgt, 'top': top_z, 'top_hit': top_z in IDS[t],
                 'display': disp, 'display_hits': sorted(set(disp) & IDS[t]),
                 'display_hit_count': sum(z in IDS[t] for z in disp), 'display_size': len(disp),
                 'display_number_hits': len(set(dc) & set(B[t])), 'display_code_count': len(dc),
                 'pool_hits': sum(z in IDS[t] for z in U), 'pool_size': len(U),
                 'pool_number_hits': len(set(pc) & set(B[t])), 'pool_code_count': len(pc),
                 'pair_hits': sum(z in IDS[t] for z in pair), 'triple_hits': sum(z in IDS[t] for z in triple),
                 'K': len(IDS[t]), 'actual': sorted(IDS[t]),
                 'null_display_hits': 5 * len(IDS[t]) / 12, 'null_display_numbers': 7 * len(dc) / 49})
n_tr = len(recs)
obs_h = [r['display_hit_count'] for r in recs]
null_h = [r['null_display_hits'] for r in recs]


def block(a, b):
    sl = [r for r in recs if a <= r['target'] <= b]
    o = statistics.mean(r['display_hit_count'] for r in sl)
    nn = statistics.mean(r['null_display_hits'] for r in sl)
    return {'from': a, 'to': b, 'n': len(sl), 'published_display_hits_mean': round(o, 3),
            'uniform_null_mean': round(nn, 3), 'published_minus_null': round(o - nn, 3),
            'published_pool_hits_mean': round(statistics.mean(r['pool_hits'] for r in sl), 3),
            'top_hits': sum(1 for r in sl if r['top_hit']), 'pair_full': sum(1 for r in sl if r['pair_hits'] == 2),
            'triple_full': sum(1 for r in sl if r['triple_hits'] == 3),
            'triple_zero': sum(1 for r in sl if r['triple_hits'] == 0)}


blocks = [block(2026309, 2026316), block(2026317, 2026327), block(2026328, 2026335),
          block(2026336, 2026346), block(2026347, 2026354)]


def conv(ps):
    d = [1.0]
    for p in ps:
        nd = [0.0] * (len(d) + 1)
        for i, v in enumerate(d):
            nd[i] += v * (1 - p)
            nd[i + 1] += v * p
        d = nd
    return d


def window_test(sl):
    obs = sum(r['display_hit_count'] for r in sl)
    out = {}
    for model in ('class_rates_at_prev_draw', 'uniform_K_over_12'):
        ps = []
        for r in sl:
            t = P.index(r['target'])
            prev = t - 1
            if model == 'class_rates_at_prev_draw':
                ps += [RATE[klass(z, LT - (T - t))] for z in r['display']]
            else:
                ps += [len(IDS[t]) / 12] * len(r['display'])
        d = conv(ps)
        out[model] = {'observed': obs, 'expected': round(sum(i * v for i, v in enumerate(d)), 3),
                      'P_at_most_observed': round(sum(v for i, v in enumerate(d) if i <= obs), 5),
                      'P_at_least_observed': round(sum(v for i, v in enumerate(d) if i >= obs), 5)}
    return out


windows = {'last6': window_test(recs[-6:]), 'last8': window_test(recs[-8:]), 'last10': window_test(recs[-10:]),
           'all40': window_test(recs)}
def paired(oh, nh):
    d = [a - b for a, b in zip(oh, nh)]
    m = statistics.mean(d)
    se = statistics.stdev(d) / math.sqrt(len(d))
    return {'n': len(d), 'obs_mean': round(statistics.mean(oh), 3), 'null_mean': round(statistics.mean(nh), 3),
            'diff': round(m, 3), 'se': round(se, 3), 't': round(m / se, 2)}


paired_all = paired(obs_h, null_h)
paired_last8 = paired(obs_h[-8:], null_h[-8:])
paired_last6 = paired(obs_h[-6:], null_h[-6:])
paired_last10 = paired(obs_h[-10:], null_h[-10:])

# walk-forward replay: expanding-window class rates (Laplace K=200), weights identity-level
def wf_order(t, counts):
    def p(z):
        k = klass(z, t)
        h, n = counts.get(k, (0, 0))
        return (h + 0.5) / (n + 1.0)
    return sorted(Z, key=lambda z: (-p(z), ZN[z]))


wf_counts = defaultdict(lambda: [0, 0])
for t in SAME:
    for z in Z:
        k = klass(z, t)
        wf_counts[k][0] += z in LIDS[t + 1]
        wf_counts[k][1] += 1


def wf_run(mode):
    counts = {k: [0.5, 1.0] for k in cls_tab}
    hits = []
    hits_tail = []
    for idx, t in enumerate(SAME):
        passes = []
        if mode == 'class':
            picks = sorted(Z, key=lambda z: (-(counts[klass(z, t)][0] / counts[klass(z, t)][1]), ZN[z]))[:5]
            passes.append(sum(z in LIDS[t + 1] for z in picks))
        else:
            # 354 convention: 3 old (streak -> r30 -> r50) + five-code-if-absent + gap1 best
            prev_ids_ = LIDS[t]
            olds = sorted(prev_ids_, key=lambda z: (-streak(z, t), -rate(z, t, 30), -rate(z, t, 50), ZN[z]))[:3]
            five = YF[LP[t] // 1000]
            news = []
            if five not in prev_ids_:
                news.append(five)
            rem = sorted([z for z in Z if z not in prev_ids_ and z != five],
                         key=lambda z: (-(gap(z, t) == 1), -rate(z, t, 30), -rate(z, t, 50), ZN[z]))
            picks = list(dict.fromkeys(olds + news + rem))[:5]
            passes.append(sum(z in LIDS[t + 1] for z in picks))
        hits.append(passes[0])
        if len(SAME) - idx <= 300:
            hits_tail.append(passes[0])
        for z in Z:
            k = klass(z, t)
            counts[k][0] += z in LIDS[t + 1]
            counts[k][1] += 1
    return {'transitions': len(hits), 'mean': round(statistics.mean(hits), 4),
            'last300': round(statistics.mean(hits_tail), 4),
            'first_half': round(statistics.mean(hits[:len(hits) // 2]), 4),
            'second_half': round(statistics.mean(hits[len(hits) // 2:]), 4)}


wf_class = wf_run('class')
wf_conv = wf_run('conv')
wf_null = round(statistics.mean(5 * len(LIDS[t + 1]) / 12 for t in SAME), 4)

# walk-forward paired test on the last 300 transitions
def wf_hits(build):
    counts = {k: [0.5, 1.0] for k in cls_tab}
    a = []
    for idx, t in enumerate(SAME):
        picks = build(counts, t)
        a.append(sum(z in LIDS[t + 1] for z in picks))
        for z in Z:
            k = klass(z, t)
            counts[k][0] += z in LIDS[t + 1]
            counts[k][1] += 1
    return a


def conv_pick(t):
    prev_ids_ = LIDS[t]
    olds = sorted(prev_ids_, key=lambda z: (-streak(z, t), -rate(z, t, 30), -rate(z, t, 50), ZN[z]))[:3]
    five = YF[LP[t] // 1000]
    news = [five] if five not in prev_ids_ else []
    rem = sorted([z for z in Z if z not in prev_ids_ and z != five],
                 key=lambda z: (-(gap(z, t) == 1), -rate(z, t, 30), -rate(z, t, 50), ZN[z]))
    return list(dict.fromkeys(olds + news + rem))[:5]


wf_class_hits = wf_hits(lambda c, t: sorted(Z, key=lambda z: (-(c[klass(z, t)][0] / c[klass(z, t)][1]), ZN[z]))[:5])
wf_conv_hits = wf_hits(lambda c, t: conv_pick(t))
tail_diff = [a - b for a, b in zip(wf_class_hits[-300:], wf_conv_hits[-300:])]
wf_cmp = {'last300_class': round(statistics.mean(wf_class_hits[-300:]), 4),
          'last300_conv': round(statistics.mean(wf_conv_hits[-300:]), 4),
          'last300_diff': round(statistics.mean(tail_diff), 4),
          'last300_diff_t': round(statistics.mean(tail_diff) / (statistics.stdev(tail_diff) / math.sqrt(len(tail_diff))), 2),
          'all_class': round(statistics.mean(wf_class_hits), 4),
          'all_conv': round(statistics.mean(wf_conv_hits), 4)}
tr_actual = [r['display_hit_count'] for r in recs]
dumpj  # (kept for linters)
audit = {
    'schema_version': '2026355-analysis-audit-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'is_original_preregistration': False,
    'conditioning_note': ('All rates are conditional descriptions of the same history that produced the selection; '
                          'they are not out-of-sample evidence.'),
    'datasets': {
        'short_2026': {'path': 'observations/2026355-all7-draws.csv', 'rows': N, 'sha256': sha(DERIVED_CSV)},
        'long_history': {'path': 'observations/macaujc2-history-2020130-2026354.csv', 'rows': NL,
                         'sha256': sha(DERIVED_HIST), 'same_year_transitions': len(SAME)},
    },
    'class_table_same_year_long_history': {
        k: {'rate': round(v[0] / v[1], 4), 'hits': v[0], 'trials': v[1],
            'first_half': round(half[k][0][0] / half[k][0][1], 4),
            'second_half': round(half[k][1][0] / half[k][1][1], 4),
            'last100_rate': round(cls100[k][0] / cls100[k][1], 4) if cls100[k][1] else None,
            'last100_trials': cls100[k][1]}
        for k, v in sorted(cls_tab.items(), key=lambda kv: -kv[1][0] / kv[1][1])},
    'state_after_2026354': {z: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in state[z].items()}
                            for z in Z},
    'ranking_at_2026355': [{'rank': i + 1, 'zodiac': z, 'class': state[z]['class'],
                            'class_rate': round(RATE[state[z]['class']], 4),
                            'rate30': round(state[z]['rate30'], 3), 'rate50': round(state[z]['rate50'], 3),
                            'code_count_2026': KL[z]} for i, z in enumerate(order)],
    'K_and_repeat_history': {
        'mean_distinct_identities_K_long': round(statistics.mean(len(s) for s in LIDS), 3),
        'share_K7_long': round(sum(1 for s in LIDS if len(s) == 7) / NL, 4),
        'share_K7_last60_long': round(sum(1 for s in LIDS[-60:] if len(s) == 7) / 60, 4),
        'last10_K_short': [len(s) for s in IDS[-10:]],
        'repeat_count_mean_same_year': round(statistics.mean(
            len(LIDS[t] & LIDS[t + 1]) for t in SAME), 3),
        'repeat_count_distribution': dict(sorted(Counter(
            len(LIDS[t] & LIDS[t + 1]) for t in SAME).items())),
        'repeat_count_mean_when_K7': round(statistics.mean(
            len(LIDS[t] & LIDS[t + 1]) for t in SAME if len(LIDS[t + 1]) == 7), 3),
        'repeat_count_mean_when_K_le_6': round(statistics.mean(
            len(LIDS[t] & LIDS[t + 1]) for t in SAME if len(LIDS[t + 1]) <= 6), 3),
        'repeat_count_n_K7': sum(1 for t in SAME if len(LIDS[t + 1]) == 7),
        'convention_3_old_exact_rate': round(sum(1 for t in SAME if len(LIDS[t] & LIDS[t + 1]) == 3) / len(SAME), 4),
        'convention_3_old_within_1_rate': round(sum(1 for t in SAME if abs(len(LIDS[t] & LIDS[t + 1]) - 3) <= 1) / len(SAME), 4),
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
        'paired_diff_vs_null_all40': paired_all,
        'paired_diff_vs_null_last10': paired_last10,
        'paired_diff_vs_null_last8': paired_last8,
        'paired_diff_vs_null_last6': paired_last6,
        'windows': windows,
        'per_period': [{'target': r['target'], 'display': r['display'], 'hits': r['display_hit_count'],
                        'K': r['K'], 'null': round(r['null_display_hits'], 2), 'top_hit': r['top_hit'],
                        'pair_hits': r['pair_hits'], 'triple_hits': r['triple_hits']} for r in recs[-10:]],
    },
    'class_rule_vs_354_convention': {
        'in_sample_class_rule': {'transitions': len(SAME), 'mean': round(statistics.mean(
            sum(z in LIDS[t + 1] for z in order_at(t)[:5]) for t in SAME), 4),
            'last300': round(statistics.mean(
                sum(z in LIDS[t + 1] for z in order_at(t)[:5]) for t in SAME[-300:]), 4),
            'last100': round(statistics.mean(
                sum(z in LIDS[t + 1] for z in order_at(t)[:5]) for t in SAME[-100:]), 4)},
        'walk_forward_expanding': {'class': wf_class, 'conv_354': wf_conv, 'uniform_null': wf_null,
                                   'paired_last300': wf_cmp},
        'conclusion': ('No rule clearly beats another. Both sit about +0.1 identities above the uniform null on '
                       '5 slots; the difference between them is inside noise (paired t -0.2 on the last 300). An '
                       'independent workspace replay with a Laplace-smoothed expanding estimate and a slightly '
                       'different 354-convention implementation gave class 2.474 / conv 2.493 / null 2.365; the '
                       'ordering flips inside noise, which is the point: there is no robust gain to tune for.'),
        'estimate_sensitivity': {'this_script': {'class': wf_class['mean'], 'conv_354': wf_conv['mean'],
                                                 'null': wf_null},
                                 'workspace_variant': {'class': 2.4736, 'conv_354': 2.4931, 'null': 2.3648}}, 
    },
    'expected_identities_hit_2026355': {
        'display_class_model': round(sum(RATE[klass(z, LT)] for z in display), 4),
        'pool_class_model': round(sum(RATE[klass(z, LT)] for z in pool), 4),
        'display_uniform_7_of_49_with_class_rates_prior_draw_K': round(5 * len(IDS[T]) / 12, 4),
        'pool_uniform_K_over_12': round(6 * len(IDS[T]) / 12, 4),
        'note': ('Class model = sum of the state-class rates at the 354 cutoff: ' +
                 ' + '.join(f'{z} {RATE[klass(z, LT)]:.4f}' for z in display) +
                 f' = {sum(RATE[klass(z, LT)] for z in display):.4f}. It is in-sample and therefore optimistic. '
                 f'Uniform K/12 is 5*{len(IDS[T])}/12 = {5 * len(IDS[T]) / 12:.4f} because K=7 makes each identity '
                 'more likely to appear. The gap is about +0.08 of 5 identities, inside noise.'),
    },
    'layout_baselines': layouts,
    'persistence_of_the_five_identities': {
        'empirical_P_identity_reappears': {z: round(emp_joint([z]), 4) for z in display + reserve},
        'uniform_P_identity_appears': {z: round(uni_joint([z]), 4) for z in display + reserve},
        'note': ('Empirical P(single identity appears next draw) is the same-year long-history frequency; the '
                 'uniform column is 1 - C(49-k,7)/C(49,7). 馬 has 5 codes so it is structurally more likely.'),
    },
    'limitations': [
        'In-sample rates; the walk-forward replay is the only partially honest check and shows no edge for the class rule over the 354 convention.',
        'The estimated edge of any ordering rule over uniform is about +0.1 identity of 5, far below the sampling noise of a few periods.',
        'P(display hits <= the observed last-8 total) under the class model is 0.37: the recent dip is compatible with ordinary variance.',
        'Class rate differences (42-57 points) are small and partly structural (five-code sign).',
    ],
}
dumpj(OBS / '2026355-analysis-audit.json', audit)
print('audit ok')
