#!/usr/bin/env python3
"""Offline release checks for the 340 seven-ball publication bundle.

From repo root: python3 observations/2026340-verify.py
Refresh the SHA list after intentional edits: add --write-sha.
The original 339 manifest remains historical; its 33 file hashes are checked against
an immutable path-preserving snapshot in observations/archive/2026339-v2-all7/.
"""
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
from urllib.parse import urlparse

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
ARCH=HERE/"archive"/"2026339-v2-all7"
MANIFEST=HERE/"2026340.sha256"
Z=["鼠","牛","虎","兔","龍","蛇","馬","羊","猴","鷄","狗","豬"]
MAP={
    1:"馬",2:"蛇",3:"龍",4:"兔",5:"虎",6:"牛",7:"鼠",8:"豬",9:"狗",10:"鷄",11:"猴",12:"羊",
    13:"馬",14:"蛇",15:"龍",16:"兔",17:"虎",18:"牛",19:"鼠",20:"豬",21:"狗",22:"鷄",23:"猴",24:"羊",
    25:"馬",26:"蛇",27:"龍",28:"兔",29:"虎",30:"牛",31:"鼠",32:"豬",33:"狗",34:"鷄",35:"猴",36:"羊",
    37:"馬",38:"蛇",39:"龍",40:"兔",41:"虎",42:"牛",43:"鼠",44:"豬",45:"狗",46:"鷄",47:"猴",48:"羊",49:"馬",
}
CORE_PATHS=[
 "README.md","index.html","zodiac_trend.html","observations/README.md","observations/index.html",
 "observations/2026339-index.html","observations/2026339-analysis.md","observations/2026339-design.json",
 "observations/2026339-manual-audit-metadata.json","observations/2026339-all7-draws.csv",
 "observations/2026339-all7-zodiac-profile.csv","observations/2026339-all7-intersections.csv",
 "observations/2026339-all7-draw-structure-summary.json","observations/2026339-all7-reanalysis.py",
 "observations/2026339-frontend-qc.js","observations/2026339-frontend-qc.json",
 "observations/2026339-verify.py","observations/2026339.sha256",
 "observations/2026340-index.html","observations/2026340-analysis.md","observations/2026340-design.json",
 "observations/2026340-manual-audit-metadata.json","observations/2026340-all7-draws.csv",
 "observations/2026340-all7-zodiac-profile.csv","observations/2026340-all7-intersections.csv",
 "observations/2026340-all7-draw-structure-summary.json","observations/2026340-position-neighbor-audit.csv",
 "observations/2026340-repeat-identity-neighbor-audit.csv","observations/2026340-saved-plan-review.csv",
 "observations/2026340-339-settlement.json","observations/2026340-all7-reanalysis.py",
 "observations/2026340-frontend-qc.js","observations/2026340-frontend-qc.json",
 "observations/2026340-verify.py",
 "observations/archive/2026339-v2-all7/README.md",
 "observations/archive/2026339-v2-all7/2026339-index.html",
 "observations/archive/2026339-v2-all7/2026339-analysis.md",
 "observations/archive/2026339-v2-all7/2026339-design.json",
 "observations/archive/2026339-v2-all7/2026339-manual-audit-metadata.json",
 "observations/archive/2026339-v2-all7/2026339-all7-draws.csv",
 "observations/archive/2026339-v2-all7/2026339-all7-zodiac-profile.csv",
 "observations/archive/2026339-v2-all7/2026339-all7-intersections.csv",
 "observations/archive/2026339-v2-all7/2026339-all7-draw-structure-summary.json",
 "observations/archive/2026339-v2-all7/2026339-all7-reanalysis.py",
 "observations/archive/2026339-v2-all7/2026339-frontend-qc.js",
 "observations/archive/2026339-v2-all7/2026339-frontend-qc.json",
 "observations/archive/2026339-v2-all7/2026339-verify.py",
 "observations/archive/2026339-v2-all7/ORIGINAL-2026339.sha256",
 "observations/archive/2026339-v2-all7/zodiac_trend-before-340.html",
 "observations/archive/2026339-v2-all7/observations-index-before-340.html",
 "observations/archive/2026339-v2-all7/root-README-before-340.md",
]


def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()

def manifest_paths():
    paths=set(CORE_PATHS)
    # Include every source file in the frozen 339 release snapshot and its six-ball archive.
    old=ARCH/"ORIGINAL-2026339.sha256"
    if old.is_file():
        for line in old.read_text(encoding="utf-8").splitlines():
            _,rel=line.split("  ",1)
            paths.add((ARCH/"snapshot"/rel).relative_to(ROOT).as_posix())
            if rel.startswith("observations/archive/2026339-v1-sixball/"):
                paths.add(rel)
    return sorted(paths)

def refresh_manifest():
    lines=[]
    for rel in manifest_paths():
        p=ROOT/rel
        if not p.is_file():raise SystemExit("manifest path missing: "+rel)
        lines.append(f"{sha(p)}  {rel}")
    MANIFEST.write_text("\n".join(lines)+"\n",encoding="utf-8")

def check_manifest():
    seen=set()
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected,rel=line.split("  ",1)
        assert rel not in seen,f"duplicate manifest path {rel}"
        seen.add(rel);p=ROOT/rel
        assert p.is_file(),f"missing manifest file {rel}"
        assert sha(p)==expected,f"SHA mismatch {rel}"
    assert seen==set(manifest_paths()),"manifest path set incomplete or unexpected"
    return len(seen)

def check_frozen_339():
    original=ARCH/"ORIGINAL-2026339.sha256"
    assert original.is_file()
    lines=original.read_text(encoding="utf-8").splitlines()
    assert len(lines)==33
    for line in lines:
        expected,rel=line.split("  ",1)
        snap=ARCH/"snapshot"/rel
        assert snap.is_file(),f"missing frozen 339 snapshot: {rel}"
        assert sha(snap)==expected,f"frozen 339 snapshot SHA mismatch: {rel}"
        # The separate original six-ball archive remains intact at its public path.
        if rel.startswith("observations/archive/2026339-v1-sixball/"):
            live=ROOT/rel
            assert live.is_file() and sha(live)==expected,f"339 six-ball history changed: {rel}"
    archived_page=(ARCH/"snapshot/observations/2026339-index.html").read_text(encoding="utf-8")
    assert "339开奖结果未查询或使用" in archived_page
    assert "正式赛前" in archived_page
    return len(lines)

def check_local_links(path:Path):
    text=path.read_text(encoding="utf-8")
    failures=[]
    for href in re.findall(r'href=["\']([^"\']+)',text,re.I):
        href=html.unescape(href)
        if href.startswith(("https://","http://","mailto:","#","javascript:")):continue
        target=href.split("#",1)[0].split("?",1)[0]
        if not target:continue
        dest=(path.parent/target).resolve()
        if not dest.exists():failures.append(href)
    assert not failures,f"broken local links in {path.relative_to(ROOT)}: {failures}"

def main():
    if "--write-sha" in sys.argv:
        refresh_manifest()
        print(json.dumps({"status":"WROTE_340_SHA256_MANIFEST","entries":len(manifest_paths())},ensure_ascii=False));return
    # Reproduce every generated release artifact before checking any digest.
    proc=subprocess.run([sys.executable,str(HERE/"2026340-all7-reanalysis.py"),"--check"],cwd=ROOT,
                        text=True,capture_output=True,check=True)
    generated=json.loads(proc.stdout)
    with (HERE/"2026340-all7-draws.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==1070 and rows[0]["period"]=="2024001" and rows[-1]["period"]=="2026339"
    assert sum(r["source"]=="local_csv_mixed_source_unverified" for r in rows)==1067
    assert [r["period"] for r in rows[-3:]]==["2026337","2026338","2026339"]
    assert [int(rows[-1][f"ball_{i}"]) for i in range(1,8)]==[16,3,30,38,24,25,14]
    assert [rows[-1][f"zodiac_{i}"] for i in range(1,8)]==["兔","龍","牛","蛇","羊","馬","蛇"]
    assert rows[-1]["source"]=="user_provided_unverified" and not rows[-1]["date"]
    for r in rows:
        balls=[int(r[f"ball_{i}"]) for i in range(1,8)]
        zods=[r[f"zodiac_{i}"] for i in range(1,8)]
        assert len(set(balls))==7 and all(1<=n<=49 for n in balls)
        assert all(z in Z for z in zods)
        assert int(r["distinct_zodiacs"])==len(set(zods))
        if int(r["period"])>=2026048:assert zods==[MAP[n] for n in balls]

    design=json.loads((HERE/"2026340-design.json").read_text(encoding="utf-8"))
    meta=json.loads((HERE/"2026340-manual-audit-metadata.json").read_text(encoding="utf-8"))
    summary=json.loads((HERE/"2026340-all7-draw-structure-summary.json").read_text(encoding="utf-8"))
    settlement=json.loads((HERE/"2026340-339-settlement.json").read_text(encoding="utf-8"))
    proposal=design["proposal"]
    assert design["target"]==2026340 and design["analysis_cutoff"]==2026339
    assert design["result_2026340_queried_or_used"] is False and design["publication_authorized"] is True
    assert proposal["universe_zodiacs"]==["蛇","馬","羊","猴","鷄","狗"]
    assert proposal["top_zodiac"]=="鷄" and proposal["pair_zodiacs"]==["馬","蛇"]
    assert proposal["triple_zodiacs"]==["馬","羊","猴"] and proposal["shared_pair_triple_identity"]=="馬"
    assert proposal["undisplayed_reserve_zodiacs"]==["狗"]
    assert proposal["current_2026_map_code_count_universe"]==25 and proposal["current_2026_map_code_count_display"]==21
    assert meta["result_2026339_user_provided_and_used_in_340_review"] is True
    assert meta["result_2026340_queried_or_used"] is False and meta["publication_authorized"] is True
    assert summary["seven_ball_equal_weight"] is True
    assert summary["position_7_independent_for_sequence_analysis"] is True
    assert summary["position_7_is_still_included_in_all_ball_frequencies_and_identity_sets"] is True
    assert summary["source_disclosure"]["user_provided_rows"]==[2026337,2026338,2026339]
    assert summary["recent250_draw_structure"]["distinct_zodiac_count_observed"]=={"1":0,"2":0,"3":0,"4":13,"5":73,"6":128,"7":36}
    assert summary["recent250_draw_structure"]["draws_with_any_repeated_zodiac"]==214
    assert summary["window_structure_and_position_audit"]["250"]["all7_ring_adjacency"]["draws_with_at_least_one_edge"]==243
    p250=summary["window_structure_and_position_audit"]["250"]["main6_position_adjacency"]
    assert p250["same_zodiac_edges"]==66 and p250["ring_neighbor_zodiac_edges"]==208
    r250=summary["window_structure_and_position_audit"]["250"]["repeated_identity_neighbor_audit"]
    assert r250["repeated_identity_instances"]==290
    assert r250["ring_neighbor_sides_histogram_0_1_2"]=={"0":121,"1":135,"2":34}
    assert r250["main6_position_neighbor_side_checks"]==847 and r250["main6_position_sides_matching_ring_neighbor"]==106
    assert list(r250["per_zodiac"])==Z
    assert summary["saved_plan_review"]["record_count"]==28
    assert summary["saved_plan_review"]["top_hits"]==18
    assert summary["saved_plan_review"]["pair_at_least_one_hits"]==24
    assert summary["saved_plan_review"]["pair_full_hits"]==8
    assert summary["saved_plan_review"]["triple_at_least_one_hits"]==28
    assert summary["saved_plan_review"]["triple_full_hits"]==1
    assert summary["saved_plan_review"]["universe_hit_slots"]==89
    assert settlement["result_source"]=="user_provided_unverified" and settlement["date"] is None
    assert settlement["distinct_zodiac_count"]==6
    assert settlement["forecast_settlement"]["top_hit"] is False
    assert settlement["forecast_settlement"]["pair_hit"]==["蛇"]
    assert settlement["forecast_settlement"]["pair_missed"]==["鼠"]
    assert settlement["forecast_settlement"]["triple_hit"]==["蛇","馬"]
    assert settlement["forecast_settlement"]["triple_missed"]==["鷄"]
    assert settlement["forecast_settlement"]["universe_hit"]==["馬","蛇"]
    assert settlement["forecast_settlement"]["universe_missed"]==["鼠","虎","鷄","狗"]
    assert settlement["structure"]["position7_matches_main6_positions"]==[4]
    assert settlement["structure"]["repeated_zodiac_ring_neighbors_present"]=={"蛇":["龍","馬"]}

    # Position-level 339 audit: 7th is independent; ring set includes all seven.
    with (HERE/"2026340-position-neighbor-audit.csv").open(encoding="utf-8-sig",newline="") as f:
        pa={int(r["period"]):r for r in csv.DictReader(f)}
    r339=pa[2026339]
    assert r339["main6_positions_1_to_6"]=="兔 龍 牛 蛇 羊 馬"
    assert r339["main6_adjacent_same_zodiac_edges"]=="0"
    assert r339["main6_adjacent_ring_neighbor_edges"]=="2"
    assert r339["position7_zodiac"]=="蛇" and r339["position7_matching_main6_positions"]=="4"
    assert r339["position7_independent_no_left_right_sequence_neighbors"]=="true"
    with (HERE/"2026340-repeat-identity-neighbor-audit.csv").open(encoding="utf-8-sig",newline="") as f:
        rep=[r for r in csv.DictReader(f) if r["period"]=="2026339"]
    assert len(rep)==1 and rep[0]["repeated_zodiac"]=="蛇"
    assert rep[0]["ring_left_neighbor_zodiac"]=="龍" and rep[0]["ring_right_neighbor_zodiac"]=="馬"
    assert rep[0]["ring_neighbor_sides_present_count"]=="2"
    assert rep[0]["main6_left_position_neighbors"]=="4:牛"
    assert rep[0]["main6_right_position_neighbors"]=="4:羊"
    assert rep[0]["position7_is_sequence_neighbor"]=="false"

    # The embedded chart data must match the all-seven audit ledger for each visible row.
    chart=(ROOT/"zodiac_trend.html").read_text(encoding="utf-8")
    m=re.search(r'const DATA=(\{"rows":.*?\}), ZN=DATA\.order, ALL=DATA\.rows;',chart,re.S)
    assert m,"chart DATA block not found"
    data=json.loads(m.group(1));chart_rows=data["rows"]
    assert len(chart_rows)==250 and chart_rows[0][0]==2026090 and chart_rows[-1][0]==2026339
    for cr in chart_rows:
        rr=next(r for r in rows if int(r["period"])==cr[0])
        assert [int(rr[f"ball_{i}"]) for i in range(1,7)]==cr[2]
        assert [Z.index(rr[f"zodiac_{i}"]) for i in range(1,7)]==cr[3]
        assert int(rr["ball_7"])==cr[4] and Z.index(rr["zodiac_7"])==cr[5]
        expected_date=f"{rr['date'][5:7]}/{rr['date'][8:10]}" if rr["date"] else "--/--"
        assert cr[1]==expected_date
    dm=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=',chart,re.S)
    assert dm,"manual plan map not found"
    decisions=json.loads(dm.group(1))
    assert decisions["2026338"]=={"U":[0,2,6,5,9,10],"top":10,"A":5,"B":0,"C":9,"D":6,"top_overlap_mode":"coverage"}
    assert decisions["2026339"]=={"U":[5,6,7,8,9,10],"top":9,"A":6,"B":5,"C":7,"D":8,"top_overlap_mode":"coverage"}
    assert "人工方案展示 · 340覆盖型·六肖含替补·无摇号" in chart
    assert "<div class=\"entnote\">" not in chart
    assert ".dn.sp{background:#16a34a}" in chart and ".zch.sp{background:#16a34a}" in chart
    old_chart=(ARCH/"zodiac_trend-before-340.html").read_text(encoding="utf-8")
    assert re.findall(r"<style>([\s\S]*?)</style>",chart,re.I)==re.findall(r"<style>([\s\S]*?)</style>",old_chart,re.I),"chart CSS/layout style changed"
    for control in ("grid","drawIn","drawSp","btnDraw","btnUndoDraw","btnMaxZod","btnT33","btnE22","h1sub"):
        assert f'id="{control}"' in chart,f"chart control removed: {control}"

    # Current and historical pages must disclose the right time boundary and source.
    report=(HERE/"2026340-analysis.md").read_text(encoding="utf-8")
    current_page=(HERE/"2026340-index.html").read_text(encoding="utf-8")
    obs_index=(HERE/"index.html").read_text(encoding="utf-8")
    obs_readme=(HERE/"README.md").read_text(encoding="utf-8")
    root_readme=(ROOT/"README.md").read_text(encoding="utf-8")
    for text in (report,current_page,obs_index,obs_readme,root_readme):
        assert "340" in text
        assert "未核验" in text or "未独立核验" in text or "未獨立核驗" in text or "not independently" in text.lower()
        assert "不保证" in text or "不保證" in text or "不保证命中" in text
    assert "340结果未查询或使用" in report and "339结果未查询或使用" not in report
    assert "339的赛前发布快照" in report
    assert "馬" in report
    assert "第七位" in report and "环邻" in report
    assert "archive/2026339-v2-all7" in report
    for page in (HERE/"2026340-index.html",HERE/"index.html"):
        check_local_links(page)

    # Run actual page JS through the static DOM shim when Node is present.
    node=shutil.which("node")
    node_status="SKIPPED_NODE_NOT_INSTALLED"
    if node:
        proc=subprocess.run([node,str(HERE/"2026340-frontend-qc.js")],cwd=ROOT,text=True,capture_output=True,check=True)
        runtime=json.loads(proc.stdout)
        saved=json.loads((HERE/"2026340-frontend-qc.json").read_text(encoding="utf-8"))
        assert runtime==saved,"saved frontend QC JSON differs from fresh run"
        assert runtime["status"]=="PASS_STATIC_RUNTIME_DOM_SHIM"
        assert runtime["range"]==[2026090,2026339] and runtime["target"]==2026340
        assert runtime["manual_340_slots"]["pair"]==[6,5]
        assert runtime["manual_340_slots"]["triple"]==[6,7,8]
        assert runtime["restored_special_display"]["number_markers"]=="green"
        assert runtime["restored_special_display"]["zodiac_markers"]=="green"
        assert runtime["bottom_extra_note_removed"] is True
        node_status=runtime["status"]

    frozen_entries=check_frozen_339()
    manifest_entries=check_manifest()
    result={"status":"PASS_340_ALL7_RELEASE_CONTENT","generated_artifacts":generated["files"],
        "data_rows":len(rows),"chart_rows":len(chart_rows),"current_target":2026340,
        "candidate":"六肖蛇馬羊猴鷄狗；top鷄；二馬蛇；三馬羊猴；共同位馬；狗替補",
        "339_settlement":"top未中；二肖1/2；三肖2/3；六肖2/6",
        "recent250_ring_adjacency":"243/250","recent250_main6_position_ring_neighbor_edges":"208/1250",
        "recent250_main6_position_same_identity_edges":"66/1250",
        "historic_339_manifest_files_verified":frozen_entries,
        "frontend_qc":node_status,"sha256_entries":manifest_entries}
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
