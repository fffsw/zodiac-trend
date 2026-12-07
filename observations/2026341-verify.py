#!/usr/bin/env python3
"""Offline integrity, reproducibility, archive, content, and dashboard checks for 341."""
from __future__ import annotations
import csv
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
ARCH=HERE/"archive/2026340-v1-all7"
ARCH341=HERE/"archive/2026341-v1-all7"
MANIFEST=HERE/"2026341.sha256"
Z=["鼠","牛","虎","兔","龍","蛇","馬","羊","猴","鷄","狗","豬"]
MAP={1:"馬",2:"蛇",3:"龍",4:"兔",5:"虎",6:"牛",7:"鼠",8:"豬",9:"狗",10:"鷄",11:"猴",12:"羊",
     13:"馬",14:"蛇",15:"龍",16:"兔",17:"虎",18:"牛",19:"鼠",20:"豬",21:"狗",22:"鷄",23:"猴",24:"羊",
     25:"馬",26:"蛇",27:"龍",28:"兔",29:"虎",30:"牛",31:"鼠",32:"豬",33:"狗",34:"鷄",35:"猴",36:"羊",
     37:"馬",38:"蛇",39:"龍",40:"兔",41:"虎",42:"牛",43:"鼠",44:"豬",45:"狗",46:"鷄",47:"猴",48:"羊",49:"馬"}
CORE_PATHS=[
 "README.md","zodiac_trend.html","observations/README.md","observations/index.html",
 "observations/2026340.sha256","observations/2026340-index.html","observations/2026340-analysis.md",
 "observations/2026340-all7-reanalysis.py",
 "observations/2026341-index.html","observations/2026341-analysis.md","observations/2026341-design.json",
 "observations/2026341-manual-audit-metadata.json","observations/2026341-all7-draws.csv",
 "observations/2026341-all7-zodiac-profile.csv","observations/2026341-short-window-volatility.csv",
 "observations/2026341-short-window-5draw-blocks.csv","observations/2026341-all7-intersections.csv",
 "observations/2026341-all7-draw-structure-summary.json","observations/2026341-position-neighbor-audit.csv",
 "observations/2026341-repeat-identity-neighbor-audit.csv","observations/2026341-saved-plan-review.csv",
 "observations/2026341-340-settlement.json","observations/2026341-all7-reanalysis.py",
 "observations/2026341-frontend-qc.js","observations/2026341-frontend-qc.json","observations/2026341-verify.py",
 "observations/archive/2026340-v1-all7/README.md",
 "observations/archive/2026340-v1-all7/ORIGINAL-2026340.sha256",
 "observations/archive/2026341-v1-all7/README.md",
 "observations/archive/2026341-v1-all7/ORIGINAL-2026341.sha256",
]


def sha(path:Path)->str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def old_entries():
    lines=(HERE/"2026340.sha256").read_text(encoding="utf-8").splitlines()
    parsed=[]
    for line in lines:
        digest,rel=line.split("  ",1)
        parsed.append((digest,rel))
    return parsed


def original_341_entries():
    lines=(ARCH341/"ORIGINAL-2026341.sha256").read_text(encoding="utf-8").splitlines()
    return [line.split("  ",1) for line in lines]


def manifest_paths():
    paths=set(CORE_PATHS)
    for _,rel in old_entries():
        paths.add((ARCH/"snapshot"/rel).relative_to(ROOT).as_posix())
    for _,rel in original_341_entries():
        paths.add((ARCH341/"snapshot"/rel).relative_to(ROOT).as_posix())
    return sorted(paths)


def refresh_manifest():
    lines=[]
    for rel in manifest_paths():
        path=ROOT/rel
        if not path.is_file(): raise SystemExit("missing manifest file: "+rel)
        lines.append(f"{sha(path)}  {rel}")
    MANIFEST.write_text("\n".join(lines)+"\n",encoding="utf-8")


def check_manifest():
    seen=set()
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected,rel=line.split("  ",1)
        assert rel not in seen,f"duplicate manifest path {rel}"
        seen.add(rel)
        path=ROOT/rel
        assert path.is_file(),f"manifest file missing: {rel}"
        assert sha(path)==expected,f"SHA mismatch: {rel}"
    assert seen==set(manifest_paths()),"manifest is incomplete or includes unexpected paths"
    return len(seen)


def check_frozen_340():
    original=ARCH/"ORIGINAL-2026340.sha256"
    assert original.is_file()
    assert original.read_bytes()==(HERE/"2026340.sha256").read_bytes(),"frozen original manifest differs"
    entries=old_entries()
    assert len(entries)==100
    assert len({rel for _,rel in entries})==100
    for expected,rel in entries:
        snap=ARCH/"snapshot"/rel
        assert snap.is_file(),f"missing 340 snapshot: {rel}"
        assert sha(snap)==expected,f"340 snapshot SHA mismatch: {rel}"
    archived_page=(ARCH/"snapshot/observations/2026340-index.html").read_text(encoding="utf-8")
    assert "340結果未查詢或使用" in archived_page
    assert "沒有回寫339賽前快照" in archived_page
    return len(entries)


def check_frozen_341_v1():
    original=ARCH341/"ORIGINAL-2026341.sha256"
    assert original.is_file()
    entries=original_341_entries()
    assert len(entries)==126 and len({rel for _,rel in entries})==126
    for expected,rel in entries:
        snap=ARCH341/"snapshot"/rel
        assert snap.is_file(),f"missing 341-v1 snapshot: {rel}"
        assert sha(snap)==expected,f"341-v1 snapshot SHA mismatch: {rel}"
    old_design=json.loads((ARCH341/"snapshot/observations/2026341-design.json").read_text(encoding="utf-8"))
    old_proposal=old_design["proposal"]
    assert old_proposal["top_zodiac"]=="狗"
    assert old_proposal["unique_display_zodiacs"]==["狗","馬","羊","蛇","龍"]
    return len(entries)


def check_local_links(path:Path):
    text=path.read_text(encoding="utf-8")
    failures=[]
    for href in re.findall(r'href=["\']([^"\']+)',text,re.I):
        href=html.unescape(href)
        if href.startswith(("https://","http://","mailto:","#","javascript:")): continue
        target=href.split("#",1)[0].split("?",1)[0]
        if not target: continue
        dest=(path.parent/target).resolve()
        if not dest.exists(): failures.append(href)
    assert not failures,f"broken local links in {path.relative_to(ROOT)}: {failures}"


def normalized_chart(text:str)->str:
    text=re.sub(r"const DATA=\{.*?\}, ZN=DATA\.order", "const DATA=<FROZEN_DATA>, ZN=DATA.order", text, flags=re.S)
    text=re.sub(r"const MANUAL_SITE_DECISIONS_V50=\{.*?\}; let COLS=", "const MANUAL_SITE_DECISIONS_V50=<MANUAL_DECISIONS>; let COLS=", text, flags=re.S)
    text=re.sub(r'<small id="h1sub">.*?</small>', '<small id="h1sub"><RANGE></small>', text, flags=re.S)
    text=re.sub(r"// User-provided manual rows .*?\n", "// <SOURCE_SCOPE>\n", text)
    text=re.sub(r"const userProvidedManual = .*?;", "const userProvidedManual = <SOURCE_SCOPE>;", text)
    text=re.sub(r"// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。.*?\n", "// <CURRENT_MANUAL_PLAN>\n", text)
    return text


def check_chart():
    current=(ROOT/"zodiac_trend.html").read_text(encoding="utf-8")
    baseline=(ARCH/"zodiac_trend-before-341.html").read_text(encoding="utf-8")
    assert normalized_chart(current)==normalized_chart(baseline),"chart changed outside data, forecast, range, and source-label scope"
    css=lambda s:re.findall(r"<style>([\s\S]*?)</style>",s,re.I)
    assert css(current)==css(baseline),"chart CSS/layout styling changed"
    assert re.findall(r'\bid="([^"]+)"',current)==re.findall(r'\bid="([^"]+)"',baseline),"chart controls/layout IDs changed"
    assert 'class="entnote"' not in current,"removed bottom extra note returned"
    assert ".dn.sp" in current and ".zch.sp" in current,"green special markers/styles missing"
    m=re.search(r"const DATA=(\{.*?\}), ZN=DATA\.order",current,re.S); assert m
    data=json.loads(m.group(1))
    assert len(data["rows"])==251
    assert data["rows"][0][0]==2026090 and data["rows"][-1]==[2026340,"--/--",[24,45,1,26,3,30],[7,10,6,5,4,1],27,4]
    assert "2026090–2026340 · 251期数据" in current
    m=re.search(r"const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=",current,re.S); assert m
    decisions=json.loads(m.group(1))
    assert decisions["2026340"]=={"U":[0,1,2,3,5,8],"top":0,"A":1,"B":2,"C":8,"D":3,"top_overlap_mode":"coverage"}
    return len(data["rows"])


def run_runtime_qc():
    node=shutil.which("node")
    assert node,"Node.js is required for the dashboard runtime shim check"
    proc=subprocess.run([node,str(HERE/"2026341-frontend-qc.js")],cwd=ROOT,text=True,capture_output=True,check=True)
    runtime=json.loads(proc.stdout)
    saved=json.loads((HERE/"2026341-frontend-qc.json").read_text(encoding="utf-8"))
    assert runtime==saved,"saved dashboard QC JSON is stale"
    assert runtime["range"]==[2026090,2026340] and runtime["target"]==2026341
    assert runtime["manual_341_slots"]["top"]==0
    assert runtime["manual_341_slots"]["pair"]==[1,2]
    assert runtime["manual_341_slots"]["triple"]==[1,8,3]
    assert runtime["restored_special_display"]["number_marker"]=="green"
    assert runtime["restored_special_display"]["zodiac_marker"]=="green"
    return runtime


def main():
    if "--write-sha" in sys.argv:
        refresh_manifest()
        print(json.dumps({"status":"WROTE_341_SHA256_MANIFEST","entries":len(manifest_paths())},ensure_ascii=False))
        return

    proc=subprocess.run([sys.executable,str(HERE/"2026341-all7-reanalysis.py"),"--check"],cwd=ROOT,
                        text=True,capture_output=True,check=True)
    generated=json.loads(proc.stdout)
    assert generated["status"]=="PASS_REPRODUCIBLE_341_OUTPUTS"
    with (HERE/"2026341-all7-draws.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==1071 and rows[0]["period"]=="2024001" and rows[-1]["period"]=="2026340"
    assert [r["period"] for r in rows[-4:]]==["2026337","2026338","2026339","2026340"]
    assert sum(r["source"]=="local_csv_mixed_source_unverified" for r in rows)==1067
    assert sum(r["source"]=="user_provided_unverified" for r in rows)==4
    for row in rows:
        balls=[int(row[f"ball_{i}"]) for i in range(1,8)]
        zods=[row[f"zodiac_{i}"] for i in range(1,8)]
        assert len(set(balls))==7 and all(1<=n<=49 for n in balls)
        assert all(z in Z for z in zods)
        assert int(row["distinct_zodiacs"])==len(set(zods))
        if int(row["period"])>=2026048: assert zods==[MAP[n] for n in balls]
    assert [int(rows[-1][f"ball_{i}"]) for i in range(1,8)]==[24,45,1,26,3,30,27]
    assert [rows[-1][f"zodiac_{i}"] for i in range(1,8)]==["羊","狗","馬","蛇","龍","牛","龍"]
    assert rows[-1]["source"]=="user_provided_unverified" and rows[-1]["date"]==""

    design=json.loads((HERE/"2026341-design.json").read_text(encoding="utf-8"))
    meta=json.loads((HERE/"2026341-manual-audit-metadata.json").read_text(encoding="utf-8"))
    summary=json.loads((HERE/"2026341-all7-draw-structure-summary.json").read_text(encoding="utf-8"))
    settlement=json.loads((HERE/"2026341-340-settlement.json").read_text(encoding="utf-8"))
    p=design["proposal"]
    assert design["target"]==2026341 and design["analysis_cutoff"]==2026340
    assert design["publication_authorized"] is True and design["authorization_quote"]=="你复盘确定好就上线，不用问我。"
    assert p["universe_zodiacs"]==["鼠","牛","虎","兔","蛇","猴"]
    assert p["top_zodiac"]=="鼠" and p["pair_zodiacs"]==["牛","虎"]
    assert p["triple_zodiacs"]==["牛","猴","兔"] and p["shared_pair_triple_identity"]=="牛"
    assert p["undisplayed_reserve_zodiacs"]==["蛇"]
    assert p["current_2026_map_code_count_universe"]==24 and p["current_2026_map_code_count_display"]==20
    assert p["display_codes_sorted"]==[4,5,6,7,11,16,17,18,19,23,28,29,30,31,35,40,41,42,43,47]
    assert p["previous_v1_display_overlap_count_with_340_result"]==5
    assert p["previous_v1_display_overlap_with_340_result"]==["狗","馬","羊","蛇","龍"]
    assert p["display_overlap_count_with_340_result"]==1 and p["display_overlap_with_340_result"]==["牛"]
    assert summary["target_period"]==2026341 and summary["analysis_cutoff_period"]==2026340
    assert summary["seven_ball_equal_weight"] is True
    assert summary["position_7_independent_for_sequence_analysis"] is True
    assert summary["position_7_is_still_included_in_all_ball_frequencies_and_identity_sets"] is True
    assert summary["source_disclosure"]["user_provided_rows"]==[2026337,2026338,2026339,2026340]
    short=summary["short_window_volatility"]
    all_scope=short["scopes"]["combined_through_2026340"]
    local_scope=short["scopes"]["local_only_through_2026336"]
    assert all_scope["windows"]["5"]["current_period_range"]==[2026336,2026340]
    assert all_scope["windows"]["5"]["comparison_period_range"]==[2026331,2026335]
    assert all_scope["windows"]["5"]["current_user_provided_draws"]==4
    assert all_scope["windows"]["5"]["zodiacs"]["蛇"]["current_balls"]==7
    assert all_scope["windows"]["5"]["zodiacs"]["蛇"]["comparison_balls"]==2
    assert local_scope["windows"]["5"]["current_period_range"]==[2026332,2026336]
    assert local_scope["windows"]["5"]["zodiacs"]["蛇"]["delta_balls"]==0
    assert short["last_four_user_provided_draws_2026337_to_2026340"]["ball_counts"]["蛇"]==6
    assert len(all_scope["last_45_split_into_nine_nonoverlapping_5_draw_blocks"])==9
    assert summary["saved_plan_review"]["record_count"]==29
    assert summary["saved_plan_review"]["top_hits"]==18
    assert summary["saved_plan_review"]["pair_at_least_one_hits"]==25
    assert summary["saved_plan_review"]["pair_full_hits"]==9
    assert summary["saved_plan_review"]["triple_at_least_one_hits"]==29
    assert summary["saved_plan_review"]["triple_full_hits"]==1
    assert summary["saved_plan_review"]["universe_hit_slots"]==93
    assert summary["saved_plan_review"]["universe_total_slots"]==172
    assert settlement["result_source"]=="user_provided_unverified" and settlement["date"] is None
    assert settlement["official_source_date_zodiac_mapping_and_predraw_status_independently_verified"] is False
    assert settlement["prior_published_plan"]["result_340_used_for_340_pre-draw_plan"] is False
    assert settlement["forecast_settlement"]["top_hit"] is False
    assert settlement["forecast_settlement"]["pair_hit"]==["馬","蛇"]
    assert settlement["forecast_settlement"]["triple_hit"]==["馬","羊"]
    assert settlement["forecast_settlement"]["triple_missed"]==["猴"]
    assert settlement["forecast_settlement"]["universe_hit"]==["蛇","馬","羊","狗"]
    assert settlement["forecast_settlement"]["display_hit"]==["馬","蛇","羊"]
    assert settlement["forecast_settlement"]["reserve_hit"]==["狗"]
    assert settlement["prior_339_to_340_identity_intersection"]==["牛","龍","蛇","馬","羊"]
    assert settlement["structure"]["ring_adjacent_edges"]==3
    assert settlement["structure"]["ring_longest_run"]==4
    assert settlement["structure"]["ring_consecutive_triples"]==2
    assert settlement["structure"]["main6_adjacent_same_zodiac_edges"]==0
    assert settlement["structure"]["main6_adjacent_ring_neighbor_edges"]==2
    assert settlement["structure"]["position7_matches_main6_positions"]==[5]
    assert meta["publication_authorized"] is True and meta["result_2026341_queried_or_used"] is False

    with (HERE/"2026341-position-neighbor-audit.csv").open(encoding="utf-8-sig",newline="") as f:
        pos=list(csv.DictReader(f))
    assert len(pos)==1071 and pos[-1]["period"]=="2026340"
    assert pos[-1]["position7_independent_no_left_right_sequence_neighbors"]=="true"
    with (HERE/"2026341-repeat-identity-neighbor-audit.csv").open(encoding="utf-8-sig",newline="") as f:
        repeated=list(csv.DictReader(f))
    rows340=[r for r in repeated if r["period"]=="2026340"]
    assert len(rows340)==1 and rows340[0]["repeated_zodiac"]=="龍"
    assert rows340[0]["ring_left_neighbor_zodiac"]=="兔" and rows340[0]["ring_right_neighbor_zodiac"]=="蛇"
    assert rows340[0]["ring_neighbor_sides_present_count"]=="1"
    assert rows340[0]["position7_is_sequence_neighbor"]=="false"
    with (HERE/"2026341-all7-zodiac-profile.csv").open(encoding="utf-8-sig",newline="") as f:
        profile=list(csv.DictReader(f))
    assert [r["zodiac"] for r in profile]==Z
    assert (profile[8]["zodiac"],profile[8]["w10_balls"],profile[8]["w10_periods"],profile[8]["all_balls"],profile[8]["all_periods"])==("猴","3","3","619","509")
    with (HERE/"2026341-short-window-volatility.csv").open(encoding="utf-8-sig",newline="") as f:
        volatility_rows=list(csv.DictReader(f))
    assert len(volatility_rows)==2*4*12
    snake5=next(r for r in volatility_rows if r["scope"]=="combined_through_2026340" and r["window_draws"]=="5" and r["zodiac"]=="蛇")
    assert snake5["current_balls"]=="7" and snake5["comparison_balls"]=="2" and snake5["current_user_provided_draws"]=="4"
    with (HERE/"2026341-short-window-5draw-blocks.csv").open(encoding="utf-8-sig",newline="") as f:
        block_rows=list(csv.DictReader(f))
    assert len(block_rows)==2*9*12

    report=(HERE/"2026341-analysis.md").read_text(encoding="utf-8")
    page=(HERE/"2026341-index.html").read_text(encoding="utf-8")
    for text in ["短期波动","最近5、10、20、45期","12生肖逐球频数","逐期命中与漏项","第七位独立处理","来源、日期", "不保证命中"]:
        if text not in report and text not in page: raise AssertionError("required disclosure missing: "+text)
    assert "2026341" in report and "猴" in report
    for z in Z: assert f"|{z}|" in report
    for path in (HERE/"2026341-index.html",HERE/"index.html",ARCH/"README.md",ARCH341/"README.md"):
        check_local_links(path)
    chart_rows=check_chart()
    runtime=run_runtime_qc()
    frozen_count=check_frozen_340()
    frozen_v1_count=check_frozen_341_v1()
    if not MANIFEST.is_file(): raise AssertionError("341 SHA manifest missing")
    manifest_count=check_manifest()
    print(json.dumps({"status":"PASS_341_RELEASE_QA","input_rows":len(rows),"chart_rows":chart_rows,
                      "saved_plans":summary["saved_plan_review"]["record_count"],"frozen_340_sha_entries":frozen_count,
                      "frozen_341_v1_sha_entries":frozen_v1_count,"sha_manifest_entries":manifest_count,
                      "dashboard_runtime_qc":runtime["status"],
                      "plan":{"top":p["top_zodiac"],"pair":p["pair_zodiacs"],"triple":p["triple_zodiacs"],
                              "shared":p["shared_pair_triple_identity"]}},ensure_ascii=False,indent=2))


if __name__=="__main__": main()
