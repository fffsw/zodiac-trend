#!/usr/bin/env python3
"""Append the user-supplied 2026352 result, settle 2026352, and build the
exploratory 2026353 candidate plus every page/JSON/CSV/hash for this release.

Inputs are read-only: observations/2026352-all7-draws.csv and
observations/2026352-candidate.json are never rewritten. The 2026352 row is
appended to a NEW derived file. The candidate is a conditional, non-official
exploratory list; it is neither a preregistration nor evidence of an edge.
"""
import csv, json, statistics, hashlib
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
BASE = OBS / '2026352-all7-draws.csv'          # read-only, 1082 rows, ends 2026351
DERIVED = OBS / '2026353-all7-draws.csv'       # written, 1083 rows, ends 2026352
SOURCE = OBS / '2026353-source-352.json'
PRIOR_CAND = OBS / '2026352-candidate.json'
CHART = ROOT / 'zodiac_trend.html'

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
CODE = {
    '鼠': [7, 19, 31, 43], '牛': [6, 18, 30, 42], '虎': [5, 17, 29, 41], '兔': [4, 16, 28, 40],
    '龍': [3, 15, 27, 39], '蛇': [2, 14, 26, 38], '馬': [1, 13, 25, 37, 49], '羊': [12, 24, 36, 48],
    '猴': [11, 23, 35, 47], '鷄': [10, 22, 34, 46], '狗': [9, 21, 33, 45], '豬': [8, 20, 32, 44],
}
W_PRIMARY = (35, 40, 45)
W_CONTEXT = (10, 20, 60, 100, 250)
Q = {k: 1 - comb(49 - k, 7) / comb(49, 7) for k in (4, 5)}
SCREENSHOT_SHA = 'c28b429f69627c15822ad0b926e6c6ca73ad78b42ae9c8a467704e0e693e9f8c'
TARGET = 2026353
CUTOFF = 2026352
CODE_LEN = {z: len(v) for z, v in CODE.items()}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, text):
    Path(path).write_text(text, encoding='utf-8')


def dumpj(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


base_bytes = BASE.read_bytes()
raw = list(csv.DictReader(base_bytes.decode('utf-8').splitlines()))
assert len(raw) == 1082 and raw[-1]['period'] == '2026351', (len(raw), raw[-1]['period'])

# ---------------------------------------------------------------- 352 source row
# User-supplied screenshot (issue + draw datetime visible). Cross-checked against
# two independent third-party result pages; not an official/regulatory certification.
nums = [31, 2, 23, 12, 44, 17, 16]
zods = ['鼠', '蛇', '猴', '羊', '豬', '虎', '兔']
assert len(set(nums)) == 7 and all(1 <= n <= 49 for n in nums)
assert all(zods[i] == next(z for z, codes in CODE.items() if nums[i] in codes) for i in range(7))
source_record = {
    'schema_version': '2026353-user-source-record-v1',
    'record_type': 'user_provided_draw_screenshot_transcription',
    'period': 2026352,
    'date': '2026-12-18',
    'draw_datetime_visible_in_image': '2026-12-18 21:32:32',
    'numbers_ordered': nums,
    'zodiacs_ordered': zods,
    'six_main_numbers': nums[:6],
    'special_number': nums[6],
    'distinct_zodiacs': sorted(set(zods)),
    'distinct_zodiac_count': len(set(zods)),
    'screenshot_path': 'observations/archive/2026353-sources/2026352-result-user-screenshot.png',
    'screenshot_sha256': SCREENSHOT_SHA,
    'independent_verification': 'not an official or regulatory certification; two third-party result pages fetched on 2026-12-18 UTC showed the same ordered numbers and zodiac labels (see 2026353-source-crosscheck.json)',
    'notes': 'User screenshot visibly lists issues 2026347-2026352 with draw datetimes. The 2026352 row shows 31鼠 02蛇 23猴 12羊 44豬 17虎 + 16兔. The image is archived byte-for-byte; the 2026 number-to-zodiac map was applied only as a consistency check.',
}
dumpj(SOURCE, source_record)

crosscheck = {
    'schema_version': '2026353-source-crosscheck-v1',
    'period': 2026352,
    'checked_on_utc': '2026-12-18',
    'screenshot_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': zods},
    'endpoints': [
        {'name': 'macaujc.com 新澳門六合彩開獎歷史', 'url': 'https://macaujc.com/macaujc2/',
         'observed_issue': 2026352, 'observed_datetime': '2026-12-18 21:32:32',
         'observed_numbers_ordered': [31, 2, 23, 12, 44, 17, 16],
         'observed_zodiacs_ordered': ['鼠', '蛇', '猴', '羊', '豬', '虎', '兔'], 'matches_screenshot': True},
        {'name': 'molhc.com 新澳门六合彩', 'url': 'https://molhc.com/',
         'observed_issue': 2026352, 'observed_datetime': '2026-12-18 21:32:32',
         'observed_numbers_ordered': [31, 2, 23, 12, 44, 17, 16],
         'observed_zodiacs_ordered': ['鼠', '蛇', '猴', '羊', '豬', '虎', '兔'], 'matches_screenshot': True},
    ],
    'conclusion': 'Ordered numbers and zodiac labels agree across the user screenshot and two third-party pages; a shared upstream is possible and this is not official/regulatory certification.',
    'not_used_for_selection': True,
}
dumpj(OBS / '2026353-source-crosscheck.json', crosscheck)

row = {'period': '2026352', 'date': '2026-12-18',
       'source': 'user_provided_screenshot_issue_and_datetime_visible',
       **{f'ball_{i + 1}': str(nums[i]) for i in range(7)},
       **{f'zodiac_{i + 1}': zods[i] for i in range(7)},
       'distinct_zodiacs': str(len(set(zods))), 'repeat_extra_balls': str(7 - len(set(zods)))}
assert '2026352' not in {r['period'] for r in raw}
rows = [dict(r) for r in raw] + [row]
fieldnames = list(raw[0].keys())
import io
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator='\n')
w.writeheader()
for r in rows:
    w.writerow({k: r[k] for k in fieldnames})
write(DERIVED, buf.getvalue())
derived_bytes = DERIVED.read_bytes()
assert len(list(csv.DictReader(derived_bytes.decode('utf-8').splitlines()))) == 1083

# audit csv for the 352 row (per-release convention)
write(OBS / '2026353-user-input-audit.csv',
      'period,screenshot_sha256,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
      f'2026352,{SCREENSHOT_SHA},yes,yes,"31鼠,02蛇,23猴,12羊,44豬,17虎 + 16兔",'
      'all seven number-zodiac pairs match the project 2026 map,'
      'not an official certification; two third-party result pages agreed on ordered numbers and datetimes\n')

# ---------------------------------------------------------------- helpers
def ids(r):
    return {r[f'zodiac_{i}'] for i in range(1, 8)}


def balls(r, z):
    return sum(r[f'zodiac_{i}'] == z for i in range(1, 8))


def feat(data, t, w):
    cur, old = data[t - w + 1:t + 1], data[t - 2 * w + 1:t - w + 1]
    out = {}
    for z in Z:
        k = CODE_LEN[z]
        cb, pb = sum(balls(r, z) for r in cur), sum(balls(r, z) for r in old)
        ca, pa = sum(z in ids(r) for r in cur), sum(z in ids(r) for r in old)
        out[z] = {
            'k': k, 'current_balls': cb, 'previous_balls': pb, 'delta_balls': cb - pb,
            'delta_balls_4eq': (cb - pb) * 4 / k,
            'current_appearance_draws': ca, 'previous_appearance_draws': pa,
            'delta_appearance_draws': ca - pa,
            'delta_appearance_4eq': (ca - pa) * Q[4] / Q[k],
        }
    return out


def rankmap(v):
    ordered = sorted(v, key=lambda z: (-v[z], Z.index(z)))
    out, i = {}, 0
    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and abs(v[ordered[j]] - v[ordered[i]]) < 1e-10:
            j += 1
        rank = (i + 1 + j) / 2
        for z in ordered[i:j]:
            out[z] = rank
        i = j
    return out


T = len(rows) - 1
ALLW = sorted(set(W_PRIMARY + W_CONTEXT))
window = {w: feat(rows, T, w) for w in ALLW}
metric_ranks = {}
for w in W_PRIMARY:
    for m in ('delta_balls_4eq', 'delta_appearance_4eq'):
        metric_ranks[f'{m}_W{w}'] = rankmap({z: window[w][z][m] for z in Z})
score = {z: statistics.mean(metric_ranks[k][z] for k in metric_ranks) for z in Z}
order = sorted(Z, key=lambda z: (score[z], Z.index(z)))
prev_ids = ids(rows[-1])
prev_ids_351 = ids(rows[-2])
assert prev_ids == set(zods) and len(prev_ids) == 7
assert prev_ids_351 == {'牛', '虎', '馬', '鷄', '鼠'}

rank_table = []
for i, z in enumerate(order, 1):
    rank_table.append({
        'rank': i, 'zodiac': z, 'average_primary_rank': round(score[z], 3),
        'previous_draw_identity': z in prev_ids,
        'W35': {k: round(window[35][z][k], 3) for k in ('delta_balls_4eq', 'delta_appearance_4eq')},
        'W40': {k: round(window[40][z][k], 3) for k in ('delta_balls_4eq', 'delta_appearance_4eq')},
        'W45': {k: round(window[45][z][k], 3) for k in ('delta_balls_4eq', 'delta_appearance_4eq')},
        'context': {str(w): [round(window[w][z]['delta_balls_4eq'], 3), round(window[w][z]['delta_appearance_4eq'], 3)] for w in W_CONTEXT},
        'positive_primary_both': sum(window[w][z]['delta_balls_4eq'] > 0 and window[w][z]['delta_appearance_4eq'] > 0 for w in W_PRIMARY),
    })

# window sensitivity: what a single window would pick
sensitivity = {}
for w in ALLW:
    s = {z: statistics.mean(rankmap({x: window[w][x][m] for x in Z})[z] for m in ('delta_balls_4eq', 'delta_appearance_4eq')) for z in Z}
    sensitivity[f'W{w}'] = {
        'top6': sorted(Z, key=lambda z: (s[z], Z.index(z)))[:6],
        'old3': sorted(prev_ids, key=lambda z: (s[z], Z.index(z)))[:3],
        'new2': sorted(set(Z) - prev_ids, key=lambda z: (s[z], Z.index(z)))[:2],
    }

# ---------------------------------------------------------------- 353 selection
old_by_score = sorted(prev_ids, key=lambda z: (score[z], Z.index(z)))
new_by_score = sorted(set(Z) - prev_ids, key=lambda z: (score[z], Z.index(z)))
display_selected = old_by_score[:3] + new_by_score[:2]
# Reserve: best-ranked non-display zodiac under the same neutral rule. Note this
# happens to be 鷄, the sign that was reserve in 352 as well; it is not a carry-over.
rest = sorted(set(Z) - set(display_selected), key=lambda z: (score[z], Z.index(z)))
reserve = rest[0]
pool_members = set(display_selected) | {reserve}
display = sorted(display_selected, key=lambda z: (score[z], Z.index(z)))
pool = sorted(pool_members, key=lambda z: (score[z], Z.index(z)))
top = display[0]
A, B, C, D = display[1:5]
pair, triple = [A, B], [A, C, D]
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert len(display) == 5 and len(pool) == 6 and len(set(display) & prev_ids) == 3
# Code totals follow the zodiac code sizes: 馬 has five numbers, the other eleven have four.
# 353 shows 狗/牛/鼠/羊/龍 and pool adds 鷄; every one of those five/six signs has four codes,
# so this version yields 20 display codes and 24 pool codes rather than 21/25.
assert len(display_codes) == sum(CODE_LEN[z] for z in display) == 20 and len(pool_codes) == sum(CODE_LEN[z] for z in pool) == 24
# Locked expectation for this data cutoff
# (all-12 rank order: 1 狗 2 牛 3 鼠 4 鷄 5 羊 6 龍 7 猴 8 馬 9 虎 10 豬 11 蛇 12 兔).
assert order == ['狗', '牛', '鼠', '鷄', '羊', '龍', '猴', '馬', '虎', '豬', '蛇', '兔'], order
assert top == '狗' and (A, B, C, D) == ('牛', '鼠', '羊', '猴') and reserve == '鷄', (top, A, B, C, D, reserve)
assert display == ['狗', '牛', '鼠', '羊', '猴'] and pool == ['狗', '牛', '鼠', '鷄', '羊', '猴']
assert set(display) & prev_ids == {'鼠', '羊', '猴'} and set(display) - prev_ids == {'狗', '牛'}

# raw pre-constraint top six, reported for transparency
raw_top6 = order[:6]

# ---------------------------------------------------------------- 352 settlement
prior = json.loads(PRIOR_CAND.read_text(encoding='utf-8'))
sel = prior['selection']
actual_set, actual_ids, bc = set(nums), set(zods), Counter(zods)
dset, pset = set(sel['display_codes_sorted']), set(sel['universe_codes_sorted'])
d3 = set(sel['display_zodiacs'])
v352 = {
    'top_zodiac': sel['top_zodiac'], 'top_hit': sel['top_zodiac'] in actual_ids,
    'top_ball_hits': bc[sel['top_zodiac']],
    'pair_zodiacs': sel['pair_zodiacs'],
    'pair_identity_hits': sorted(set(sel['pair_zodiacs']) & actual_ids),
    'pair_identity_hit_count': len(set(sel['pair_zodiacs']) & actual_ids),
    'pair_ball_hits': sum(bc[z] for z in sel['pair_zodiacs']),
    'triple_zodiacs': sel['triple_zodiacs'],
    'triple_identity_hits': sorted(set(sel['triple_zodiacs']) & actual_ids),
    'triple_identity_hit_count': len(set(sel['triple_zodiacs']) & actual_ids),
    'triple_ball_hits': sum(bc[z] for z in sel['triple_zodiacs']),
    'display_zodiacs': sel['display_zodiacs'],
    'display_identity_hits': sorted(d3 & actual_ids),
    'display_identity_hit_count': len(d3 & actual_ids),
    'display_previous_identities_in_list': sorted(d3 & prev_ids_351),
    'display_previous_identity_count_in_list': len(d3 & prev_ids_351),
    'actual_repeated_identities_from351': sorted(actual_ids & prev_ids_351),
    'actual_repeated_identity_count_from351': len(actual_ids & prev_ids_351),
    'display_number_hits': sorted(dset & actual_set),
    'display_number_hit_count': len(dset & actual_set),
    'pool_zodiacs': sel['universe_zodiacs'],
    'pool_identity_hits': sorted(set(sel['universe_zodiacs']) & actual_ids),
    'pool_identity_hit_count': len(set(sel['universe_zodiacs']) & actual_ids),
    'pool_number_hits': sorted(pset & actual_set),
    'pool_number_hit_count': len(pset & actual_set),
    'reserve_zodiac': sel['reserve_zodiacs'][0],
    'reserve_identity_hit': sel['reserve_zodiacs'][0] in actual_ids,
    'reserve_number_hits': sorted(set(CODE[sel['reserve_zodiacs'][0]]) & actual_set),
}
assert v352['display_identity_hits'] == ['鼠'] and v352['top_hit'] is False
assert v352['actual_repeated_identities_from351'] == ['虎', '鼠']

trans = [len(ids(a) & ids(b)) for a, b in zip(rows, rows[1:])]
empirical = {
    'transitions': len(trans), 'exactly_three': trans.count(3),
    'exactly_three_rate': trans.count(3) / len(trans),
    'mean': statistics.mean(trans), 'distribution': dict(sorted(Counter(trans).items())),
    'latest_100_exactly_three': trans[-100:].count(3), 'latest_100_mean': statistics.mean(trans[-100:]),
    'last_transition_overlap_352_from_351': trans[-1],
}
# exact uniform 7-of-49 overlap distribution for 353 given the 7 distinct 352 identities
outside = 49 - sum(CODE_LEN[z] for z in prev_ids)
dp = {(0, 0): 1}
for z in sorted(prev_ids):
    k = CODE_LEN[z]
    nd = defaultdict(int)
    for (b, h), ways in dp.items():
        for j in range(k + 1):
            if b + j <= 7:
                nd[(b + j, h + (j > 0))] += ways * comb(k, j)
    dp = nd
exact = Counter()
for (b, h), ways in dp.items():
    r = 7 - b
    if 0 <= r <= outside:
        exact[h] += ways * comb(outside, r)
den = comb(49, 7)
exact_overlap = {
    'previous_distinct_identities': sorted(prev_ids), 'previous_identity_count': len(prev_ids),
    'denominator': den,
    'distribution': {str(i): {'ways': exact[i], 'probability': exact[i] / den} for i in range(8)},
    'expected_overlap': sum(i * n for i, n in exact.items()) / den,
    'exactly_three_probability': exact[3] / den,
    'most_likely_overlap': max(range(8), key=lambda i: exact[i]),
}
expect_hits = {
    'display21_expected_ball_hits': 7 * 21 / 49, 'pool25_expected_ball_hits': 7 * 25 / 49,
    'display21_observed_352': v352['display_number_hit_count'], 'pool25_observed_352': v352['pool_number_hit_count'],
}

# free-text / structural notes kept consistent across every artifact
SELECTION_RULE = ('Average ranks over six W35/W40/W45 deltas, with ball-count and appearance-period '
                  'changes scaled to four-code equivalents; exploratory, post hoc and not preregistered.')
CONSTRAINT_NOTE = ('Displayed five = the three best-ranked 352 identities (鼠, 羊, 猴) + the two best-ranked '
                   'identities that were not in 352 (狗, 牛). Pool adds reserve 鷄. NOTE the shortfall: the '
                   'third "old" pick 猴 ranks 7th overall, while 鷄 (4th) and 龍 (6th) rank higher; the '
                   '3-old/2-new split is a list-structure convention carried over from the 352 release, so it '
                   'was kept, but it costs ranking quality this period and is not a forecast that exactly three '
                   'identities will repeat. All 12 signs were re-ranked; no sign was forced in or out to hit a '
                   'code count, so 20/24 codes result instead of 21/25.')
TOP_NOTE = ('狗 is the top single pick and is separate from A-D. Pool (6) = 狗 + A-D + reserve 鷄, i.e. the '
            'displayed five (狗 A-D) plus the reserve. This "coverage" arrangement matches the 352 candidate '
            'structure: top outside A-D, reserve outside the displayed five.')
OLD_NOTE = ('The three "old" slots go to the best-ranked 352 identities: 鼠 (rank 3), 羊 (5), 猴 (7). '
            '猴 is the weak link: 鷄 (4) and 龍 (6) rank higher overall but were not in 352, so under the '
            '3-old/2-new list convention they are passed over for display.')

candidate = {
    'schema_version': '2026353-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026352-all7-draws.csv', 'base_sha256': sha(BASE), 'base_rows': 1082,
        'derived_path': 'observations/2026353-all7-draws.csv', 'derived_sha256': hashlib.sha256(derived_bytes).hexdigest(),
        'derived_rows': 1083, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2026353-source-352.json',
        'source_screenshot_sha256': SCREENSHOT_SHA,
        'prior_candidate_path': 'observations/2026352-candidate.json', 'prior_candidate_sha256': sha(PRIOR_CAND),
    },
    'source_status': {
        'latest_draw': 'user-provided screenshot with visible issue and draw datetime (2026-12-18 21:32:32); two third-party result pages agreed on the ordered numbers',
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn; third-party pages listed the next issue as 2026353',
    },
    'selection': {
        'universe_zodiacs': pool, 'top_zodiac': top,
        'A_zodiac': A, 'B_zodiac': B, 'C_zodiac': C, 'D_zodiac': D,
        'pair_zodiacs': pair, 'triple_zodiacs': triple,
        'display_zodiacs': display, 'reserve_zodiacs': [reserve],
        'display_zodiac_ranks': {z: order.index(z) + 1 for z in display},
        'pool_zodiac_ranks': {z: order.index(z) + 1 for z in pool},
        'raw_top6_before_constraint': raw_top6,
        'display_previous_identity_overlap': sorted(set(display) & prev_ids),
        'display_previous_identity_count': len(set(display) & prev_ids),
        'display_new_identities': sorted(set(display) - prev_ids),
        'display_new_identity_count': len(set(display) - prev_ids),
        'display_codes_sorted': display_codes, 'display_code_count': len(display_codes),
        'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
        'top_overlap_mode': 'coverage', 'top_separate_from_A_to_D': True,
        'shared_A_risk': '牛 is shared by pair and triple; if 牛 is absent both combination columns are incomplete.',
        'selection_rule': SELECTION_RULE,
        'constraint_note': CONSTRAINT_NOTE, 'slot_note': TOP_NOTE, 'old_slot_note': OLD_NOTE,
    },
    'universe_number_map_2026': CODE,
    'limitations': [
        'Combinations are an exploratory list, not a probability claim and not a guarantee.',
        'The composite rank was fixed after reviewing historical data; it is not a preregistered or validated model.',
        'Recent frequency differences are descriptive; historical hot/cold counts do not change future draw probabilities.',
        'Exactly three previous-draw identities inside the displayed five is a list-structure requirement, not a forecast of the real repeat count.',
        'Third-party agreement on the 2026352 result is not official or regulatory certification, and endpoints may share an upstream.',
        'A single period result (hit or miss) cannot validate or refute the selection rule.',
    ],
}
dumpj(OBS / '2026353-candidate.json', candidate)

freeze = {
    'schema_version': '2026353-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'forecast-time candidate freeze after exploratory analysis; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial_public_release',
    'created_from_user_instruction': 'Append the user-supplied 2026352 screenshot, update the site, settle 2026352 and give a next-issue zodiac candidate.',
    'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'target_draw_status': 'Assumed not yet drawn when this record was written (2026-12-18 UTC); third-party pages listed 2026353 as the next issue. This record is not a trusted timestamp.',
    'publication_status': 'Prepared for public release at the user request; Git commit/Pages deployment status is verified separately and this JSON is not proof of deployment.',
    'publication_note': 'The six-metric ranking was specified after reviewing historical data. The candidate is frozen here for later scoring; the method is neither preregistered nor validated.',
    'candidate_path': 'observations/2026353-candidate.json',
    'analysis_path': 'observations/2026353-analysis.md',
    'input_sha256': hashlib.sha256(derived_bytes).hexdigest(),
    'source_screenshot_sha256': SCREENSHOT_SHA,
    'selection': candidate['selection'],
    'draw_status': 'Assumed target because the user asked for the next issue after 2026352.',
}
dumpj(OBS / '2026353-freeze-record.json', freeze)

settlement = {
    'schema_version': '2026352-postdraw-settlement-v1',
    'target_period': 2026352, 'record_type': 'append-only screenshot-transcribed-settlement',
    'source_record_path': 'observations/2026353-source-352.json',
    'numbers_ordered': nums, 'zodiacs_ordered': zods,
    'draw_datetime': '2026-12-18 21:32:32',
    'distinct_identities': sorted(actual_ids), 'distinct_identity_count': len(actual_ids),
    'previous_351_distinct_identities': sorted(prev_ids_351),
    'actual_repeated_identities_from351': sorted(actual_ids & prev_ids_351),
    'actual_repeated_identity_count_from351': len(actual_ids & prev_ids_351),
    'candidate_version_scored': 'observations/2026352-candidate.json',
    'v352_settlement': v352,
    'number_hit_expectations_if_uniform_7_of_49': expect_hits,
    'interpretation': ('Miss on almost every column: top 狗 absent, display 1/5 identities and 1/21 codes, '
                       'pair 1/2, triple 0/3, pool 1/6 identities and 1/25 codes, reserve absent. '
                       '351->352 repeated only 虎 and 鼠, i.e. 2 identities, so the demanded 3-old display '
                       'structure was impossible to satisfy in this period. Single-draw misses do not refute '
                       'a rule any more than single hits validate it.'),
    'source_caveat': 'User-supplied screenshot with visible issue and datetime; two third-party pages agreed on the ordered numbers; no official certification.',
    'version_boundary': {
        'candidate_version_scored': 'observations/2026352-candidate.json',
        'original_preregistration_for_352': 'none created; the 352 list was itself an exploratory, post hoc candidate',
        'note': 'All tabulated columns belong only to the 2026352 candidate as published. No 352 file, preregistration, frozen record or SHA list is rewritten by this settlement.',
    },
}
dumpj(OBS / '2026352-settlement.json', settlement)

report = {
    'target_period': TARGET,
    'conditioning_note': 'Conditional forecast using the user-supplied 2026352 screenshot as the latest outcome; two third-party result pages agreed on the ordered numbers, which is not an official certification.',
    'input': {
        'base_csv_path': BASE.relative_to(ROOT).as_posix(), 'base_csv_sha256': sha(BASE), 'base_csv_rows': len(raw),
        'base_csv_latest_period': raw[-1]['period'],
        'derived_csv_path': DERIVED.relative_to(ROOT).as_posix(), 'derived_csv_sha256': hashlib.sha256(derived_bytes).hexdigest(),
        'derived_csv_rows': len(rows), 'source_record_path': SOURCE.relative_to(ROOT).as_posix(),
        'source_screenshot_sha256': SCREENSHOT_SHA, 'screenshot_row': row,
        'integrity': {'invalid_rows': [], 'duplicate_number_rows': [], 'distinct_mismatch_rows': []},
    },
    'retrospective_2026352': {'actual_numbers_ordered': nums, 'actual_zodiacs_ordered': zods, **v352},
    'repeat_analysis_through_352': {'empirical': empirical, 'exact_uniform_baseline_for_353': exact_overlap},
    'latest_12_zodiac_primary_ranking': rank_table,
    'selection_sensitivity': sensitivity,
    'proposed_2026353_candidate': candidate['selection'],
    'limitations': candidate['limitations'],
}
dumpj(OBS / '2026353-analysis-audit.json', report)

print(json.dumps({
    'derived_csv_sha256': hashlib.sha256(derived_bytes).hexdigest(),
    'base_csv_sha256': sha(BASE),
    'ranking': [(r['rank'], r['zodiac'], r['average_primary_rank'], r['previous_draw_identity']) for r in rank_table],
    'sensitivity': sensitivity,
    'settlement_352': v352,
    'repeat': {'empirical': empirical, 'exact': exact_overlap},
    'candidate': candidate['selection'],
}, ensure_ascii=False, indent=2))
