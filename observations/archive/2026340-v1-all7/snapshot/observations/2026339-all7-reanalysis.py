#!/usr/bin/env python3
"""Reproduce the 339 seven-ball descriptive audit from the published CSV.

All seven ball positions are treated equally. The per-row zodiac labels for 2024–
2026047 are preserved as supplied by the mixed historical CSV; those rows are not
remapped through the 2026 number map. The 2026 map below is used only to check the
periods for which the site records that mapping and to define the stated uniform
reference model. It is not an external authentication of the mapping or results.
"""
from __future__ import annotations
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "2026339-all7-draws.csv"
PROFILE_FILE = HERE / "2026339-all7-zodiac-profile.csv"
INTERSECTIONS_FILE = HERE / "2026339-all7-intersections.csv"
SUMMARY_FILE = HERE / "2026339-all7-draw-structure-summary.json"
ZODIAC_ORDER = ["鼠", "牛", "虎", "兔", "龍", "蛇", "馬", "羊", "猴", "鷄", "狗", "豬"]
CURRENT_2026_MAP = {
    1:"馬",2:"蛇",3:"龍",4:"兔",5:"虎",6:"牛",7:"鼠",8:"豬",9:"狗",10:"鷄",11:"猴",12:"羊",
    13:"馬",14:"蛇",15:"龍",16:"兔",17:"虎",18:"牛",19:"鼠",20:"豬",21:"狗",22:"鷄",23:"猴",24:"羊",
    25:"馬",26:"蛇",27:"龍",28:"兔",29:"虎",30:"牛",31:"鼠",32:"豬",33:"狗",34:"鷄",35:"猴",36:"羊",
    37:"馬",38:"蛇",39:"龍",40:"兔",41:"虎",42:"牛",43:"鼠",44:"豬",45:"狗",46:"鷄",47:"猴",48:"羊",49:"馬",
}
GROUP_SIZES = Counter(CURRENT_2026_MAP.values())
WINDOWS = [10, 20, 35, 40, 45, 60, 100, 250]
N_BALLS = 7
N_WAYS = math.comb(49, N_BALLS)
RING_EDGES = [(i, (i + 1) % 12) for i in range(12)]


def choose(n: int, k: int) -> int:
    return math.comb(n, k) if 0 <= k <= n else 0


def next_period(period: int) -> int:
    year, ordinal = divmod(period, 1000)
    days = 366 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 365
    return year * 1000 + ordinal + 1 if ordinal < days else (year + 1) * 1000 + 1


def load_rows():
    rows = []
    with DATA_FILE.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            balls = [int(r[f"ball_{i}"]) for i in range(1, 8)]
            zodiacs = [r[f"zodiac_{i}"] for i in range(1, 8)]
            assert len(set(balls)) == 7, f"duplicate ball in {r['period']}"
            assert all(z in ZODIAC_ORDER for z in zodiacs), f"unknown zodiac in {r['period']}"
            assert int(r["distinct_zodiacs"]) == len(set(zodiacs))
            assert int(r["repeat_extra_balls"]) == 7 - len(set(zodiacs))
            period = int(r["period"])
            if period >= 2026048:
                assert zodiacs == [CURRENT_2026_MAP[n] for n in balls], f"2026 map mismatch in {period}"
            rows.append({
                "period": period, "date": r["date"], "source": r["source"],
                "balls": balls, "zodiacs": zodiacs,
                "unique": sorted(set(zodiacs), key=ZODIAC_ORDER.index),
            })
    assert len(rows) == 1069
    assert rows[0]["period"] == 2024001 and rows[-1]["period"] == 2026338
    assert sum(r["source"] == "local_csv_mixed_source_unverified" for r in rows) == 1067
    assert sum(r["source"] == "user_provided_unverified" for r in rows) == 2
    assert all(next_period(a["period"]) == b["period"] for a,b in zip(rows,rows[1:]))
    assert [r["period"] for r in rows[-250:]][0] == 2026089
    return rows


def transition_hist(rows):
    counts = Counter()
    out = []
    for a, b in zip(rows, rows[1:]):
        inter = sorted(set(a["unique"]) & set(b["unique"]), key=ZODIAC_ORDER.index)
        counts[len(inter)] += 1
        out.append({
            "previous_period": a["period"], "current_period": b["period"],
            "previous_source": a["source"], "current_source": b["source"],
            "previous_unique_zodiacs": " ".join(a["unique"]),
            "current_unique_zodiacs": " ".join(b["unique"]),
            "intersection_count": len(inter), "intersection_zodiacs": " ".join(inter),
        })
    return counts, out


def unique_distribution_ways():
    # Number of 7-number combinations with exactly k zodiac identities represented.
    dp = {(0, 0): 1}
    for z in ZODIAC_ORDER:
        m = GROUP_SIZES[z]
        nxt = Counter()
        for (used, distinct), ways in dp.items():
            for x in range(min(m, N_BALLS - used) + 1):
                nxt[(used + x, distinct + int(x > 0))] += ways * choose(m, x)
        dp = nxt
    return {k: dp.get((N_BALLS, k), 0) for k in range(13)}


def intersection_distribution_ways():
    # Ordered pairs of independent 7-number draws; count shared zodiac identities,
    # deduplicating each draw's zodiac identities before taking the intersection.
    dp = {(0, 0, 0): 1}
    for z in ZODIAC_ORDER:
        m = GROUP_SIZES[z]
        nxt = Counter()
        for (a0, b0, shared0), ways in dp.items():
            for a in range(min(m, N_BALLS - a0) + 1):
                for b in range(min(m, N_BALLS - b0) + 1):
                    shared = shared0 + int(a > 0 and b > 0)
                    nxt[(a0 + a, b0 + b, shared)] += ways * choose(m, a) * choose(m, b)
        dp = nxt
    return {k: sum(w for (a,b,shared),w in dp.items() if a == N_BALLS and b == N_BALLS and shared == k)
            for k in range(13)}


def identity_mask_ways():
    # Number of draws for which the exact zodiac-identity set is each 12-bit mask.
    dp = {(0, 0): 1}
    for i, z in enumerate(ZODIAC_ORDER):
        m = GROUP_SIZES[z]
        nxt = Counter()
        for (mask, used), ways in dp.items():
            for x in range(min(m, N_BALLS - used) + 1):
                nxt[(mask | ((1 << i) if x else 0), used + x)] += ways * choose(m, x)
        dp = nxt
    ways = Counter({mask: n for (mask, used), n in dp.items() if used == N_BALLS})
    assert sum(ways.values()) == N_WAYS
    return ways


def mask_edges(mask):
    return sum(bool(mask & (1 << a) and mask & (1 << b)) for a,b in RING_EDGES)


def exact_column_model(mask_ways):
    zix = {z:i for i,z in enumerate(ZODIAC_ORDER)}
    top = [zix["狗"]]
    pair = [zix["蛇"], zix["鼠"]]
    triple = [zix["蛇"], zix["鷄"], zix["馬"]]
    def complete(mask, group):
        return all(mask & (1 << z) for z in group)
    counts = Counter()
    for mask, ways in mask_ways.items():
        n = int(complete(mask,top)) + int(complete(mask,pair)) + int(complete(mask,triple))
        counts[n] += ways
    col = {
        "single_top_dog": sum(w for m,w in mask_ways.items() if complete(m,top)),
        "pair_snake_mouse": sum(w for m,w in mask_ways.items() if complete(m,pair)),
        "triple_snake_chicken_horse": sum(w for m,w in mask_ways.items() if complete(m,triple)),
        "complete_columns_0_to_3": {str(k): counts[k] for k in range(4)},
    }
    return col


def build_outputs():
    rows = load_rows()
    summary = {
        "schema_version": "2026339-all7-review-v1",
        "target_period": 2026339,
        "analysis_cutoff_period": 2026338,
        "seven_ball_equal_weight": True,
        "position_7_special_category": False,
        "result_2026339_queried_or_used": False,
        "source_disclosure": {
            "local_history_rows": 1067,
            "local_history_periods": [2024001, 2026336],
            "user_provided_rows": [2026337, 2026338],
            "combined_rows": len(rows),
            "official_source_date_mapping_and_predraw_status_independently_verified": False,
            "historical_zodiacs_before_2026048": "preserved per-row from local mixed-source CSV; not remapped with the 2026 map",
        },
    }

    # Rolling ball counts and distinct draw-presence counts.
    profile_rows = []
    rolling = {}
    for window in WINDOWS:
        selected = rows[-window:]
        ball_counts = Counter(z for r in selected for z in r["zodiacs"])
        period_counts = Counter(z for r in selected for z in set(r["zodiacs"]))
        rolling[str(window)] = {}
        for z in ZODIAC_ORDER:
            m = GROUP_SIZES[z]
            p_present = 1 - choose(49-m, N_BALLS) / N_WAYS
            expected_balls = window * N_BALLS * m / 49
            expected_periods = window * p_present
            rolling[str(window)][z] = {
                "balls": ball_counts[z], "periods": period_counts[z],
                "expected_balls_uniform_49": round(expected_balls, 6),
                "expected_periods_uniform_49": round(expected_periods, 6),
            }
    summary["rolling_ball_frequency"] = rolling
    for z in ZODIAC_ORDER:
        row = {"zodiac": z, "code_count_2026_map": GROUP_SIZES[z]}
        for window in WINDOWS:
            x = rolling[str(window)][z]
            row[f"w{window}_balls"] = x["balls"]
            row[f"w{window}_periods"] = x["periods"]
            row[f"w{window}_balls_expected"] = f"{x['expected_balls_uniform_49']:.3f}"
            row[f"w{window}_periods_expected"] = f"{x['expected_periods_uniform_49']:.3f}"
        profile_rows.append(row)

    recent250 = rows[-250:]
    unique_obs = Counter(len(set(r["zodiacs"])) for r in recent250)
    repeat_extra_obs = Counter(7 - len(set(r["zodiacs"])) for r in recent250)
    unique_ways = unique_distribution_ways()
    unique_prob = {str(k): unique_ways[k] / N_WAYS for k in range(13) if unique_ways[k]}
    summary["recent250_draw_structure"] = {
        "periods": [recent250[0]["period"], recent250[-1]["period"]],
        "distinct_zodiac_count_observed": {str(k): unique_obs[k] for k in range(1,8)},
        "repeat_extra_balls_observed": {str(k): repeat_extra_obs[k] for k in range(0,7)},
        "draws_with_any_repeated_zodiac": sum(v for k,v in unique_obs.items() if k < 7),
        "draws_with_any_repeated_zodiac_rate": sum(v for k,v in unique_obs.items() if k < 7) / 250,
        "distinct_zodiac_count_uniform_model_probability": unique_prob,
        "any_repeated_zodiac_uniform_model_probability": 1 - unique_ways[7] / N_WAYS,
    }

    # Recent 250 adjacent pairs require 251 draws (2026088 through 2026338).
    last250_pairs = rows[-251:]
    recent_pair_hist, all_pair_rows = transition_hist(rows)
    recent250_hist, _ = transition_hist(last250_pairs)
    local_hist, _ = transition_hist(rows[:1067])
    histogram = lambda c: {str(k): c.get(k,0) for k in range(8)}
    inter_ways = intersection_distribution_ways()
    inter_prob = {str(k): inter_ways[k] / (N_WAYS*N_WAYS) for k in range(8)}
    summary["adjacent_period_identity_intersections"] = {
        "identity_deduplicated_within_each_draw": True,
        "recent_250_pairs": {
            "period_range": [last250_pairs[0]["period"], rows[-1]["period"]],
            "count": 250, "histogram_0_to_7": histogram(recent250_hist),
            "three_or_four_count": recent250_hist[3] + recent250_hist[4],
            "three_or_four_rate": (recent250_hist[3] + recent250_hist[4]) / 250,
        },
        "local_mixed_source_pairs_through_2026336": {
            "period_range": [rows[0]["period"], rows[1066]["period"]],
            "count": 1066, "histogram_0_to_7": histogram(local_hist),
            "three_or_four_count": local_hist[3] + local_hist[4],
            "three_or_four_rate": (local_hist[3] + local_hist[4]) / 1066,
        },
        "combined_pairs_through_2026338": {
            "count": len(rows)-1, "histogram_0_to_7": histogram(recent_pair_hist),
            "three_or_four_count": recent_pair_hist[3] + recent_pair_hist[4],
            "three_or_four_rate": (recent_pair_hist[3] + recent_pair_hist[4]) / (len(rows)-1),
        },
        "independent_uniform_49_choose_7_pair_model_probability": inter_prob,
        "independent_uniform_49_choose_7_three_or_four_rate": inter_prob["3"] + inter_prob["4"],
    }

    # Zodiac-ring adjacency on the 250 recent draws, counting each ring edge once.
    zix = {z:i for i,z in enumerate(ZODIAC_ORDER)}
    masks = [sum(1 << zix[z] for z in set(r["zodiacs"])) for r in recent250]
    edge_hist = Counter(mask_edges(m) for m in masks)
    mask_ways = identity_mask_ways()
    any_edge_ways = sum(w for m,w in mask_ways.items() if mask_edges(m) > 0)
    edge_total_ways = sum(mask_edges(m)*w for m,w in mask_ways.items())
    summary["zodiac_ring_adjacency_recent250"] = {
        "ring_order": ZODIAC_ORDER,
        "draws_with_at_least_one_adjacent_identity_pair": sum(v for k,v in edge_hist.items() if k>0),
        "draws_with_at_least_one_adjacent_identity_pair_rate": sum(v for k,v in edge_hist.items() if k>0)/250,
        "mean_adjacent_ring_edges_per_draw": sum(k*v for k,v in edge_hist.items())/250,
        "edge_count_histogram": {str(k):edge_hist[k] for k in range(8)},
        "uniform_model_at_least_one_adjacent_pair_probability": any_edge_ways/N_WAYS,
        "uniform_model_mean_adjacent_ring_edges_per_draw": edge_total_ways/N_WAYS,
    }

    # The current proposal and exact uniform 7-number reference model.
    candidate_universe = ["鼠", "虎", "馬", "蛇", "鷄", "狗"]
    display = ["狗", "蛇", "鼠", "鷄", "馬"]
    reserve = ["虎"]
    roles = {"top":"狗", "A":"蛇", "B":"鼠", "C":"鷄", "D":"馬"}
    slot_model = exact_column_model(mask_ways)
    summary["current_candidate"] = {
        "status": "nonofficial_manual_observation_not_predraw_authenticated",
        "universe_zodiacs": candidate_universe,
        "universe_code_count_2026_map": sum(GROUP_SIZES[z] for z in candidate_universe),
        "top_zodiac": roles["top"],
        "A_zodiac": roles["A"], "B_zodiac": roles["B"],
        "C_zodiac": roles["C"], "D_zodiac": roles["D"],
        "pair_zodiacs": [roles["A"], roles["B"]],
        "triple_zodiacs": [roles["A"], roles["C"], roles["D"]],
        "unique_display_zodiacs": display,
        "display_code_count_2026_map": sum(GROUP_SIZES[z] for z in display),
        "undisplayed_reserve_zodiacs": reserve,
        "shared_pair_triple_identity": roles["A"],
        "known_338_unique_identity_overlap": [z for z in candidate_universe if z in set(rows[-1]["unique"])],
        "uniform_49_choose_7_reference": {
            "sample_space_size": N_WAYS,
            "complete_column_ways": slot_model,
            "complete_column_probabilities": {
                "top_single": slot_model["single_top_dog"] / N_WAYS,
                "pair": slot_model["pair_snake_mouse"] / N_WAYS,
                "triple": slot_model["triple_snake_chicken_horse"] / N_WAYS,
                "exactly_0_1_2_3_complete_columns": {
                    str(k): slot_model["complete_columns_0_to_3"][str(k)]/N_WAYS for k in range(4)
                },
            },
        },
        "selection_is_not_accuracy_evidence": True,
    }

    # The draw ledger already gives all required per-period fields. The intersection
    # audit is the only generated row-level derivative.
    intersections_file_rows = all_pair_rows
    return {
        PROFILE_FILE.name: (profile_rows, "csv"),
        INTERSECTIONS_FILE.name: (intersections_file_rows, "csv"),
        SUMMARY_FILE.name: (summary, "json"),
    }


def serialize_outputs(outputs):
    result = {}
    for name, (content, kind) in outputs.items():
        if kind == "json":
            result[name] = (json.dumps(content, ensure_ascii=False, indent=2, sort_keys=False) + "\n").encode("utf-8")
        else:
            if name == PROFILE_FILE.name:
                fieldnames = ["zodiac", "code_count_2026_map"]
                for w in WINDOWS:
                    fieldnames += [f"w{w}_balls", f"w{w}_periods", f"w{w}_balls_expected", f"w{w}_periods_expected"]
            else:
                fieldnames = ["previous_period", "current_period", "previous_source", "current_source",
                    "previous_unique_zodiacs", "current_unique_zodiacs", "intersection_count", "intersection_zodiacs"]
            import io
            s = io.StringIO(newline="")
            writer = csv.DictWriter(s, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            writer.writerows(content)
            result[name] = ("\ufeff" + s.getvalue()).encode("utf-8")
    return result


def main():
    outputs = serialize_outputs(build_outputs())
    if "--check" in sys.argv:
        problems = []
        for name, content in outputs.items():
            path = HERE / name
            if not path.exists() or path.read_bytes() != content:
                problems.append(name)
        if problems:
            raise SystemExit("STALE GENERATED FILES: " + ", ".join(problems))
        print(json.dumps({"status":"PASS_REPRODUCIBLE_ALL7_ARTIFACTS", "files":sorted(outputs)},ensure_ascii=False))
        return
    for name, content in outputs.items():
        (HERE / name).write_bytes(content)
    print(json.dumps({"status":"WROTE_ALL7_ARTIFACTS", "files":sorted(outputs)},ensure_ascii=False))


if __name__ == "__main__":
    main()
