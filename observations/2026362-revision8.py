#!/usr/bin/env python3
"""Revision 8 correction for the 2026362 candidate (pre-draw, 2026-12-28).

Trigger: after the revision-7 candidate for 2026362 was published, the user
objected that the display contained all four identities drawn in 2026361
（鼠牛虎羊） - i.e. the unified ordering mechanically repeated the previous
draw on this K=4 cutoff state, where our own after-K4 replay already
measured the unified ordering BELOW the uniform null (rev7 2.2569 vs
2.2946). The user asked for the prediction to be replaced.

Revision 8 adds a K=4-state branch: when the previous draw has K=4, order
identities by their after-K4 broad-class presence rates (estimated on all
144 same-era after-K4 transitions), tie-broken by the overall subklass3
rate, streak length, previous balls, absence length and page order. On all
other previous-K states the revision-7 unified ordering stands.

Honesty box: the branch replay is in-sample (2.3681 vs uniform 2.2946) but
its halves flip (-0.0637 / +0.2106) and the cross-half check (rates from one
half applied to the other) is ~null (+0.0162 / -0.0081). NO edge is claimed;
the change replaces a mechanical repeat-the-previous-draw list, on a state
where just-drawn identities repeat at 0.4531 vs a 0.4853 baseline, with a
conditionally-described list. The revision-7 candidate files are retained
unchanged as superseded records; the 362 settlement will score revision 8.

Outputs:
  observations/2026362-candidate-rev8.json
  observations/2026362-freeze-record-rev8.json
  observations/2026361-revision8-correction.json
"""
import csv, hashlib, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OBS = ROOT / 'observations'
Z = ['鼠', '牛', '虎', '兔', '龍', '蛇', '馬', '羊', '猴', '鷄', '狗', '豬']
ZI = {z: i for i, z in enumerate(Z)}

def rd(name):
    return json.loads((OBS / name).read_text(encoding='utf-8'))

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def dumpj(name, obj):
    (OBS / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('wrote', name)

audit = rd('2026362-analysis-audit.json')
eras = audit['era_map_from_data']
CODE = eras[-1]['code_map']
rows = list(csv.DictReader(open(OBS / 'macaujc2-history-2020130-2026361.csv', encoding='utf-8')))
LP = [int(r['period']) for r in rows]
LZ = [[('鷄' if r[f'zodiac_{i}'] == '雞' else r[f'zodiac_{i}']) for i in range(1, 8)] for r in rows]
LIDS = [set(z) for z in LZ]
ERA = [next(j for j, e in enumerate(eras) if e['first_period'] <= p <= e['last_period']) for p in LP]
FIVE = [eras[ERA[t]]['five_code_zodiac'] for t in range(len(LP))]
assert LP[-1] == 2026361 and len(LIDS[-1]) == 4

def streak(z, t):
    s = 0
    while t >= 0 and z in LIDS[t]:
        s += 1; t -= 1
    return s

def gap(z, t):
    g = 0
    while t >= 0 and z not in LIDS[t]:
        g += 1; t -= 1
    return g

def retgap(z, t):
    if z in LIDS[t] and streak(z, t) == 1 and t - 1 >= 0 and ERA[t - 1] == ERA[t]:
        return gap(z, t - 1)
    return 99

def balls(z, t):
    return LZ[t].count(z)

def sub3(z, t):
    if z == FIVE[t]:
        return 'five_present' if z in LIDS[t] else (
            'fiveabs_gap1' if gap(z, t) == 1 else 'fiveabs_gap2' if gap(z, t) == 2 else 'fiveabs_gap3p')
    if z in LIDS[t]:
        if streak(z, t) >= 2:
            return 'streak2p_single' if balls(z, t) == 1 else 'streak2p_multi'
        return 's1ret1' if retgap(z, t) <= 1 else 's1ret2p'
    g = gap(z, t)
    return 'gap1' if g == 1 else ('gap2_3' if g <= 3 else 'gap4p')

def broad(z, t):
    s = sub3(z, t)
    if s == 'five_present':
        return 'five_present'
    if s.startswith('fiveabs'):
        return 'five_absent'
    if s == 'streak2p_single':
        return '4present_streak2p_single'
    if s in ('streak2p_multi', 's1ret1', 's1ret2p'):
        return '4present_other'
    if s == 'gap1':
        return '4absent_gap1'
    if s == 'gap2_3':
        return '4absent_gap2-3'
    return '4absent_gap4p'

SAME = [t for t in range(len(LP) - 1) if ERA[t] == ERA[t + 1]]
K4 = [t for t in SAME if len(LIDS[t]) == 4]
assert len(K4) == 144, len(K4)

def rates(trans, keyfun):
    acc = {}
    for t in trans:
        for z in Z:
            v = acc.setdefault(keyfun(z, t), [0, 0])
            v[1] += 1
            v[0] += int(z in LIDS[t + 1])
    return {k: {'hits': v[0], 'trials': v[1], 'rate': round(v[0] / v[1], 4)} for k, v in sorted(acc.items())}

overall_sub3 = rates(SAME, sub3)
k4_broad = rates(K4, broad)
half = len(K4) // 2
k4_broad_early, k4_broad_late = rates(K4[:half], broad), rates(K4[half:], broad)
k4_sub3 = rates(K4, sub3)

def order_r8(t, rate_tbl):
    return sorted(Z, key=lambda z: (-rate_tbl[broad(z, t)]['rate'],
                                    -overall_sub3[sub3(z, t)]['rate'],
                                    -streak(z, t), balls(z, t), gap(z, t), ZI[z]))

def replay(trans, fn):
    hs, ns = [], []
    for t in trans:
        hs.append(len(set(fn(t)[:5]) & LIDS[t + 1]))
        ns.append(5 * len(LIDS[t + 1]) / 12)
    return {'n': len(hs), 'mean': round(statistics.mean(hs), 4),
            'null': round(statistics.mean(ns), 4),
            'diff': round(statistics.mean(hs) - statistics.mean(ns), 4)}

rep_in = replay(K4, lambda t: order_r8(t, k4_broad))
rep_cross_e_on_l = replay(K4[half:], lambda t: order_r8(t, k4_broad_early))
rep_cross_l_on_e = replay(K4[:half], lambda t: order_r8(t, k4_broad_late))
rep_halves = {'early': replay(K4[:half], lambda t: order_r8(t, k4_broad)),
              'late': replay(K4[half:], lambda t: order_r8(t, k4_broad))}
print('rev8 in-sample', rep_in)
print('rev8 cross early->late', rep_cross_e_on_l, 'late->early', rep_cross_l_on_e)

T = len(LP) - 1
order = order_r8(T, k4_broad)
display, reserve = order[:5], [order[5]]
pair, triple = [order[0], order[1]], [order[0], order[2], order[3]]
assert order == ['馬', '鷄', '豬', '鼠', '牛', '虎', '羊', '龍', '蛇', '猴', '狗', '兔'], order
pool = display + reserve
display_codes = sorted(c for z in display for c in CODE[z])
pool_codes = sorted(c for z in pool for c in CODE[z])
prev_drawn = sorted(LIDS[T], key=lambda z: ZI[z])
overlap = [z for z in display if z in LIDS[T]]
drawn_in_pool = [z for z in pool if z in LIDS[T]]
print('rev8 display', display, 'reserve', reserve, 'pair', pair, 'triple', triple)
print('codes', display_codes, pool_codes)
print('overlap with 361 drawn:', overlap, 'pool:', drawn_in_pool)

base_csv = OBS / '2026361-all7-draws.csv'
derived_csv = OBS / '2026362-all7-draws.csv'
hist_csv = OBS / 'macaujc2-history-2020130-2026361.csv'
input_commitment = {
    'base_csv': 'observations/2026361-all7-draws.csv', 'base_rows': 1091, 'base_sha256': sha(base_csv),
    'derived_csv': 'observations/2026362-all7-draws.csv', 'derived_rows': 1092, 'derived_sha256': sha(derived_csv),
    'long_history_csv': 'observations/macaujc2-history-2020130-2026361.csv',
    'long_history_rows': len(rows), 'long_history_sha256': sha(hist_csv),
}
rev7_cand = rd('2026362-candidate.json')
selection = {
    'universe_zodiacs': pool,
    'display_zodiacs': display,
    'reserve_zodiacs': reserve,
    'top_zodiac': order[0], 'A_zodiac': order[1], 'B_zodiac': order[2],
    'C_zodiac': order[3], 'D_zodiac': order[4],
    'pair_zodiacs': pair, 'triple_zodiacs': triple,
    'display_codes_sorted': display_codes, 'universe_codes_sorted': pool_codes,
    'display_code_count': len(display_codes), 'universe_code_count': len(pool_codes),
    'overlap_mode': 'coverage',
    'display_previous_identity_count': len(overlap),
    'display_previous_identity_overlap': overlap,
    'display_new_identities': [z for z in display if z not in LIDS[T]],
    'drawn_2026361_identities_in_pool': drawn_in_pool,
    'changes_vs_revision7': {
        'superseded_display': rev7_cand['selection']['display_zodiacs'],
        'superseded_reserve': rev7_cand['selection']['reserve_zodiacs'],
        'superseded_pair': rev7_cand['selection']['pair_zodiacs'],
        'superseded_triple': rev7_cand['selection']['triple_zodiacs'],
        'kept_in_display': [z for z in display if z in rev7_cand['selection']['display_zodiacs']],
        'dropped_from_display': [z for z in rev7_cand['selection']['display_zodiacs'] if z not in display],
        'added_to_display': [z for z in display if z not in rev7_cand['selection']['display_zodiacs']],
    },
}
evidence = {
    'after_K4_transitions': len(K4),
    'after_K4_broad_class_rates': k4_broad,
    'after_K4_broad_class_rates_early_half': k4_broad_early,
    'after_K4_broad_class_rates_late_half': k4_broad_late,
    'after_K4_subklass3_rates': k4_sub3,
    'presence_after_K4': audit['k4_aftermath_analysis']['presence_after_K4'],
    'replay_rev8_after_K4_in_sample': rep_in,
    'replay_rev8_after_K4_halves_in_sample': rep_halves,
    'replay_rev8_after_K4_cross_half': {'early_rates_on_late': rep_cross_e_on_l,
                                       'late_rates_on_early': rep_cross_l_on_e},
    'replay_rev7_after_K4_for_reference': audit['rule_replays_by_prevK']['after_K4']['rev7'],
}
candidate = {
    'schema_version': '2026362-candidate-rev8-v1',
    'record_type': 'REVISED candidate for 2026362 (revision 8), issued 2026-12-28 before the 2026362 draw at user request; supersedes the revision-7 candidate for the same target',
    'target_period': 2026362, 'analysis_cutoff_period': 2026361,
    'revision': 8, 'supersedes_revision': 7,
    'superseded_candidate': {'path': 'observations/2026362-candidate.json',
                             'sha256': sha(OBS / '2026362-candidate.json'),
                             'selection': rev7_cand['selection']},
    'is_original_preregistration': False,
    'input_commitment': input_commitment,
    'selection': selection,
    'ranking_at_cutoff_revision8': order,
    'state_at_cutoff': {z: {'subklass3': sub3(z, T), 'broad_class': broad(z, T),
                            'streak': streak(z, T), 'gap': gap(z, T), 'balls_in_2026361': balls(z, T)}
                        for z in Z},
    'rule': ('If the previous draw (2026361) has K=4: order by after-K4 broad-class presence rate '
             '(144 same-era after-K4 transitions), then overall subklass3 rate, streak desc, balls asc, '
             'absence asc, page order. Otherwise the revision-7 unified ordering. Layout unchanged: '
             'pair=Top+A, triple=Top+B+C.'),
    'evidence': evidence,
    'limitations': [
        'After-K4 cross-half replay is approximately null (+0.0162 / -0.0081); the in-sample replay (+0.0735) is optimistic because the class rates are estimated on the replayed transitions. No predictive edge is claimed for revision 8.',
        'The change was made at the user\'s request after the revision-7 list was published and before the 2026362 draw; it is post hoc and exploratory, not a preregistration.',
        'Only 2 of the 4 identities drawn in 2026361 （鼠，牛） remain in the display (plus 虎 as reserve); 羊 drops out of the pool. This follows the after-K4 class rates （五码缺席 .5714 > 缺席2-3 .4831 > 连≥2·单球 .4583 > 在场其他 .4455 ≈ 缺席1 .4452 > 缺席≥4 .4222), not a claim that cold identities will hit.',
        'The 362 settlement will score revision 8; the superseded revision-7 list is retained in this record and in observations/2026361-revision8-correction.json for the audit trail (its counterfactual score will be disclosed at settlement).',
    ],
}
dumpj('2026362-candidate-rev8.json', candidate)

freeze = {
    'schema_version': '2026362-freeze-record-rev8-v1',
    'target_period': 2026362, 'analysis_cutoff_period': 2026361,
    'is_original_preregistration': False,
    'record_type': 'freeze record for the revision-8 candidate (pre-draw, 2026-12-28)',
    'input_sha256': input_commitment['derived_sha256'],
    'candidate_sha256': sha(OBS / '2026362-candidate-rev8.json'),
    'supersedes': {'candidate': 'observations/2026362-candidate.json',
                   'candidate_sha256': sha(OBS / '2026362-candidate.json'),
                   'freeze': 'observations/2026362-freeze-record.json',
                   'freeze_sha256': sha(OBS / '2026362-freeze-record.json')},
    'selection': {'display_zodiacs': display, 'reserve_zodiacs': reserve,
                  'pair_zodiacs': pair, 'triple_zodiacs': triple,
                  'top_zodiac': order[0]},
}
dumpj('2026362-freeze-record-rev8.json', freeze)

correction = {
    'schema_version': '2026361-revision8-correction-v1',
    'record_type': 'pre-draw correction of the 2026362 candidate (revision 7 -> revision 8), triggered by user objection on 2026-12-28',
    'target_period': 2026362, 'analysis_cutoff_period': 2026361,
    'trigger': ('The published revision-7 display （馬鼠牛虎羊） contained all four identities drawn in 2026361 '
                '（鼠牛虎羊）: on this K=4 cutoff the unified ordering mechanically repeats the previous draw, '
                'while our own after-K4 replay already measured that ordering below uniform (rev7 2.2569 vs '
                '2.2946). The user asked for the prediction to be replaced before the draw.'),
    'supersedes': 'revision 7 candidate for 2026362 (observations/2026362-candidate.json), retained unchanged',
    'changes': [
        {'change': 'K=4-state ordering branch (after-K4 broad-class rates)',
         'from': 'revision-7 unified ordering applied on the K=4 cutoff (display repeats 4/4 just-drawn identities)',
         'to': 'on K=4 states only: order by after-K4 broad-class presence rates, then overall subklass3 rate / streak / balls / gap / page; other states unchanged',
         'evidence': evidence,
         'new_selection': selection},
        {'change': 'disclosure standard on K4 states',
         'from': 'candidate published with the no-edge caveat in notes',
         'to': 'explicit pre-draw admission that the rev7 list had no measured advantage on this state and that rev8 cross-half replay is also ~null; settlement will score rev8 and disclose the rev7 counterfactual',
         'evidence': evidence},
    ],
    'interpretation': ('Revision 8 does not claim a predictive edge: its cross-half after-K4 replay is approximately '
                       'the uniform null. What it removes is the mechanical repeat-the-previous-draw list on the '
                       'one state where just-drawn identities measurably repeat LESS than baseline (0.4531 vs '
                       '0.4853) and where absent identities （五码缺席 .5714, 缺席2-3 .4831) out-rate present ones '
                       'in-sample. The replacement is a conditional-rate description, issued post hoc at user '
                       'request before the draw; the superseded list and this record are kept for audit.'),
}
dumpj('2026361-revision8-correction.json', correction)
print('revision8 ok; display', display, 'reserve', reserve, 'pair', pair, 'triple', triple)
