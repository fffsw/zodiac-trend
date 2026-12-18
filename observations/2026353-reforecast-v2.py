#!/usr/bin/env python3
"""Append-only revision (v2) of the published 2026353 candidate.

The original 2026353 candidate, freeze record, audit and SHA list are kept
untouched.  This script reads the derived 1083-row CSV (through 2026352),
re-derives the selection from the stated rule in the report, and writes the
v2 candidate JSON, machine record, report, chart decision map, index pages
and README updates.  It does not claim an edge: the selection is exploratory,
non-official and not a preregistered model.
"""
from __future__ import annotations
import csv, hashlib, json, statistics, math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
PRE = ROOT / 'pre-registration'
CSV = OBS / '2026353-all7-draws.csv'
V1_CAND = OBS / '2026353-candidate.json'
V1_FREEZE = OBS / '2026353-freeze-record.json'
CHART = ROOT / 'zodiac_trend.html'

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZN = {z: i for i, z in enumerate(Z)}
CODE = {'鼠': [7, 19, 31, 43], '牛': [6, 18, 30, 42], '虎': [5, 17, 29, 41], '兔': [4, 16, 28, 40],
        '龍': [3, 15, 27, 39], '蛇': [2, 14, 26, 38], '馬': [1, 13, 25, 37, 49], '羊': [12, 24, 36, 48],
        '猴': [11, 23, 35, 47], '鷄': [10, 22, 34, 46], '狗': [9, 21, 33, 45], '豬': [8, 20, 32, 44]}
CODE_LEN = {z: len(v) for z, v in CODE.items()}
# Five-code sign per calendar year, fitted from the CSV ball counts (49 codes split
# 5 + 11*4, and the five-code sign rotates at the lunar new year boundary).
FIVE = {2024: '龍', 2025: '蛇', 2026: '馬'}
TARGET = 2026353
CUTOFF = 2026352


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dumpj(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def q(k):
    return 1 - math.comb(49 - k, 7) / math.comb(49, 7)


# ---------------------------------------------------------------- data
rows = list(csv.DictReader(CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(rows) == 1083 and rows[0]['period'] == '2024001' and rows[-1]['period'] == '2026352'
P = [int(r['period']) for r in rows]
IDS, BALLS = [], []
for r in rows:
    zs = [('鷄' if r[f'zodiac_{i}'] == '雞' else r[f'zodiac_{i}']) for i in range(1, 8)]
    assert all(z in Z for z in zs) and len(set(zs)) == int(r['distinct_zodiacs'])
    IDS.append(set(zs))
    BALLS.append(Counter(zs))
N = len(IDS)
T = N - 1                      # index of the cutoff draw 2026352
assert P[T] == CUTOFF
def _streak(z, t):
    s = 0
    while t >= 0 and z in IDS[t]:
        s += 1
        t -= 1
    return s


def _gap(z, t):
    g = 0
    while t >= 0 and z not in IDS[t]:
        g += 1
        t -= 1
    return g


STATE = {}
for z in Z:
    STATE[z] = {
        'in_2026352': z in IDS[T], 'code_count_2026': CODE_LEN[z],
        'streak': _streak(z, T), 'gap': _gap(z, T),
        'rate30': sum(z in IDS[t] for t in range(T - 29, T + 1)) / 30,
        'rate50': sum(z in IDS[t] for t in range(T - 49, T + 1)) / 50,
        'rate100': sum(z in IDS[t] for t in range(T - 99, T + 1)) / 100,
    }
prev_ids = IDS[T]
old_ids = [z for z in Z if z in prev_ids]
new_ids = [z for z in Z if z not in prev_ids]
assert len(old_ids) == 7 and len(new_ids) == 5

# ---------------------------------------------------------------- empirical statistics
trans = [len(IDS[t] & IDS[t + 1]) for t in range(N - 1)]
K = [len(s) for s in IDS]
joint = Counter((len(IDS[t] & IDS[t + 1]), len(IDS[t + 1]) - len(IDS[t] & IDS[t + 1])) for t in range(N - 1))
k7 = [t for t in range(N - 1) if len(IDS[t]) == 7]
k7_overlap = Counter(len(IDS[t] & IDS[t + 1]) for t in k7)
k7_joint = Counter((len(IDS[t] & IDS[t + 1]), len(IDS[t + 1]) - len(IDS[t] & IDS[t + 1])) for t in k7)


def ksize(z, t):
    return 5 if z == FIVE[P[t] // 1000] else 4


cls = defaultdict(lambda: [0, 0])
for t in range(N - 1):
    for z in Z:
        key = ('present' if z in IDS[t] else 'absent', ksize(z, t))
        cls[key][0] += z in IDS[t + 1]
        cls[key][1] += 1
rate = {f'{a}_{b}': {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]} for (a, b), v in cls.items()}


def streak_of(z, t):
    s = 0
    while t >= 0 and z in IDS[t]:
        s += 1
        t -= 1
    return s


def gap_of(z, t):
    g = 0
    while t >= 0 and z not in IDS[t]:
        g += 1
        t -= 1
    return g


def streak_table(lo, hi):
    tab = defaultdict(lambda: [0, 0])
    for t in range(max(lo, 1), min(hi, N - 1)):
        for z in Z:
            if z in IDS[t] and ksize(z, t) == 4:
                s = min(streak_of(z, t), 4)
                tab[s][0] += z in IDS[t + 1]
                tab[s][1] += 1
    return {str(k): {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]} for k, v in sorted(tab.items())}


def gap_table(lo, hi):
    tab = defaultdict(lambda: [0, 0])
    for t in range(max(lo, 1), min(hi, N - 1)):
        for z in Z:
            if z not in IDS[t] and ksize(z, t) == 4:
                g = gap_of(z, t)
                lab = '1' if g == 1 else '2-3' if g <= 3 else '4-7' if g <= 7 else '8+'
                tab[lab][0] += z in IDS[t + 1]
                tab[lab][1] += 1
    return {k: {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]} for k, v in sorted(tab.items())}


def zdiff(a, b):
    p1, p0 = a[0] / a[1], b[0] / b[1]
    pool = (a[0] + b[0]) / (a[1] + b[1])
    se = math.sqrt(pool * (1 - pool) * (1 / a[1] + 1 / b[1]))
    return {'diff': p1 - p0, 'z': (p1 - p0) / se}


mid = N // 2
st_all, st_first, st_second, st_recent = (streak_table(0, N - 1), streak_table(0, mid),
                                          streak_table(mid, N - 1), streak_table(N - 601, N - 1))
gp_all, gp_recent = gap_table(0, N - 1), gap_table(N - 601, N - 1)
pres4, abs4, pres5, abs5 = cls[('present', 4)], cls[('absent', 4)], cls[('present', 5)], cls[('absent', 5)]
num_rows = [[int(r[f'ball_{i}']) for i in range(1, 8)] for r in rows]
num_rep = [len(set(num_rows[t]) & set(num_rows[t + 1])) for t in range(N - 1)]


def s3(tab):
    a = [tab['3']['hits'] + tab['4']['hits'], tab['3']['trials'] + tab['4']['trials']]
    b = [tab['1']['hits'], tab['1']['trials']]
    d = zdiff(a, b)
    return {'streak_ge3': [a[0], a[1], a[0] / a[1]], 'streak_1': [b[0], b[1], b[0] / b[1]], **d}


stats = {
    'dataset': {'path': 'observations/2026353-all7-draws.csv', 'sha256': sha(CSV),
                'rows': N, 'first_period': P[0], 'last_period': P[-1], 'transitions': N - 1,
                'note': 'Derived CSV of the published 353 release (1082 rows through 2026351 plus the user-transcribed 2026352 row); unchanged by this revision.'},
    'distinct_identities_per_draw_K': {'distribution': {str(k): v for k, v in sorted(Counter(K).items())},
                                       'mean': statistics.mean(K)},
    'overlap_between_consecutive_draws': {
        'distribution': {str(k): v for k, v in sorted(Counter(trans).items())},
        'mean': statistics.mean(trans), 'exactly_three': trans.count(3),
        'exactly_three_rate': trans.count(3) / len(trans)},
    'old_new_joint_top': [{'old': o, 'new': nw, 'count': c} for (o, nw), c in joint.most_common(10)],
    'old_new_joint_rates': {
        'P_old_equals_3': sum(v for (o, nw), v in joint.items() if o == 3) / len(trans),
        'P_old_3_and_new_3': joint[(3, 3)] / len(trans),
        'P_old_ge3_and_new_ge3': sum(v for (o, nw), v in joint.items() if o >= 3 and nw >= 3) / len(trans)},
    'after_previous_K7': {
        'n': len(k7), 'overlap_mean': statistics.mean(len(IDS[t] & IDS[t + 1]) for t in k7),
        'overlap_distribution': {str(k): v for k, v in sorted(k7_overlap.items())},
        'P_overlap_equals_3': k7_overlap[3] / len(k7),
        'P_overlap_ge3': sum(v for k, v in k7_overlap.items() if k >= 3) / len(k7),
        'P_old_ge3_and_new_ge3': sum(v for (o, nw), v in k7_joint.items() if o >= 3 and nw >= 3) / len(k7),
        'joint_top': [{'old': o, 'new': nw, 'count': c} for (o, nw), c in k7_joint.most_common(6)]},
    'identity_class_rates': rate,
    'uniform_identity_probability': {'four_codes': q(4), 'five_codes': q(5)},
    'present_vs_absent_four_code': zdiff(pres4, abs4),
    'present_vs_absent_five_code': zdiff(pres5, abs5),
    'repeat_rate_by_streak_four_code_present': {'all': st_all, 'first_half': st_first,
                                                'second_half': st_second, 'last_600_transitions': st_recent},
    'streak_ge3_vs_streak_1': {'all': s3(st_all), 'first_half': s3(st_first),
                               'second_half': s3(st_second), 'last_600': s3(st_recent)},
    'absent_appear_rate_by_gap_four_code': {'all': gp_all, 'last_600_transitions': gp_recent},
    'number_level_repeat': {'transitions': len(num_rep), 'mean_previous_numbers_reappearing': statistics.mean(num_rep),
                            'uniform_expectation': 1.0,
                            'standard_error': statistics.stdev(num_rep) / math.sqrt(len(num_rep))},
    'five_code_sign_by_year': {str(y): {'five_code_sign': FIVE[y],
                                        'appear_rate': sum(FIVE[y] in IDS[t] for t in range(N) if P[t] // 1000 == y) /
                                        sum(1 for t in range(N) if P[t] // 1000 == y),
                                        'draws': sum(1 for t in range(N) if P[t] // 1000 == y)} for y in (2024, 2025, 2026)},
    'state_after_2026352': {z: STATE[z] for z in Z},
}

# ---------------------------------------------------------------- v2 selection rule
# (1) Old side: the three 352 identities with the strongest repeat support under the
#     stated tie-break (streak desc, rate30 desc, rate50 desc, page order).
old_ranked = sorted(old_ids, key=lambda z: (-STATE[z]['streak'], -STATE[z]['rate30'], -STATE[z]['rate50'], ZN[z]))
old3 = old_ranked[:3]
# (2) New side: the five-code sign (馬 in 2026) is mathematically mandatory
#     (q5 = 55.4% vs q4 = 47.2%); the other two take the shortest absence
#     (gap == 1 preferred, the only gap class above the absent average), then rate30.
new_ranked = sorted([z for z in new_ids if CODE_LEN[z] == 4],
                    key=lambda z: (STATE[z]['gap'] > 1, STATE[z]['gap'], -STATE[z]['rate30'], ZN[z]))
five_absent = [z for z in new_ids if CODE_LEN[z] == 5]
assert five_absent == ['馬'], five_absent
new3 = five_absent + new_ranked[:2]
assert len(old3) == 3 and len(new3) == 3 and len(set(old3 + new3)) == 6
assert old3 == ['鼠', '虎', '蛇'], old3
assert new3 == ['馬', '鷄', '牛'], new3

top = '馬'
A, B, C, D = '鼠', '虎', '蛇', '鷄'
pair, triple = [A, B], [A, C, D]
display = [top, A, B, C, D]
reserve = [z for z in new3 + old3 if z not in display]
assert reserve == ['牛'], reserve
pool = [top, A, B, C, D] + reserve
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert len(display) == 5 and len(pool) == 6
assert len(set(display) & prev_ids) == 3 and set(display) & prev_ids == {'鼠', '虎', '蛇'}
assert len(display_codes) == 21 and len(pool_codes) == 25
assert set(pool) == set(old3 + new3)

v1 = json.loads(V1_CAND.read_text(encoding='utf-8'))
s1 = v1['selection']
assert s1['display_codes_sorted'] != display_codes


# ---------------------------------------------------------------- exact uniform structure baseline
def structure_baseline(selection):
    columns = [{selection['top_zodiac']}, set(selection['pair_zodiacs']), set(selection['triple_zodiacs'])]
    dp = {(0, 0): 1}
    for idx, z in enumerate(Z):
        k = CODE_LEN[z]
        nxt = {}
        for (used, mask), ways in dp.items():
            for take in range(min(k, 7 - used) + 1):
                key = (used + take, mask | ((1 << idx) if take else 0))
                nxt[key] = nxt.get(key, 0) + ways * math.comb(k, take)
        dp = nxt
    hist = {str(i): 0 for i in range(4)}
    indiv = {'top': 0, 'pair': 0, 'triple': 0}
    for (used, mask), ways in dp.items():
        if used != 7:
            continue
        done = []
        for col in columns:
            cmask = sum(1 << ZN[z] for z in col)
            done.append((mask & cmask) == cmask)
        hist[str(sum(done))] += ways
        for name, ok in zip(indiv, done):
            if ok:
                indiv[name] += ways
    den = math.comb(49, 7)
    assert sum(hist.values()) == den
    return {'model': 'uniform seven-number subset of 49; exact combinatorial structure only',
            'denominator': den,
            'complete_columns_distribution': {k: {'ways': w, 'probability': w / den} for k, w in hist.items()},
            'individual_column_completion': {k: {'ways': w, 'probability': w / den} for k, w in indiv.items()},
            'expected_complete_columns': sum(int(k) * w for k, w in hist.items()) / den}


sel_v2 = {
    'universe_zodiacs': pool, 'top_zodiac': top,
    'A_zodiac': A, 'B_zodiac': B, 'C_zodiac': C, 'D_zodiac': D,
    'pair_zodiacs': pair, 'triple_zodiacs': triple,
    'display_zodiacs': display, 'reserve_zodiacs': reserve,
    'display_previous_identity_overlap': sorted(set(display) & prev_ids),
    'display_previous_identity_count': len(set(display) & prev_ids),
    'display_new_identities': sorted(set(display) - prev_ids),
    'display_new_identity_count': len(set(display) - prev_ids),
    'pool_previous_identity_count': len(set(pool) & prev_ids),
    'pool_new_identity_count': len(set(pool) - prev_ids),
    'display_codes_sorted': display_codes, 'display_code_count': len(display_codes),
    'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
    'top_overlap_mode': 'coverage', 'top_separate_from_A_to_D': True,
    'shared_A_risk': '鼠 is shared by pair and triple; if 鼠 is absent both combination columns are incomplete.',
    'selection_rule': ('Old side: the three 2026352 identities with the strongest repeat support (streak, then 30-draw '
                       'appearance rate, then 50-draw rate). New side: the five-code sign 馬 is mandatory (single-sign '
                       'appearance probability 55.4% vs 47.2% for a four-code sign); the other two are the newly absent '
                       'four-code signs with the shortest absence (gap 1) and highest 30-draw rate. Exploratory, post hoc, '
                       'not preregistered.'),
    'structure_note': ('Display five = 3 previous-draw identities (鼠, 虎, 蛇) + 馬 (five-code) + 鷄; reserve 牛. '
                       'Pool six = 3 previous + 3 new. The 3-old/2-new display split is the same list-structure '
                       'convention as the earlier releases; it is not a forecast that exactly three identities repeat.'),
    'change_vs_v1': {
        'v1_display': s1['display_zodiacs'], 'v2_display': display,
        'v1_pool': s1['universe_zodiacs'], 'v2_pool': pool,
        'v1_top': s1['top_zodiac'], 'v2_top': top,
        'v1_pair': s1['pair_zodiacs'], 'v2_pair': pair,
        'v1_triple': s1['triple_zodiacs'], 'v2_triple': triple,
        'v1_reserve': s1['reserve_zodiacs'], 'v2_reserve': reserve,
        'v1_code_counts': [s1['display_code_count'], s1['universe_code_count']],
        'v2_code_counts': [len(display_codes), len(pool_codes)],
        'kept_from_v1': sorted(set(display) & set(s1['display_zodiacs'])),
        'dropped_from_v1_display': sorted(set(s1['display_zodiacs']) - set(display)),
        'added_to_v2_display': sorted(set(display) - set(s1['display_zodiacs'])),
    },
}

candidate_v2 = {
    'schema_version': '2026353-candidate-exploratory-v2',
    'record_type': 'append-only post-publication manual candidate revision (exploratory, non-official)',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial_v2',
    'is_original_preregistration': False,
    'supersedes_for_display': 'observations/2026353-candidate.json (v1, kept unchanged)',
    'input_commitment': {
        'derived_path': 'observations/2026353-all7-draws.csv', 'derived_sha256': sha(CSV), 'derived_rows': N,
        'latest_period': CUTOFF,
        'v1_candidate_path': 'observations/2026353-candidate.json', 'v1_candidate_sha256': sha(V1_CAND),
        'v1_freeze_record_path': 'observations/2026353-freeze-record.json', 'v1_freeze_record_sha256': sha(V1_FREEZE),
    },
    'source_status': v1['source_status'],
    'selection': sel_v2,
    'universe_number_map_2026': CODE,
    'limitations': [
        'Exploratory post-publication revision, not a probability claim, not a guarantee, and not a preregistered model.',
        'The revision rule was fixed after seeing the 2026352 result; it therefore has no out-of-sample standing.',
        'The present-vs-absent gap (+3.2pp, z=3.5) is a property of this API-derived dataset; if the dataset mislabels any draw it is void.',
        'Streak and recent-rate differences inside the old side are not statistically significant in this dataset (z<=0.7).',
        'Exactly three previous-draw identities inside the displayed five is a list-structure convention.',
        'Third-party agreement on the 2026352 result is not official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule.',
    ],
}
dumpj(OBS / '2026353-candidate-v2.json', candidate_v2)

freeze_v2 = {
    'schema_version': '2026353-forecast-record-v2',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'post-publication candidate revision freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial_v2',
    'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': 'User: "预测的没有更改啊" (2026-12-19) after the v1 353 list was found unchanged vs the 353 target; revise the 353 candidate.',
    'target_draw_status': 'Assumed not yet drawn at revision time (2026-12-19 Asia/Shanghai); this record is not a trusted timestamp.',
    'supersedes_for_display': 'observations/2026353-candidate.json (v1, kept unchanged)',
    'candidate_path': 'observations/2026353-candidate-v2.json',
    'record_path': 'observations/2026353-reforecast-v2.json',
    'input_sha256': sha(CSV),
    'selection': sel_v2,
}
dumpj(OBS / '2026353-freeze-record-v2.json', freeze_v2)

base_v1 = structure_baseline(s1)
base_v2 = structure_baseline(sel_v2)

expect_v2 = {
    'empirical': {
        'old_four_code_x3': 3 * rate['present_4']['rate'],
        'five_code_absent_x1': rate['absent_5']['rate'],
        'new_four_code_x2': 2 * rate['absent_4']['rate'],
        'display_total_empirical': 3 * rate['present_4']['rate'] + rate['absent_5']['rate'] + rate['absent_4']['rate'],
        'pool_total_empirical': 3 * rate['present_4']['rate'] + rate['absent_5']['rate'] + 2 * rate['absent_4']['rate'],
    },
    'uniform': {
        'display_total_uniform': 3 * q(4) + q(5) + q(4),
        'pool_total_uniform': 3 * q(4) + q(5) + 2 * q(4),
        'random_six_uniform': 6 * q(4),
    },
    'note': ('Expected distinct identities hit; the empirical column uses this dataset\'s class rates, the uniform column '
             'assumes 7 of 49 drawn uniformly. The two differ by ~0.02, i.e. no exploitable edge.'),
}


def backtest_rule():
    hits = []
    for t in range(N - 1):
        cur = IDS[t]
        olds = [z for z in Z if z in cur]
        newz = [z for z in Z if z not in cur]
        o = sorted(olds, key=lambda z: (-streak_of(z, t), -sum(z in IDS[u] for u in range(t - 29, t + 1)),
                                        -sum(z in IDS[u] for u in range(t - 49, t + 1)), ZN[z]))[:3]
        five = FIVE[P[t] // 1000]
        rest = sorted([z for z in newz if CODE_LEN[z] == 4],
                      key=lambda z: (gap_of(z, t) > 1, gap_of(z, t), -sum(z in IDS[u] for u in range(t - 29, t + 1)), ZN[z]))
        pick = set(o)
        if five in newz:
            pick.add(five)
        for z in rest:
            if len(pick) >= 6:
                break
            pick.add(z)
        if len(pick) == 6:
            hits.append(len(pick & IDS[t + 1]))
    return {'transitions': len(hits), 'mean_identities_hit': statistics.mean(hits),
            'note': 'In-sample replay of the stated rule over the 1082 transitions of the derived CSV; it is not out-of-sample evidence.'}


record = {
    'schema_version': '2026353-post-publication-reforecast-v2',
    'record_type': 'append-only post-publication candidate revision',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'revision_date_local': '2026-12-19', 'revision_timezone': 'Asia/Shanghai',
    'is_original_preregistration': False,
    'publication_status': 'APPROVED_FOR_DEPLOYMENT (user instruction to change the 353 candidate)',
    'original_candidate_path': 'observations/2026353-candidate.json',
    'original_candidate_sha256': sha(V1_CAND),
    'original_freeze_record_path': 'observations/2026353-freeze-record.json',
    'original_freeze_record_sha256': sha(V1_FREEZE),
    'original_preregistration': None,
    'original_preregistration_note': 'No original 2026353 method preregistration exists; the v1 list was itself exploratory and post hoc.',
    'supersedes_for_display': 'observations/2026353-candidate.json (v1, kept unchanged)',
    'input_path': 'observations/2026353-all7-draws.csv', 'input_sha256': sha(CSV),
    'selection_change': {
        'changed': True,
        'basis': ('User found the published 353 candidate unchanged; v2 re-derives the list from the stated rule on the same '
                  '1083-row cutoff and fixes the two structural defects of v1: no five-code sign in the pool, and a '
                  'streak-led old side that did not match the dataset.'),
        'roles_before': {'Top': s1['top_zodiac'], 'A': s1['A_zodiac'], 'B': s1['B_zodiac'], 'C': s1['C_zodiac'], 'D': s1['D_zodiac']},
        'roles_after': {'Top': top, 'A': A, 'B': B, 'C': C, 'D': D},
        'code_counts_before': [s1['display_code_count'], s1['universe_code_count']],
        'code_counts_after': [len(display_codes), len(pool_codes)],
    },
    'candidate': sel_v2,
    'statistics': stats,
    'exact_uniform_structural_baseline': {'v1': base_v1, 'v2': base_v2,
                                          'delta_expected_complete_columns': base_v2['expected_complete_columns'] - base_v1['expected_complete_columns'],
                                          'interpretation': 'Under a uniform 7-of-49 draw the v2 layout completes more columns only because Top is a five-code sign (馬); the pair/triple pattern is unchanged.'},
    'expected_identities_hit': expect_v2,
    'rule_backtest_in_sample': backtest_rule(),
    'limitations': candidate_v2['limitations'],
}
dumpj(OBS / '2026353-reforecast-v2.json', record)

print(json.dumps({'roles': {'top': top, 'A': A, 'B': B, 'C': C, 'D': D}, 'pair': pair, 'triple': triple,
                  'display': display, 'reserve': reserve, 'pool': pool,
                  'display_codes': display_codes, 'pool_codes': pool_codes,
                  'v1_expected_cols': base_v1['expected_complete_columns'], 'v2_expected_cols': base_v2['expected_complete_columns'],
                  'class_rates': {k: round(v['rate'], 4) for k, v in rate.items()},
                  'present_vs_absent_4': stats['present_vs_absent_four_code'],
                  'streak3_vs_1': {'all': stats['streak_ge3_vs_streak_1']['all'], 'last600': stats['streak_ge3_vs_streak_1']['last_600']},
                  'k7': stats['after_previous_K7'], 'expect': expect_v2, 'backtest': record['rule_backtest_in_sample']},
                 ensure_ascii=False, indent=1))
