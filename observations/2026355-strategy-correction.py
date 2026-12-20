#!/usr/bin/env python3
"""2026355 strategy correction (revision 2).

Rebuilds the number->zodiac code map per Chinese-New-Year era directly from the
2405-row history file, recomputes the pre-draw state-class table with the
era-accurate five-code sign, re-tests every class with draw-clustered standard
errors, re-derives the ranking rule, and replays the previously published rule
(revision 1) against the corrected rule.

Writes observations/2026355-strategy-correction.json.  Read-only on the CSV.
"""
import csv, json, math, itertools, statistics
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
CSV = OBS / 'macaujc2-history-2020130-2026354.csv'
Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZN = {z: i for i, z in enumerate(Z)}
P4 = 1 - comb(45, 7) / comb(49, 7)          # uniform P(a 4-code identity appears)
P5 = 1 - comb(44, 7) / comb(49, 7)          # uniform P(the 5-code identity appears)

rows = list(csv.DictReader(CSV.open(encoding='utf-8-sig')))
PER = [int(r['period']) for r in rows]
N = len(PER)
BALL = [[int(r[f'ball_{i}']) for i in range(1, 8)] for r in rows]
LAB = [['鷄' if r[f'zodiac_{i}'] == '雞' else r[f'zodiac_{i}'] for i in range(1, 8)] for r in rows]
ID = [frozenset(l) for l in LAB]

# ---------------------------------------------------------------- era (§ code map)
# The code->zodiac map rotates at Chinese New Year, not on 1 January.  A new era
# starts at the first row where >=4 of the 7 balls carry a zodiac that contradicts
# the map already learned in the running era.  The five-code sign is the zodiac
# that owns 5 of the 49 numbers in that era's map.
map_now, eras, start = {}, [], 0
for t in range(N):
    bad = sum(1 for i in range(7) if BALL[t][i] in map_now and map_now[BALL[t][i]] != LAB[t][i])
    if bad >= 4:
        eras.append({'rows': list(range(start, t)), 'map': dict(map_now)})
        map_now, start = {}, t
    for i in range(7):
        map_now[BALL[t][i]] = LAB[t][i]
eras.append({'rows': list(range(start, N)), 'map': dict(map_now)})

FIVE, ERA, CODE = [None] * N, [None] * N, {}
for k, e in enumerate(eras):
    cnt = Counter(e['map'].values())
    five = [z for z, c in cnt.items() if c == 5][0]
    e['five_code_zodiac'] = five
    for t in e['rows']:
        FIVE[t], ERA[t] = five, k
    cm = defaultdict(list)
    for n, z in e['map'].items():
        cm[z].append(n)
    CODE[k] = {z: sorted(v) for z, v in sorted(cm.items())}

# calendar-year labelling for the bug report
year_five = {}
for t in range(N):
    year_five.setdefault(PER[t] // 1000, Counter(FIVE[t]).most_common(1)[0][0])
mis_rows = sum(1 for t in range(N) if FIVE[t] != year_five[PER[t] // 1000])
SAME = [t for t in range(N - 1) if ERA[t] == ERA[t + 1]]


def streak(z, t):
    s, k = 0, ERA[t]
    while t >= 0 and ERA[t] == k and z in ID[t]:
        s += 1
        t -= 1
    return s


def gap(z, t):
    g, k = 0, ERA[t]
    while t >= 0 and ERA[t] == k and z not in ID[t]:
        g += 1
        t -= 1
    return g


def nball(z, t):
    return sum(1 for x in LAB[t] if x == z)


def klass(z, t):
    if z == FIVE[t]:
        return 'five_present' if z in ID[t] else 'five_absent'
    if z in ID[t]:
        return '4present_streak2p_single' if (streak(z, t) >= 2 and nball(z, t) == 1) else '4present_other'
    g = gap(z, t)
    return '4absent_gap1' if g == 1 else ('4absent_gap2-3' if g <= 3 else '4absent_gap4p')


# ---------------------------------------------------------------- class table + clustered t
CLS = ['five_present', 'five_absent', '4present_streak2p_single', '4present_other',
       '4absent_gap1', '4absent_gap2-3', '4absent_gap4p']
STRUCT = {'five_present': P5, 'five_absent': P5, '4present_streak2p_single': P4, '4present_other': P4,
          '4absent_gap1': P4, '4absent_gap2-3': P4, '4absent_gap4p': P4}
hits = defaultdict(int)
trials = defaultdict(int)
per_draw = []          # (draw index, {class: (hits, trials)})
for t in SAME:
    d = defaultdict(lambda: [0, 0])
    for z in Z:
        c = klass(z, t)
        d[c][0] += 1 if z in ID[t + 1] else 0
        d[c][1] += 1
        hits[c] += 1 if z in ID[t + 1] else 0
        trials[c] += 1
    per_draw.append(d)

table = {}
for c in CLS:
    r = hits[c] / trials[c]
    dif = [d[c][0] - r * d[c][1] for d in per_draw]          # per-draw residual
    v = [x * x for x in dif]
    n = len(SAME)
    # clustered (by draw) variance of the residual sum -> se of the rate
    var_sum = (sum(v) - sum(dif) ** 2 / n) / (n - 1)
    se = math.sqrt(n * var_sum) / trials[c]
    table[c] = {
        'rate': r, 'hits': hits[c], 'trials': trials[c],
        'structural_uniform': STRUCT[c],
        'excess_pp': 100 * (r - STRUCT[c]),
        'clustered_t_vs_structural': (r - STRUCT[c]) / se,
    }

# pooled five-code row (present + absent)
five_rows = [d for d in per_draw]
h5 = sum(d['five_present'][0] + d['five_absent'][0] for d in five_rows)
n5 = sum(d['five_present'][1] + d['five_absent'][1] for d in five_rows)
r5 = h5 / n5
res5 = [d['five_present'][0] + d['five_absent'][0] - r5 * (d['five_present'][1] + d['five_absent'][1]) for d in per_draw]
n = len(SAME)
se5 = math.sqrt(n * (sum(x * x for x in res5) - sum(res5) ** 2 / n) / (n - 1)) / n5
five_pooled = {'rate': r5, 'hits': h5, 'trials': n5, 'structural_uniform': P5,
               'excess_pp': 100 * (r5 - P5), 'clustered_t_vs_structural': (r5 - P5) / se5}

# ---------------------------------------------------------------- own-identity baselines
own, own_n = {}, {}
for z in Z:
    tt = [t for t in range(N) if FIVE[t] != z]
    own[z] = sum(1 for t in tt if z in ID[t]) / len(tt)
    own_n[z] = len(tt)
base_hit, base_tot = defaultdict(int), defaultdict(int)
for t in SAME:
    for z in Z:
        c = klass(z, t)
        if c == 'five_present' or c == 'five_absent':
            continue
        ex = (1 if z in ID[t + 1] else 0) - own[z]
        base_hit[c] += ex
        base_tot[c] += 1
# clustered se of mean excess per class
base_tab = {}
for c in CLS:
    if c.startswith('five'):
        continue
    dif = []
    for d in per_draw:
        s = 0.0
        for z in Z:
            if klass(z, SAME[len(dif)]) == c:
                s += (1 if z in ID[SAME[len(dif)] + 1] else 0) - own[z]
        dif.append(s)
    n = len(SAME)
    var_sum = (sum(x * x for x in dif) - sum(dif) ** 2 / n) / (n - 1)
    se = math.sqrt(n * var_sum) / base_tot[c]
    base_tab[c] = {'mean_excess_pp': 100 * base_hit[c] / base_tot[c], 'clustered_t': (base_hit[c] / base_tot[c]) / se,
                   'trials': base_tot[c]}

# ---------------------------------------------------------------- ranking rules
TIER = {'five_present': 0, 'five_absent': 0, '4present_streak2p_single': 1, '4absent_gap1': 2,
        '4present_other': 2, '4absent_gap2-3': 3, '4absent_gap4p': 4}
TIER_NAME = {0: '五码肖档', 1: '连≥2·单球档', 2: '并列档（缺席1期 / 上期出现但不在前两档）',
             3: '缺席2–3期档', 4: '缺席≥4期档'}


def r30(z, t):
    lo = max(0, t - 29)
    return sum(1 for u in range(lo, t + 1) if z in ID[u]) / (t + 1 - lo)


def rule_rev1(t):
    """Previously published rule: raw class rate, ties by 30-draw rate, 50-draw rate, page order."""
    r50 = {}
    for z in Z:
        lo = max(0, t - 49)
        r50[z] = sum(1 for u in range(lo, t + 1) if z in ID[u]) / (t + 1 - lo)
    return sorted(Z, key=lambda z: (-table[klass(z, t)]['rate'], -r30(z, t), -r50[z], ZN[z]))[:5]


def rule_rev2(t, k=5):
    """Corrected rule: coarse tiers by evidence strength, ties inside a tier by the
    identity's own four-code long-run base rate (expanding window), then page order."""
    def ob(z):
        tt = [u for u in range(t) if FIVE[u] != z]
        return sum(1 for u in tt if z in ID[u]) / len(tt) if tt else P4
    r = sorted(Z, key=lambda z: (TIER[klass(z, t)], -ob(z), ZN[z]))
    return r if k is None else r[:k]


def replay(fn):
    h = [sum(1 for z in fn(t) if z in ID[t + 1]) for t in SAME]
    nul = [5 * len(ID[t + 1]) / 12 for t in SAME]
    return h, nul


h1, nul = replay(rule_rev1)
h2, _ = replay(rule_rev2)
d = [a - b for a, b in zip(h2, h1)]
diff = {'mean_diff': statistics.mean(d), 'paired_t': statistics.mean(d) / (statistics.stdev(d) / math.sqrt(len(d)))}
walk = {
    'transitions': len(SAME),
    'rev1_published_mean': statistics.mean(h1),
    'rev2_corrected_mean': statistics.mean(h2),
    'uniform_null_mean': statistics.mean(nul),
    'rev2_minus_rev1': diff,
    'rev2_last300': statistics.mean(h2[-300:]),
    'rev1_last300': statistics.mean(h1[-300:]),
    'last500_diff': statistics.mean(h2[-500:]) - statistics.mean(h1[-500:]),
    'per_era_rev2': [{'era': k, 'five_code_zodiac': e['five_code_zodiac'],
                      'rev2': statistics.mean([h for h, t in zip(h2, SAME) if ERA[t] == k]),
                      'null': statistics.mean([n for n, t in zip(nul, SAME) if ERA[t] == k]),
                      'n': sum(1 for t in SAME if ERA[t] == k)} for k, e in enumerate(eras)],
}

# ---------------------------------------------------------------- cutoff state / picks
T = N - 1
state = []
for z in Z:
    state.append({'zodiac': z, 'class': klass(z, T), 'tier': TIER[klass(z, T)],
                  'tier_name': TIER_NAME[TIER[klass(z, T)]],
                  'own_4code_base_rate': own[z], 'own_4code_rows': own_n[z],
                  'in_2026354': z in ID[T], 'streak': streak(z, T), 'gap': gap(z, T),
                  'balls_in_2026354': nball(z, T), 'code_count': len(CODE[ERA[T]][z]),
                  'rate30': r30(z, T)})
rk = rule_rev2(T, None)
disp, res = rk[:5], rk[5]
top, A, B, C, D = disp[0], disp[1], disp[2], disp[3], disp[4]
pair, triple = [A, B], [A, C, D]
C26 = CODE[ERA[T]]
disp_codes = sorted(n for z in disp for n in C26[z])
pool_codes = sorted(n for z in disp + [res] for n in C26[z])


def p_all(S):
    S = list(dict.fromkeys(S))
    cs = [len(C26[z]) for z in S]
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
layout = {'P_top': p_all([top]), 'P_pair': p_all(pair), 'P_triple': p_all(triple),
          'expected_complete_columns': p_all([top]) + p_all(pair) + p_all(triple),
          'P_any_column': p_any, 'P_all_three': p_all(list(set().union(*cols)))}
e_ids = {'display': sum(P5 if z == FIVE[T] else P4 for z in disp),
         'pool': sum(P5 if z == FIVE[T] else P4 for z in disp + [res])}

out = {
    'schema_version': '2026355-strategy-correction-v1',
    'target_period': 2026355, 'analysis_cutoff_period': 2026354,
    'record_type': 'non-official exploratory strategy correction; not a preregistration',
    'is_original_preregistration': False,
    'input_path': 'observations/macaujc2-history-2020130-2026354.csv',
    'rows': N,
    'bug': {
        'what': 'The five-code signing zodiac was taken from the calendar year of the period number (period//1000).',
        'why_wrong': 'The number->zodiac code map rotates at Chinese New Year. The 2026 map only starts at 2026048 (2026-02-19); 2026001-2026047 still belonged to the 蛇 era.',
        'rows_mislabeled': mis_rows,
        'share_mislabeled': mis_rows / N,
    },
    'era_map_from_data': [
        {'era': k, 'first_period': PER[e['rows'][0]], 'last_period': PER[e['rows'][-1]],
         'rows': len(e['rows']), 'five_code_zodiac': e['five_code_zodiac'],
         'code_map': CODE[k]} for k, e in enumerate(eras)],
    'calendar_year_five_code_zodiac': {str(y): z for y, z in year_five.items()},
    'same_era_transitions': len(SAME),
    'class_table_era_corrected': table,
    'five_code_pooled': five_pooled,
    'class_vs_own_baseline': base_tab,
    'own_4code_base_rate': {z: {'rate': own[z], 'rows': own_n[z]} for z in Z},
    'walk_forward': walk,
    'state_after_2026354': state,
    'ranking_2026355': rk,
    'picks_2026355': {
        'universe_zodiacs': disp + [res], 'display_zodiacs': disp, 'reserve_zodiacs': [res],
        'top_zodiac': top, 'A_zodiac': A, 'B_zodiac': B, 'C_zodiac': C, 'D_zodiac': D,
        'pair_zodiacs': pair, 'triple_zodiacs': triple,
        'display_codes_sorted': disp_codes, 'display_code_count': len(disp_codes),
        'universe_codes_sorted': pool_codes, 'universe_code_count': len(pool_codes),
        'top_overlap_mode': 'coverage',
        'display_previous_identity_overlap': sorted([z for z in disp if z in ID[T]], key=lambda z: ZN[z]),
        'display_previous_identity_count': sum(1 for z in disp if z in ID[T]),
        'display_new_identities': [z for z in disp if z not in ID[T]],
        'pool_previous_identity_count': sum(1 for z in disp + [res] if z in ID[T]),
    },
    'layout_uniform': layout,
    'expected_identity_hits_uniform': e_ids,
    'notes': [
        'Class rates are estimated in-sample on the same history that ranks the identities; they carry no out-of-sample status.',
        'Draw-clustered t statistics treat the 12 identities within one transition as dependent.',
        'The corrected rule and the previously published rule replay within 0.007 identities of five; neither beats the other significantly.',
        'The 兔 / 鼠 ordering inside the tie tier rests on own-base rates that are only weakly persistent (early-vs-late correlation about 0.5); treat it as a deterministic tie-break, not a forecast.',
    ],
}
# ---------------------------------------------------------------- tie-break variants (does the tie-break do any work?)
def rule_tier(t, mode):
    def ob(z):
        tt = [u for u in range(t) if FIVE[u] != z]
        return sum(1 for u in tt if z in ID[u]) / len(tt) if tt else P4
    def key(z):
        base = (TIER[klass(z, t)],)
        if mode == 'ownbase':
            return base + (-ob(z), ZN[z])
        if mode == 'r30':
            return base + (-r30(z, t), ZN[z])
        return base + (ZN[z],)
    return sorted(Z, key=key)[:5]


tiebreak = {}
for mode in ('ownbase', 'r30', 'page'):
    h, _ = replay(lambda t, m=mode: rule_tier(t, m))
    tiebreak[mode] = {'mean': statistics.mean(h), 'last300': statistics.mean(h[-300:]),
                      'last500': statistics.mean(h[-500:])}
tb = [a - b for a, b in zip(replay(lambda t: rule_tier(t, 'ownbase'))[0], replay(lambda t: rule_tier(t, 'page'))[0])]
tiebreak['ownbase_minus_page'] = {'mean_diff': statistics.mean(tb),
                                  'paired_t': statistics.mean(tb) / (statistics.stdev(tb) / math.sqrt(len(tb)))}
out['tiebreak_variants'] = tiebreak

(OBS / '2026355-strategy-correction.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('era rows mislabeled:', mis_rows, f'({100*mis_rows/N:.1f}%)')
for k, e in enumerate(eras):
    print(' era', k, PER[e['rows'][0]], PER[e['rows'][-1]], e['five_code_zodiac'], len(e['rows']))
for c in CLS:
    print(f" {c:26s} {100*table[c]['rate']:5.2f}% n={table[c]['trials']:5d} excess {table[c]['excess_pp']:+5.2f}pp t {table[c]['clustered_t_vs_structural']:+5.2f}")
print('five pooled: %.2f%% excess %+.2fpp t %+.2f' % (100*five_pooled['rate'], five_pooled['excess_pp'], five_pooled['clustered_t_vs_structural']))
print('walk:', {k: v for k, v in walk.items() if k != 'per_era_rev2'})
print('picks:', disp, 'reserve', res, 'top', top, 'pair', pair, 'triple', triple)
print('display codes', disp_codes, len(disp_codes), 'pool', len(pool_codes))
print('tiebreak variants:', out['tiebreak_variants'])
