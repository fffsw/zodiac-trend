#!/usr/bin/env python3
"""Rebuild 2026345 source ledger, manual chart extension and audit artifacts.

Inputs are the frozen 2026341 source table in this repository and the separately
archived user-provided 2026337-2026344 audit CSV. The latter is not official
source authentication. Screenshot dates are retained only in that audit file;
new chart dates remain blank because the claimed dates conflict with the current
system date and have not been independently verified.
"""
from __future__ import annotations
import csv, json, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / "observations"
BASE = OBS / "2026341-all7-draws.csv"
AUDIT = OBS / "2026345-user-input-audit.csv"
OUT = OBS / "2026345-all7-draws.csv"
Z = ["鼠", "牛", "虎", "兔", "龍", "蛇", "馬", "羊", "猴", "鷄", "狗", "豬"]
WINDOWS = (5, 10, 20, 35, 45, 100, 250)
FIELDS = ["period", "date", "source", *(f"ball_{i}" for i in range(1,8)),
          *(f"zodiac_{i}" for i in range(1,8)), "distinct_zodiacs", "repeat_extra_balls"]


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load_current_2026_map(html: str):
    m = re.search(r"const DATA=(\{.*?\}), ZN=DATA\.order", html, re.S)
    if not m:
        raise SystemExit("cannot parse embedded chart DATA")
    data = json.loads(m.group(1))
    return {int(n): data["order"][int(z)] for n, z in data["n2z"].items()}, data


def load_records():
    base = read_csv(BASE)
    assert len(base) == 1071 and base[-1]["period"] == "2026340"
    by_period = {int(r["period"]): dict(r) for r in base}
    assert len(by_period) == len(base)
    html = (ROOT / "zodiac_trend.html").read_text(encoding="utf-8")
    number_to_zodiac, _ = load_current_2026_map(html)
    audit_rows = read_csv(AUDIT)
    assert [int(r["period"]) for r in audit_rows] == list(range(2026337, 2026345))
    for r in audit_rows:
        p = int(r["period"])
        balls = [int(r[f"ball_{i}"]) for i in range(1,7)] + [int(r["ball_7_special"])]
        zods = [r[f"zodiac_{i}"] for i in range(1,7)] + [r["zodiac_7_special"]]
        assert len(set(zods)) == int(r["distinct_zodiac_count"])
        assert all(1 <= n <= 49 for n in balls)
        if p >= 2026048:
            assert [number_to_zodiac[n] for n in balls] == zods, f"mapping mismatch {p}"
        if p <= 2026340:
            old = by_period[p]
            assert [int(old[f"ball_{i}"]) for i in range(1,8)] == balls, f"history mismatch {p}"
            assert [old[f"zodiac_{i}"] for i in range(1,8)] == zods, f"history zodiac mismatch {p}"
            continue
        assert p not in by_period
        row = {"period": str(p), "date": "", "source": "user_provided_screenshot_unverified"}
        row.update({f"ball_{i}": str(n) for i, n in enumerate(balls,1)})
        row.update({f"zodiac_{i}": z for i, z in enumerate(zods,1)})
        row["distinct_zodiacs"] = str(len(set(zods)))
        row["repeat_extra_balls"] = str(len(zods)-len(set(zods)))
        by_period[p] = row
    rows = [by_period[p] for p in sorted(by_period)]
    assert len(rows) == 1075 and rows[0]["period"] == "2024001" and rows[-1]["period"] == "2026344"
    assert sum(r["source"] == "local_csv_mixed_source_unverified" for r in rows) == 1067
    assert sum(r["source"] == "user_provided_unverified" for r in rows) == 4
    assert sum(r["source"] == "user_provided_screenshot_unverified" for r in rows) == 4
    return rows, number_to_zodiac, audit_rows


def zodiac_counts(rows):
    balls = Counter()
    appearances = Counter()
    for r in rows:
        zods = [r[f"zodiac_{i}"] for i in range(1,8)]
        balls.update(zods)
        appearances.update(set(zods))
    return balls, appearances


def build_ledger(rows):
    out = []
    for n in WINDOWS:
        current, previous = rows[-n:], rows[-2*n:-n]
        cb, ca = zodiac_counts(current)
        pb, pa = zodiac_counts(previous)
        source_counts = Counter(r["source"] for r in current)
        prev_source_counts = Counter(r["source"] for r in previous)
        for z in Z:
            out.append({
                "window_draws": n,
                "current_start": current[0]["period"], "current_end": current[-1]["period"],
                "previous_start": previous[0]["period"], "previous_end": previous[-1]["period"],
                "zodiac": z,
                "current_ball_count": cb[z], "current_appearance_periods": ca[z],
                "previous_ball_count": pb[z], "previous_appearance_periods": pa[z],
                "delta_ball_count": cb[z]-pb[z],
                "delta_appearance_periods": ca[z]-pa[z],
                "current_user_or_screenshot_rows": sum(v for k,v in source_counts.items() if k != "local_csv_mixed_source_unverified"),
                "previous_user_or_screenshot_rows": sum(v for k,v in prev_source_counts.items() if k != "local_csv_mixed_source_unverified"),
            })
    write_csv(OBS / "2026345-zodiac-ledger.csv", list(out[0]), out)
    return out


def build_settlements(rows):
    by = {int(r["period"]): {r[f"zodiac_{i}"] for i in range(1,8)} for r in rows}
    v1 = {"version":"341-v1-initial", "pool":["狗","馬","羊","蛇","龍","鷄"], "top":["狗"],
          "pair":["馬","羊"], "triple":["馬","蛇","龍"], "display":["狗","馬","羊","蛇","龍"], "reserve":["鷄"]}
    v2 = {"version":"341-v2-last-predraw", "pool":["鼠","牛","虎","兔","蛇","猴"], "top":["鼠"],
          "pair":["牛","虎"], "triple":["牛","猴","兔"], "display":["鼠","牛","虎","猴","兔"], "reserve":["蛇"]}
    plans = []
    for plan in (v1,v2):
        actual = by[2026341]
        for field in ("top","pair","triple","pool","display","reserve"):
            choice=plan[field]
            hit=[z for z in choice if z in actual]
            miss=[z for z in choice if z not in actual]
            plans.append({"target_period":2026341,"version":plan["version"],"slot":field,
                          "chosen_zodiacs":"、".join(choice),"actual_unique_zodiacs":"、".join(z for z in Z if z in actual),
                          "hit_zodiacs":"、".join(hit),"missed_zodiacs":"、".join(miss),
                          "hits":len(hit),"slots":len(choice),"settled":True,
                          "source":"user_provided_screenshot_unverified"})
    for p in (2026342,2026343,2026344):
        plans.append({"target_period":p,"version":"no_saved_predraw_plan_found","slot":"all",
                      "chosen_zodiacs":"","actual_unique_zodiacs":"、".join(z for z in Z if z in by[p]),
                      "hit_zodiacs":"","missed_zodiacs":"","hits":"","slots":"","settled":False,
                      "source":"user_provided_screenshot_unverified"})
    write_csv(OBS / "2026345-plan-settlement.csv", list(plans[0]), plans)

    stress=[]
    for p in (2026341,2026342,2026343,2026344):
        actual=by[p]
        stress.append({"period":p,"source":"user_provided_unverified",
                       "v2_pool_hits":"、".join(z for z in v2["pool"] if z in actual),
                       "v2_pool_hit_count":sum(z in actual for z in v2["pool"]),"v2_pool_size":6,
                       "v2_display_hits":"、".join(z for z in v2["display"] if z in actual),
                       "v2_display_hit_count":sum(z in actual for z in v2["display"]),"v2_display_size":5,
                       "is_predraw_settlement":p==2026341})
    write_csv(OBS / "2026345-v2-fixed-list-stress.csv", list(stress[0]), stress)
    summary={
        "target_341_result_unique_zodiacs":[z for z in Z if z in by[2026341]],
        "v1":v1,"v2":v2,
        "settlement":{xv:{x["slot"]:{"hits":x["hits"],"slots":x["slots"],"hit_zodiacs":x["hit_zodiacs"],"missed_zodiacs":x["missed_zodiacs"]}
                    for x in plans if x["version"]==xv}
                    for xv in (v1["version"],v2["version"])},
        "predraw_plan_status_by_period":{"2026341":"v2 is last saved before draw; v1 retained as version audit",
                                         "2026342":"no saved predraw plan found",
                                         "2026343":"no saved predraw plan found",
                                         "2026344":"no saved predraw plan found"},
        "v2_fixed_list_stress_not_predraw_results":stress,
        "saved_plans_2026309_to_2026340":{"reference":"2026341-saved-plan-review.csv","count":29,
            "top_hits":"18/29","pair_at_least_one":"25/29","pair_full":"9/29",
            "triple_at_least_one":"29/29","triple_full":"1/29","pool_hits":"93/172","mean_pool_hits":"3.21/6",
            "caveat":"Mixed sources; not a uniform prospective blind test."}
    }
    (OBS / "2026345-plan-settlement.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def build_design():
    map_codes={
        "鼠":[7,19,31,43],"牛":[6,18,30,42],"龍":[3,15,27,39],
        "馬":[1,13,25,37,49],"鷄":[10,22,34,46],"狗":[9,21,33,45],
    }
    display=["狗","鼠","牛","鷄","龍"]
    codes=sorted(n for z in display for n in map_codes[z])
    design={
        "schema_version":"2026345-user-authorized-manual-review-v1",
        "target_period":2026345,"analysis_cutoff_period":2026344,
        "publication_authorized":True,
        "authorization_quote":"选择好就上线，确保是按照以前历史的进行，查看skill流程",
        "status":"user_authorized_nonofficial_scenario_candidate; screenshot dates conflict with current system date",
        "source_cutoff":"User screenshot records for 2026341–2026344; not independently verified.",
        "date_warning":"Screenshot dates show 2026-12-07 through 2026-12-10, later than current system date 2026-10-13. The dates are not placed in chart rows and the result source is not authenticated.",
        "seven_ball_method":"All seven balls equally counted. Ball frequency counts repeat identities per ball; draw appearance counts deduplicate within a period. The seventh ball is included in seven-ball counts and not treated as the right neighbor of position 6.",
        "proposal":{
            "universe_zodiacs":["鼠","牛","龍","馬","鷄","狗"],"top_zodiac":"狗",
            "A_zodiac":"牛","B_zodiac":"鼠","C_zodiac":"鷄","D_zodiac":"龍",
            "pair_zodiacs":["牛","鼠"],"triple_zodiacs":["牛","鷄","龍"],
            "shared_pair_triple_identity":"牛","display_zodiacs_in_chart_order":["狗","牛","鼠","鷄","龍"],
            "display_zodiacs_in_report_order":display,"undisplayed_reserve_zodiacs":["馬"],
            "current_2026_map_code_count_universe":25,"current_2026_map_code_count_display":20,
            "number_codes_2026_map":map_codes,"display_codes_sorted":codes,
            "site_engine_format":"legacy v5.0 shared-A slots: top, A/B pair, A/C/D triple; one Universe identity is not displayed and is the reserve.",
            "shared_identity_risk":"牛 is shared by pair and triple; absence makes both combinations incomplete."
        },
        "analysis_method":{"current_vs_previous_nonoverlapping_windows":list(WINDOWS),
            "selection_logic":"Use 20/35/45-draw cross-window direction as main structure; 10-draw as short warning; 100/250 as background. Avoid treating one period or prior overlap as predictive evidence.",
            "limits":"Overlapping windows are correlated; source rows are unverified; counts do not change draw odds or guarantee outcomes."}
    }
    (OBS / "2026345-design.json").write_text(json.dumps(design,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    metadata={
        "status":"USER_AUTHORIZED_PROVISIONAL_345_CANDIDATE",
        "target_period":2026345,"analysis_cutoff_period":2026344,
        "publication_authorized":True,"authorization_quote":design["authorization_quote"],
        "user_instruction_scope":"Select the candidate and publish following the historical process; inspect the skill/process guide.",
        "skill_file_found":False,
        "process_reference":"Repository README.md release discipline: ordinary reviewed Git commit, fast-forward push, deployment status and live SHA verification; do not use legacy destructive helper scripts.",
        "source_rows":{"local_mixed_source_unverified":1067,"user_provided_2026337_to_2026340":4,"user_screenshot_2026341_to_2026344":4,"total":1075},
        "screenshot_dates_shown":{"2026341":"2026-12-07","2026342":"2026-12-08","2026343":"2026-12-09","2026344":"2026-12-10"},
        "current_system_date":"2026-10-13",
        "date_conflict":True,
        "official_source_date_mapping_and_predraw_status_independently_verified":False,
        "chart_dates_for_341_to_344":"blank; label as user-provided and unverified",
        "historical_plans":{"2026309_to_2026340":"29 saved plan records referenced from 2026341-saved-plan-review.csv; mixed-source, not uniform blind test",
            "2026341":"two versions preserved and settled separately; v2 is last predraw version",
            "2026342_to_2026344":"no predraw plan found; not scored"},
        "historical_artifacts_modified":False,
        "prohibited_deploy_script_executed":False
    }
    (OBS / "2026345-manual-audit-metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def update_chart(rows, number_to_zodiac):
    path=ROOT/"zodiac_trend.html"
    html=path.read_text(encoding="utf-8")
    m=re.search(r"const DATA=(\{.*?\}), ZN=DATA\.order",html,re.S)
    if not m: raise SystemExit("chart DATA object not found")
    data=json.loads(m.group(1))
    data["n2z"]={str(k):Z.index(v) for k,v in number_to_zodiac.items()}
    # Add screenshots only if not already present; otherwise verify exact rows.
    existing={r[0]:r for r in data["rows"]}
    for r in rows[-4:]:
        p=int(r["period"])
        balls=[int(r[f"ball_{i}"]) for i in range(1,7)]
        zods=[r[f"zodiac_{i}"] for i in range(1,7)]
        special=int(r["ball_7"]); special_zodiac=r["zodiac_7"]
        chart_row=[p,"--/--",balls,[Z.index(z) for z in zods],special,Z.index(special_zodiac)]
        if p in existing:
            if existing[p] != chart_row: raise SystemExit(f"existing chart row mismatch {p}")
        else:
            data["rows"].append(chart_row)
    data["rows"].sort(key=lambda r:r[0])
    data["rows"]=data["rows"][-251:]
    assert len(data["rows"])==251 and data["rows"][0][0]==2026094 and data["rows"][-1][0]==2026344
    new_data=json.dumps(data,ensure_ascii=False,separators=(",",":"))
    html=html[:m.start(1)]+new_data+html[m.end(1):]

    # Update the small range subtitle, without touching the dashboard layout.
    html=re.sub(r'(<small id="h1sub">).*?(</small>)',
                r'\g<1>新澳门 2026094–2026344 · 251期数据 · 横向滚动查看 · 含用户截图未核验记录\g<2>',
                html,count=1)
    html=html.replace(
        "// User-provided manual rows 334–340 have no independently authenticated date or official source.\n    const userProvidedManual = r[0]>=2026334 && r[0]<=2026340;",
        "// Rows 334–344 have no independently authenticated dates or official source; 341–344 are user screenshot records.\n    const userProvidedManual = r[0]>=2026334 && r[0]<=2026344;"
    )
    # A persistent in-chart warning prevents the scenario rows and forecast from appearing authenticated.
    warning=(
        '<div id="sourceWarning345" style="margin:10px 12px;padding:10px 14px;border-left:4px solid #b45309;'
        'background:#fff7e6;color:#5c4511;line-height:1.5;border-radius:6px">'
        '<b>来源/日期提示：</b>341–344来自用户截图，标注日期2026-12-07至12-10；本版分析日期为2026-10-13，日期在未来且未独立核验。'
        '走势图日期留空；345候选仅按截图情景登记，不代表当前可验证的开奖预测。'
        '<a href="observations/2026345-index.html">完整复盘与来源说明</a></div>\n'
    )
    if 'id="sourceWarning345"' not in html:
        html=html.replace('<div class="barwrap">',warning+'<div class="barwrap">',1)
    html=html.replace('人工方案展示 · 340覆盖型·六肖含替补·无摇号','人工方案展示 · 345覆盖型·六肖含替补·无摇号')
    # 2026345: pool mouse, ox, dragon, horse, rooster, dog; top dog; A/B=ox+mouse; A/C/D=ox+rooster+dragon.
    dec_match=re.search(r"const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=",html,re.S)
    if not dec_match: raise SystemExit("manual decisions map not found")
    dec=json.loads(dec_match.group(1))
    wanted={"U":[0,1,4,6,9,10],"top":10,"A":1,"B":0,"C":9,"D":4,"top_overlap_mode":"coverage"}
    if "2026344" in dec and dec["2026344"] != wanted: raise SystemExit("unexpected existing 345 decision")
    dec["2026344"]=wanted
    replacement=json.dumps(dec,ensure_ascii=False,separators=(",",":"))
    html=html[:dec_match.start(1)]+replacement+html[dec_match.end(1):]
    comment="// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。2026340键对应341短期波动重析方案；2026344键对应345鼠牛龍馬鷄狗候选，top狗，A牛/B鼠/C鷄/D龍，馬为未展示替补。\n"
    html=re.sub(r"// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。[^\n]*\n",comment,html,count=1)
    path.write_text(html,encoding="utf-8")


def main():
    rows, number_to_zodiac, audit_rows = load_records()
    write_csv(OUT,FIELDS,rows)
    build_ledger(rows)
    build_settlements(rows)
    build_design()
    update_chart(rows,number_to_zodiac)
    print(json.dumps({"status":"BUILT_2026345_REVIEW_ARTIFACTS",
                      "rows":len(rows),"cutoff":rows[-1]["period"],
                      "current_periods":{"5":[rows[-5]["period"],rows[-1]["period"]],
                                         "10":[rows[-10]["period"],rows[-1]["period"]]},
                      "chart_range":[2026094,2026344],
                      "future_date_conflict_not_suppressed":True},ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
