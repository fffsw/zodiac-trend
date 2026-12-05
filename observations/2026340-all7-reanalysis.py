#!/usr/bin/env python3
"""Reproduce the 340 seven-ball review bundle from its recorded inputs.

All seven balls contribute equally to ball frequencies and within-draw zodiac sets.
For sequence-position checks, positions 1–6 are analyzed as their own ordered line;
position 7 is an independent special position and is never treated as a left/right
sequence neighbor of position 6. Zodiac-ring adjacency is a separate identity-level
calculation. Historical per-row labels before 2026048 are preserved, not remapped.
"""
from __future__ import annotations
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA_FILE = HERE / "2026340-all7-draws.csv"
PROFILE_FILE = HERE / "2026340-all7-zodiac-profile.csv"
INTERSECTIONS_FILE = HERE / "2026340-all7-intersections.csv"
POSITION_FILE = HERE / "2026340-position-neighbor-audit.csv"
REPEAT_FILE = HERE / "2026340-repeat-identity-neighbor-audit.csv"
BACKTEST_FILE = HERE / "2026340-saved-plan-review.csv"
SUMMARY_FILE = HERE / "2026340-all7-draw-structure-summary.json"
DESIGN_FILE = HERE / "2026340-design.json"
META_FILE = HERE / "2026340-manual-audit-metadata.json"
SETTLEMENT_FILE = HERE / "2026340-339-settlement.json"
REPORT_FILE = HERE / "2026340-analysis.md"
CHART_FILE = ROOT / "zodiac_trend.html"
Z = ["鼠", "牛", "虎", "兔", "龍", "蛇", "馬", "羊", "猴", "鷄", "狗", "豬"]
CURRENT_MAP = {
    1:"馬",2:"蛇",3:"龍",4:"兔",5:"虎",6:"牛",7:"鼠",8:"豬",9:"狗",10:"鷄",11:"猴",12:"羊",
    13:"馬",14:"蛇",15:"龍",16:"兔",17:"虎",18:"牛",19:"鼠",20:"豬",21:"狗",22:"鷄",23:"猴",24:"羊",
    25:"馬",26:"蛇",27:"龍",28:"兔",29:"虎",30:"牛",31:"鼠",32:"豬",33:"狗",34:"鷄",35:"猴",36:"羊",
    37:"馬",38:"蛇",39:"龍",40:"兔",41:"虎",42:"牛",43:"鼠",44:"豬",45:"狗",46:"鷄",47:"猴",48:"羊",49:"馬",
}
GROUP_SIZE = Counter(CURRENT_MAP.values())
N_BALLS = 7
N_WAYS = math.comb(49, 7)
RING_EDGES = [(i, (i + 1) % 12) for i in range(12)]
WINDOWS = [10, 20, 35, 40, 45, 60, 100, 250]


def next_period(period: int) -> int:
    year, ordinal = divmod(period, 1000)
    days = 366 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 365
    return year * 1000 + ordinal + 1 if ordinal < days else (year + 1) * 1000 + 1


def load_rows():
    rows = []
    with DATA_FILE.open(encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            balls = [int(raw[f"ball_{i}"]) for i in range(1, 8)]
            zods = [raw[f"zodiac_{i}"] for i in range(1, 8)]
            assert len(set(balls)) == 7 and all(1 <= n <= 49 for n in balls), f"invalid balls in {raw['period']}"
            assert all(z in Z for z in zods), f"invalid zodiac in {raw['period']}"
            assert int(raw["distinct_zodiacs"]) == len(set(zods)), f"identity count mismatch in {raw['period']}"
            assert int(raw["repeat_extra_balls"]) == 7 - len(set(zods)), f"repeat count mismatch in {raw['period']}"
            period = int(raw["period"])
            if period >= 2026048:
                assert zods == [CURRENT_MAP[n] for n in balls], f"2026 mapping mismatch in {period}"
            rows.append({"period":period, "date":raw["date"], "source":raw["source"],
                         "balls":balls, "zodiacs":zods,
                         "unique":sorted(set(zods), key=Z.index)})
    assert len(rows) == 1070 and rows[0]["period"] == 2024001 and rows[-1]["period"] == 2026339
    assert sum(r["source"] == "local_csv_mixed_source_unverified" for r in rows) == 1067
    assert sum(r["source"] == "user_provided_unverified" for r in rows) == 3
    assert all(next_period(a["period"]) == b["period"] for a,b in zip(rows,rows[1:]))
    assert rows[-1]["balls"] == [16,3,30,38,24,25,14]
    assert rows[-1]["zodiacs"] == ["兔","龍","牛","蛇","羊","馬","蛇"]
    assert rows[-1]["date"] == ""
    return rows


def load_decisions():
    text = CHART_FILE.read_text(encoding="utf-8")
    m = re.search(r"const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=", text, re.S)
    assert m, "manual plan decisions not found in chart"
    return json.loads(m.group(1))


def next_ring(z): return Z[(Z.index(z) - 1) % 12]
def prev_ring(z): return Z[(Z.index(z) + 1) % 12]

def are_ring_neighbors(a, b):
    return a != b and ((Z.index(a)-Z.index(b)) % 12 in (1, 11))


def ring_mask(zodiacs):
    return sum(1 << Z.index(z) for z in set(zodiacs))


def ring_edge_count(mask):
    return sum(bool(mask & (1 << a) and mask & (1 << b)) for a,b in RING_EDGES)


def ring_longest_run(mask):
    if mask == 0: return 0
    if mask == (1 << 12) - 1: return 12
    best = 0
    for i in range(12):
        if mask & (1 << i) and not (mask & (1 << ((i - 1) % 12))):
            j, run = i, 0
            while mask & (1 << j):
                run += 1; j = (j + 1) % 12
            best = max(best, run)
    return best


def ring_triples(mask):
    return sum(bool(mask & (1 << i) and mask & (1 << ((i+1)%12)) and mask & (1 << ((i+2)%12)))
               for i in range(12))


def row_position_audit(r):
    zods = r["zodiacs"]
    main = zods[:6]
    special = zods[6]
    counts = Counter(zods)
    repeated = {z for z,n in counts.items() if n > 1}
    same_edges = sum(main[i] == main[i+1] for i in range(5))
    ring_neighbor_edges = sum(are_ring_neighbors(main[i], main[i+1]) for i in range(5))
    max_run = 1
    run = 1
    for a,b in zip(main, main[1:]):
        run = run + 1 if a == b else 1
        max_run = max(max_run, run)
    special_matches = [i+1 for i,z in enumerate(main) if z == special]
    special_ring_positions = [i+1 for i,z in enumerate(main) if are_ring_neighbors(z, special)]
    repeated_main_positions = [i for i,z in enumerate(main) if z in repeated]
    repeat_side_checks = 0
    repeat_side_ring_matches = 0
    repeat_side_same_matches = 0
    for i in repeated_main_positions:
        for j in (i-1, i+1):
            if 0 <= j < 6:
                repeat_side_checks += 1
                if main[j] == main[i]: repeat_side_same_matches += 1
                if are_ring_neighbors(main[i], main[j]): repeat_side_ring_matches += 1
    mask = ring_mask(zods)
    return {
        "period":r["period"], "source":r["source"],
        "main6_positions_1_to_6":" ".join(main),
        "main6_adjacent_same_zodiac_edges":same_edges,
        "main6_adjacent_ring_neighbor_edges":ring_neighbor_edges,
        "main6_longest_same_zodiac_position_run":max_run,
        "position7_zodiac":special,
        "position7_matches_main6_ball_count":len(special_matches),
        "position7_matching_main6_positions":" ".join(map(str,special_matches)),
        "position7_ring_neighbor_main6_ball_count":len(special_ring_positions),
        "position7_ring_neighbor_main6_positions":" ".join(map(str,special_ring_positions)),
        "position7_is_repeated_identity_in_all7":str(special in repeated).lower(),
        "position7_independent_no_left_right_sequence_neighbors":"true",
        "all7_unique_zodiacs":" ".join(r["unique"]),
        "all7_ring_adjacent_edges":ring_edge_count(mask),
        "all7_ring_longest_run":ring_longest_run(mask),
        "all7_ring_consecutive_triples":ring_triples(mask),
        "all7_repeated_identity_count":len(repeated),
        "all7_repeated_identities":" ".join(z for z in Z if z in repeated),
        "repeated_identity_main6_ball_occurrences":len(repeated_main_positions),
        "repeated_identity_main6_neighbor_side_checks":repeat_side_checks,
        "repeated_identity_main6_neighbor_sides_same_zodiac":repeat_side_same_matches,
        "repeated_identity_main6_neighbor_sides_ring_neighbor":repeat_side_ring_matches,
    }


def repeated_identity_audit_rows(r):
    zods = r["zodiacs"]
    main = zods[:6]
    counts = Counter(zods)
    repeated = [z for z in Z if counts[z] > 1]
    out = []
    for z in repeated:
        left_ring, right_ring = next_ring(z), prev_ring(z)
        ring_present = set(zods)
        positions_all = [i+1 for i,x in enumerate(zods) if x == z]
        main_positions = [i+1 for i,x in enumerate(main) if x == z]
        left_neighbors, right_neighbors = [], []
        position_side_count = position_ring_matches = position_same_matches = 0
        for pos in main_positions:
            i = pos - 1
            for j, target in ((i-1,left_neighbors),(i+1,right_neighbors)):
                if 0 <= j < 6:
                    target.append(f"{pos}:{main[j]}")
                    position_side_count += 1
                    if main[j] == z: position_same_matches += 1
                    if are_ring_neighbors(z, main[j]): position_ring_matches += 1
        out.append({
            "period":r["period"], "source":r["source"], "repeated_zodiac":z,
            "ball_count_all7":counts[z], "positions_all7":" ".join(map(str,positions_all)),
            "ring_left_neighbor_zodiac":left_ring,
            "ring_left_neighbor_present_in_draw":str(left_ring in ring_present).lower(),
            "ring_right_neighbor_zodiac":right_ring,
            "ring_right_neighbor_present_in_draw":str(right_ring in ring_present).lower(),
            "ring_neighbor_sides_present_count":int(left_ring in ring_present)+int(right_ring in ring_present),
            "main6_occurrence_positions":" ".join(map(str,main_positions)),
            "main6_left_position_neighbors":" ".join(left_neighbors),
            "main6_right_position_neighbors":" ".join(right_neighbors),
            "main6_position_neighbor_side_checks":position_side_count,
            "main6_position_sides_same_zodiac":position_same_matches,
            "main6_position_sides_matching_ring_neighbor":position_ring_matches,
            "position7_occurrence_count":int(zods[6] == z),
            "position7_is_sequence_neighbor":"false",
        })
    return out


def unique_distribution_ways():
    def c(n,k): return math.comb(n,k) if 0 <= k <= n else 0
    dp = {(0,0):1}
    for z in Z:
        m = GROUP_SIZE[z]
        nxt = Counter()
        for (used,distinct),ways in dp.items():
            for x in range(min(m,7-used)+1):
                nxt[(used+x, distinct+int(x>0))] += ways*c(m,x)
        dp = nxt
    return {k:dp.get((7,k),0) for k in range(13)}


def identity_mask_ways():
    def c(n,k): return math.comb(n,k) if 0 <= k <= n else 0
    dp = {(0,0):1}
    for i,z in enumerate(Z):
        m=GROUP_SIZE[z]; nxt=Counter()
        for (mask,used),ways in dp.items():
            for x in range(min(m,7-used)+1):
                nxt[(mask | ((1<<i) if x else 0), used+x)] += ways*c(m,x)
        dp=nxt
    ways=Counter({mask:n for (mask,used),n in dp.items() if used==7})
    assert sum(ways.values()) == N_WAYS
    return ways


def intersection_distribution_ways():
    def c(n,k): return math.comb(n,k) if 0 <= k <= n else 0
    dp={(0,0,0):1}
    for z in Z:
        m=GROUP_SIZE[z]; nxt=Counter()
        for (a0,b0,shared0),ways in dp.items():
            for a in range(min(m,7-a0)+1):
                for b in range(min(m,7-b0)+1):
                    nxt[(a0+a,b0+b,shared0+int(a>0 and b>0))] += ways*c(m,a)*c(m,b)
        dp=nxt
    return {k:sum(w for (a,b,s),w in dp.items() if a==7 and b==7 and s==k) for k in range(13)}


def transition_hist(rows):
    hist=Counter(); out=[]
    for a,b in zip(rows,rows[1:]):
        inter=sorted(set(a["unique"]) & set(b["unique"]), key=Z.index)
        hist[len(inter)] += 1
        out.append({"previous_period":a["period"],"current_period":b["period"],
            "previous_source":a["source"],"current_source":b["source"],
            "previous_unique_zodiacs":" ".join(a["unique"]),
            "current_unique_zodiacs":" ".join(b["unique"]),
            "intersection_count":len(inter),"intersection_zodiacs":" ".join(inter)})
    return hist,out


def get_decision_groups(raw):
    if raw.get("mode") in ("disjoint6","overlap5"):
        pair=raw["pair"]
        triple=raw["triple"]
    else:
        pair=[raw.get("A",raw.get("a_zodiac")),raw.get("B",raw.get("b_zodiac"))]
        triple=[raw.get("A",raw.get("a_zodiac")),raw.get("C",raw.get("c_zodiac")),raw.get("D",raw.get("d_zodiac"))]
    def name(v): return Z[v] if isinstance(v,int) else v
    return [name(v) for v in pair],[name(v) for v in triple]


def plan_backtest(rows, decisions):
    by_period={r["period"]:r for r in rows}
    out=[]
    for tail_s,raw in sorted(decisions.items(),key=lambda kv:int(kv[0])):
        target=next_period(int(tail_s))
        if target not in by_period: continue
        result=by_period[target]
        actual=set(result["unique"])
        pair,triple=get_decision_groups(raw)
        universe=[Z[v] if isinstance(v,int) else v for v in raw.get("U",[])]
        top=raw.get("top",raw.get("top_zodiac"))
        top=Z[top] if isinstance(top,int) else top
        pair_hit=[z for z in pair if z in actual]
        triple_hit=[z for z in triple if z in actual]
        pool_hit=[z for z in universe if z in actual]
        out.append({
            "plan_tail_period":int(tail_s),"target_period":target,"source":result["source"],
            "actual_unique_zodiacs":" ".join(result["unique"]),
            "top_zodiac":top,"top_hit":str(top in actual).lower(),
            "pair_zodiacs":" ".join(pair),"pair_hit_zodiacs":" ".join(pair_hit),
            "pair_missed_zodiacs":" ".join(z for z in pair if z not in actual),
            "pair_hit_count":len(pair_hit),"pair_size":len(pair),
            "triple_zodiacs":" ".join(triple),"triple_hit_zodiacs":" ".join(triple_hit),
            "triple_missed_zodiacs":" ".join(z for z in triple if z not in actual),
            "triple_hit_count":len(triple_hit),"triple_size":len(triple),
            "universe_zodiacs":" ".join(universe),"universe_hit_zodiacs":" ".join(pool_hit),
            "universe_missed_zodiacs":" ".join(z for z in universe if z not in actual),
            "universe_hit_count":len(pool_hit),"universe_size":len(universe),
        })
    return out


def summarize_window(selected):
    n=len(selected)
    pos=[row_position_audit(r) for r in selected]
    repeated_rows=[a for r in selected for a in repeated_identity_audit_rows(r)]
    repeat_side_hist=Counter(a["ring_neighbor_sides_present_count"] for a in repeated_rows)
    main6_adjacent_same=sum(int(a["main6_adjacent_same_zodiac_edges"]) for a in pos)
    main6_adjacent_ring=sum(int(a["main6_adjacent_ring_neighbor_edges"]) for a in pos)
    draws_same=sum(int(a["main6_adjacent_same_zodiac_edges"])>0 for a in pos)
    draws_ring=sum(int(a["main6_adjacent_ring_neighbor_edges"])>0 for a in pos)
    special_hist=Counter(int(a["position7_matches_main6_ball_count"]) for a in pos)
    repeat_occurrences=sum(int(a["repeated_identity_main6_ball_occurrences"]) for a in pos)
    repeat_neighbor_sides=sum(int(a["repeated_identity_main6_neighbor_side_checks"]) for a in pos)
    repeat_neighbor_same=sum(int(a["repeated_identity_main6_neighbor_sides_same_zodiac"]) for a in pos)
    repeat_neighbor_ring=sum(int(a["repeated_identity_main6_neighbor_sides_ring_neighbor"]) for a in pos)
    masks=[ring_mask(r["zodiacs"]) for r in selected]
    edge_hist=Counter(ring_edge_count(m) for m in masks)
    run_hist=Counter(ring_longest_run(m) for m in masks)
    triple_total=sum(ring_triples(m) for m in masks)
    ring_maskways=identity_mask_ways()
    any_edges=sum(w for m,w in ring_maskways.items() if ring_edge_count(m)>0)
    edge_model_total=sum(ring_edge_count(m)*w for m,w in ring_maskways.items())
    repeated_identity_count=len(repeated_rows)
    ring_presence=sum(v for k,v in repeat_side_hist.items() if k>0)
    repeat_by_zodiac={}
    for z in Z:
        zrows=[a for a in repeated_rows if a["repeated_zodiac"]==z]
        zh=Counter(a["ring_neighbor_sides_present_count"] for a in zrows)
        repeat_by_zodiac[z]={"repeated_identity_instances":len(zrows),
            "ring_neighbor_sides_histogram_0_1_2":{str(k):zh[k] for k in range(3)}}
    return {
        "draw_count":n,"period_range":[selected[0]["period"],selected[-1]["period"]],
        "all7_ring_adjacency":{"draws_with_at_least_one_edge":sum(v for k,v in edge_hist.items() if k>0),
            "rate":sum(v for k,v in edge_hist.items() if k>0)/n,
            "edge_total":sum(k*v for k,v in edge_hist.items()),
            "mean_edges_per_draw":sum(k*v for k,v in edge_hist.items())/n,
            "edge_count_histogram":{str(k):edge_hist[k] for k in range(8)},
            "longest_run_histogram":{str(k):run_hist[k] for k in range(1,8)},
            "draws_longest_run_at_least_3":sum(v for k,v in run_hist.items() if k>=3),
            "draws_longest_run_at_least_5":sum(v for k,v in run_hist.items() if k>=5),
            "consecutive_triple_windows":triple_total,
            "uniform_model_any_edge_probability":any_edges/N_WAYS,
            "uniform_model_mean_edges_per_draw":edge_model_total/N_WAYS},
        "main6_position_adjacency":{"possible_edges_per_draw":5,
            "same_zodiac_edges":main6_adjacent_same,"possible_edges_total":5*n,
            "same_zodiac_edge_rate":main6_adjacent_same/(5*n),
            "draws_with_at_least_one_same_zodiac_edge":draws_same,
            "draw_rate_with_same_zodiac_edge":draws_same/n,
            "draws_with_same_zodiac_position_run_at_least_3":sum(a["main6_longest_same_zodiac_position_run"]>=3 for a in pos),
            "ring_neighbor_zodiac_edges":main6_adjacent_ring,
            "ring_neighbor_edges_rate":main6_adjacent_ring/(5*n),
            "draws_with_at_least_one_ring_neighbor_position_pair":draws_ring,
            "draw_rate_with_ring_neighbor_position_pair":draws_ring/n,
            "max_same_zodiac_run_histogram":{str(k):sum(a["main6_longest_same_zodiac_position_run"]==k for a in pos) for k in range(1,7)}},
        "independent_position7":{"position7_zodiac_matches_any_main6_draws":sum(int(a["position7_matches_main6_ball_count"])>0 for a in pos),
            "position7_zodiac_matches_any_main6_rate":sum(int(a["position7_matches_main6_ball_count"])>0 for a in pos)/n,
            "matched_main6_ball_count_histogram":{str(k):special_hist[k] for k in range(7)},
            "position7_ring_neighbor_main6_ball_comparisons":sum(int(a["position7_ring_neighbor_main6_ball_count"]) for a in pos),
            "position7_has_no_left_right_sequence_neighbor":True},
        "repeated_identity_neighbor_audit":{"repeated_identity_instances":repeated_identity_count,
            "ring_neighbor_sides_histogram_0_1_2":{str(k):repeat_side_hist[k] for k in range(3)},
            "ring_at_least_one_side_present":ring_presence,
            "ring_at_least_one_side_rate":ring_presence/repeated_identity_count if repeated_identity_count else 0,
            "main6_repeated_identity_ball_occurrences":repeat_occurrences,
            "main6_position_neighbor_side_checks":repeat_neighbor_sides,
            "main6_position_sides_same_zodiac":repeat_neighbor_same,
            "main6_position_sides_matching_ring_neighbor":repeat_neighbor_ring,
            "main6_position_sides_matching_ring_neighbor_rate":repeat_neighbor_ring/repeat_neighbor_sides if repeat_neighbor_sides else 0,
            "position7_repeated_identity_rows":sum(int(a["position7_is_repeated_identity_in_all7"]=="true") for a in pos),
            "per_zodiac":repeat_by_zodiac},
    }


def candidate_exact_model(maskways):
    idx={z:Z.index(z) for z in Z}
    top=[idx["鷄"]]
    pair=[idx["馬"],idx["蛇"]]
    triple=[idx["馬"],idx["羊"],idx["猴"]]
    def complete(mask, group): return all(mask & (1<<i) for i in group)
    full=Counter()
    for mask,ways in maskways.items():
        full[sum(complete(mask,g) for g in (top,pair,triple))] += ways
    return {
        "single_top_chicken":sum(w for m,w in maskways.items() if complete(m,top)),
        "pair_horse_snake":sum(w for m,w in maskways.items() if complete(m,pair)),
        "triple_horse_goat_monkey":sum(w for m,w in maskways.items() if complete(m,triple)),
        "complete_columns_0_to_3":{str(k):full[k] for k in range(4)},
    }


def csv_bytes(rows, fieldnames):
    import io
    s=io.StringIO(newline="")
    w=csv.DictWriter(s,fieldnames=fieldnames,lineterminator="\n")
    w.writeheader(); w.writerows(rows)
    return ("\ufeff"+s.getvalue()).encode("utf-8")


def json_bytes(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode("utf-8")


def write_json(path, obj):
    return (path.name,json_bytes(obj))


def build():
    rows=load_rows()
    decisions=load_decisions()
    zix={z:i for i,z in enumerate(Z)}
    # Rolling ball counts (all seven) and draw-presence counts (identity-deduplicated).
    windows=WINDOWS+[len(rows)]
    rolling={}; profile=[]
    for window in windows:
        selected=rows[-window:]
        ball_counts=Counter(z for r in selected for z in r["zodiacs"])
        period_counts=Counter(z for r in selected for z in set(r["zodiacs"]))
        key="all" if window==len(rows) else str(window)
        rolling[key]={}
        for z in Z:
            m=GROUP_SIZE[z]
            p=1-math.comb(49-m,7)/N_WAYS
            eb=window*7*m/49
            ep=window*p
            rolling[key][z]={"balls":ball_counts[z],"periods":period_counts[z],
                "expected_balls_uniform_49":round(eb,6),"expected_periods_uniform_49":round(ep,6)}
    for z in Z:
        rec={"zodiac":z,"code_count_2026_map":GROUP_SIZE[z]}
        for window in WINDOWS:
            key=str(window); rec[f"w{window}_balls"]=rolling[key][z]["balls"]
            rec[f"w{window}_periods"]=rolling[key][z]["periods"]
            rec[f"w{window}_balls_expected"]=f"{rolling[key][z]['expected_balls_uniform_49']:.3f}"
            rec[f"w{window}_periods_expected"]=f"{rolling[key][z]['expected_periods_uniform_49']:.3f}"
        rec["all_balls"]=rolling["all"][z]["balls"]
        rec["all_periods"]=rolling["all"][z]["periods"]
        profile.append(rec)

    # All-draw row-wise position audits and one row per repeated-zodiac identity.
    position_rows=[row_position_audit(r) for r in rows]
    repeat_rows=[a for r in rows for a in repeated_identity_audit_rows(r)]
    position_fields=list(position_rows[0])
    repeat_fields=list(repeat_rows[0])

    # Period-to-period overlap uses unique identities, not repeated ball counts.
    all_hist,all_transitions=transition_hist(rows)
    recent_pairs=rows[-251:]
    recent_hist,_=transition_hist(recent_pairs)
    local_hist,_=transition_hist(rows[:1067])
    hist=lambda c:{str(k):c.get(k,0) for k in range(8)}
    interways=intersection_distribution_ways()
    interprob={str(k):interways[k]/(N_WAYS*N_WAYS) for k in range(8)}

    # Ring, position, and repeated-identity analyses are reported separately.
    ring_stats={str(w):summarize_window(rows[-w:]) for w in (45,250,len(rows))}
    structure_recent=Counter(len(set(r["zodiacs"])) for r in rows[-250:])
    repeat_draws=sum(len(set(r["zodiacs"]))<7 for r in rows[-250:])
    unique_ways=unique_distribution_ways()
    unique_prob={str(k):unique_ways[k]/N_WAYS for k in range(1,8)}

    # Exact 2026-code-set reference for the unchanged candidate; not a claim of real odds.
    universe=["蛇","馬","羊","猴","鷄","狗"]
    display=["鷄","馬","蛇","羊","猴"]
    reserve=["狗"]
    roles={"top":"鷄","A":"馬","B":"蛇","C":"羊","D":"猴"}
    maskways=identity_mask_ways()
    exact=candidate_exact_model(maskways)
    current_unique=rows[-1]["unique"]
    candidate_overlap=[z for z in universe if z in set(current_unique)]
    candidate_ring=ring_edge_count(ring_mask(universe))
    c_summary={
        "status":"user_authorized_nonofficial_candidate_for_340; candidate unchanged from prior proposal; no 340 result used",
        "universe_zodiacs":universe,"universe_code_count_2026_map":sum(GROUP_SIZE[z] for z in universe),
        "top_zodiac":roles["top"],"A_zodiac":roles["A"],"B_zodiac":roles["B"],
        "C_zodiac":roles["C"],"D_zodiac":roles["D"],
        "pair_zodiacs":[roles["A"],roles["B"]],
        "triple_zodiacs":[roles["A"],roles["C"],roles["D"]],
        "unique_display_zodiacs":display,"display_code_count_2026_map":sum(GROUP_SIZE[z] for z in display),
        "undisplayed_reserve_zodiacs":reserve,"shared_pair_triple_identity":roles["A"],
        "known_339_unique_identity_overlap":candidate_overlap,
        "candidate_ring_edge_count":candidate_ring,"candidate_ring_longest_run":ring_longest_run(ring_mask(universe)),
        "candidate_ring_consecutive_triples":ring_triples(ring_mask(universe)),
        "uniform_49_choose_7_reference":{"sample_space_size":N_WAYS,"complete_column_ways":exact,
            "complete_column_probabilities":{"top_single":exact["single_top_chicken"]/N_WAYS,
                "pair":exact["pair_horse_snake"]/N_WAYS,
                "triple":exact["triple_horse_goat_monkey"]/N_WAYS,
                "exactly_0_1_2_3_complete_columns":{k:v/N_WAYS for k,v in exact["complete_columns_0_to_3"].items()}},
            "not_real_world_odds_or_evidence_of_predictive_skill":True},
        "selection_is_not_accuracy_evidence":True,
    }

    # Settlement is explicitly a retrospective check of the published 339 plan.
    d339=decisions["2026338"]
    btest=plan_backtest(rows,decisions)
    b339=next(x for x in btest if x["target_period"]==2026339)
    prior=rows[-2]
    actual339=rows[-1]
    settlement={
        "schema_version":"2026340-review-settlement-339-v1",
        "reviewed_in_target_340_release":True,
        "target_period_reviewed":2026339,
        "result_source":"user_provided_unverified",
        "date":None,"official_source_date_zodiac_mapping_and_predraw_status_independently_verified":False,
        "balls_in_recorded_order":actual339["balls"],"zodiacs_in_recorded_order":actual339["zodiacs"],
        "ball_count":7,"distinct_zodiac_count":len(actual339["unique"]),
        "ball_counts_by_zodiac":{z:actual339["zodiacs"].count(z) for z in Z},
        "prior_published_plan_target_339":{"universe_zodiacs":[Z[i] for i in d339["U"]],
            "top_zodiac":Z[d339["top"]],"pair_zodiacs":get_decision_groups(d339)[0],
            "triple_zodiacs":get_decision_groups(d339)[1],
            "undisplayed_reserve_zodiacs":["虎"],"formal_predraw_preregistration":False,
            "predraw_status_authenticated":False},
        "actual_unique_zodiacs":actual339["unique"],
        "prior_338_to_339_identity_intersection":sorted(set(prior["unique"])&set(actual339["unique"]),key=Z.index),
        "forecast_settlement":{"top_hit":b339["top_hit"]=="true",
            "pair_hit":b339["pair_hit_zodiacs"].split(),"pair_missed":b339["pair_missed_zodiacs"].split(),
            "triple_hit":b339["triple_hit_zodiacs"].split(),"triple_missed":b339["triple_missed_zodiacs"].split(),
            "universe_hit":b339["universe_hit_zodiacs"].split(),"universe_missed":b339["universe_missed_zodiacs"].split(),
            "reserve_hit":False},
        "structure":{"ring_order":Z,"ring_edges":ring_edge_count(ring_mask(actual339["zodiacs"])),
            "ring_longest_run":ring_longest_run(ring_mask(actual339["zodiacs"])),
            "ring_consecutive_triples":ring_triples(ring_mask(actual339["zodiacs"])),
            "main6_positions_1_to_6":actual339["zodiacs"][:6],
            "position7_independent_zodiac":actual339["zodiacs"][6],
            "position7_matches_main6_positions":[i+1 for i,z in enumerate(actual339["zodiacs"][:6]) if z==actual339["zodiacs"][6]],
            "repeated_zodiac_identities":[z for z in Z if actual339["zodiacs"].count(z)>1],
            "repeated_zodiac_ring_neighbors_present":{"蛇":[z for z in (next_ring("蛇"),prev_ring("蛇")) if z in set(actual339["zodiacs"])]}},
        "result_339_was_not_used_for_339_predraw_record":True,
    }

    # Saved forecast audit: only target periods with an actual row are included.
    bsummary={
        "saved_plan_target_periods":[x["target_period"] for x in btest],
        "record_count":len(btest),"top_hits":sum(x["top_hit"]=="true" for x in btest),
        "pair_at_least_one_hits":sum(int(x["pair_hit_count"])>0 for x in btest),
        "pair_full_hits":sum(int(x["pair_hit_count"])==int(x["pair_size"]) for x in btest),
        "triple_at_least_one_hits":sum(int(x["triple_hit_count"])>0 for x in btest),
        "triple_full_hits":sum(int(x["triple_hit_count"])==int(x["triple_size"]) for x in btest),
        "universe_hit_slots":sum(int(x["universe_hit_count"]) for x in btest),
        "universe_total_slots":sum(int(x["universe_size"]) for x in btest),
        "universe_full_hits":sum(int(x["universe_hit_count"])==int(x["universe_size"]) for x in btest),
        "not_a_preregistered_contiguous_blind_test":True,
    }

    summary={
        "schema_version":"2026340-all7-review-v1","target_period":2026340,"analysis_cutoff_period":2026339,
        "seven_ball_equal_weight":True,
        "position_7_independent_for_sequence_analysis":True,
        "position_7_is_still_included_in_all_ball_frequencies_and_identity_sets":True,
        "result_2026340_queried_or_used":False,
        "source_disclosure":{"local_history_rows":1067,"local_history_periods":[2024001,2026336],
            "user_provided_rows":[2026337,2026338,2026339],"combined_rows":len(rows),
            "official_source_date_mapping_and_predraw_status_independently_verified":False,
            "historical_zodiacs_before_2026048":"preserved per-row from mixed-source CSV; not remapped with the 2026 map"},
        "rolling_ball_frequency":rolling,
        "recent250_draw_structure":{"periods":[rows[-250]["period"],rows[-1]["period"]],
            "distinct_zodiac_count_observed":{str(k):structure_recent[k] for k in range(1,8)},
            "draws_with_any_repeated_zodiac":repeat_draws,"draws_with_any_repeated_zodiac_rate":repeat_draws/250,
            "distinct_zodiac_count_uniform_model_probability":unique_prob,
            "any_repeated_zodiac_uniform_model_probability":1-unique_ways[7]/N_WAYS},
        "adjacent_period_identity_intersections":{"identity_deduplicated_within_each_draw":True,
            "recent_250_pairs":{"period_range":[recent_pairs[0]["period"],rows[-1]["period"],],"count":250,
                "histogram_0_to_7":hist(recent_hist),"three_or_four_count":recent_hist[3]+recent_hist[4],
                "three_or_four_rate":(recent_hist[3]+recent_hist[4])/250},
            "local_mixed_source_pairs_through_2026336":{"period_range":[rows[0]["period"],rows[1066]["period"]],
                "count":1066,"histogram_0_to_7":hist(local_hist),"three_or_four_count":local_hist[3]+local_hist[4]},
            "combined_pairs_through_2026339":{"count":len(rows)-1,"histogram_0_to_7":hist(all_hist),
                "three_or_four_count":all_hist[3]+all_hist[4],"three_or_four_rate":(all_hist[3]+all_hist[4])/(len(rows)-1)},
            "independent_uniform_49_choose_7_pair_model_probability":{str(k):interprob[str(k)] for k in range(8)},
            "independent_uniform_49_choose_7_three_or_four_rate":interprob["3"]+interprob["4"]},
        "window_structure_and_position_audit":ring_stats,
        "339_settlement":settlement,
        "saved_plan_review":bsummary,
        "current_candidate":c_summary,
    }

    design={"schema_version":"2026340-all7-manual-review-v1","target":2026340,"analysis_cutoff":2026339,
        "analysis_basis":"All seven balls count equally in ball-frequency and zodiac-identity metrics. The first six stored positions are analyzed as their own ordered line; position 7 is reported independently and is not treated as the physical left/right neighbor of position 6. Zodiac-ring adjacency is a separate identity-level relation.",
        "result_2026340_queried_or_used":False,
        "official_source_date_zodiac_mapping_and_predraw_status_independently_verified":False,
        "publication_authorized":True,
        "proposal":{"universe_zodiacs":universe,"top_zodiac":"鷄","A_zodiac":"馬","B_zodiac":"蛇","C_zodiac":"羊","D_zodiac":"猴",
            "pair_zodiacs":["馬","蛇"],"triple_zodiacs":["馬","羊","猴"],"shared_pair_triple_identity":"馬",
            "unique_display_zodiacs":display,"undisplayed_reserve_zodiacs":["狗"],
            "current_2026_map_code_count_universe":25,"current_2026_map_code_count_display":21,
            "number_codes_2026_map":{"蛇":[2,14,26,38],"馬":[1,13,25,37,49],"羊":[12,24,36,48],"猴":[11,23,35,47],"鷄":[10,22,34,46],"狗":[9,21,33,45]}},
        "candidate_preserved_from_prior_proposal_without_substantive_change":True,
        "selection_is_not_accuracy_evidence":True}
    meta={"status":"USER_AUTHORIZED_NONOFFICIAL_340_ALL7_RELEASE","target":2026340,"analysis_cutoff":2026339,
        "authorization_basis":"User instructed to complete the previously presented candidate all the way through launch; no intermediate routine confirmation requested.",
        "analysis_basis":design["analysis_basis"],"identity_counting":"Deduplicate zodiac identities for within-draw distinct-zodiac counts and cross-period intersections; count each ball for ball-frequency.",
        "local_history_rows":1067,"local_history_period_range":[2024001,2026336],
        "combined_rows":len(rows),"user_rows":[2026337,2026338,2026339],
        "user_339_record":{"balls":actual339["balls"],"zodiacs":actual339["zodiacs"],"date":None,
            "source":"user-provided; source, date, mapping and predraw status not independently verified"},
        "official_source_date_mapping_and_predraw_status_independently_verified":False,
        "historical_zodiacs_before_2026048":"Preserved per-row from local mixed-source CSV; not remapped using 2026 map.",
        "candidate_preserved_without_substantive_change":True,"publication_authorized":True,
        "formal_predraw_preregistration":False,"predraw_status_authenticated":False,
        "result_2026339_user_provided_and_used_in_340_review":True,"result_2026340_queried_or_used":False,
        "original_339_release_snapshot":"archive/2026339-v2-all7/","result_339_not_used_for_339_predraw_record":True}

    # Human-readable full review, generated from the same records and calculations.
    report=build_report(rows,rolling,ring_stats,summary,settlement,btest,bsummary,c_summary,exact,design)
    outputs={
        PROFILE_FILE.name:csv_bytes(profile,list(profile[0])),
        INTERSECTIONS_FILE.name:csv_bytes(all_transitions,list(all_transitions[0])),
        POSITION_FILE.name:csv_bytes(position_rows,position_fields),
        REPEAT_FILE.name:csv_bytes(repeat_rows,repeat_fields),
        BACKTEST_FILE.name:csv_bytes(btest,list(btest[0])),
        SUMMARY_FILE.name:json_bytes(summary),
        DESIGN_FILE.name:json_bytes(design),
        META_FILE.name:json_bytes(meta),
        SETTLEMENT_FILE.name:json_bytes(settlement),
        REPORT_FILE.name:report.encode("utf-8"),
    }
    return outputs, summary


def build_report(rows,rolling,ring_stats,summary,settlement,btest,bsummary,candidate,exact,design):
    zh=lambda s:s
    def src_label(source):
        return "用户提供·未核验" if source=="user_provided_unverified" else "本地混合源·未核验"
    def pct(x): return f"{100*x:.1f}%"
    lines=[]; A=lines.append
    A("# 340期生肖复盘与人工展示方案")
    A("")
    A("> **目标340期；分析截止339期。** 已按你此前给出的“六肖蛇、馬、羊、猴、鷄、狗；主鷄；二馬＋蛇；三馬＋羊＋猴；狗替补”原样推进。339用户提供结果用于本次赛后复盘；340结果未查询或使用。来源、日期、号码—生肖映射与赛前时点不作独立认证。")
    A("")
    A("## 一、结论先读")
    s339=settlement["forecast_settlement"]
    A(f"- **339复盘：** 用户提供的七球为`{'、'.join(settlement['zodiacs_in_recorded_order'])}`，共7球、{settlement['distinct_zodiac_count']}个不同生肖；蛇重复2球。上一版339六肖鼠、虎、馬、蛇、鷄、狗命中蛇、馬 **2/6**；top狗未中；二肖蛇＋鼠命中蛇、漏鼠；三肖蛇＋鷄＋馬命中蛇和馬、漏鷄；替补虎未中。")
    A("- **340候选保持不变：** 六肖蛇、馬、羊、猴、鷄、狗；top鷄；二肖馬＋蛇；三肖馬＋羊＋猴；二、三肖共享馬，狗为未展示替补。可见5肖、21码；六肖全集25码。")
    A("- 最近250期身份去重生肖环至少有一条相邻边的为 **{}/250（{}）**；近250期平码1–6数组的5个相邻位置槽位中，出现生肖环邻肖的边数为 **{} / {}**，而同一生肖紧邻边为 **{} / {}**。这两类概念严格分开。".format(
        ring_stats["250"]["all7_ring_adjacency"]["draws_with_at_least_one_edge"],pct(ring_stats["250"]["all7_ring_adjacency"]["rate"]),
        ring_stats["250"]["main6_position_adjacency"]["ring_neighbor_zodiac_edges"],5*250,
        ring_stats["250"]["main6_position_adjacency"]["same_zodiac_edges"],5*250))
    A("- 位置数组的第七位继续计入七球频数、独肖集合与生肖环统计；仅在“左右相邻位置”统计中独立处理，不把第七位误作第六位右邻或实物开奖顺序。")
    A("- 记录的28条已有方案不是连续抽样或盲测：主肖18/28；二肖至少命中1个24/28、全中8/28；三肖至少命中1个28/28、全中1/28；六肖池累计命中89/166个槽位。来源混合，不能据此声称预测优势。")
    A("")
    A("## 二、来源、口径与339边界")
    A("- 七球输入共1070行：本地混合来源记录1067期（2024001–2026336），另有用户提供的337、338、339三行。来源、日期、映射和赛前状态均未独立核验；339记录日期留空，没有擅自补日期。")
    A("- 早于2026048的混合来源生肖标签按原CSV逐行保留，不用2026号码生肖映射回填。2026048之后只按站内当前2026映射检查号码对应；这不是外部开奖来源认证。")
    A("- 球频数一律逐球累计：同生肖两球计两球；单期独肖数和相邻期交集按生肖身份去重。均匀49码参照只是假设七个不同号码等可能、不放回抽取的精确组合模型。")
    A("- 339的赛前发布快照保存在`archive/2026339-v2-all7/`；它当时的记录仍写明339结果未使用。当前报告是随后收到用户结果后的赛后复盘，不回写伪装成339赛前预测。")
    A("")
    A("## 三、339逐项命中与漏项")
    A(f"- 开奖记录（用户提供，未独立核验）：`{' '.join(str(n).zfill(2) for n in settlement['balls_in_recorded_order'])}`；对应生肖：`{'、'.join(settlement['zodiacs_in_recorded_order'])}`。蛇2球、其余各1球；按生肖身份计独肖{settlement['distinct_zodiac_count']}个：{'、'.join(settlement['actual_unique_zodiacs'])}。")
    A(f"- 338→339去重生肖交集为{len(settlement['prior_338_to_339_identity_intersection'])}肖：{'、'.join(settlement['prior_338_to_339_identity_intersection'])}。")
    A("|339旧方案栏位|原方案|命中|漏项|结果|")
    A("|---|---|---|---|---|")
    plan=settlement["prior_published_plan_target_339"]
    fs=settlement["forecast_settlement"]
    A(f"|top|{plan['top_zodiac']}|{'是' if fs['top_hit'] else '否'}|{'' if fs['top_hit'] else plan['top_zodiac']}|{'中' if fs['top_hit'] else '未中'}|")
    A(f"|二肖|{'＋'.join(plan['pair_zodiacs'])}|{'、'.join(fs['pair_hit']) or '无'}|{'、'.join(fs['pair_missed']) or '无'}|{len(fs['pair_hit'])}/{len(plan['pair_zodiacs'])}|")
    A(f"|三肖|{'＋'.join(plan['triple_zodiacs'])}|{'、'.join(fs['triple_hit']) or '无'}|{'、'.join(fs['triple_missed']) or '无'}|{len(fs['triple_hit'])}/{len(plan['triple_zodiacs'])}|")
    A(f"|六肖池|{'、'.join(plan['universe_zodiacs'])}|{'、'.join(fs['universe_hit']) or '无'}|{'、'.join(fs['universe_missed']) or '无'}|{len(fs['universe_hit'])}/{len(plan['universe_zodiacs'])}|")
    A(f"|未展示替补|虎|无|虎|0/1|")
    A("")
    A("这只是基于现存339方案与用户所给结果的赛后逐项核对；不等于预注册盲测，也不为未来概率提供证据。")
    A("")
    A("## 四、已有预测逐期回看（缺档不补造）")
    A("以下是站内保存并可匹配结果的28条方案；期号有缺口，未把空档补成测试。命中/漏项均按不同生肖身份计，历史标签来源混合。")
    A("|目标期|实际独肖|top|二肖命中／漏项|三肖命中／漏项|六肖池命中／漏项|来源|")
    A("|---:|---|---|---|---|---|---|")
    for x in btest:
        A(f"|{x['target_period']}|{x['actual_unique_zodiacs']}|{x['top_zodiac']}{'✓' if x['top_hit']=='true' else '×'}|中：{x['pair_hit_zodiacs'] or '无'}；漏：{x['pair_missed_zodiacs'] or '无'}|中：{x['triple_hit_zodiacs'] or '无'}；漏：{x['triple_missed_zodiacs'] or '无'}|{x['universe_hit_count']}/{x['universe_size']}中：{x['universe_hit_zodiacs'] or '无'}；漏：{x['universe_missed_zodiacs'] or '无'}|{src_label(x['source'])}|")
    A("")
    A(f"- 合计：主肖{bsummary['top_hits']}/{bsummary['record_count']}；二肖至少中1个{bsummary['pair_at_least_one_hits']}/{bsummary['record_count']}、全中{bsummary['pair_full_hits']}/{bsummary['record_count']}；三肖至少中1个{bsummary['triple_at_least_one_hits']}/{bsummary['record_count']}、全中{bsummary['triple_full_hits']}/{bsummary['record_count']}；六肖池命中{bsummary['universe_hit_slots']}/{bsummary['universe_total_slots']}（均值{bsummary['universe_hit_slots']/bsummary['record_count']:.2f}个/方案），全中{bsummary['universe_full_hits']}/{bsummary['record_count']}。")
    A("- 方案记录并非一致的赛前留档或预注册；只能当保存数据的回看，不能当统一规则胜率。")
    A("")
    A("## 五、十二生肖完整频数与出镜期")
    A("表中为`球数/出镜期数`；球数逐球计，同期出镜期数按身份去重。窗口是包括本次用户339行的七球记录。")
    A("|生肖|近10期|近20期|近45期|近100期|近250期|全1070期|")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for z in Z:
        vals=[]
        for w in (10,20,45,100,250):
            d=rolling[str(w)][z]; vals.append(f"{d['balls']}/{d['periods']}")
        d=rolling['all'][z]; vals.append(f"{d['balls']}/{d['periods']}")
        A(f"|{z}|"+"|".join(vals)+"|")
    A("")
    # Short, medium and long window orderings include all twelve identities.
    for w,label in ((10,"近10期"),(20,"近20期"),(45,"近45期"),(100,"近100期"),(250,"近250期"),("all","全1070期")):
        ordered=sorted(Z,key=lambda z:(-rolling[str(w)][z]["balls"],Z.index(z)))
        top=', '.join(f"{z}{rolling[str(w)][z]['balls']}球" for z in ordered[:4])
        low=', '.join(f"{z}{rolling[str(w)][z]['balls']}球" for z in ordered[-3:])
        A(f"- {label}球數前四：{top}；末三：{low}。排名只描述已記錄樣本；不等於下一期概率排序。")
    A("")
    A("### 339後各生肖連續出鏡")
    streaks={}; gaps={}
    for z in Z:
        last=max(i for i,r in enumerate(rows) if z in r['zodiacs'])
        gaps[z]=len(rows)-1-last
        n=0
        for r in reversed(rows):
            if z in r['zodiacs']: n+=1
            else: break
        streaks[z]=n
    A("|生肖|截至339連續出現期數|距離最近出鏡期數（0=339）|")
    A("|---|---:|---:|")
    for z in Z: A(f"|{z}|{streaks[z]}|{gaps[z]}|")
    A("")
    A("連出和遗漏长度只描述过去；不能推出下期续出或反转。")
    A("")
    A("## 六、生肖环连肖：按七球去重身份分析")
    ring250=ring_stats['250']['all7_ring_adjacency']; ring45=ring_stats['45']['all7_ring_adjacency']; ringall=ring_stats['1070']['all7_ring_adjacency']
    A("生肖环固定顺序：`鼠→牛→虎→兔→龍→蛇→馬→羊→猴→鷄→狗→豬→鼠`。只先把每期七球生肖按身份去重，再看环边；与下面位置数组的相邻指标无关。")
    A("|指标|近45期|近250期|全1070期|")
    A("|---|---:|---:|---:|")
    for name,key,fmt in (("至少有1条生肖环邻接边","draws_with_at_least_one_edge",lambda x,n:f"{x}/{n} ({x/n:.1%})"),
                         ("最长环连段≥3","draws_longest_run_at_least_3",lambda x,n:f"{x}/{n} ({x/n:.1%})"),
                         ("最长环连段≥5","draws_longest_run_at_least_5",lambda x,n:f"{x}/{n} ({x/n:.1%})")):
        vals=[]
        for w,s in ((45,ring45),(250,ring250),(1070,ringall)):
            x=s[key] if key=="draws_with_at_least_one_edge" else ring_stats[str(w)]["all7_ring_adjacency"][key]
            vals.append(fmt(x,w))
        A(f"|{name}|"+"|".join(vals)+"|")
    A("")
    A(f"近250期平均环邻边{ring250['mean_edges_per_draw']:.3f}条/期；49码均匀七球参照为{ring250['uniform_model_mean_edges_per_draw']:.3f}。至少一条边的观察为{ring250['draws_with_at_least_one_edge']}/250，参照为{ring250['uniform_model_any_edge_probability']:.3%}。接近参照不构成规则或预测优势。")
    A("")
    A("### 最长生肖环连段分布（每期按七球独肖集合）")
    A("|最长连段肖数|近45期|近250期|全1070期|")
    A("|---:|---:|---:|---:|")
    for k in range(1,8):
        A(f"|{k}|"+"|".join(str(ring_stats[str(w)]["all7_ring_adjacency"]["longest_run_histogram"][str(k)]) for w in (45,250,1070))+"|")
    A("")
    A("## 七、号码/球位数组相邻：与生肖环统计分开")
    A("本节只在记录序列位置1–6之间比较五条边（1–2至5–6）。它是数组相邻，不代表真实抽取先后。位置7单独列出；它照常进入七球频率、独肖数和生肖环集合，但没有作为位置6的普通右邻。")
    A("|位置指标|近45期|近250期|全1070期|")
    A("|---|---:|---:|---:|")
    for title,path,field,denom in (("前六位置中同一生肖紧邻边数","main6_position_adjacency","same_zodiac_edges",lambda n:5*n),
                                  ("前六位置中生肖环邻肖紧邻边数","main6_position_adjacency","ring_neighbor_zodiac_edges",lambda n:5*n)):
        vals=[]
        for w in (45,250,1070):
            v=ring_stats[str(w)][path][field]; d=denom(w); vals.append(f"{v}/{d} ({v/d:.1%})")
        A(f"|{title}|"+"|".join(vals)+"|")
    for title,path,field in (("前六存在至少一条同肖相邻边的期数","main6_position_adjacency","draws_with_at_least_one_same_zodiac_edge"),
                             ("前六存在至少一组环邻生肖相邻位置的期数","main6_position_adjacency","draws_with_at_least_one_ring_neighbor_position_pair"),
                             ("前六存在同肖连续3位及以上的期数","main6_position_adjacency","draws_with_same_zodiac_position_run_at_least_3")):
        vals=[]
        for w in (45,250,1070):
            x=ring_stats[str(w)][path][field]; vals.append(f"{x}/{w} ({x/w:.1%})")
        A(f"|{title}|"+"|".join(vals)+"|")
    A("")
    A("### 第七位独立统计")
    A("|窗口|第七位生肖与前六球同身份的期数|第七位与前六位置比较中，生肖环邻肖关系次数|")
    A("|---:|---:|---:|")
    for w in (45,250,1070):
        s=ring_stats[str(w)]["independent_position7"]
        A(f"|{w}|{s['position7_zodiac_matches_any_main6_draws']}/{w} ({s['position7_zodiac_matches_any_main6_rate']:.1%})|{s['position7_ring_neighbor_main6_ball_comparisons']}|")
    A("这里报告的是第七位与前六的身份/生肖环关系，不把它叫作左右邻位。339本行：前六是兔、龍、牛、蛇、羊、馬；前六数组中同肖相邻边0，环邻生肖位置边2组（兔–龍、羊–馬）。第七位蛇与前六第4位蛇同身份；其与第2位龍、第6位馬为环邻肖关系，但它们都不是位置6→7的物理/序列邻边。")
    A("")
    A("### 重肖的生肖环左右邻与前六位置左右邻")
    A("对每期每个重肖身份（七球中出现至少两球）各计一个身份实例。生肖环左右侧是固定环序的前、后肖；位置左右侧则只查重肖在前六位置中的出现点，且不跨第六位到第七位。两个口径不能互代。")
    A("|窗口|重肖身份实例|环邻0侧／1侧／2侧|环上至少1侧出现|前六重肖球位左右侧检查|其中为重肖环邻肖的侧数|")
    A("|---:|---:|---:|---:|---:|---:|")
    for w in (45,250,1070):
        s=ring_stats[str(w)]["repeated_identity_neighbor_audit"]
        h=s["ring_neighbor_sides_histogram_0_1_2"]
        A(f"|{w}|{s['repeated_identity_instances']}|{h['0']}／{h['1']}／{h['2']}|{s['ring_at_least_one_side_present']} ({s['ring_at_least_one_side_rate']:.1%})|{s['main6_position_neighbor_side_checks']}|{s['main6_position_sides_matching_ring_neighbor']}|")
    A("")
    A("#### 近250期：按重肖身份逐生肖的生肖环左右邻")
    A("|重肖生肖|重肖身份例数|环邻0侧|环邻1侧|环邻2侧|")
    A("|---|---:|---:|---:|---:|")
    per_z=ring_stats["250"]["repeated_identity_neighbor_audit"]["per_zodiac"]
    for z in Z:
        v=per_z[z]; h=v["ring_neighbor_sides_histogram_0_1_2"]
        A(f"|{z}|{v['repeated_identity_instances']}|{h['0']}|{h['1']}|{h['2']}|")
    A("")
    A("第七位出现重复生肖时，独立记为该身份的另一球位；它不增加前六位置左右侧数。完整逐期和逐重肖身份明细附于CSV。")
    A("")
    A("### 339当期连肖与重肖左右邻")
    A("339生肖去重集合为牛、兔、龍、蛇、馬、羊；按环顺序可写成`兔—龍—蛇—馬—羊`五连，另有牛。共4条环边、最长连段5、3个重叠三连窗口。重复生肖蛇的环邻肖为龍、馬，两侧都出现。")
    A("位置数组是前六兔、龍、牛、蛇、羊、馬；同肖位置邻边0。蛇在第4位的前六位置邻肖为牛和羊；第七位又是蛇，但独立处理，不给它编造左右邻位。")
    A("")
    A("## 八、相邻期生肖身份交集（去重）")
    ix=summary['adjacent_period_identity_intersections']; rp=ix['recent_250_pairs']
    A(f"最近250个相邻期对为{rp['period_range'][0]}–{rp['period_range'][1]}（需251期开奖行）。")
    A("|两期生肖身份交集数|0|1|2|3|4|5|6|7|")
    A("|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    A("|次数|"+"|".join(str(rp['histogram_0_to_7'][str(k)]) for k in range(8))+"|")
    A(f"3–4肖交集为{rp['three_or_four_count']}/250 ({rp['three_or_four_rate']:.1%})；独立均匀49码七球两期模型为{ix['independent_uniform_49_choose_7_three_or_four_rate']:.2%}。这是描述性对照，期对有重叠，不能当成预测优势。")
    A("")
    A("## 九、340候选（按既有决定原样发布）")
    A("|栏位|内容|")
    A("|---|---|")
    A("|六肖全集|蛇、馬、羊、猴、鷄、狗|")
    A("|top／单肖|鷄|")
    A("|二肖|馬＋蛇|")
    A("|三肖|馬＋羊＋猴|")
    A("|共同位|馬（A位；二、三肖共享）|")
    A("|未展示替补|狗|")
    A("|实际展示|鷄、馬、蛇、羊、猴，共21码；狗在六肖全集但不补栏|")
    A("")
    A("二肖和三肖明确共用馬；若馬不出现，两栏都不完整。主肖鷄与这两组分开，但这不消除二／三肖共享风险。候选六肖在生肖环上蛇—馬—羊—猴—鷄—狗连续六肖；三肖馬—羊—猴为环上三连。羊、猴频数较低仍保留，是结构覆盖取舍，不包装成纯频率排序。狗保留在六肖但作替补，不因339旧top狗未中而宣称它更冷或应排除。")
    A("")
    A("### 候选各生肖的窗口频数")
    A("|生肖|近20球／期|近45球／期|近100球／期|近250球／期|全1070球／期|当前映射码数|")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for z in candidate['universe_zodiacs']:
        vals=[]
        for w in (20,45,100,250):
            d=rolling[str(w)][z]; vals.append(f"{d['balls']}/{d['periods']}")
        d=rolling['all'][z]
        A(f"|{z}|"+"|".join(vals)+f"|{d['balls']}/{d['periods']}|{GROUP_SIZE_LOCAL(z)}|")
    A("")
    A("这些是截止339的回顾频数。窗口间重叠，球数与出镜期是不同描述量；没有证明下一期概率改变。")
    A("")
    A("### 均匀49码七球组合参照（非实际开奖赔率）")
    ref=candidate['uniform_49_choose_7_reference']; probs=ref['complete_column_probabilities']
    A(f"当前映射下六肖全集25码、展示21码；top鷄4码，二肖馬＋蛇共9码，三肖馬＋羊＋猴共13码。样本空间C(49,7)={ref['sample_space_size']:,}。")
    A("|指标|精确组合参照比例|")
    A("|---|---:|")
    A(f"|top鷄完整|{probs['top_single']:.3%}|")
    A(f"|二肖馬＋蛇完整|{probs['pair']:.3%}|")
    A(f"|三肖馬＋羊＋猴完整|{probs['triple']:.3%}|")
    for k,v in probs['exactly_0_1_2_3_complete_columns'].items(): A(f"|恰有{k}栏完整|{v:.3%}|")
    A("")
    A("这是建立在49个号码等可能且不放回抽7球下的数学参照，不是实际开奖概率、命中保证、赔率或收益，也不证明候选优于其他生肖组合。")
    A("")
    A("## 十、复算附件与边界")
    A("- [340七球输入表](2026340-all7-draws.csv)（1070行；337–339逐行标记为用户提供未核验）")
    A("- [十二生肖滚动账本](2026340-all7-zodiac-profile.csv) · [相邻期身份交集](2026340-all7-intersections.csv)")
    A("- [生肖环与球位位置逐期表](2026340-position-neighbor-audit.csv) · [重肖身份左右邻明细](2026340-repeat-identity-neighbor-audit.csv)")
    A("- [历史保存方案逐期命中/漏项](2026340-saved-plan-review.csv) · [339赛后结算JSON](2026340-339-settlement.json)")
    A("- [结构汇总JSON](2026340-all7-draw-structure-summary.json) · [340方案JSON](2026340-design.json) · [来源与授权元数据](2026340-manual-audit-metadata.json)")
    A("- [复算生成器](2026340-all7-reanalysis.py) · [离线发布验证器](2026340-verify.py) · [SHA-256清单](2026340.sha256)")
    A("")
    A("339结果仅按用户消息记入后续审计；官方来源、日期、映射和赛前状态未认证。340结果未查询或使用。统计只作回顾描述，不保证命中或收益，请勿当作投注建议。")
    return "\n".join(lines)+"\n"


def GROUP_SIZE_LOCAL(z): return GROUP_SIZE[z]


def main():
    outputs,summary=build()
    if "--check" in sys.argv:
        stale=[name for name,content in outputs.items() if not (HERE/name).is_file() or (HERE/name).read_bytes()!=content]
        if stale: raise SystemExit("STALE GENERATED FILES: "+", ".join(stale))
        print(json.dumps({"status":"PASS_REPRODUCIBLE_340_ALL7_ARTIFACTS","files":sorted(outputs),
                          "rows":summary["source_disclosure"]["combined_rows"]},ensure_ascii=False))
        return
    for name,content in outputs.items(): (HERE/name).write_bytes(content)
    s=summary["saved_plan_review"]
    print(json.dumps({"status":"WROTE_340_ALL7_ARTIFACTS","files":sorted(outputs),
        "rows":summary["source_disclosure"]["combined_rows"],"saved_plans":s["record_count"],
        "top_hits":s["top_hits"],"pool_hit_slots":s["universe_hit_slots"],
        "recent250_ring_any_edge":summary["window_structure_and_position_audit"]["250"]["all7_ring_adjacency"]["draws_with_at_least_one_edge"],
        "candidate":summary["current_candidate"]["universe_zodiacs"]},ensure_ascii=False))


if __name__ == "__main__": main()
