#!/usr/bin/env python3
"""Append the user-supplied 2026353 result, settle 2026353 (v1 and v2 candidates
kept unchanged), and build the exploratory 2026354 candidate plus all pages,
JSON records and hash lists for this release.

Inputs are read-only: every 2026352/2026353 file and both 2026353 candidate
versions are never rewritten. The 2026353 row is appended to NEW derived files.
The candidate is a conditional, non-official exploratory list; it is neither a
preregistration nor evidence of an edge.
"""
import csv, io, json, math, statistics, hashlib, re
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
CHART = ROOT / 'zodiac_trend.html'
HIST = OBS / 'macaujc2-history-2020130-2026352.csv'
BASE_CSV = OBS / '2026353-all7-draws.csv'
DERIVED_CSV = OBS / '2026354-all7-draws.csv'
DERIVED_HIST = OBS / 'macaujc2-history-2020130-2026353.csv'
TARGET = 2026354
CUTOFF = 2026353

Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZN = {z: i for i, z in enumerate(Z)}
CODE = {'鼠': [7, 19, 31, 43], '牛': [6, 18, 30, 42], '虎': [5, 17, 29, 41], '兔': [4, 16, 28, 40],
        '龍': [3, 15, 27, 39], '蛇': [2, 14, 26, 38], '馬': [1, 13, 25, 37, 49], '羊': [12, 24, 36, 48],
        '猴': [11, 23, 35, 47], '鷄': [10, 22, 34, 46], '狗': [9, 21, 33, 45], '豬': [8, 20, 32, 44]}
KL = {z: len(v) for z, v in CODE.items()}
YF = {2020: '鼠', 2021: '牛', 2022: '虎', 2023: '兔', 2024: '龍', 2025: '蛇', 2026: '馬'}   # five-code sign per year


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dumpj(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def q(k):
    return 1 - comb(49 - k, 7) / comb(49, 7)


# ------------------------------------------------------------------ 353 result row
nums = [34, 46, 43, 16, 42, 31, 21]
zods_in = ['鷄', '鷄', '鼠', '兔', '牛', '鼠', '狗']
n2z26 = {n: z for z, ns in CODE.items() for n in ns}
assert len(set(nums)) == 7 and all(1 <= n <= 49 for n in nums)
assert zods_in == [n2z26[n] for n in nums], (zods_in, [n2z26[n] for n in nums])
dist = sorted(set(zods_in))
assert len(dist) == 5

row = {'period': '2026353', 'date': '2026-12-19',
       'source': 'user_provided_text_message_third_party_history_agreed',
       **{f'ball_{i + 1}': str(nums[i]) for i in range(7)},
       **{f'zodiac_{i + 1}': zods_in[i] for i in range(7)},
       'distinct_zodiacs': '5', 'repeat_extra_balls': '2'}

raw = list(csv.DictReader(BASE_CSV.read_text(encoding='utf-8-sig').splitlines()))
assert len(raw) == 1083 and raw[-1]['period'] == '2026352'
assert '2026353' not in {r['period'] for r in raw}
fn = list(raw[0].keys())
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=fn, lineterminator='\n')
w.writeheader()
for r in list(raw) + [row]:
    w.writerow({k: r[k] for k in fn})
DERIVED_CSV.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines()))) == 1084

# derived long-history CSV (2404 rows), original untouched
hraw = list(csv.DictReader(HIST.read_text(encoding='utf-8-sig').splitlines()))
assert len(hraw) == 2403 and hraw[-1]['period'] == '2026352'
hfn = list(hraw[0].keys())
hrow = {'period': '2026353', 'draw_time': '2026-12-19 21:32:32',
        **{f'ball_{i + 1}': str(nums[i]) for i in range(7)},
        **{f'zodiac_{i + 1}': zods_in[i] for i in range(7)},
        'distinct_zodiacs': '5', 'repeat_extra_balls': '2'}
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=hfn, lineterminator='\n')
w.writeheader()
for r in hraw + [hrow]:
    w.writerow({k: r[k] for k in hfn})
DERIVED_HIST.write_text(buf.getvalue(), encoding='utf-8')
assert len(list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines()))) == 2404

source = {
    'schema_version': '2026354-user-source-record-v1',
    'record_type': 'user_provided_text_message_transcription_with_third_party_history_crosscheck',
    'period': 2026353,
    'date': '2026-12-19',
    'date_basis': 'issue date from the draw sequence (353 follows 2026-12-18); the user message itself contained no date',
    'numbers_ordered': nums,
    'zodiacs_ordered': zods_in,
    'six_main_numbers': nums[:6],
    'special_number': nums[6],
    'distinct_zodiacs': dist,
    'distinct_zodiac_count': len(dist),
    'ball_duplicates': {'鷄': 2, '鼠': 2},
    'number_zodiac_consistency': 'all seven number-zodiac pairs match the project 2026 map (鷄 10/22/34/46, 鼠 7/19/31/43, 兔 4/16/28/40, 牛 6/18/30/42, 狗 9/21/33/45)',
    'user_message_text': '最新开奖：34 46 43 16 42 31 21 鸡鸡鼠兔牛鼠狗',
    'independent_verification': ('not an official or regulatory certification. A third-party history endpoint '
                                  '(history.macaumarksix.com/history/macaujc2/y/2026, fetched 2026-12-19 UTC) lists '
                                  'issue 2026353 with openTime 2026-12-19 21:32:32 and openCode 34,46,43,16,42,31,21; see '
                                  'observations/2026354-source-crosscheck.json. That endpoint was the source of the '
                                  '2403-period history file in this repository, so this is agreement within the same '
                                  'third-party lineage, not two independent confirmations.'),
    'screenshot': None,
    'notes': 'User sent a text message (no image). Zodiac labels in the message are transcribed; the third-party '
             'history file uses 雞 for 鷄. The user message order 34 46 43 16 42 31 21 matches the endpoint order.',
}
dumpj(OBS / '2026354-source-353.json', source)

cross = {
    'schema_version': '2026354-source-crosscheck-v1',
    'period': 2026353,
    'checked_on_utc': '2026-12-19',
    'user_message_transcription': {'numbers_ordered': nums, 'zodiacs_ordered': zods_in},
    'endpoints': [{
        'name': 'history.macaumarksix.com macaujc2 yearly history (2026)',
        'url': 'https://history.macaumarksix.com/history/macaujc2/y/2026',
        'observed_issue': 2026353,
        'observed_datetime': '2026-12-19 21:32:32',
        'observed_open_code': '34,46,43,16,42,31,21',
        'observed_zodiacs': '雞,雞,鼠,兔,牛,鼠,狗',
        'matches_user_message': True,
    }],
    'conclusion': ('The user text message and the third-party yearly history endpoint agree on issue, ordered '
                   'numbers, zodiac labels and draw time. The same endpoint family provided the repository history '
                   'file, so this is not independent confirmation and not official/regulatory certification.'),
    'not_used_for_selection': True,
}
dumpj(OBS / '2026354-source-crosscheck.json', cross)

Path(OBS / '2026354-user-input-audit.csv').write_text(
    'period,issue_visible,datetime_visible,transcription,map_check,independent_crosscheck\n'
    '2026353,text message,no (date from sequence),"34鷄,46鷄,43鼠,16兔,42牛,31鼠 + 21狗",'
    'all seven number-zodiac pairs match the project 2026 map,'
    '"third-party history endpoint agrees on issue/order/zodiacs/time; same lineage as repository history, not official"\n',
    encoding='utf-8')

# ------------------------------------------------------------------ datasets
P, B, IDs = [], [], []
for r in list(csv.DictReader(DERIVED_CSV.read_text(encoding='utf-8-sig').splitlines())):
    P.append(int(r['period']))
    B.append([int(r[f'ball_{i}']) for i in range(1, 8)])
    zs = [('鷄' if r[f'zodiac_{i}'] == '雞' else r[f'zodiac_{i}']) for i in range(1, 8)]
    assert all(z in Z for z in zs) and len(set(zs)) == int(r['distinct_zodiacs'])
    IDs.append(set(zs))
N = len(IDs)
T = N - 1
assert P[T] == CUTOFF and len(IDs[T]) == 5

LP, LB, LIDS, LK = [], [], [], []
for r in list(csv.DictReader(DERIVED_HIST.read_text(encoding='utf-8-sig').splitlines())):
    LP.append(int(r['period']))
    LB.append([int(r[f'ball_{i}']) for i in range(1, 8)])
    zs = [('鷄' if r[f'zodiac_{i}'] == '雞' else r[f'zodiac_{i}']) for i in range(1, 8)]
    LIDS.append(set(zs))
NL = len(LP)
assert NL == 2404 and LP[-1] == CUTOFF

# ------------------------------------------------------------------ helpers
def kof(z, t, P_=None):
    y = (P_ or P)[t] // 1000
    return 5 if z == YF[y] else 4


def streak(z, t, IDS_=None):
    I = IDS_ or IDs
    s = 0
    while t >= 0 and z in I[t]:
        s += 1
        t -= 1
    return s


def gap(z, t, IDS_=None):
    I = IDS_ or IDs
    g = 0
    while t >= 0 and z not in I[t]:
        g += 1
        t -= 1
    return g


def zdiff(a, b):
    p1, p0 = a[0] / a[1], b[0] / b[1]
    pool = (a[0] + b[0]) / (a[1] + b[1])
    se = math.sqrt(pool * (1 - pool) * (1 / a[1] + 1 / b[1]))
    return {'diff': p1 - p0, 'z': (p1 - p0) / se}


STATE = {}
for z in Z:
    STATE[z] = {
        'in_2026353': z in IDs[T], 'ball_count_2026353': sum(b == z for b in
                                                              [n2z26[n] for n in B[T]]),
        'code_count_2026': KL[z], 'streak': streak(z, T), 'gap': gap(z, T),
        'rate30': sum(z in IDs[u] for u in range(T - 29, T + 1)) / 30,
        'rate50': sum(z in IDs[u] for u in range(T - 49, T + 1)) / 50,
        'rate100': sum(z in IDs[u] for u in range(T - 99, T + 1)) / 100,
        'rate250': sum(z in IDs[u] for u in range(T - 249, T + 1)) / 250,
    }

# ------------------------------------------------------------------ statistics, same-year transitions (1084-row CSV)
same = [t for t in range(N - 1) if P[t] // 1000 == P[t + 1] // 1000]
trans = [len(IDs[t] & IDs[t + 1]) for t in same]
cls = defaultdict(lambda: [0, 0])
for t in same:
    for z in Z:
        k = (('present' if z in IDs[t] else 'absent'), kof(z, t))
        cls[k][0] += z in IDs[t + 1]
        cls[k][1] += 1
rate = {f'{a}_{b}': {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]} for (a, b), v in cls.items()}

mb, sb = [0, 0], [0, 0]
for t in same:
    for z in IDs[t]:
        if kof(z, t) != 4:
            continue
        tgt = mb if sum(b == z for b in [n2z26[n] for n in B[t]]) >= 2 else sb
        tgt[0] += z in IDs[t + 1]
        tgt[1] += 1
multi_ball = {'multi_ball_identities': {'hits': mb[0], 'trials': mb[1], 'rate': mb[0] / mb[1]},
              'single_ball_identities': {'hits': sb[0], 'trials': sb[1], 'rate': sb[0] / sb[1]},
              **zdiff(mb, sb),
              'note': 'identity level, in-year transitions, four-code signs present in the previous draw'}

st_tab = defaultdict(lambda: [0, 0])
for t in same:
    for z in IDs[t]:
        if kof(z, t) != 4:
            continue
        s = min(streak(z, t), 4)
        st_tab[s][0] += z in IDs[t + 1]
        st_tab[s][1] += 1
gp_tab = defaultdict(lambda: [0, 0])
for t in same:
    for z in Z:
        if z in IDs[t] or kof(z, t) != 4:
            continue
        g = gap(z, t)
        lab = '1' if g == 1 else '2-3' if g <= 3 else '4-7' if g <= 7 else '8+'
        gp_tab[lab][0] += z in IDs[t + 1]
        gp_tab[lab][1] += 1
five_tab = defaultdict(lambda: [0, 0])
for t in same:
    sign = YF[P[t] // 1000]
    g = gap(sign, t)
    lab = 'in_draw' if g == 0 else 'gap1' if g == 1 else 'gap2' if g == 2 else 'gap3-4' if g <= 4 else 'gap5+'
    five_tab[lab][0] += sign in IDs[t + 1]
    five_tab[lab][1] += 1
K = [len(s) for s in IDs]
k5t = [t for t in same if K[t] == 5]
ov5 = [len(IDs[t] & IDs[t + 1]) for t in k5t]
num_rep = [len(set(B[t]) & set(B[t + 1])) for t in same]
# same-year only, full history (long CSV)
lsame = [t for t in range(NL - 1) if LP[t] // 1000 == LP[t + 1] // 1000]
lcls = defaultdict(lambda: [0, 0])
for t in lsame:
    for z in Z:
        k = (('present' if z in LIDS[t] else 'absent'), kof(z, t, LP))
        lcls[k][0] += z in LIDS[t + 1]
        lcls[k][1] += 1
lrate = {f'{a}_{b}': {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]} for (a, b), v in lcls.items()}
lK = [len(s) for s in LIDS]
lk5 = [t for t in lsame if lK[t] == 5]
lov5 = [len(LIDS[t] & LIDS[t + 1]) for t in lk5]
ltrans = [len(LIDS[t] & LIDS[t + 1]) for t in lsame]
lmb, lsb = [0, 0], [0, 0]
lfield = {'multi_ball_identities': [0, 0], 'single_ball_identities': [0, 0]}
for t in lsame:
    for z in LIDS[t]:
        if kof(z, t, LP) != 4:
            continue
        rec = next(r for r in hraw if r['period'] == str(LP[t]))
        bc = sum(1 for i in range(1, 8) if ('鷄' if rec[f'zodiac_{i}'] == '雞' else rec[f'zodiac_{i}']) == z)
        tgt = lmb if bc >= 2 else lsb
        tgt[0] += z in LIDS[t + 1]
        tgt[1] += 1
lmulti_ball = {'multi_ball_identities': {'hits': lmb[0], 'trials': lmb[1], 'rate': lmb[0] / lmb[1]},
               'single_ball_identities': {'hits': lsb[0], 'trials': lsb[1], 'rate': lsb[0] / lsb[1]},
               **zdiff(lmb, lsb),
               'note': 'identity level, in-year transitions, four-code signs present in the previous draw'}

# ------------------------------------------------------------------ 353 settlements (both published versions)
prev_ids = IDs[T - 1]
rep_from_352 = sorted(IDs[T] & prev_ids)


def score(sel, ball_zod):
    disp = sel['display_zodiacs']
    pool = sel['universe_zodiacs']
    dc = sorted(n for z in disp for n in CODE[z])
    pc = sorted(n for z in pool for n in CODE[z])
    hit = set(nums)
    bz = Counter(ball_zod)
    return {
        'top_zodiac': sel['top_zodiac'], 'top_hit': sel['top_zodiac'] in IDs[T],
        'top_ball_hits': bz.get(sel['top_zodiac'], 0),
        'pair_zodiacs': sel['pair_zodiacs'],
        'pair_identity_hits': [z for z in sel['pair_zodiacs'] if z in IDs[T]],
        'pair_identity_hit_count': sum(z in IDs[T] for z in sel['pair_zodiacs']),
        'pair_ball_hits': sum(bz.get(z, 0) for z in sel['pair_zodiacs']),
        'triple_zodiacs': sel['triple_zodiacs'],
        'triple_identity_hits': [z for z in sel['triple_zodiacs'] if z in IDs[T]],
        'triple_identity_hit_count': sum(z in IDs[T] for z in sel['triple_zodiacs']),
        'triple_ball_hits': sum(bz.get(z, 0) for z in sel['triple_zodiacs']),
        'display_zodiacs': disp,
        'display_identity_hits': [z for z in disp if z in IDs[T]],
        'display_identity_hit_count': sum(z in IDs[T] for z in disp),
        'display_number_hits': sorted(set(dc) & hit),
        'display_number_hit_count': len(set(dc) & hit),
        'display_code_count': len(dc),
        'display_number_hit_expectation_uniform': round(7 * len(dc) / 49, 4),
        'pool_zodiacs': pool,
        'pool_identity_hits': [z for z in pool if z in IDs[T]],
        'pool_identity_hit_count': sum(z in IDs[T] for z in pool),
        'pool_number_hits': sorted(set(pc) & hit),
        'pool_number_hit_count': len(set(pc) & hit),
        'pool_code_count': len(pc),
        'pool_number_hit_expectation_uniform': round(7 * len(pc) / 49, 4),
        'reserve_zodiacs': sel['reserve_zodiacs'],
        'reserve_identity_hits': [z for z in sel['reserve_zodiacs'] if z in IDs[T]],
        'reserve_number_hits': sorted(set().union(*[set(CODE[z]) for z in sel['reserve_zodiacs']]) & hit)
        if sel['reserve_zodiacs'] else [],
    }


sel_v2 = json.loads((OBS / '2026353-candidate-v2.json').read_text(encoding='utf-8'))['selection']
sel_v1 = json.loads((OBS / '2026353-candidate.json').read_text(encoding='utf-8'))['selection']
ball_zod = zods_in
s_v2 = score(sel_v2, ball_zod)
s_v1 = score(sel_v1, ball_zod)

settle = {
    'schema_version': '2026353-postdraw-settlement-v2',
    'target_period': 2026353,
    'record_type': 'append-only settlement; settles the published v2 candidate and, separately, the superseded v1 candidate',
    'source_record_path': 'observations/2026354-source-353.json',
    'numbers_ordered': nums,
    'zodiacs_ordered': zods_in,
    'ball_duplicate_zodiacs': {'鷄': 2, '鼠': 2},
    'distinct_identities': dist,
    'distinct_identity_count': len(dist),
    'previous_2026352_distinct_identities': sorted(prev_ids),
    'actual_repeated_identities_from_352': rep_from_352,
    'actual_repeated_identity_count_from_352': len(rep_from_352),
    'candidate_version_scored': 'observations/2026353-candidate-v2.json',
    'v2_settlement': s_v2,
    'v1_settlement_kept_separate': s_v1,
    'version_boundary': {
        'candidate_version_scored': 'observations/2026353-candidate-v2.json',
        'v1_status': 'superseded for display before the draw; settled here only for the record, kept unchanged',
        'original_preregistration_for_353': 'none created; both v1 and v2 lists were exploratory and post hoc',
        'note': 'No 353 candidate, freeze record, audit, report or SHA list is rewritten by this settlement.',
    },
    'interpretation': ('v2 got 2/5 displayed identities (鼠, 鷄) and 4/21 displayed numbers, 3/6 pool identities '
                       '(鼠, 鷄 plus reserve 牛) and 5/25 pool numbers; Top 馬 missed; pair 鼠＋虎 1/2; triple 鼠＋蛇＋鷄 '
                       '2/3. Every zodiac that v2 excluded (兔, 牛, 狗) appeared; 兔 and 狗 were not in the pool at all. '
                       '353 repeated only 兔 and 鼠 from 352, i.e. 2 identities, so the 3-old/2-new display '
                       'convention did not match reality again (352→353 = 2, like 351→352 = 2). '
                       'Single-draw results neither validate nor refute the rule.'),
    'source_caveat': ('User text message (no image) plus one third-party yearly history endpoint that agrees on issue, '
                      'order, zodiac labels and draw time; the endpoint belongs to the same third-party lineage as the '
                      'repository history file. Not official or regulatory certification.'),
}
dumpj(OBS / '2026353-settlement-v2.json', settle)

# ------------------------------------------------------------------ 354 selection (exploratory, stated rule)
P4, A4, P5, A5 = rate['present_4']['rate'], rate['absent_4']['rate'], rate['present_5']['rate'], rate['absent_5']['rate']
old_ranked = sorted([z for z in Z if z in IDs[T]],
                    key=lambda z: (-STATE[z]['streak'], -STATE[z]['rate30'], -STATE[z]['rate50'], ZN[z]))
old3 = old_ranked[:3]
new4 = sorted([z for z in Z if z not in IDs[T] and KL[z] == 4],
              key=lambda z: (STATE[z]['gap'] != 1, -STATE[z]['rate30'], -STATE[z]['rate50'], ZN[z]))
five_absent = [z for z in Z if z not in IDs[T] and KL[z] == 5]
assert five_absent == ['馬'] and old3 == ['鼠', '兔', '鷄'] and new4[:3] == ['羊', '蛇', '虎'], (five_absent, old3, new4)
top = five_absent[0]
display_new = [top, new4[0]]                        # 馬 (five-code) + 羊 (gap-1 new four-code)
reserve = [new4[1]]                                 # 蛇: next best new-side sign
rest = sorted(old3 + [new4[0]], key=lambda z: (-STATE[z]['rate30'], -STATE[z]['rate50'], ZN[z]))
assert rest == ['鷄', '鼠', '羊', '兔'], rest
A, B, C, D = rest
assert top == '馬' and (A, B, C, D) == ('鷄', '鼠', '羊', '兔'), (top, A, B, C, D)
pair, triple = [A, B], [A, C, D]
display = [top, A, B, C, D]
pool = display + reserve
display_codes = sorted(n for z in display for n in CODE[z])
pool_codes = sorted(n for z in pool for n in CODE[z])
assert len(display_codes) == 21 and len(pool_codes) == 25
assert set(display) & IDs[T] == {'鼠', '兔', '鷄'} and set(display) - IDs[T] == {'馬', '羊'}
assert set(pool) == set(old3 + display_new + reserve)
assert pair == ['鷄', '鼠'] and triple == ['鷄', '羊', '兔'] and reserve == ['蛇']
assert display == ['馬', '鷄', '鼠', '羊', '兔'] and pool == ['馬', '鷄', '鼠', '羊', '兔', '蛇']
assert set(display) == set(old3 + display_new) and set(display) & IDs[T] == {'鼠', '兔', '鷄'}

sel = {
    'universe_zodiacs': pool, 'top_zodiac': top,
    'A_zodiac': A, 'B_zodiac': B, 'C_zodiac': C, 'D_zodiac': D,
    'pair_zodiacs': pair, 'triple_zodiacs': triple,
    'display_zodiacs': display, 'reserve_zodiacs': reserve,
    'display_previous_identity_overlap': sorted(set(display) & IDs[T]),
    'display_previous_identity_count': len(set(display) & IDs[T]),
    'display_new_identities': sorted(set(display) - IDs[T]),
    'display_new_identity_count': len(set(display) - IDs[T]),
    'pool_previous_identity_count': len(set(pool) & IDs[T]),
    'pool_new_identity_count': len(set(pool) - IDs[T]),
    'display_codes_sorted': display_codes, 'display_code_count': len(display_codes),
    'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
    'top_overlap_mode': 'coverage', 'top_separate_from_A_to_D': True,
    'shared_A_risk': '鷄 is A and sits in both pair and triple; if 鷄 is absent both combination columns stay incomplete.',
    'selection_rule': ('Same tie-break as the 353 v2 revision, re-run on the 2403-period history plus the 2026353 row. '
                       'Old side: the three 2026353 identities with the strongest repeat support (streak, then 30-draw '
                       'appearance rate, then 50-draw rate) = 鼠, 兔, 鷄. New side: the five-code sign 馬 is mandatory '
                       'when absent (single-sign appearance probability 55.4% for five codes vs 47.2% for four; in this '
                       'history 54.6% absent-five, 56.8% after a gap of 2); the other slots take the newly absent '
                       'four-code signs with gap 1 and the highest 30/50-draw rates (羊, then 蛇 as reserve). '
                       'Roles: A-D ordered by 30-draw appearance rate. Exploratory, post hoc, not preregistered.'),
    'structure_note': ('Display five = 3 identities from 2026353 (鼠, 兔, 鷄) + 馬 (five-code, absent in 353, gap 2) + '
                       '羊 (new); reserve 蛇. Pool six = 3 old + 3 new. The 3-old/2-new display split is the same '
                       'list-structure convention as earlier releases; it is not a forecast that exactly three '
                       'identities repeat. 353 actually repeated two identities from 352 (兔, 鼠), and 352 repeated '
                       'two from 351.'),
    'slot_note': ('Top 馬 is separate from A-D. A=鷄, B=鼠, C=羊, D=兔; pair = A+B = 鷄＋鼠; triple = A+C+D = 鷄＋羊＋兔. '
                  'The pair is a subset of the triple, so a missing 鷄 or 鼠 breaks the pair even when the triple holds.'),
}

candidate = {
    'schema_version': '2026354-candidate-exploratory-v1',
    'record_type': 'conditional_manual_candidate_nonofficial',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'input_commitment': {
        'base_path': 'observations/2026353-all7-draws.csv', 'base_sha256': sha(BASE_CSV), 'base_rows': 1083,
        'derived_path': 'observations/2026354-all7-draws.csv', 'derived_sha256': sha(DERIVED_CSV), 'derived_rows': 1084,
        'long_history_path': 'observations/macaujc2-history-2020130-2026353.csv', 'long_history_sha256': sha(DERIVED_HIST),
        'long_history_rows': 2404, 'latest_period': CUTOFF,
        'source_record_path': 'observations/2026354-source-353.json',
        'prior_candidate_path': 'observations/2026353-candidate-v2.json',
        'prior_candidate_sha256': sha(OBS / '2026353-candidate-v2.json'),
        'prior_candidate_v1_path': 'observations/2026353-candidate.json',
        'prior_candidate_v1_sha256': sha(OBS / '2026353-candidate.json'),
    },
    'source_status': {
        'latest_draw': ('user text message (34 46 43 16 42 31 21 / 雞雞鼠兔牛鼠狗) cross-checked against one '
                        'third-party yearly history endpoint that agrees on issue, order, zodiac labels and time '
                        '2026-12-19 21:32:32; same third-party lineage as the repository history file'),
        'forecast_scope': 'Conditional next-issue proposal; no official/regulatory certification of any draw result',
        'target_draw_status_at_publication': 'assumed not yet drawn (2026-12-19 Asia/Shanghai)',
    },
    'selection': sel,
    'universe_number_map_2026': CODE,
    'limitations': [
        'Exploratory list, not a probability claim, not a guarantee, and not a preregistered model.',
        'The rule was fixed after seeing the 2026353 result; it has no out-of-sample standing.',
        'Streak and recent-rate differences between candidate identities are statistically weak (see report); the only sizeable and repeated signal is the five-code sign appearance probability, which is a structural property of a 5-code zodiac.',
        'Exactly three previous-draw identities inside the displayed five is a list-structure convention.',
        'The 2026353 result comes from a user text message and one third-party endpoint of the same lineage as the repository history file; neither is official or regulatory certification.',
        'A single period result cannot validate or refute the selection rule.',
    ],
}
dumpj(OBS / '2026354-candidate.json', candidate)

freeze = {
    'schema_version': '2026354-forecast-record-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'record_type': 'pre-result candidate freeze; not a method preregistration',
    'status': 'conditional_manual_candidate_nonofficial',
    'is_original_preregistration': False,
    'is_frozen_for_target_before_result': None,
    'created_from_user_instruction': 'User: "最新开奖：34 46 43 16 42 31 21 鸡鸡鼠兔牛鼠狗，分析失败原因，并预测下期，然后更新网站" (2026-12-19)',
    'target_draw_status': 'Assumed not yet drawn at publication time (2026-12-19 Asia/Shanghai); this record is not a trusted timestamp.',
    'candidate_path': 'observations/2026354-candidate.json',
    'input_sha256': sha(DERIVED_CSV),
    'selection': sel,
}
dumpj(OBS / '2026354-freeze-record.json', freeze)

# ------------------------------------------------------------------ structure baseline (exact, uniform 7 of 49)
def structure_baseline(selection):
    columns = [{selection['top_zodiac']}, set(selection['pair_zodiacs']), set(selection['triple_zodiacs'])]
    dp = {(0, 0): 1}
    for idx, z in enumerate(Z):
        k = KL[z]
        nxt = {}
        for (used, mask), ways in dp.items():
            for take in range(min(k, 7 - used) + 1):
                key = (used + take, mask | ((1 << idx) if take else 0))
                nxt[key] = nxt.get(key, 0) + ways * comb(k, take)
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
    den = comb(49, 7)
    assert sum(hist.values()) == den
    return {'model': 'uniform seven-number subset of 49; exact combinatorial structure only',
            'denominator': den,
            'complete_columns_distribution': {k: {'ways': w, 'probability': w / den} for k, w in hist.items()},
            'individual_column_completion': {k: {'ways': w, 'probability': w / den} for k, w in indiv.items()},
            'expected_complete_columns': sum(int(k) * w for k, w in hist.items()) / den}


def expected_hits(selection):
    n_old_p4 = sum(1 for z in selection['display_zodiacs'] if z in IDs[T] and KL[z] == 4)
    n_old_p5 = sum(1 for z in selection['display_zodiacs'] if z in IDs[T] and KL[z] == 5)
    n_new_p4 = sum(1 for z in selection['display_zodiacs'] if z not in IDs[T] and KL[z] == 4)
    n_new_p5 = sum(1 for z in selection['display_zodiacs'] if z not in IDs[T] and KL[z] == 5)
    p_old_p4, p_old_p5 = P4, P5
    p_new_p4, p_new_p5 = A4, A5
    disp = n_old_p4 * p_old_p4 + n_old_p5 * p_old_p5 + n_new_p4 * p_new_p4 + n_new_p5 * p_new_p5
    pool_c = Counter(KL[z] for z in selection['universe_zodiacs'])
    pool_o = [z for z in selection['universe_zodiacs'] if z in IDs[T]]
    pool_n = [z for z in selection['universe_zodiacs'] if z not in IDs[T]]
    pool = (sum(1 for z in pool_o if KL[z] == 4) * P4 + sum(1 for z in pool_o if KL[z] == 5) * P5 +
            sum(1 for z in pool_n if KL[z] == 4) * A4 + sum(1 for z in pool_n if KL[z] == 5) * A5)
    display_u = sum(q(KL[z]) for z in selection['display_zodiacs'])
    pool_u = sum(q(KL[z]) for z in selection['universe_zodiacs'])
    return {'display_empirical': disp, 'pool_empirical': pool,
            'display_uniform': display_u, 'pool_uniform': pool_u,
            'random_six_uniform': 6 * q(4), 'random_six_empirical': 6 * A4,
            'note': ('Expected distinct identities hit. Empirical column = in-year class rates of the 1084-row CSV; '
                     'uniform column = 7 of 49 drawn at random with the 2026 code map. The two differ by about 0.05, '
                     'which is the size of this dataset\'s present-vs-absent gap, not a forecast edge.')}


def backtest_rule():
    hits = []
    for t in range(N - 1):
        cur = IDs[t]
        if len(cur) == 5:
            pass
        olds = sorted([z for z in Z if z in cur], key=lambda z: (-streak(z, t), -sum(z in IDs[u] for u in range(t - 29, t + 1)),
                                                                 -sum(z in IDs[u] for u in range(t - 49, t + 1)), ZN[z]))[:3]
        five = YF[P[t] // 1000]
        newz = [z for z in Z if z not in cur and KL[z] == 4]
        newz = sorted(newz, key=lambda z: (gap(z, t) != 1, -sum(z in IDs[u] for u in range(t - 29, t + 1)),
                                           -sum(z in IDs[u] for u in range(t - 49, t + 1)), ZN[z]))
        pick = set(olds)
        if five not in cur:
            pick.add(five)
        for z in newz:
            if len(pick) >= 6:
                break
            pick.add(z)
        if len(pick) == 6 and len(cur) >= 1:
            hits.append(len(pick & IDs[t + 1]))
    return {'transitions': len(hits), 'mean_identities_hit': statistics.mean(hits),
            'note': 'In-sample replay of the stated rule over the transitions of the 1084-row CSV; not out-of-sample evidence.'}


baseline = structure_baseline(sel)
base_353 = structure_baseline(sel_v2)

stats = {
    'dataset_short': {'path': 'observations/2026354-all7-draws.csv', 'sha256': sha(DERIVED_CSV), 'rows': N,
                      'first_period': P[0], 'last_period': P[-1], 'transitions': N - 1,
                      'same_year_transitions': len(same)},
    'dataset_long': {'path': 'observations/macaujc2-history-2020130-2026353.csv', 'sha256': sha(DERIVED_HIST),
                     'rows': NL, 'first_period': LP[0], 'last_period': LP[-1], 'same_year_transitions': len(lsame)},
    'distinct_identities_per_draw_K': {'distribution': {str(k): v for k, v in sorted(Counter(K).items())},
                                       'mean': statistics.mean(K)},
    'overlap_between_consecutive_draws_short': {
        'distribution': {str(k): v for k, v in sorted(Counter(trans).items())},
        'mean': statistics.mean(trans), 'exactly_three_rate': trans.count(3) / len(trans),
        'P_ge3': sum(1 for x in trans if x >= 3) / len(trans)},
    'overlap_between_consecutive_draws_long': {
        'distribution': {str(k): v for k, v in sorted(Counter(ltrans).items())},
        'mean': statistics.mean(ltrans), 'exactly_three_rate': ltrans.count(3) / len(ltrans),
        'P_ge3': sum(1 for x in ltrans if x >= 3) / len(ltrans)},
    'after_previous_K5_short': {'n': len(k5t), 'overlap_mean': statistics.mean(ov5),
                                'overlap_distribution': {str(k): v for k, v in sorted(Counter(ov5).items())},
                                'P_ge3': sum(1 for x in ov5 if x >= 3) / len(ov5)},
    'after_previous_K5_long': {'n': len(lk5), 'overlap_mean': statistics.mean(lov5),
                               'overlap_distribution': {str(k): v for k, v in sorted(Counter(lov5).items())},
                               'P_ge3': sum(1 for x in lov5 if x >= 3) / len(lov5)},
    'identity_class_rates_short': rate,
    'identity_class_rates_long': lrate,
    'present_vs_absent_four_code_short': zdiff(cls[('present', 4)], cls[('absent', 4)]),
    'present_vs_absent_four_code_long': zdiff(lcls[('present', 4)], lcls[('absent', 4)]),
    'multi_ball_vs_single_ball_short': multi_ball,
    'multi_ball_vs_single_ball_long': lmulti_ball,
    'repeat_rate_by_streak_four_code_short': {str(k): {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]}
                                              for k, v in sorted(st_tab.items())},
    'absent_appear_rate_by_gap_four_code_short': {k: {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]}
                                                  for k, v in sorted(gp_tab.items())},
    'five_code_sign_appear_rate_by_gap_short': {k: {'hits': v[0], 'trials': v[1], 'rate': v[0] / v[1]}
                                                for k, v in sorted(five_tab.items())},
    'uniform_identity_probability': {'four_codes': q(4), 'five_codes': q(5)},
    'number_level_repeat_short': {'transitions': len(num_rep), 'mean': statistics.mean(num_rep),
                                  'uniform_expectation': 1.0,
                                  'standard_error': statistics.stdev(num_rep) / math.sqrt(len(num_rep))},
    'state_after_2026353': STATE,
}

record = {
    'schema_version': '2026354-analysis-audit-v1',
    'target_period': TARGET, 'analysis_cutoff_period': CUTOFF,
    'is_original_preregistration': False,
    'conditioning_note': 'Conditional forecast that treats the user-supplied 2026353 message as the result; not an official result.',
    'input': {
        'base_csv_path': 'observations/2026353-all7-draws.csv', 'base_csv_sha256': sha(BASE_CSV),
        'base_csv_rows': 1083, 'derived_csv_path': 'observations/2026354-all7-draws.csv',
        'derived_csv_sha256': sha(DERIVED_CSV), 'derived_csv_rows': 1084,
        'long_history_path': 'observations/macaujc2-history-2020130-2026353.csv',
        'long_history_sha256': sha(DERIVED_HIST), 'long_history_rows': 2404,
        'source_record_path': 'observations/2026354-source-353.json',
        'integrity': {'invalid_rows': [], 'duplicate_number_rows': [], 'distinct_mismatch_rows': []},
    },
    'retrospective_2026353': {
        'actual_numbers_ordered': nums, 'actual_zodiacs_ordered': zods_in,
        'distinct_identities': dist, 'distinct_identity_count': len(dist),
        'ball_duplicate_zodiacs': {'鷄': 2, '鼠': 2},
        'actual_repeated_identities_from_352': rep_from_352,
        'v2': s_v2, 'v1_superseded': s_v1,
    },
    'statistics': stats,
    'exact_uniform_structural_baseline': {'for_2026354_layout': baseline, 'for_2026353_v2_layout': base_353},
    'expected_identities_hit_2026354': expected_hits(sel),
    'rule_backtest_in_sample': backtest_rule(),
    'limitations': candidate['limitations'],
}
dumpj(OBS / '2026354-analysis-audit.json', record)

print(json.dumps({'selection': sel, 'settle_v2_display': s_v2['display_identity_hits'],
                  'settle_v2_numbers': s_v2['display_number_hits'], 'settle_v2_pool_ids': s_v2['pool_identity_hits'],
                  'baseline_354': baseline['expected_complete_columns'], 'baseline_353v2': base_353['expected_complete_columns'],
                  'expected': record['expected_identities_hit_2026354'], 'backtest': record['rule_backtest_in_sample'],
                  'rates': {k: round(v['rate'], 4) for k, v in rate.items()}}, ensure_ascii=False, indent=1))
