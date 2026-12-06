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
    all_key = str(len(rows))
    A("# 341期全七球复盘与人工展示方案")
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
    A("## 二、已保存方案逐期命中与漏项")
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
    A("## 三、12生肖逐球频数与出镜期")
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
    A("## 四、生肖环2连/3连及重肖左右环邻")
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
    A("## 五、位置数组邻接：第七位独立处理")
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
    A("## 六、341人工方案（按授权定稿）")
    A("")
    p=candidate["proposal"]
    A(f"- **六肖池：**{'、'.join(p['universe_zodiacs'])}；**top：**{p['top_zodiac']}；**二肖：**{'＋'.join(p['pair_zodiacs'])}；**三肖：**{'＋'.join(p['triple_zodiacs'])}；二、三肖只共享{p['shared_pair_triple_identity']}；**未展示替补：**{'、'.join(p['undisplayed_reserve_zodiacs'])}。实际展示5肖、21码。")
    A("")
    A("按当前2026号码—生肖映射列码（该映射与来源未独立认证）：")
    codes=p["number_codes_2026_map"]
    A(f"- top狗：{'、'.join(f'{n:02d}' for n in codes['狗'])}。")
    A(f"- 二肖馬＋羊：馬{'、'.join(f'{n:02d}' for n in codes['馬'])}；羊{'、'.join(f'{n:02d}' for n in codes['羊'])}。")
    A(f"- 三肖馬＋蛇＋龍：馬{'、'.join(f'{n:02d}' for n in codes['馬'])}；蛇{'、'.join(f'{n:02d}' for n in codes['蛇'])}；龍{'、'.join(f'{n:02d}' for n in codes['龍'])}。")
    A(f"- 雞為六肖池未展示替補：{'、'.join(f'{n:02d}' for n in codes['鷄'])}。可见21码：`{' '.join(f'{n:02d}' for n in p['display_codes_sorted'])}`。")
    A("")
    A("### 取舍、反方与共享风险")
    A("")
    A("- 结构取舍：二肖馬–羊为环邻二连；三肖龍–蛇–馬沿生肖环连续。top狗与两组合分列；鸡转为未展示替补，回应340中“未展示替补狗出现”的复盘问题，但这不是反向补偿或命中保证。")
    A(f"- 频数背景（全部7球逐球计数，窗口包含340）：狗近20/45/100球数{rolling['20']['狗']['balls']}/{rolling['45']['狗']['balls']}/{rolling['100']['狗']['balls']}；馬{rolling['20']['馬']['balls']}/{rolling['45']['馬']['balls']}/{rolling['100']['馬']['balls']}；蛇{rolling['20']['蛇']['balls']}/{rolling['45']['蛇']['balls']}/{rolling['100']['蛇']['balls']}；龍{rolling['20']['龍']['balls']}/{rolling['45']['龍']['balls']}/{rolling['100']['龍']['balls']}。雞近100/250球数{rolling['100']['鷄']['balls']}/{rolling['250']['鷄']['balls']}；猴仍留在完整12肖审计但本方案不选。")
    A("- 反方：龍近100/250球数可能低于其4码映射在均匀参照下的期望；其入选主要基于人工结构取舍与340中的重复龍，并非频率优势。羊、猴也不因短窗偏低而被判定不可能。")
    A("- 共享风险：馬同时进入二、三肖，若馬缺席两组合都会不完整。用户要求二、三肖至少共享一个身份，本方案满足但保留该共失风险；top狗独立不能消除此风险。")
    A("")
    A("### 49码均匀不放回模型参照（仅数学对照）")
    A("")
    A(f"从49码等可能、不放回抽7码，样本空间C(49,7)={model['sample_space_size']:,}。对上述号码组精确枚举：")
    A("")
    A("|事件|组合参照|")
    A("|---|---:|")
    probs=model["complete_column_probabilities"]
    A(f"|top狗完整|{pct3(probs['top'])}|")
    A(f"|二肖馬＋羊完整|{pct3(probs['pair'])}|")
    A(f"|三肖馬＋蛇＋龍完整|{pct3(probs['triple'])}|")
    for k in range(4): A(f"|恰有{k}栏完整|{pct3(probs['exactly_0_1_2_3_complete_columns'][str(k)])}|")
    A("")
    A("这只是49码均匀组合的理论参照，不是澳门实际开奖概率、预测能力或收益保证；候选不是统一预注册盲测。")
    A("")
    A("## 七、来源、口径与发布边界")
    A("")
    A("- 底表共1071期：本地混合来源未核验1067期，用户提供未核验337–340共4期。来源、日期和映射不因保存于CSV而获认证。历史早期生肖标签保留，不用2026映射回填。")
    A("- 340赛前发布版本、100项原SHA及其文件快照冻结在[`archive/2026340-v1-all7/`](archive/2026340-v1-all7/README.md)。冻结页当时称“340结果未查询或使用”，只描述该历史时点；340用户数据后来用于本复盘，未回写冻结快照。")
    A("- 341方案已按用户明确授权定稿；公开页面上线是否完成，以Git提交、Pages部署及线上SHA核验为准。统计是描述性分析，不保证命中、收益或任何预测优势。")
    A("")
    return "\n".join(lines).rstrip() + "\n"


def build():
    rows = read_rows()
    decisions = load_decisions()
    assert decisions["2026340"] == {"U":[4,5,6,7,9,10],"top":10,"A":6,"B":7,"C":5,"D":4,"top_overlap_mode":"coverage"}
    assert decisions["2026339"]["top"] == 9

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
    proposal={
        "status":"user_authorized_nonofficial_candidate_for_341",
        "universe_zodiacs":["龍","蛇","馬","羊","鷄","狗"],
        "top_zodiac":"狗",
        "A_zodiac":"馬","B_zodiac":"羊","C_zodiac":"蛇","D_zodiac":"龍",
        "pair_zodiacs":["馬","羊"],"triple_zodiacs":["馬","蛇","龍"],
        "shared_pair_triple_identity":"馬",
        "unique_display_zodiacs":["狗","馬","羊","蛇","龍"],
        "undisplayed_reserve_zodiacs":["鷄"],
        "current_2026_map_code_count_universe":25,
        "current_2026_map_code_count_display":21,
        "number_codes_2026_map":{z:codes[z] for z in ["狗","馬","羊","蛇","龍","鷄"]},
        "display_codes_sorted":sorted({n for z in ["狗","馬","羊","蛇","龍"] for n in codes[z]}),
        "result_2026341_queried_or_used":False,
        "selection_is_not_accuracy_evidence":True,
        "shared_identity_risk":"Horse (馬) is present in both combination groups; absence of 馬 makes both groups incomplete.",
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
    local_rows=rows[:1067]
    local_hist,_=mod.transition_hist(local_rows)
    unique_ways=mod.unique_distribution_ways()
    summary={
        "schema_version":"2026341-all7-review-v1",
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
        "schema_version":"2026341-all7-manual-review-v1",
        "target":2026341,"analysis_cutoff":2026340,
        "analysis_basis":"All seven balls contribute equally to ball frequency and zodiac identity sets. Positions 1–6 form the ordered line for sequence-neighbor checks; position 7 is independent for sequence adjacency. Zodiac-ring adjacency is separate.",
        "source_2026340":"User-provided, date/source/mapping/predraw status not independently verified.",
        "result_2026341_queried_or_used":False,
        "official_source_date_zodiac_mapping_and_predraw_status_independently_verified":False,
        "publication_authorized":True,
        "authorization_quote":"你复盘确定好就上线，不用问我。",
        "proposal":proposal,
        "candidate_rationale":[
            "二肖馬–羊为生肖环邻对；三肖龍–蛇–馬沿生肖环连续。",
            "Top狗单列；二、三肖按用户要求共享馬，明确承认共享位缺席会同时影响两栏。",
            "以近窗频数作描述背景，不把单期或历史频数当作预测优势；雞为未展示替补。",
        ],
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
        "candidate_preserves_pair_triple_shared_identity":"馬",
    }

    report=build_report(rows,rolling,ring_stats,summary,settlement,backtest,design,model)
    output_data={
        "2026341-all7-zodiac-profile.csv":csv_bytes(profile,list(profile[0])),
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
