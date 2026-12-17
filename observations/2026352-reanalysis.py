#!/usr/bin/env python3
"""Reconcile the user-supplied 2026351 result and explore 2026352.

The source CSV is read-only. The screenshot row is appended in memory only,
with no invented calendar date. All forecast claims are conditional on the
user-supplied screenshot being the correct 2026351 result.
"""
import csv, json, math, statistics, hashlib
from collections import Counter, defaultdict
from itertools import product
from math import comb
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations'
BASE=OBS/'2026351-all7-draws.csv'
SOURCE=OBS/'2026352-source-351.json'
DERIVED=OBS/'2026352-all7-draws.csv'
OUT=OBS
Z=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
CODE={
 '鼠':[7,19,31,43], '牛':[6,18,30,42], '虎':[5,17,29,41], '兔':[4,16,28,40],
 '龍':[3,15,27,39], '蛇':[2,14,26,38], '馬':[1,13,25,37,49], '羊':[12,24,36,48],
 '猴':[11,23,35,47], '鷄':[10,22,34,46], '狗':[9,21,33,45], '豬':[8,20,32,44]
}
W_PRIMARY=(35,40,45)
W_CONTEXT=(10,20,60,100,250)
Q={k:1-comb(49-k,7)/comb(49,7) for k in (4,5)}
raw=list(csv.DictReader(BASE.open(encoding='utf-8',newline='')))
sha=hashlib.sha256(BASE.read_bytes()).hexdigest()

# Screenshot transcription: period is visible; calendar date is not.
source_record=json.loads(SOURCE.read_text(encoding='utf-8'))
nums=source_record['numbers_ordered']; zods=source_record['zodiacs_ordered']
assert len(nums)==len(zods)==7 and len(set(nums))==7 and set(zods)<=set(Z)
assert all(zods[i]==next(z for z,codes in CODE.items() if nums[i] in codes) for i in range(7))
screenshot={'period':'2026351','date':'','source':'user_provided_screenshot_period_visible_date_absent',
 **{f'ball_{i+1}':str(nums[i]) for i in range(7)},
 **{f'zodiac_{i+1}':zods[i] for i in range(7)},
 'distinct_zodiacs':'5','repeat_extra_balls':'2'}
assert screenshot['period'] not in {r['period'] for r in raw}
rows=raw+[screenshot]
rows.sort(key=lambda r:int(r['period']))
assert rows[-1]['period']=='2026351'
with DERIVED.open(encoding='utf-8-sig',newline='') as f:
    derived=list(csv.DictReader(f))
assert len(derived)==len(rows) and derived[-1]['period']=='2026351'
assert [int(derived[-1][f'ball_{i}']) for i in range(1,8)]==nums
assert [derived[-1][f'zodiac_{i}'] for i in range(1,8)]==zods


def ids(row): return {row[f'zodiac_{i}'] for i in range(1,8)}
def balls(row,z): return sum(row[f'zodiac_{i}']==z for i in range(1,8))
prev_ids=ids(rows[-1])

# Integrity review of available CSV rows and the user-supplied 351 row.
invalid=[]; duplicate=[]; distinct_mismatch=[]
for r in rows:
    n=[int(r[f'ball_{i}']) for i in range(1,8)]
    zz=[r[f'zodiac_{i}'] for i in range(1,8)]
    if len(set(n))!=7: duplicate.append(r['period'])
    if min(n)<1 or max(n)>49 or any(z not in Z for z in zz): invalid.append(r['period'])
    if len(set(zz))!=int(r['distinct_zodiacs']): distinct_mismatch.append(r['period'])


def feat(data,t,w):
    cur=data[t-w+1:t+1]
    old=data[t-2*w+1:t-w+1]
    ans={}
    for z in Z:
        k=len(CODE[z])
        cb=sum(balls(r,z) for r in cur); pb=sum(balls(r,z) for r in old)
        ca=sum(z in ids(r) for r in cur); pa=sum(z in ids(r) for r in old)
        ans[z]={
          'k':k,'current_balls':cb,'previous_balls':pb,'delta_balls':cb-pb,
          'delta_balls_4eq':(cb-pb)*4/k,
          'current_appearance_draws':ca,'previous_appearance_draws':pa,
          'delta_appearance_draws':ca-pa,
          'delta_appearance_4eq':(ca-pa)*Q[4]/Q[k],
          'current_ball_rate_per_draw':cb/w,
          'current_appearance_rate':ca/w
        }
    return ans


def rankmap(v):
    ordered=sorted(v,key=lambda z:(-v[z],Z.index(z)))
    out={}; i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and abs(v[ordered[j]]-v[ordered[i]])<1e-10: j+=1
        rank=(i+1+j)/2
        for z in ordered[i:j]: out[z]=rank
        i=j
    return out

T=len(rows)-1
window={str(w):feat(rows,T,w) for w in sorted(set(W_PRIMARY+W_CONTEXT))}
# Main exploratory score: average rank over 6 W35/40/45 deltas, after scaling ball-count and appearance-period changes to four-code equivalents.
metric_ranks={}
for w in W_PRIMARY:
    for metric in ('delta_balls_4eq','delta_appearance_4eq'):
        metric_ranks[f'{metric}_W{w}']=rankmap({z:window[str(w)][z][metric] for z in Z})
score={z:statistics.mean(metric_ranks[k][z] for k in metric_ranks) for z in Z}
rank_order=sorted(Z,key=lambda z:(score[z],Z.index(z)))
rank_table=[]
for i,z in enumerate(rank_order,1):
    rank_table.append({
      'rank':i,'zodiac':z,'average_primary_rank':round(score[z],3),
      'previous_draw_identity':z in prev_ids,
      'W35':{k:round(window['35'][z][k],3) for k in ('delta_balls_4eq','delta_appearance_4eq')},
      'W40':{k:round(window['40'][z][k],3) for k in ('delta_balls_4eq','delta_appearance_4eq')},
      'W45':{k:round(window['45'][z][k],3) for k in ('delta_balls_4eq','delta_appearance_4eq')},
      'context':{str(w):[round(window[str(w)][z]['delta_balls_4eq'],3),round(window[str(w)][z]['delta_appearance_4eq'],3)] for w in W_CONTEXT},
      'positive_primary_both_windows':sum(window[str(w)][z]['delta_balls_4eq']>0 and window[str(w)][z]['delta_appearance_4eq']>0 for w in W_PRIMARY)
    })

# Sensitivity: per-window primary score within old/new sets.
sensitivity={}
for w in W_PRIMARY:
    s={z:statistics.mean(rankmap({x:window[str(w)][x][m] for x in Z})[z] for m in ('delta_balls_4eq','delta_appearance_4eq')) for z in Z}
    sensitivity[f'W{w}']={
      'old3':sorted(prev_ids,key=lambda z:(s[z],Z.index(z)))[:3],
      'new2':sorted(set(Z)-prev_ids,key=lambda z:(s[z],Z.index(z)))[:2]
    }
for w in (10,20,60,100,250):
    s={z:statistics.mean(rankmap({x:window[str(w)][x][m] for x in Z})[z] for m in ('delta_balls_4eq','delta_appearance_4eq')) for z in Z}
    sensitivity[f'W{w}']={
      'old3':sorted(prev_ids,key=lambda z:(s[z],Z.index(z)))[:3],
      'new2':sorted(set(Z)-prev_ids,key=lambda z:(s[z],Z.index(z)))[:2]
    }

# Proposed list: retain existing production 21/25 code-count format, therefore
# include 5-code Horse in the displayed five. Exactly three prior identities
# are displayed; the three best remaining prior signs and two best new signs
# are selected by the exploratory 6-metric primary rank.
old_by_score=sorted(prev_ids,key=lambda z:(score[z],Z.index(z)))
new_by_score=sorted(set(Z)-prev_ids,key=lambda z:(score[z],Z.index(z)))
prior_display=['馬']+[z for z in old_by_score if z!='馬'][:2]
new_display=new_by_score[:2]
display=prior_display+new_display
assert len(set(display))==5 and len(set(display)&prev_ids)==3 and '馬' in display
rest=sorted(set(Z)-set(display),key=lambda z:(score[z],Z.index(z)))
reserve=rest[0]
pool=display+[reserve]
assert len(pool)==6 and len(set(pool)&set(display))==5
# top+roles presentation convention: Top first, A is best-ranked remainder;
# pair A/B, triple A/C/D.
top=sorted(display,key=lambda z:(score[z],Z.index(z)))[0]
rem=sorted(set(display)-{top},key=lambda z:(score[z],Z.index(z)))
A,B,C,D=rem
pair=[A,B]; triple=[A,C,D]
display_codes=sorted(n for z in display for n in CODE[z])
pool_codes=sorted(n for z in pool for n in CODE[z])
assert len(display_codes)==21 and len(pool_codes)==25

# Actual 351 outcome versus v2 published candidate.
actual_ball_counts=Counter(zods)
actual_ids=set(zods)
v2={
 'top':'馬','pool':['馬','龍','狗','鷄','牛','鼠'],
 'display':['馬','狗','龍','鷄','牛'],'reserve':'鼠',
 'pair':['狗','龍'],'triple':['狗','鷄','牛'],
 'display_codes':[1,3,6,9,10,13,15,18,21,22,25,27,30,33,34,37,39,42,45,46,49],
 'pool_codes':[1,3,6,7,9,10,13,15,18,19,21,22,25,27,30,31,33,34,37,39,42,43,45,46,49]
}
previous_draw_350={'鼠','虎','龍','馬','猴','豬'}
actual_overlap_350=previous_draw_350 & actual_ids
v2_display_codes=set(v2['display_codes']); v2_pool_codes=set(v2['pool_codes'])
actual_number_set=set(nums)
retrospective={
 'actual_numbers_ordered':nums,'actual_zodiacs_ordered':zods,'actual_distinct_identities':sorted(actual_ids),
 'actual_identity_count':len(actual_ids),
 'period350_distinct_identities':sorted(previous_draw_350),
 'actual_repeated_identities_from350':sorted(actual_overlap_350),
 'actual_repeated_identity_count_from350':len(actual_overlap_350),
 'v2':{
   'top_hit':v2['top'] in actual_ids,
   'top_ball_hits':actual_ball_counts[v2['top']],
   'pair_identity_hits':sorted(set(v2['pair'])&actual_ids),
   'pair_identity_hit_count':len(set(v2['pair'])&actual_ids),
   'triple_identity_hits':sorted(set(v2['triple'])&actual_ids),
   'triple_identity_hit_count':len(set(v2['triple'])&actual_ids),
   'display_identity_hits':sorted(set(v2['display'])&actual_ids),
   'display_identity_hit_count':len(set(v2['display'])&actual_ids),
   'display_previous_identities':sorted(set(v2['display'])&previous_draw_350),
   'display_previous_identity_count':len(set(v2['display'])&previous_draw_350),
   'display_number_hits':sorted(v2_display_codes&actual_number_set),
   'display_number_hit_count':len(v2_display_codes&actual_number_set),
   'pool_identity_hits':sorted(set(v2['pool'])&actual_ids),
   'pool_identity_hit_count':len(set(v2['pool'])&actual_ids),
   'pool_number_hits':sorted(v2_pool_codes&actual_number_set),
   'pool_number_hit_count':len(v2_pool_codes&actual_number_set),
   'reserve_identity_hit':v2['reserve'] in actual_ids,
   'reserve_number_hits':sorted(set(CODE[v2['reserve']])&actual_number_set),
   'pair_ball_hits':sum(actual_ball_counts[z] for z in v2['pair']),
   'triple_ball_hits':sum(actual_ball_counts[z] for z in v2['triple'])
 }
}

# Empirical and exact three-repeat context, through 351.
trans=[len(ids(a)&ids(b)) for a,b in zip(rows,rows[1:])]
empirical={
 'transitions':len(trans),'exactly_three':trans.count(3),'exactly_three_rate':trans.count(3)/len(trans),
 'mean':statistics.mean(trans),'distribution':dict(sorted(Counter(trans).items())),
 'latest_100_exactly_three':trans[-100:].count(3),'latest_100_mean':statistics.mean(trans[-100:])
}
# Exact number-of-identities overlap distribution for a fair 7-of-49 draw given
# the user-supplied 351 distinct identities and 2026 zodiac code sizes.
outside=49-sum(len(CODE[z]) for z in prev_ids)
dp={(0,0):1}
for z in sorted(prev_ids):
    k=len(CODE[z]); nd=defaultdict(int)
    for (balls,hit),ways in dp.items():
        for j in range(k+1):
            if balls+j<=7: nd[(balls+j,hit+(j>0))]+=ways*comb(k,j)
    dp=nd
exact=Counter()
for (balls,hit),ways in dp.items():
    r=7-balls
    if 0<=r<=outside: exact[hit]+=ways*comb(outside,r)
den=comb(49,7)
exact_dist={str(i):{'ways':exact[i],'probability':exact[i]/den} for i in range(8)}
exact_overlap={'previous_distinct_identities':sorted(prev_ids),'denominator':den,'distribution':exact_dist,
               'expected_overlap':sum(i*n for i,n in exact.items())/den,
               'exactly_three_probability':exact[3]/den}

# Validate result code count and random expectation for v2.
random_baseline={
 'display_codes_21_expected_ball_hits':7*21/49,
 'pool_codes_25_expected_ball_hits':7*25/49,
 'top_horse_expected_ball_hits':7*5/49,
 'pair_8_codes_expected_ball_hits':7*8/49,
 'triple_12_codes_expected_ball_hits':7*12/49
}

report={
 'target_period':2026352,
 'conditioning_note':'Conditional forecast using the user-supplied screenshot as the 2026351 outcome; its calendar date is not visible in the image and no official source was independently verified.',
 'input':{'csv_path':BASE.relative_to(ROOT).as_posix(),'csv_sha256':sha,'csv_rows':len(raw),'csv_latest_period':raw[-1]['period'],
          'derived_csv_path':DERIVED.relative_to(ROOT).as_posix(),'derived_csv_sha256':hashlib.sha256(DERIVED.read_bytes()).hexdigest(),
          'derived_csv_rows':len(derived),'source_record_path':SOURCE.relative_to(ROOT).as_posix(),
          'source_screenshot_sha256':source_record['screenshot_sha256'],
          'analysis_rows_after_screenshot_append':len(rows),'screenshot_row':screenshot,
          'integrity':{'invalid_rows':invalid,'duplicate_number_rows':duplicate,'distinct_mismatch_rows':distinct_mismatch}},
 'retrospective_2026351':retrospective,
 'repeat_analysis_through_351':{'empirical':empirical,'exact_uniform_baseline_for_352':exact_overlap},
 'latest_12_zodiac_primary_ranking':rank_table,
 'selection_sensitivity':sensitivity,
 'proposed_2026352_candidate':{
   'pool_zodiacs_in_ranked_order':sorted(pool,key=lambda z:(score[z],Z.index(z))),
   'display_five':sorted(display,key=lambda z:(score[z],Z.index(z))),
   'display_previous_identity_overlap':sorted(set(display)&prev_ids),
   'display_previous_identity_count':len(set(display)&prev_ids),
   'reserve':reserve,'top':top,'A':A,'B':B,'C':C,'D':D,
   'pair':pair,'triple':triple,
   'display_code_count':len(display_codes),'display_codes':display_codes,
   'pool_code_count':len(pool_codes),'pool_codes':pool_codes,
   'primary_score_method':'Average ranks over six W35/W40/W45 deltas, with ball-count and appearance-period changes scaled to four-code equivalents; exploratory and not preregistered.',
   'constraint_note':'Exactly three of the displayed five are previous-draw identities. Horse is forced into the displayed five to preserve the existing 21-code / 25-code output size; this is a formatting constraint, not a statistical edge.', 'previous_candidate_overlap_note':'The resulting six-sign set happens to equal the 2026351 v2 pool, but was rebuilt from a new all-12 ranking: dog, ox, rat, rooster, dragon, goat were the raw top six; horse (rank 7) replaces goat (rank 6) for the 21-code display format. The match is not evidence of predictive skill.'
 },
 'limitations':[
   'The 2026351 screenshot is user-provided, shows issue and numbers but no date; exact source is not independently authenticated.',
   'Search results did not independently corroborate the screenshot; at least one page surfaced a 2026351 cutoff but still showed the 2026350 result.',
   'Recent frequency and overlap diagnostics are descriptive and do not establish future predictive advantage.',
   'The composite rank is newly specified for this exploratory reselection; do not present it as preregistered or validated.',
   'For the next draw, exactly three prior identities is a user-requested list constraint, not a guarantee that three will repeat.'
 ]
}
(OUT/'2026352-analysis-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({
 'retrospective':retrospective,'actual_overlap':sorted(actual_overlap_350),
 'repeat':{'empirical':empirical,'exact':exact_overlap},
 'ranking':rank_table,'sensitivity':sensitivity,'candidate':report['proposed_2026352_candidate']
},ensure_ascii=False,indent=2))
