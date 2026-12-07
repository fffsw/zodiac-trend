#!/usr/bin/env python3
"""Reproduce the 341 all-seven-ball review package from the recorded input ledger.

The 340 row is user-provided and has not been independently authenticated. No 341
result is looked up or used. Ball-frequency counts include all seven balls; sequence
position checks use positions 1–6 only, while position 7 remains a separate position.
Zodiac-ring adjacency is a separate identity-level relation. Historical labels before
the 2026 mapping boundary are preserved as recorded, not remapped.
"""
from __future__ import annotations
import csv
import hashlib
import importlib.util
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INPUT = HERE / "2026341-all7-draws.csv"
CHART = ROOT / "zodiac_trend.html"
Z = ["鼠", "牛", "虎", "兔", "龍", "蛇", "馬", "羊", "猴", "鷄", "狗", "豬"]
N_WAYS = math.comb(49, 7)

spec = importlib.util.spec_from_file_location("audit340", HERE / "2026340-all7-reanalysis.py")
if spec is None or spec.loader is None:
    raise RuntimeError("Could not load the shared all-seven-ball audit helpers")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
MAP = mod.CURRENT_MAP
GROUP_SIZE = mod.GROUP_SIZE

OUTPUT_NAMES = [
    "2026341-all7-zodiac-profile.csv",
    "2026341-short-window-volatility.csv",
    "2026341-short-window-5draw-blocks.csv",
    "2026341-all7-intersections.csv",
    "2026341-position-neighbor-audit.csv",
    "2026341-repeat-identity-neighbor-audit.csv",
    "2026341-saved-plan-review.csv",
    "2026341-all7-draw-structure-summary.json",
    "2026341-design.json",
    "2026341-manual-audit-metadata.json",
    "2026341-340-settlement.json",
    "2026341-analysis.md",
]


def read_rows():
    rows = []
    with INPUT.open(encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            balls = [int(raw[f"ball_{i}"]) for i in range(1, 8)]
            zodiacs = [raw[f"zodiac_{i}"] for i in range(1, 8)]
            assert len(set(balls)) == 7 and all(1 <= n <= 49 for n in balls), raw["period"]
            assert all(z in Z for z in zodiacs), raw["period"]
            assert int(raw["distinct_zodiacs"]) == len(set(zodiacs)), raw["period"]
            assert int(raw["repeat_extra_balls"]) == 7 - len(set(zodiacs)), raw["period"]
            period = int(raw["period"])
            if period >= 2026048:
                assert zodiacs == [MAP[n] for n in balls], f"2026 mapping mismatch in {period}"
            rows.append({
                "period": period,
                "date": raw["date"],
                "source": raw["source"],
                "balls": balls,
                "zodiacs": zodiacs,
                "unique": sorted(set(zodiacs), key=Z.index),
            })
    assert len(rows) == 1071 and rows[0]["period"] == 2024001 and rows[-1]["period"] == 2026340
    assert all(mod.next_period(a["period"]) == b["period"] for a, b in zip(rows, rows[1:]))
    assert sum(r["source"] == "local_csv_mixed_source_unverified" for r in rows) == 1067
    assert sum(r["source"] == "user_provided_unverified" for r in rows) == 4
    assert [r["period"] for r in rows[-4:]] == [2026337, 2026338, 2026339, 2026340]
    assert all(not r["date"] for r in rows[-4:])
    assert rows[-1]["balls"] == [24, 45, 1, 26, 3, 30, 27]
    assert rows[-1]["zodiacs"] == ["羊", "狗", "馬", "蛇", "龍", "牛", "龍"]
    assert rows[-1]["source"] == "user_provided_unverified"
    return rows


def load_decisions():
    text = CHART.read_text(encoding="utf-8")
    m = re.search(r"const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=", text, re.S)
    assert m, "manual chart decisions were not found"
    decisions = json.loads(m.group(1))
    assert "2026339" in decisions and "2026340" in decisions
    return decisions


def zname(value):
    return Z[value] if isinstance(value, int) else value


def csv_bytes(rows, fields):
    import io
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return ("\ufeff" + stream.getvalue()).encode("utf-8")


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def count_window(selected):
    balls = Counter(z for row in selected for z in row["zodiacs"])
    periods = Counter(z for row in selected for z in set(row["zodiacs"]))
    return balls, periods


def build_short_window_volatility(rows, local_rows):
    """Compare adjacent, non-overlapping 5/10/20/45-draw windows.

    The combined series ends at user-provided, unverified 2026340; the sensitivity
    series excludes all four user-provided rows and ends at local 2026336.
    """
    assert len(local_rows) == 1067 and local_rows[-1]["period"] == 2026336
    assert [r["period"] for r in rows[-4:]] == [2026337, 2026338, 2026339, 2026340]
    scopes = {}
    for name, series in (("combined_through_2026340", rows),
                         ("local_only_through_2026336", local_rows)):
        windows = {}
        for n in (5, 10, 20, 45):
            current = series[-n:]
            previous = series[-2*n:-n]
            assert len(current) == n and len(previous) == n
            cb, cp = count_window(current)
            pb, pp = count_window(previous)
            windows[str(n)] = {
                "current_period_range": [current[0]["period"], current[-1]["period"]],
                "comparison_period_range": [previous[0]["period"], previous[-1]["period"]],
                "current_user_provided_draws": sum(r["source"] == "user_provided_unverified" for r in current),
                "comparison_user_provided_draws": sum(r["source"] == "user_provided_unverified" for r in previous),
                "zodiacs": {
                    z: {
                        "current_balls": cb[z], "comparison_balls": pb[z],
                        "delta_balls": cb[z] - pb[z],
                        "current_appearance_periods": cp[z], "comparison_appearance_periods": pp[z],
                        "delta_appearance_periods": cp[z] - pp[z],
                    } for z in Z
                },
            }
        recent45 = series[-45:]
        blocks = [recent45[i:i+5] for i in range(0, 45, 5)]
        assert len(blocks) == 9 and all(len(block) == 5 for block in blocks)
        block_records = []
        block_balls = {z: [] for z in Z}
        block_periods = {z: [] for z in Z}
        for index, block in enumerate(blocks, 1):
            cb, cp = count_window(block)
            record = {
                "block_index_oldest_first": index,
                "period_range": [block[0]["period"], block[-1]["period"]],
                "user_provided_draws": sum(r["source"] == "user_provided_unverified" for r in block),
                "zodiacs": {z: {"balls": cb[z], "appearance_periods": cp[z]} for z in Z},
            }
            block_records.append(record)
            for z in Z:
                block_balls[z].append(cb[z])
                block_periods[z].append(cp[z])
        block_stats = {}
        for z in Z:
            series_counts = block_balls[z]
            block_stats[z] = {
                "ball_counts_oldest_to_newest": series_counts,
                "appearance_periods_oldest_to_newest": block_periods[z],
                "mean_balls_per_5_draw_block": round(sum(series_counts) / 9, 3),
                "population_sd_balls_per_5_draw_block": round(
                    math.sqrt(sum((x - sum(series_counts) / 9) ** 2 for x in series_counts) / 9), 3),
                "ball_count_range": max(series_counts) - min(series_counts),
                "latest_block_balls": series_counts[-1],
            }
        scopes[name] = {
            "cutoff_period": series[-1]["period"],
            "draw_count": len(series),
            "user_provided_draw_count": sum(r["source"] == "user_provided_unverified" for r in series),
            "windows": windows,
            "last_45_split_into_nine_nonoverlapping_5_draw_blocks": block_records,
            "five_draw_block_volatility": block_stats,
        }
    tail = rows[-4:]
    tail_balls, tail_periods = count_window(tail)
    return {
        "method": "For each N in 5, 10, 20, 45, compare the latest N draws with the immediately preceding, non-overlapping N draws. Ball counts include all seven balls; appearance-period counts count each zodiac at most once per draw.",
        "scopes": scopes,
        "last_four_user_provided_draws_2026337_to_2026340": {
            "source_status": "User-provided; source, date, mapping, and predraw status not independently verified.",
            "ball_counts": {z: tail_balls[z] for z in Z},
            "appearance_period_counts": {z: tail_periods[z] for z in Z},
        },
        "interpretation_limit": "Descriptive historical volatility only. The 5/10/20/45 windows overlap across scales and are not independent evidence; no next-draw probability or guarantee is inferred.",
    }


def short_window_csv_rows(short_window):
    comparison_rows = []
    block_rows = []
    for scope_name, scope in short_window["scopes"].items():
        for window, record in scope["windows"].items():
            for z in Z:
                m = record["zodiacs"][z]
                comparison_rows.append({
                    "scope": scope_name, "window_draws": int(window),
                    "current_start_period": record["current_period_range"][0],
                    "current_end_period": record["current_period_range"][1],
                    "comparison_start_period": record["comparison_period_range"][0],
                    "comparison_end_period": record["comparison_period_range"][1],
                    "current_user_provided_draws": record["current_user_provided_draws"],
                    "comparison_user_provided_draws": record["comparison_user_provided_draws"],
                    "zodiac": z, "current_balls": m["current_balls"],
                    "comparison_balls": m["comparison_balls"], "delta_balls": m["delta_balls"],
                    "current_appearance_periods": m["current_appearance_periods"],
                    "comparison_appearance_periods": m["comparison_appearance_periods"],
                    "delta_appearance_periods": m["delta_appearance_periods"],
                })
        for block in scope["last_45_split_into_nine_nonoverlapping_5_draw_blocks"]:
            for z in Z:
                block_rows.append({
                    "scope": scope_name, "block_index_oldest_first": block["block_index_oldest_first"],
                    "block_start_period": block["period_range"][0], "block_end_period": block["period_range"][1],
                    "user_provided_draws": block["user_provided_draws"], "zodiac": z,
                    "ball_count": block["zodiacs"][z]["balls"],
                    "appearance_periods": block["zodiacs"][z]["appearance_periods"],
                })
    return comparison_rows, block_rows


def ordered_unique(values):
    out = []
    for value in values:
        if value not in out:
            out.append(value)
    return out


def candidate_model(proposal):
    maskways = mod.identity_mask_ways()
    groups = [[proposal["top_zodiac"]], proposal["pair_zodiacs"], proposal["triple_zodiacs"]]
    def complete(mask, group):
        return all(mask & (1 << Z.index(z)) for z in group)
    by_full_columns = Counter()
    for mask, ways in maskways.items():
        by_full_columns[sum(complete(mask, group) for group in groups)] += ways
    ways = {
        "top": sum(n for mask, n in maskways.items() if complete(mask, groups[0])),
        "pair": sum(n for mask, n in maskways.items() if complete(mask, groups[1])),
        "triple": sum(n for mask, n in maskways.items() if complete(mask, groups[2])),
        "exactly_0_1_2_3_complete_columns": {str(k): by_full_columns[k] for k in range(4)},
    }
    return {
        "sample_space_size": N_WAYS,
        "complete_column_ways": ways,
        "complete_column_probabilities": {
            "top": ways["top"] / N_WAYS,
            "pair": ways["pair"] / N_WAYS,
            "triple": ways["triple"] / N_WAYS,
            "exactly_0_1_2_3_complete_columns": {
                str(k): by_full_columns[k] / N_WAYS for k in range(4)
            },
        },
        "assumption": "Uniformly choose 7 distinct numbers from 1–49; this is a mathematical reference only, not an authenticated real-world draw model or prediction claim.",
    }


def build_report(rows, rolling, ring_stats, summary, settlement, backtest, candidate, model):
    lines = []
    A = lines.append
    def pct(value): return f"{100 * value:.1f}%"
    def pct3(value): return f"{100 * value:.3f}%"
    def zlist(values): return "、".join(values) if values else "無"
    def source_label(source):
        return "用户提供·未核验" if source == "user_provided_unverified" else "本地混合源·未核验"
    volatility = summary["short_window_volatility"]
    combined = volatility["scopes"]["combined_through_2026340"]
    local_only = volatility["scopes"]["local_only_through_2026336"]
    p = candidate["proposal"]
    def window_cell(scope, window, zodiac):
        m = scope["windows"][str(window)]["zodiacs"][zodiac]
        return (f"{m['current_balls']}/{m['current_appearance_periods']} 对 "
                f"{m['comparison_balls']}/{m['comparison_appearance_periods']}；"
                f"球数Δ{m['delta_balls']:+d}、出镜期Δ{m['delta_appearance_periods']:+d}")
    all_key = str(len(rows))
    A("# 341期全七球复盘与短期波动重析")
    A("")
    A("> **目标2026341期（341期）；资料截止2026340期（340期）。** 340记录只来自用户提供，来源、日期、号码—生肖映射及赛前状态未经独立核验；未查询外部340结果。340赛前页面与其100项SHA清单已冻结归档。本报告的341候选按用户“你复盘确定好就上线，不用问我”的授权定稿；没有使用341开奖结果。")
    A("")
    A("## 一、340方案赛后复盘")
    A("")
    A(f"- 用户提供的340原序：`{'、'.join(f'{n:02d}{z}' for n,z in zip(rows[-1]['balls'], rows[-1]['zodiacs']))}`；7球、6个不同生肖，龍重複2球。此数据仅在340发布之后用于复盘和341研究，未倒写为340赛前依据。")
    A(f"- 340旧方案：六肖{'、'.join(settlement['prior_published_plan']['universe_zodiacs'])}；top{settlement['prior_published_plan']['top_zodiac']}；二肖{'＋'.join(settlement['prior_published_plan']['pair_zodiacs'])}；三肖{'＋'.join(settlement['prior_published_plan']['triple_zodiacs'])}；未展示替补{'、'.join(settlement['prior_published_plan']['undisplayed_reserve_zodiacs'])}。")
    f = settlement["forecast_settlement"]
    A(f"- 结算：top{'中' if f['top_hit'] else '未中'}；二肖中{zlist(f['pair_hit'])}、漏{zlist(f['pair_missed'])}（{len(f['pair_hit'])}/2）；三肖中{zlist(f['triple_hit'])}、漏{zlist(f['triple_missed'])}（{len(f['triple_hit'])}/3）；六肖池中{zlist(f['universe_hit'])}、漏{zlist(f['universe_missed'])}（{len(f['universe_hit'])}/6）；可见5肖中{zlist(f['display_hit'])}、漏{zlist(f['display_missed'])}（{len(f['display_hit'])}/5）。替补狗实际出现，但不算正式栏目命中。")
    A("- 复盘结论只限本期：共享位馬出现，二肖全中、三肖2/3；失分集中在top雞及三肖漏猴。六肖池4/6与可见展示3/5口径不同；替补命中不等于正式展示命中。不能据单期把雞/猴永久剔除，也不能把狗/龍视为必选。")
    A("")
    A("### 340本期环邻、位置邻接与跨期交集")
    A("")
    s = settlement["structure"]
    A(f"- 七球独肖：{zlist(s['all7_unique_zodiacs'])}。生肖环序为鼠→牛→虎→兔→龍→蛇→馬→羊→猴→鷄→狗→豬→鼠；龍—蛇—馬—羊形成最长4连，3条环边、2个三连窗口。龍的环邻肖为兔、蛇，其中蛇出现。")
    A(f"- 位置1–6：{'、'.join(s['main6_positions_1_to_6'])}；同肖紧邻边{s['main6_adjacent_same_zodiac_edges']}条，环邻肖位置边{s['main6_adjacent_ring_neighbor_edges']}条（馬–蛇、蛇–龍）。第七位龍与前六第{s['position7_matches_main6_positions'][0]}位同身份；第七位不接作位置6的右邻。")
    A(f"- 339→340按生肖身份去重的交集{len(settlement['prior_339_to_340_identity_intersection'])}个：{zlist(settlement['prior_339_to_340_identity_intersection'])}。这是描述事实，不设为341的重肖配额。")
    A("")
    A("## 二、短期波动与数据敏感性（341重定的主依据）")
    A("")
    A("口径：每个窗口都把最近N期与紧邻此前、互不重叠的N期比较；球数按全部7球逐球计，出镜期按每期同肖去重。不同长度窗口彼此嵌套，不能当成独立证据相加。")
    A(f"- 合并序列截至{combined['cutoff_period']}，近5/10/20/45期窗口含337–340用户提供、未核验记录中的{combined['user_provided_draw_count']}期；本地敏感性序列截至{local_only['cutoff_period']}，排除全部4期用户提供记录。")
    for scope, label in ((combined, "合并序列（含337–340用户提供记录）"),
                         (local_only, "敏感性复核（仅本地序列，截止2026336）")):
        A("")
        A(f"### {label}")
        A("")
        for n in (5,10,20,45):
            w = scope["windows"][str(n)]
            A(f"- {n}期：当前{w['current_period_range'][0]}–{w['current_period_range'][1]}，对照{w['comparison_period_range'][0]}–{w['comparison_period_range'][1]}；当前窗内用户提供期数{w['current_user_provided_draws']}。")
        A("")
        A("|生肖|近5期|近10期|近20期|近45期|")
        A("|---|---|---|---|---|")
        for z in Z:
            A(f"|{z}|" + "|".join(window_cell(scope,n,z) for n in (5,10,20,45)) + "|")
    tail = volatility["last_four_user_provided_draws_2026337_to_2026340"]
    snake5 = combined["windows"]["5"]["zodiacs"]["蛇"]
    local_snake5 = local_only["windows"]["5"]["zodiacs"]["蛇"]
    tail_snake_balls = tail["ball_counts"]["蛇"]
    tail_snake_periods = tail["appearance_period_counts"]["蛇"]
    A("")
    A(f"- **尾部敏感性：**合并版蛇近5期为{snake5['current_balls']}球/{snake5['current_appearance_periods']}期，对照{snake5['comparison_balls']}球/{snake5['comparison_appearance_periods']}期；其中337–340四条用户记录贡献{tail_snake_balls}球、{tail_snake_periods}个出镜期。排除这四条后，本地截至336的近5期蛇为{local_snake5['current_balls']}球/{local_snake5['current_appearance_periods']}期，对照{local_snake5['comparison_balls']}球/{local_snake5['comparison_appearance_periods']}期，波动方向不同。")
    A("- 其他跨窗反差：鼠在合并近20/45期较前窗分别增3/7球，但近5/10各减2；牛近5/10/20分别增1/3/4球、近45减3；虎与猴近20各增6球，但近10分别减4/5；兔近10增2、近20减5。它们是窗口间的历史摆动，不构成反转或延续预测。")
    A("")
    A("### 近45期分成九个不重叠5期块：波动形状与来源敏感性")
    A("")
    A("以下计数按较早至较近排列；SD是9个5期块球数的总体标准差，仅作描述。合并版最后一块含337–340四条用户记录；本地版末块止于336，二者分块边界相差4期。完整逐块数据见[5期分块CSV](2026341-short-window-5draw-blocks.csv)，相邻窗口比较见[波动CSV](2026341-short-window-volatility.csv)。")
    A("")
    A("|生肖|合并版9块球数|SD／范围|本地版9块球数|SD／范围|")
    A("|---|---|---:|---|---:|")
    for z in ("鼠","牛","虎","兔","猴","蛇"):
        a = combined["five_draw_block_volatility"][z]
        b = local_only["five_draw_block_volatility"][z]
        A(f"|{z}|{'、'.join(map(str,a['ball_counts_oldest_to_newest']))}|{a['population_sd_balls_per_5_draw_block']:.2f}／{a['ball_count_range']}|{'、'.join(map(str,b['ball_counts_oldest_to_newest']))}|{b['population_sd_balls_per_5_draw_block']:.2f}／{b['ball_count_range']}|")
    A("")
    A(f"- **341展示取舍：**top{p['top_zodiac']}；二肖{'＋'.join(p['pair_zodiacs'])}；三肖{'＋'.join(p['triple_zodiacs'])}；显示5肖{'、'.join(p['unique_display_zodiacs'])}，仅340独肖中{('、'.join(p['display_overlap_with_340_result']) if p['display_overlap_with_340_result'] else '無')}（{p['display_overlap_count_with_340_result']}/5）。上一版可见5肖{ '、'.join(p['previous_v1_displayed_zodiacs']) }恰为340独肖5/5；本次不把340重复当配额，但避免继续整组重叠。")
    A("")
    A("## 三、已保存方案逐期命中与漏项")
    A("")
    A("保存档案共29条可结算方案，覆盖目标期至340；来源混合，337–340为用户提供且未独立核验。历史记录并非统一预注册的连续盲测。每期结果中的独肖按身份去重。")
    A("")
    A("|目标期|实际独肖|top|二肖命中／漏项|三肖命中／漏项|六肖池命中／漏项|来源|")
    A("|---:|---|---|---|---|---|---|")
    for row in backtest:
        A(f"|{row['target_period']}|{row['actual_unique_zodiacs']}|{row['top_zodiac']}{'✓' if row['top_hit']=='true' else '×'}|中{row['pair_hit_zodiacs'] or '無'}；漏{row['pair_missed_zodiacs'] or '無'}|中{row['triple_hit_zodiacs'] or '無'}；漏{row['triple_missed_zodiacs'] or '無'}|{row['universe_hit_count']}/{row['universe_size']}中{row['universe_hit_zodiacs'] or '無'}；漏{row['universe_missed_zodiacs'] or '無'}|{source_label(row['source'])}|")
    b = summary["saved_plan_review"]
    n = b["record_count"]
    A("")
    A(f"- 描述性汇总：top {b['top_hits']}/{n}；二肖至少中1个{b['pair_at_least_one_hits']}/{n}、全中{b['pair_full_hits']}/{n}；三肖至少中1个{b['triple_at_least_one_hits']}/{n}、全中{b['triple_full_hits']}/{n}；六肖池累计{b['universe_hit_slots']}/{b['universe_total_slots']}，均值{b['universe_hit_slots']/n:.2f}个/方案，全中{b['universe_full_hits']}/{n}。这些是留存记录的结果，不是未来胜率。")
    A("")
    A("## 四、12生肖逐球频数与出镜期")
    A("")
    A(f"每个球逐球计频；同一期出镜期按生肖身份去重。窗口包含340，完整底表{len(rows)}期。2026048以前沿用混合来源旧标签，不使用2026号码映射回填。")
    A("")
    A("|生肖|近10球/期|近20球/期|近45球/期|近100球/期|近250球/期|全期球/期|")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for z in Z:
        cells = [f"{rolling[str(w)][z]['balls']}/{rolling[str(w)][z]['periods']}" for w in (10,20,45,100,250)]
        cells.append(f"{rolling['all'][z]['balls']}/{rolling['all'][z]['periods']}")
        A(f"|{z}|" + "|".join(cells) + "|")
    A("")
    tops = sorted(Z, key=lambda z: (-rolling["20"][z]["balls"], Z.index(z)))[:4]
    A(f"- 近20球数靠前为{'、'.join(f'{z}{rolling['20'][z]['balls']}' for z in tops)}；近45马{rolling['45']['馬']['balls']}、蛇{rolling['45']['蛇']['balls']}、狗{rolling['45']['狗']['balls']}、鸡{rolling['45']['鷄']['balls']}。这只是窗口描述，码数组大小并不相同。")
    mstats = [rolling[str(w)]["猴"] for w in (10,20,45,100,250)]
    A(f"- 猴完整保留：近10 {mstats[0]['balls']}球/{mstats[0]['periods']}期、近20 {mstats[1]['balls']}/{mstats[1]['periods']}、近45 {mstats[2]['balls']}/{mstats[2]['periods']}、近100 {mstats[3]['balls']}/{mstats[3]['periods']}、近250 {mstats[4]['balls']}/{mstats[4]['periods']}、全期{rolling['all']['猴']['balls']}/{rolling['all']['猴']['periods']}。低频不等于不可能，340漏猴也不是单独剔除依据。")
    A("")
    A("## 五、生肖环2连/3连及重肖左右环邻")
    A("")
    A("环邻按12生肖环序计算；先把单期7球压成生肖身份集合，再统计环边和连续段。它不等同于号码数组位置相邻。")
    A("")
    A("|指标|近45|近250|全期|")
    A("|---|---:|---:|---:|")
    for label, key in [("至少有1条环邻边的期数", "draws_with_at_least_one_edge"), ("最长环连段≥3的期数", "draws_longest_run_at_least_3"), ("最长环连段≥5的期数", "draws_longest_run_at_least_5")]:
        vals=[]
        for w in (45,250,len(rows)):
            q=ring_stats[str(w)]["all7_ring_adjacency"]; vals.append(f"{q[key]}/{w}（{pct(q[key]/w)}）")
        A(f"|{label}|"+"|".join(vals)+"|")
    A("")
    A("|最长环连段（恰好）|近45|近250|全期|")
    A("|---:|---:|---:|---:|")
    for k in range(1,8):
        A(f"|{k}|"+"|".join(str(ring_stats[str(w)]['all7_ring_adjacency']['longest_run_histogram'][str(k)]) for w in (45,250,len(rows)))+"|")
    A("")
    r250=ring_stats["250"]["repeated_identity_neighbor_audit"]
    A(f"近250期有{r250['repeated_identity_instances']}个重肖生肖身份实例，其中至少一侧环邻出现{r250['ring_at_least_one_side_present']}次（{pct(r250['ring_at_least_one_side_rate'])}）；该条件频数只描述历史，不代表下一期条件概率。")
    A("")
    A("### 近250期按重肖身份拆分")
    A("")
    A("|重肖生肖|实例数|0侧环邻出现|1侧出现|2侧出现|")
    A("|---|---:|---:|---:|---:|")
    for z in Z:
        row=r250["per_zodiac"][z]; h=row["ring_neighbor_sides_histogram_0_1_2"]
        A(f"|{z}|{row['repeated_identity_instances']}|{h['0']}|{h['1']}|{h['2']}|")
    A("")
    A("## 六、位置数组邻接：第七位独立处理")
    A("")
    A("主号数组只统计位置1–2至5–6五条边；第七球纳入全部球频、生肖集合、重肖身份及环邻统计，但不当作位置6的右邻。数组顺序不代表实际抽取时间先后。")
    A("")
    A("|指标|近45|近250|全期|")
    A("|---|---:|---:|---:|")
    for label,key in [("前六同生肖紧邻边", "same_zodiac_edges"), ("前六为生肖环邻肖的边", "ring_neighbor_zodiac_edges")]:
        vals=[]
        for w in (45,250,len(rows)):
            q=ring_stats[str(w)]["main6_position_adjacency"]; d=5*w
            vals.append(f"{q[key]}/{d}（{pct(q[key]/d)}）")
        A(f"|{label}|"+"|".join(vals)+"|")
    for label,key in [("有至少一条前六同肖紧邻边的期数", "draws_with_at_least_one_same_zodiac_edge"), ("前六同肖连续≥3位的期数", "draws_with_same_zodiac_position_run_at_least_3")]:
        vals=[]
        for w in (45,250,len(rows)):
            q=ring_stats[str(w)]["main6_position_adjacency"]; vals.append(f"{q[key]}/{w}（{pct(q[key]/w)}）")
        A(f"|{label}|"+"|".join(vals)+"|")
    A("")
    q7=ring_stats[str(len(rows))]["independent_position7"]
    A(f"- 第七位与前六存在同身份号码的期数：{q7['position7_zodiac_matches_any_main6_draws']}/{len(rows)}；前六匹配球数分布见结构JSON与逐期审计表。")
    A(f"- 340位置1–6羊、狗、马、蛇、龙、牛：同肖紧邻0条，生肖环邻肖2条；第七位龍与位置5同身份，但不补成位置6邻接。")
    A("")
    A("## 七、341人工方案（按授权定稿）")
    A("")
    p=candidate["proposal"]
    A(f"- **六肖池：**{'、'.join(p['universe_zodiacs'])}；**top：**{p['top_zodiac']}；**二肖：**{'＋'.join(p['pair_zodiacs'])}；**三肖：**{'＋'.join(p['triple_zodiacs'])}；二、三肖只共享{p['shared_pair_triple_identity']}；**未展示替补：**{'、'.join(p['undisplayed_reserve_zodiacs'])}。实际展示{len(p['unique_display_zodiacs'])}肖、{p['current_2026_map_code_count_display']}码。")
    A("")
    A("按当前2026号码—生肖映射列码（该映射与来源未独立认证）：")
    codes=p["number_codes_2026_map"]
    A(f"- top{p['top_zodiac']}：{'、'.join(f'{n:02d}' for n in codes[p['top_zodiac']])}。")
    A(f"- 二肖{'＋'.join(p['pair_zodiacs'])}：" + "；".join(f"{z}{'、'.join(f'{n:02d}' for n in codes[z])}" for z in p["pair_zodiacs"]) + "。")
    A(f"- 三肖{'＋'.join(p['triple_zodiacs'])}：" + "；".join(f"{z}{'、'.join(f'{n:02d}' for n in codes[z])}" for z in p["triple_zodiacs"]) + "。")
    reserve=p["undisplayed_reserve_zodiacs"][0]
    A(f"- {reserve}为六肖池未展示替补：{'、'.join(f'{n:02d}' for n in codes[reserve])}。可见码：`{' '.join(f'{n:02d}' for n in p['display_codes_sorted'])}`。")
    A("")
    A("### 短波动取舍、反方与共享风险")
    A("")
    w = combined["windows"]
    A(f"- top{p['top_zodiac']}选鼠是人工结构位，不是“概率最高”结论：鼠近20/45窗分别较前窗增{w['20']['zodiacs']['鼠']['delta_balls']:+d}/{w['45']['zodiacs']['鼠']['delta_balls']:+d}球，但近5/10窗各{w['5']['zodiacs']['鼠']['delta_balls']:+d}/{w['10']['zodiacs']['鼠']['delta_balls']:+d}球，呈中期累积、极短窗回落的混合信号。")
    A(f"- 牛、虎、猴、兔用于二／三肖：牛近10/20增{w['10']['zodiacs']['牛']['delta_balls']:+d}/{w['20']['zodiacs']['牛']['delta_balls']:+d}球但近45{w['45']['zodiacs']['牛']['delta_balls']:+d}；虎近20增{w['20']['zodiacs']['虎']['delta_balls']:+d}、近10{w['10']['zodiacs']['虎']['delta_balls']:+d}；猴近20增{w['20']['zodiacs']['猴']['delta_balls']:+d}、近10{w['10']['zodiacs']['猴']['delta_balls']:+d}；兔近10增{w['10']['zodiacs']['兔']['delta_balls']:+d}、近20{w['20']['zodiacs']['兔']['delta_balls']:+d}。牛＋虎成二肖；牛＋猴＋兔成三肖；不是同一方向的“热肖”拼盘。")
    A(f"- 蛇近5/10合并窗最突出（Δ{w['5']['zodiacs']['蛇']['delta_balls']:+d}/{w['10']['zodiacs']['蛇']['delta_balls']:+d}球），但该跃升对337–340四条未核验用户记录高度敏感，且蛇也在340独肖中；故放在未展示替补，不把这段尖峰当稳健信号。")
    A("- 生肖环结构：牛–虎为一条环邻边；三肖牛、猴、兔不组成连续环段。选择重点是短窗方向不一致及减少旧案整组重肖，不为追求表面连肖而牺牲来源敏感性。")
    A(f"- 340重合复核：新显示生肖中与340独肖重合{p['display_overlap_count_with_340_result']}/5（{'、'.join(p['display_overlap_with_340_result']) or '無'}），较上一版5/5降低；这是针对全重合问题的版本审视，不表示避重能提高下一期命中率。")
    A(f"- 共享风险：{p['shared_pair_triple_identity']}同时进入二、三肖，若该肖缺席两组合都会不完整；top{p['top_zodiac']}独立，不能消除此共失风险。")
    A("")
    A("### 49码均匀不放回模型参照（仅数学对照）")
    A("")
    A(f"从49码等可能、不放回抽7码，样本空间C(49,7)={model['sample_space_size']:,}。对上述号码组精确枚举：")
    A("")
    A("|事件|组合参照|")
    A("|---|---:|")
    probs=model["complete_column_probabilities"]
    A(f"|top{p['top_zodiac']}完整|{pct3(probs['top'])}|")
    A(f"|二肖{'＋'.join(p['pair_zodiacs'])}完整|{pct3(probs['pair'])}|")
    A(f"|三肖{'＋'.join(p['triple_zodiacs'])}完整|{pct3(probs['triple'])}|")
    for k in range(4): A(f"|恰有{k}栏完整|{pct3(probs['exactly_0_1_2_3_complete_columns'][str(k)])}|")
    A("")
    A("这只是49码均匀组合的理论参照，不是澳门实际开奖概率、预测能力或收益保证；候选不是统一预注册盲测。")
    A("")
    A("## 八、来源、口径与发布边界")
    A("")
    A("- 底表共1071期：本地混合来源未核验1067期，用户提供未核验337–340共4期。来源、日期和映射不因保存于CSV而获认证。历史早期生肖标签保留，不用2026映射回填。")
    A("- 340赛前发布版本、100项原SHA及其文件快照冻结在[`archive/2026340-v1-all7/`](archive/2026340-v1-all7/README.md)。冻结页当时称“340结果未查询或使用”，只描述该历史时点；340用户数据后来用于本复盘，未回写冻结快照。")
    A("- 341初版展示狗、馬、羊、蛇、龍与340独肖全部重合；初版126项SHA及快照已冻结在[`archive/2026341-v1-all7/`](archive/2026341-v1-all7/README.md)，本次重析不覆盖旧版。")
    A("- 341方案已按用户明确授权定稿；公开页面上线是否完成，以Git提交、Pages部署及线上SHA核验为准。统计是描述性分析，不保证命中、收益或任何预测优势。")
    A("")
    return "\n".join(lines).rstrip() + "\n"


def build():
    rows = read_rows()
    decisions = load_decisions()
    assert decisions["2026340"] == {"U":[0,1,2,3,5,8],"top":0,"A":1,"B":2,"C":8,"D":3,"top_overlap_mode":"coverage"}
    assert decisions["2026339"]["top"] == 9
    local_rows = [r for r in rows if r["source"] == "local_csv_mixed_source_unverified"]
    short_window = build_short_window_volatility(rows, local_rows)

    rolling = {}
    for window in (10,20,45,100,250):
        selected=rows[-window:]
        ball_counts=Counter(z for r in selected for z in r["zodiacs"])
        period_counts=Counter(z for r in selected for z in set(r["zodiacs"]))
        rolling[str(window)]={z:{"balls":ball_counts[z],"periods":period_counts[z]} for z in Z}
    ball_counts=Counter(z for r in rows for z in r["zodiacs"])
    period_counts=Counter(z for r in rows for z in set(r["zodiacs"]))
    rolling["all"]={z:{"balls":ball_counts[z],"periods":period_counts[z]} for z in Z}

    profile=[]
    for z in Z:
        record={"zodiac":z,"code_count_2026_map":GROUP_SIZE[z]}
        for window in (10,20,45,100,250):
            record[f"w{window}_balls"]=rolling[str(window)][z]["balls"]
            record[f"w{window}_periods"]=rolling[str(window)][z]["periods"]
        record["all_balls"]=rolling["all"][z]["balls"]
        record["all_periods"]=rolling["all"][z]["periods"]
        profile.append(record)

    intersections_hist, intersections=mod.transition_hist(rows)
    position_rows=[mod.row_position_audit(r) for r in rows]
    repeated_rows=[a for r in rows for a in mod.repeated_identity_audit_rows(r)]
    ring_stats={str(w):mod.summarize_window(rows[-w:]) for w in (45,250,len(rows))}
    structure_recent=Counter(len(set(r["zodiacs"])) for r in rows[-250:])
    repeat_draws=sum(len(set(r["zodiacs"]))<7 for r in rows[-250:])

    backtest=mod.plan_backtest(rows,decisions)
    assert len(backtest)==29 and backtest[-1]["target_period"]==2026340
    saved={
        "target_periods":[r["target_period"] for r in backtest],
        "record_count":len(backtest),
        "top_hits":sum(r["top_hit"]=="true" for r in backtest),
        "pair_at_least_one_hits":sum(int(r["pair_hit_count"])>0 for r in backtest),
        "pair_full_hits":sum(int(r["pair_hit_count"])==int(r["pair_size"]) for r in backtest),
        "triple_at_least_one_hits":sum(int(r["triple_hit_count"])>0 for r in backtest),
        "triple_full_hits":sum(int(r["triple_hit_count"])==int(r["triple_size"]) for r in backtest),
        "universe_hit_slots":sum(int(r["universe_hit_count"]) for r in backtest),
        "universe_total_slots":sum(int(r["universe_size"]) for r in backtest),
        "universe_full_hits":sum(int(r["universe_hit_count"])==int(r["universe_size"]) for r in backtest),
        "not_a_preregistered_contiguous_blind_test":True,
    }

    # Preserve the 340 release plan, keyed by the 339 data tail; settle only against user-supplied 340.
    plan340=decisions["2026339"]
    pair340,triple340=mod.get_decision_groups(plan340)
    universe340=[zname(v) for v in plan340["U"]]
    top340=zname(plan340["top"])
    actual340=set(rows[-1]["unique"])
    display340=ordered_unique([top340,*pair340,*triple340])
    reserve340=[z for z in universe340 if z not in display340]
    result340=next(r for r in backtest if r["target_period"]==2026340)
    prev_inter=sorted(set(rows[-2]["unique"]) & actual340,key=Z.index)
    repeat340=[a for a in mod.repeated_identity_audit_rows(rows[-1])]
    repeated_neighbors={}
    for item in repeat340:
        z=item["repeated_zodiac"]
        nbrs=[Z[(Z.index(z)-1)%12],Z[(Z.index(z)+1)%12]]
        repeated_neighbors[z]={"ring_neighbors":nbrs,"present_in_draw":[n for n in nbrs if n in actual340]}
    pos340=mod.row_position_audit(rows[-1])
    settlement={
        "schema_version":"2026341-review-settlement-340-v1",
        "target_period_reviewed":2026340,
        "result_source":"user_provided_unverified",
        "date":None,
        "official_source_date_zodiac_mapping_and_predraw_status_independently_verified":False,
        "balls_in_recorded_order":rows[-1]["balls"],
        "zodiacs_in_recorded_order":rows[-1]["zodiacs"],
        "ball_count":7,
        "distinct_zodiac_count":len(rows[-1]["unique"]),
        "ball_counts_by_zodiac":{z:rows[-1]["zodiacs"].count(z) for z in Z},
        "prior_published_plan":{"universe_zodiacs":universe340,"top_zodiac":top340,
            "pair_zodiacs":pair340,"triple_zodiacs":triple340,
            "undisplayed_reserve_zodiacs":reserve340,"displayed_zodiacs":display340,
            "result_340_used_for_340_pre-draw_plan":False,"predraw_status_authenticated":False},
        "actual_unique_zodiacs":rows[-1]["unique"],
        "prior_339_to_340_identity_intersection":prev_inter,
        "forecast_settlement":{"top_hit":result340["top_hit"]=="true",
            "pair_hit":result340["pair_hit_zodiacs"].split(),"pair_missed":result340["pair_missed_zodiacs"].split(),
            "triple_hit":result340["triple_hit_zodiacs"].split(),"triple_missed":result340["triple_missed_zodiacs"].split(),
            "universe_hit":result340["universe_hit_zodiacs"].split(),"universe_missed":result340["universe_missed_zodiacs"].split(),
            "display_hit":[z for z in display340 if z in actual340],
            "display_missed":[z for z in display340 if z not in actual340],
            "reserve_hit":[z for z in reserve340 if z in actual340]},
        "structure":{"ring_order":Z,"all7_unique_zodiacs":rows[-1]["unique"],
            "ring_adjacent_edges":mod.ring_edge_count(mod.ring_mask(rows[-1]["zodiacs"])),
            "ring_longest_run":mod.ring_longest_run(mod.ring_mask(rows[-1]["zodiacs"])),
            "ring_consecutive_triples":mod.ring_triples(mod.ring_mask(rows[-1]["zodiacs"])),
            "main6_positions_1_to_6":rows[-1]["zodiacs"][:6],
            "main6_adjacent_same_zodiac_edges":int(pos340["main6_adjacent_same_zodiac_edges"]),
            "main6_adjacent_ring_neighbor_edges":int(pos340["main6_adjacent_ring_neighbor_edges"]),
            "position7_independent_zodiac":rows[-1]["zodiacs"][6],
            "position7_matches_main6_positions":[i+1 for i,z in enumerate(rows[-1]["zodiacs"][:6]) if z==rows[-1]["zodiacs"][6]],
            "repeated_zodiac_identities":[z for z in Z if rows[-1]["zodiacs"].count(z)>1],
            "repeated_zodiac_ring_neighbors":repeated_neighbors},
        "result_340_was_not_used_for_340_predraw_plan":True,
        "result_340_user_provided_and_used_only_afterward_for_341_review":True,
    }

    codes={z:[n for n in range(1,50) if MAP[n]==z] for z in Z}
    universe=["鼠","牛","虎","兔","蛇","猴"]
    top_zodiac="鼠"
    pair_zodiacs=["牛","虎"]
    triple_zodiacs=["牛","猴","兔"]
    shared_identity="牛"
    display_zodiacs=ordered_unique([top_zodiac,*pair_zodiacs,*triple_zodiacs])
    reserve_zodiacs=[z for z in universe if z not in display_zodiacs]
    previous_v1_displayed=["狗","馬","羊","蛇","龍"]
    previous_v1_overlap=[z for z in previous_v1_displayed if z in actual340]
    display_overlap=[z for z in display_zodiacs if z in actual340]
    assert previous_v1_overlap==previous_v1_displayed and display_overlap==["牛"]
    pool_codes={n for z in universe for n in codes[z]}
    display_codes=sorted({n for z in display_zodiacs for n in codes[z]})
    combined_windows=short_window["scopes"]["combined_through_2026340"]["windows"]
    local_windows=short_window["scopes"]["local_only_through_2026336"]["windows"]
    tail_source=short_window["last_four_user_provided_draws_2026337_to_2026340"]
    candidate_rationale=[
        "先比较最近5/10/20/45期与紧邻的同长度前窗；另以本地序列截止2026336做敏感性复核。337–340由用户提供且未独立核验，不把合并窗口的短尖峰单独当成预测信号。",
        f"Top鼠作为人工结构位：合并近20/45期差值{combined_windows['20']['zodiacs']['鼠']['delta_balls']:+d}/{combined_windows['45']['zodiacs']['鼠']['delta_balls']:+d}球，近5/10期却各{combined_windows['5']['zodiacs']['鼠']['delta_balls']:+d}球；呈中期偏强、极短窗回落的混合走势，不代表概率最高。",
        f"二肖牛＋虎、三肖牛＋猴＋兔：牛近10/20期差值{combined_windows['10']['zodiacs']['牛']['delta_balls']:+d}/{combined_windows['20']['zodiacs']['牛']['delta_balls']:+d}，虎与猴近20期均{combined_windows['20']['zodiacs']['虎']['delta_balls']:+d}、近10期分别{combined_windows['10']['zodiacs']['虎']['delta_balls']:+d}/{combined_windows['10']['zodiacs']['猴']['delta_balls']:+d}，兔近10/20期为{combined_windows['10']['zodiacs']['兔']['delta_balls']:+d}/{combined_windows['20']['zodiacs']['兔']['delta_balls']:+d}。这些方向不一致，属波动组合而非单向热度排序。",
        f"蛇近5/10合并窗上涨{combined_windows['5']['zodiacs']['蛇']['delta_balls']:+d}/{combined_windows['10']['zodiacs']['蛇']['delta_balls']:+d}球，但337–340四条未核验用户记录本身贡献{tail_source['ball_counts']['蛇']}球/{tail_source['appearance_period_counts']['蛇']}期；且蛇在340结果出现，故只留作未展示替补以降低尾部来源敏感性。",
        f"上一版可见生肖对340为{len(previous_v1_overlap)}/5重合；本版为{len(display_overlap)}/5（{'、'.join(display_overlap)}）。这是针对版本重复问题的审视，不是避开已开奖生肖可提高命中率的证据。",
    ]
    proposal={
        "status":"user_authorized_nonofficial_candidate_for_341",
        "universe_zodiacs":universe,
        "top_zodiac":top_zodiac,
        "A_zodiac":"牛","B_zodiac":"虎","C_zodiac":"猴","D_zodiac":"兔",
        "pair_zodiacs":pair_zodiacs,"triple_zodiacs":triple_zodiacs,
        "shared_pair_triple_identity":shared_identity,
        "unique_display_zodiacs":display_zodiacs,
        "undisplayed_reserve_zodiacs":reserve_zodiacs,
        "current_2026_map_code_count_universe":len(pool_codes),
        "current_2026_map_code_count_display":len(display_codes),
        "number_codes_2026_map":{z:codes[z] for z in universe},
        "display_codes_sorted":display_codes,
        "previous_v1_displayed_zodiacs":previous_v1_displayed,
        "previous_v1_display_overlap_with_340_result":previous_v1_overlap,
        "previous_v1_display_overlap_count_with_340_result":len(previous_v1_overlap),
        "display_overlap_with_340_result":display_overlap,
        "display_overlap_count_with_340_result":len(display_overlap),
        "result_2026341_queried_or_used":False,
        "selection_is_not_accuracy_evidence":True,
        "shared_identity_risk":"Ox (牛) is present in both combination groups; absence of 牛 makes both groups incomplete.",
    }
    model=candidate_model(proposal)
    current_candidate={
        **proposal,
        "candidate_ring_edge_count":mod.ring_edge_count(mod.ring_mask(proposal["universe_zodiacs"])),
        "candidate_ring_longest_run":mod.ring_longest_run(mod.ring_mask(proposal["universe_zodiacs"])),
        "candidate_ring_consecutive_triples":mod.ring_triples(mod.ring_mask(proposal["universe_zodiacs"])),
        "uniform_49_choose_7_reference":model,
    }

    recent_pairs=rows[-251:]
    recent_hist,_=mod.transition_hist(recent_pairs)
    local_hist,_=mod.transition_hist(local_rows)
    unique_ways=mod.unique_distribution_ways()
    summary={
        "schema_version":"2026341-all7-review-v2",
        "target_period":2026341,"analysis_cutoff_period":2026340,
        "seven_ball_equal_weight":True,
        "position_7_independent_for_sequence_analysis":True,
        "position_7_is_still_included_in_all_ball_frequencies_and_identity_sets":True,
        "result_2026341_queried_or_used":False,
        "source_disclosure":{"local_history_rows":1067,"local_history_periods":[2024001,2026336],
            "user_provided_rows":[2026337,2026338,2026339,2026340],"combined_rows":len(rows),
            "official_source_date_mapping_and_predraw_status_independently_verified":False,
            "historical_zodiacs_before_2026048":"Preserved per-row from mixed-source input; not remapped using the 2026 map."},
        "rolling_ball_frequency":rolling,
        "short_window_volatility":short_window,
        "recent250_draw_structure":{"periods":[rows[-250]["period"],rows[-1]["period"]],
            "distinct_zodiac_count_observed":{str(k):structure_recent[k] for k in range(1,8)},
            "draws_with_any_repeated_zodiac":repeat_draws,
            "draws_with_any_repeated_zodiac_rate":repeat_draws/250,
            "distinct_zodiac_count_uniform_49_choose_7_probability":{str(k):unique_ways[k]/N_WAYS for k in range(1,8)},
            "any_repeated_zodiac_uniform_49_choose_7_probability":1-unique_ways[7]/N_WAYS},
        "adjacent_period_identity_intersections":{"identity_deduplicated_within_each_draw":True,
            "recent250_pairs":{"period_range":[recent_pairs[0]["period"],rows[-1]["period"]],"count":250,
                "histogram_0_to_7":{str(k):recent_hist.get(k,0) for k in range(8)}},
            "local_mixed_source_pairs_through_2026336":{"period_range":[local_rows[0]["period"],local_rows[-1]["period"]],
                "count":len(local_rows)-1,"histogram_0_to_7":{str(k):local_hist.get(k,0) for k in range(8)}},
            "combined_pairs_through_2026340":{"count":len(rows)-1,"histogram_0_to_7":{str(k):intersections_hist.get(k,0) for k in range(8)}},
            "339_to_340_intersection":prev_inter},
        "window_structure_and_position_audit":ring_stats,
        "340_settlement":settlement,
        "saved_plan_review":saved,
        "current_candidate":current_candidate,
        "uniform_model_reference_not_real_world_odds":True,
    }
    design={
        "schema_version":"2026341-all7-manual-review-v2",
        "target":2026341,"analysis_cutoff":2026340,
        "analysis_basis":"All seven balls contribute equally to ball frequency and zodiac identity sets. Short-term volatility compares the latest non-overlapping 5/10/20/45-draw windows with the immediately preceding same-length windows, plus a sensitivity run excluding user-provided 2026337–2026340. Positions 1–6 form the ordered line for sequence-neighbor checks; position 7 is independent for sequence adjacency. Zodiac-ring adjacency is separate.",
        "source_2026340":"User-provided, date/source/mapping/predraw status not independently verified.",
        "result_2026341_queried_or_used":False,
        "official_source_date_zodiac_mapping_and_predraw_status_independently_verified":False,
        "publication_authorized":True,
        "authorization_quote":"你复盘确定好就上线，不用问我。",
        "proposal":proposal,
        "candidate_rationale":candidate_rationale,
        "previous_version_comparison":{"v1_displayed_zodiacs":previous_v1_displayed,
            "v1_overlap_with_340_result":previous_v1_overlap,
            "v2_displayed_zodiacs":display_zodiacs,"v2_overlap_with_340_result":display_overlap,
            "interpretation":"Version review only; reducing overlap with the preceding result is not evidence of improved predictive accuracy."},
        "selection_is_not_accuracy_evidence":True,
        "model_reference":model,
    }
    metadata={
        "status":"USER_AUTHORIZED_NONOFFICIAL_341_ALL7_RELEASE",
        "target":2026341,"analysis_cutoff":2026340,
        "publication_authorized":True,
        "authorization_quote":"你复盘确定好就上线，不用问我。",
        "identity_counting":"Count every ball for ball-frequency. Deduplicate zodiac identities within a draw for distinct-zodiac and cross-period intersection counts.",
        "position_7_rule":"Position 7 is included in all seven-ball statistics and identity audits, but not appended as the right sequence neighbor of position 6.",
        "local_history_rows":1067,"local_history_period_range":[2024001,2026336],
        "combined_rows":len(rows),"user_provided_rows":[2026337,2026338,2026339,2026340],
        "user_340_record":{"balls":rows[-1]["balls"],"zodiacs":rows[-1]["zodiacs"],"date":None,
            "source":"user-provided; source, date, mapping and predraw status not independently verified"},
        "official_source_date_mapping_and_predraw_status_independently_verified":False,
        "historical_zodiacs_before_2026048":"Preserved per-row from mixed-source input; not remapped with the 2026 map.",
        "result_340_used_for_340_predraw_plan":False,
        "result_340_user_provided_and_used_only_afterward_for_341_review":True,
        "result_2026341_queried_or_used":False,
        "formal_predraw_preregistration":False,"predraw_status_authenticated":False,
        "frozen_340_release":"archive/2026340-v1-all7/",
        "original_340_sha_entries":100,
        "candidate_preserves_pair_triple_shared_identity":"牛",
        "short_window_volatility_scopes":["combined_through_2026340","local_only_through_2026336"],
        "previous_version_reanalysis_due_to_display_overlap_with_340":True,
    }

    report=build_report(rows,rolling,ring_stats,summary,settlement,backtest,design,model)
    volatility_rows, block_rows = short_window_csv_rows(short_window)
    output_data={
        "2026341-all7-zodiac-profile.csv":csv_bytes(profile,list(profile[0])),
        "2026341-short-window-volatility.csv":csv_bytes(volatility_rows,list(volatility_rows[0])),
        "2026341-short-window-5draw-blocks.csv":csv_bytes(block_rows,list(block_rows[0])),
        "2026341-all7-intersections.csv":csv_bytes(intersections,list(intersections[0])),
        "2026341-position-neighbor-audit.csv":csv_bytes(position_rows,list(position_rows[0])),
        "2026341-repeat-identity-neighbor-audit.csv":csv_bytes(repeated_rows,list(repeated_rows[0])),
        "2026341-saved-plan-review.csv":csv_bytes(backtest,list(backtest[0])),
        "2026341-all7-draw-structure-summary.json":json_bytes(summary),
        "2026341-design.json":json_bytes(design),
        "2026341-manual-audit-metadata.json":json_bytes(metadata),
        "2026341-340-settlement.json":json_bytes(settlement),
        "2026341-analysis.md":report.encode("utf-8"),
    }
    return output_data, summary


def main():
    outputs, summary = build()
    if "--check" in sys.argv:
        mismatches=[]
        for name,content in outputs.items():
            path=HERE/name
            if not path.is_file() or path.read_bytes()!=content:
                mismatches.append(name)
        if mismatches:
            raise SystemExit("generated output mismatch: "+", ".join(mismatches))
        print(json.dumps({"status":"PASS_REPRODUCIBLE_341_OUTPUTS","outputs":len(outputs),
                          "rows":summary["source_disclosure"]["combined_rows"],
                          "saved_plan_count":summary["saved_plan_review"]["record_count"]},ensure_ascii=False))
        return
    for name,content in outputs.items():
        (HERE/name).write_bytes(content)
    print(json.dumps({"status":"WROTE_341_REVIEW_OUTPUTS","outputs":len(outputs),
                      "rows":summary["source_disclosure"]["combined_rows"],
                      "saved_plan_count":summary["saved_plan_review"]["record_count"]},ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
