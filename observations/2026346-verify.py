#!/usr/bin/env python3
"""Independent offline QC for the 2026346 nonofficial review release."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, subprocess
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/"observations"
BASELINE_345="29c58e5ddb674f07042da6bbf530e427012d693a"
Z=["鼠","牛","虎","兔","龍","蛇","馬","羊","猴","鷄","狗","豬"]
MAP={1:"馬",2:"蛇",3:"龍",4:"兔",5:"虎",6:"牛",7:"鼠",8:"豬",9:"狗",10:"鷄",11:"猴",12:"羊",
13:"馬",14:"蛇",15:"龍",16:"兔",17:"虎",18:"牛",19:"鼠",20:"豬",21:"狗",22:"鷄",23:"猴",24:"羊",
25:"馬",26:"蛇",27:"龍",28:"兔",29:"虎",30:"牛",31:"鼠",32:"豬",33:"狗",34:"鷄",35:"猴",36:"羊",
37:"馬",38:"蛇",39:"龍",40:"兔",41:"虎",42:"牛",43:"鼠",44:"豬",45:"狗",46:"鷄",47:"猴",48:"羊",49:"馬"}
WINDOWS=(5,10,20,35,45,100,250)
MANIFEST_PATHS=[
    "README.md","zodiac_trend.html","observations/README.md","observations/index.html",
    "observations/2026346-index.html","observations/2026346-analysis.md",
    "observations/2026346-all7-draws.csv","observations/2026346-user-input-audit.csv",
    "observations/2026346-zodiac-ledger.csv","observations/2026346-plan-settlement.csv",
    "observations/2026346-plan-settlement.json","observations/2026346-design.json",
    "observations/2026346-manual-audit-metadata.json","observations/2026346-build.py",
    "observations/2026346-verify.py","observations/2026346-frontend-qc.js",
    "observations/2026346-frontend-qc.json",
    "observations/2026345-index.html","observations/2026345-analysis.md",
    "observations/2026345-all7-draws.csv","observations/2026345-user-input-audit.csv",
    "observations/2026345-zodiac-ledger.csv","observations/2026345-plan-settlement.csv",
    "observations/2026345-plan-settlement.json","observations/2026345-v2-fixed-list-stress.csv",
    "observations/2026345-design.json","observations/2026345-manual-audit-metadata.json",
    "observations/2026345-build.py","observations/2026345-verify.py",
    "observations/2026345-frontend-qc.js","observations/2026345-frontend-qc.json",
    "observations/2026345.sha256","observations/2026341-saved-plan-review.csv",
    "observations/2026341.sha256",
]


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    return digest_bytes(Path(path).read_bytes())


def git_blob(revision,path):
    return subprocess.check_output(["git","show",f"{revision}:{path}"],cwd=ROOT)


def read_chart_data(chart):
    m=re.search(r"const DATA=(\{.*?\}), ZN=DATA\.order",chart,re.S)
    if not m: raise AssertionError("cannot parse chart DATA object")
    return json.loads(m.group(1)),m


def table_after(lines,heading):
    try: at=lines.index(heading)+1
    except ValueError: raise AssertionError(f"Markdown table heading missing: {heading}")
    table=[]
    for line in lines[at:]:
        if not line.startswith("|"):
            if table: break
            continue
        cells=[c.strip() for c in line.strip().strip("|").split("|")]
        if cells and all(set(c)<=set("-:") for c in cells): continue
        table.append(cells)
    return table


def verify_historical_345_snapshot():
    """Verify the old 20-entry 345 release list against its pinned Git tree."""
    manifest=OBS/"2026345.sha256"
    lines=manifest.read_text(encoding="utf-8").splitlines()
    assert len(lines)==20,f"expected original 345 manifest with 20 items, got {len(lines)}"
    historic=[]
    for line in lines:
        parts=line.split("  ",1)
        assert len(parts)==2,f"bad 345 SHA line: {line}"
        expected,rel=parts
        old=git_blob(BASELINE_345,rel)
        assert digest_bytes(old)==expected,f"historical 345 SHA mismatch at pinned release: {rel}"
        historic.append(rel)
    # The old release's content files remain unchanged. Only these shared live
    # entry points intentionally advance to 346; the 345 SHA itself stays frozen.
    shared={"README.md","zodiac_trend.html","observations/index.html"}
    for rel in historic:
        if rel in shared: continue
        assert (ROOT/rel).read_bytes()==git_blob(BASELINE_345,rel),f"historical artifact was changed: {rel}"
    assert manifest.read_bytes()==git_blob(BASELINE_345,"observations/2026345.sha256")
    return {"baseline_commit":BASELINE_345,"historical_345_manifest_entries":len(lines),
            "historical_345_files_preserved":len(historic)-len(shared),
            "shared_current_files_advanced":sorted(shared)}


def validate():
    rows=read_csv(OBS/"2026346-all7-draws.csv")
    audit=read_csv(OBS/"2026346-user-input-audit.csv")
    fields=["period","date","source",*(f"ball_{i}" for i in range(1,8)),
            *(f"zodiac_{i}" for i in range(1,8)),"distinct_zodiacs","repeat_extra_balls"]
    assert len(rows)==1076 and rows[0]["period"]=="2024001" and rows[-1]["period"]=="2026345"
    assert list(rows[0])==fields
    assert len({r["period"] for r in rows})==1076
    assert [int(r["period"]) for r in audit]==list(range(2026337,2026346))
    counts=Counter(r["source"] for r in rows)
    expected_counts={"local_csv_mixed_source_unverified":1067,
                     "user_provided_unverified":4,
                     "user_provided_screenshot_unverified":5}
    assert counts==expected_counts,counts
    by={int(r["period"]):r for r in rows}
    for r in rows:
        balls=[int(r[f"ball_{i}"]) for i in range(1,8)]
        zs=[r[f"zodiac_{i}"] for i in range(1,8)]
        assert len(balls)==len(zs)==7 and all(1<=n<=49 for n in balls)
        assert all(z in Z for z in zs)
        assert int(r["distinct_zodiacs"])==len(set(zs))
        assert int(r["repeat_extra_balls"])==7-len(set(zs))
        if int(r["period"])>=2026048:
            assert [MAP[n] for n in balls]==zs,f"2026 map mismatch at {r['period']}"
    # Prior published observations are byte-for-byte retained, then the one
    # screenshot scenario for 345 is appended with no invented date.
    old=read_csv(OBS/"2026345-all7-draws.csv")
    assert len(old)==1075 and old[-1]["period"]=="2026344"
    assert rows[:-1]==old,"the frozen 345 baseline rows were changed"
    new=by[2026345]
    assert new["date"]=="" and new["source"]=="user_provided_screenshot_unverified"
    balls345=[1,37,23,39,21,30,46]
    zods345=["馬","馬","猴","龍","狗","牛","鷄"]
    assert [int(new[f"ball_{i}"]) for i in range(1,8)]==balls345
    assert [new[f"zodiac_{i}"] for i in range(1,8)]==zods345
    assert int(new["distinct_zodiacs"])==6 and int(new["repeat_extra_balls"])==1
    for r in rows:
        if 2026341<=int(r["period"])<=2026345:
            assert r["date"]=="" and r["source"]=="user_provided_screenshot_unverified"
    old_audit=read_csv(OBS/"2026345-user-input-audit.csv")
    assert audit[:-1]==old_audit,"prior user-input audit rows were changed"
    assert len(audit)==9 and audit[-1]["date_shown"]=="not visible"
    assert audit[-1]["source_status"]=="user screenshot / unverified"
    assert [audit[-1][f"ball_{i}"] for i in range(1,7)]==["01","37","23","39","21","30"]
    assert audit[-1]["ball_7_special"]=="46" and audit[-1]["zodiac_7_special"]=="鷄"

    # Independently recompute all adjacent non-overlapping window rows.
    expected_ledger=[]
    for n in WINDOWS:
        current=rows[-n:]; previous=rows[-2*n:-n]
        cb=Counter(r[f"zodiac_{i}"] for r in current for i in range(1,8))
        ca=Counter(z for r in current for z in {r[f"zodiac_{i}"] for i in range(1,8)})
        pb=Counter(r[f"zodiac_{i}"] for r in previous for i in range(1,8))
        pa=Counter(z for r in previous for z in {r[f"zodiac_{i}"] for i in range(1,8)})
        current_user=sum(r["source"]!="local_csv_mixed_source_unverified" for r in current)
        previous_user=sum(r["source"]!="local_csv_mixed_source_unverified" for r in previous)
        for z in Z:
            expected_ledger.append({
              "window_draws":str(n),"current_start":current[0]["period"],"current_end":current[-1]["period"],
              "previous_start":previous[0]["period"],"previous_end":previous[-1]["period"],"zodiac":z,
              "current_ball_count":str(cb[z]),"current_appearance_periods":str(ca[z]),
              "previous_ball_count":str(pb[z]),"previous_appearance_periods":str(pa[z]),
              "delta_ball_count":str(cb[z]-pb[z]),"delta_appearance_periods":str(ca[z]-pa[z]),
              "current_user_or_screenshot_rows":str(current_user),
              "previous_user_or_screenshot_rows":str(previous_user),
            })
    ledger=read_csv(OBS/"2026346-zodiac-ledger.csv")
    assert ledger==expected_ledger and len(ledger)==84,"window ledger does not independently reproduce"
    ledger_by={(int(r["window_draws"]),r["zodiac"]):r for r in ledger}
    totals_ball=Counter(r[f"zodiac_{i}"] for r in rows for i in range(1,8))
    totals_period=Counter(z for r in rows for z in {r[f"zodiac_{i}"] for i in range(1,8)})

    analysis=(OBS/"2026346-analysis.md").read_text(encoding="utf-8")
    lines=analysis.splitlines()
    current_header="|生肖|近5球数/出镜期|近10球数/出镜期|近20球数/出镜期|近35球数/出镜期|近45球数/出镜期|近100球数/出镜期|近250球数/出镜期|全史球数/出镜期|"
    current_table=table_after(lines,current_header)
    assert len(current_table)==12
    for r in current_table:
        z=r[0]
        assert z in Z and len(r)==9
        wanted=[f"{ledger_by[(n,z)]['current_ball_count']}/{ledger_by[(n,z)]['current_appearance_periods']}" for n in WINDOWS]
        wanted.append(f"{totals_ball[z]}/{totals_period[z]}")
        assert r[1:]==wanted,f"analysis frequency table mismatch for {z}"
    assert {r[0] for r in current_table}==set(Z)
    delta_header="|生肖|Δ近5球/出镜期|Δ近10球/出镜期|Δ近20球/出镜期|Δ近35球/出镜期|Δ近45球/出镜期|Δ近100球/出镜期|Δ近250球/出镜期|"
    delta_table=table_after(lines,delta_header)
    assert len(delta_table)==12
    for r in delta_table:
        z=r[0]
        wanted=[f"{int(ledger_by[(n,z)]['delta_ball_count']):+d}/{int(ledger_by[(n,z)]['delta_appearance_periods']):+d}" for n in WINDOWS]
        assert r[1:]==wanted,f"analysis delta table mismatch for {z}"

    # Check the saved historical plans and strictly separate absent forecasts.
    old_settlement=read_csv(OBS/"2026345-plan-settlement.csv")
    settlement=read_csv(OBS/"2026346-plan-settlement.csv")
    assert len(old_settlement)==15 and len(settlement)==21
    assert settlement[:15]==old_settlement,"prior settlements were changed"
    missing=[r for r in settlement if r["target_period"] in {"2026342","2026343","2026344"}]
    assert len(missing)==3 and all(r["settled"]=="False" and r["version"]=="no_saved_predraw_plan_found" for r in missing)
    plan345=read_json(OBS/"2026345-design.json")["proposal"]
    expected_choices={
      "top":[plan345["top_zodiac"]],"pair":plan345["pair_zodiacs"],
      "triple":plan345["triple_zodiacs"],"pool":plan345["universe_zodiacs"],
      "display":plan345["display_zodiacs_in_report_order"],"reserve":plan345["undisplayed_reserve_zodiacs"],
    }
    new_rows=settlement[15:]
    assert [r["slot"] for r in new_rows]==list(expected_choices)
    actual345=set(zods345)
    for r in new_rows:
        key=r["slot"]; choices=expected_choices[key]
        hits=[z for z in choices if z in actual345]
        missed=[z for z in choices if z not in actual345]
        assert r["target_period"]=="2026345" and r["version"]=="345-published-predraw"
        assert r["chosen_zodiacs"]=="、".join(choices)
        assert r["actual_unique_zodiacs"]=="、".join(z for z in Z if z in actual345)
        assert r["hit_zodiacs"]=="、".join(hits) and r["missed_zodiacs"]=="、".join(missed)
        assert int(r["hits"])==len(hits) and int(r["slots"])==len(choices)
        assert r["settled"]=="True" and r["source"]=="user_provided_screenshot_unverified"
    js=read_json(OBS/"2026346-plan-settlement.json")
    assert js["target_period"]==2026346 and js["analysis_cutoff_period"]==2026345 and js["input_rows"]==1076
    assert js["source_counts"]==expected_counts
    assert js["periods"]["2026342"]["predraw_plan_found"] is False
    assert js["periods"]["2026343"]["predraw_plan_found"] is False
    assert js["periods"]["2026344"]["predraw_plan_found"] is False
    p345=js["periods"]["2026345"]
    assert p345["balls"]==balls345 and p345["zodiacs"]==zods345 and p345["date_shown"] is None
    assert p345["settlement"]["top"]["hit_count"]==1
    assert p345["settlement"]["pair"]["hit_count"]==1
    assert p345["settlement"]["triple"]["hit_count"]==3
    assert p345["settlement"]["pool"]["hit_count"]==5
    assert p345["settlement"]["display"]["hit_count"]==4
    assert p345["settlement"]["reserve"]["hit_count"]==1
    assert p345["actual_number_hits_in_display"]==[21,30,39,46]
    assert p345["actual_number_hits_in_reserve"]==[1,37]
    assert p345["actual_number_outside_pool"]==[23]

    # Verify selected candidate and the 2026 zodiac-to-number map.
    design=read_json(OBS/"2026346-design.json")
    prop=design["proposal"]
    assert design["target_period"]==2026346 and design["analysis_cutoff_period"]==2026345
    assert design["publication_authorized"] is True
    assert prop["universe_zodiacs"]==["狗","鷄","牛","龍","鼠","馬"]
    assert prop["top_zodiac"]=="狗" and prop["pair_zodiacs"]==["鷄","牛"]
    assert prop["triple_zodiacs"]==["鷄","龍","鼠"]
    assert prop["shared_pair_triple_identity"]=="鷄"
    assert prop["display_zodiacs_in_chart_order"]==["狗","鷄","牛","龍","鼠"]
    assert prop["undisplayed_reserve_zodiacs"]==["馬"]
    display=[3,6,7,9,10,15,18,19,21,22,27,30,31,33,34,39,42,43,45,46]
    universe=[1,3,6,7,9,10,13,15,18,19,21,22,25,27,30,31,33,34,37,39,42,43,45,46,49]
    assert prop["display_codes_sorted"]==display and prop["universe_codes_sorted"]==universe
    assert len(display)==20 and len(set(display))==20 and len(universe)==25
    map_codes={"鼠":[7,19,31,43],"牛":[6,18,30,42],"虎":[5,17,29,41],"兔":[4,16,28,40],
      "龍":[3,15,27,39],"蛇":[2,14,26,38],"馬":[1,13,25,37,49],"羊":[12,24,36,48],
      "猴":[11,23,35,47],"鷄":[10,22,34,46],"狗":[9,21,33,45],"豬":[8,20,32,44]}
    assert prop["number_codes_2026_map"]=={z:map_codes[z] for z in prop["universe_zodiacs"]}
    metadata=read_json(OBS/"2026346-manual-audit-metadata.json")
    assert metadata["publication_authorized"] is True and metadata["selected_candidate"]=={
      "universe_zodiacs":["狗","鷄","牛","龍","鼠","馬"],"top_zodiac":"狗","A_zodiac":"鷄","B_zodiac":"牛",
      "C_zodiac":"龍","D_zodiac":"鼠","pair_zodiacs":["鷄","牛"],"triple_zodiacs":["鷄","龍","鼠"],
      "shared_pair_triple_identity":"鷄","display_zodiacs_in_chart_order":["狗","鷄","牛","龍","鼠"],
      "undisplayed_reserve_zodiacs":["馬"]}
    assert metadata["date_conflict"] is True and metadata["session_reference_date"]=="2026-10-13"
    assert metadata["official_source_date_mapping_independently_verified"] is False
    assert metadata["skill_file_found"] is False and metadata["prohibited_deploy_script_executed"] is False
    assert metadata["screenshot_dates_shown"]["2026345"] is None

    # Preserve 341–340 saved-plan aggregate and explicitly exclude unrecorded 342–344.
    saved=read_csv(OBS/"2026341-saved-plan-review.csv")
    assert len(saved)==29
    summary={
      "top":sum(r["top_hit"]=="true" for r in saved),
      "pair_at_least_one":sum(int(r["pair_hit_count"])>0 for r in saved),
      "pair_full":sum(int(r["pair_hit_count"])==int(r["pair_size"]) for r in saved),
      "triple_at_least_one":sum(int(r["triple_hit_count"])>0 for r in saved),
      "triple_full":sum(int(r["triple_hit_count"])==int(r["triple_size"]) for r in saved),
      "pool_hits":sum(int(r["universe_hit_count"]) for r in saved),
      "pool_slots":sum(int(r["universe_size"]) for r in saved),
    }
    assert summary=={"top":18,"pair_at_least_one":25,"pair_full":9,"triple_at_least_one":29,
      "triple_full":1,"pool_hits":93,"pool_slots":172},summary

    # Check the chart's visible data row, manual slot wiring, warning, and history.
    chart=(ROOT/"zodiac_trend.html").read_text(encoding="utf-8")
    data,_=read_chart_data(chart)
    chart_rows=data["rows"]
    assert len(chart_rows)==251 and chart_rows[0][0]==2026095 and chart_rows[-1][0]==2026345
    row_chart=chart_rows[-1]
    assert row_chart==[2026345,"--/--",balls345[:6],[Z.index(z) for z in zods345[:6]],46,Z.index("鷄")]
    dm=re.search(r"const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=",chart,re.S)
    assert dm,"manual chart map not found"
    decisions=json.loads(dm.group(1))
    assert decisions["2026345"]=={"U":[0,1,4,6,9,10],"top":10,"A":9,"B":1,"C":4,"D":0,"top_overlap_mode":"coverage"}
    assert decisions["2026344"]=={"U":[0,1,4,6,9,10],"top":10,"A":1,"B":0,"C":9,"D":4,"top_overlap_mode":"coverage"}
    baseline_chart=git_blob(BASELINE_345,"zodiac_trend.html").decode("utf-8")
    old_data,_=read_chart_data(baseline_chart)
    old_rows={r[0]:r for r in old_data["rows"]}
    new_rows={r[0]:r for r in chart_rows}
    assert all(new_rows[p]==old_rows[p] for p in range(2026095,2026345)),"prior chart rows changed"
    old_dec=json.loads(re.search(r"const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=",baseline_chart,re.S).group(1))
    assert all(decisions[k]==v for k,v in old_dec.items()),"prior chart candidate map changed"
    for text in ("id=\"sourceWarning346\"","2026-12-07至12-10","2026-10-13",
                 "345截图只显示期号、不显示日期","条件性人工方案","observations/2026346-index.html",
                 "人工方案展示 · 346覆盖型·六肖含替补·无摇号"):
        assert text in chart,f"chart disclosure or target label missing: {text}"
    assert "r[0]<=2026345" in chart and "2026345键对应346候选" in chart
    # The dashboard keeps its established layout and controls; only approved
    # data/plan/range/source-scope labels and warning content advance.
    def normalize_chart(s):
        s=re.sub(r"const DATA=\{.*?\}, ZN=DATA\.order","const DATA=<DATA>, ZN=DATA.order",s,flags=re.S)
        s=re.sub(r"const MANUAL_SITE_DECISIONS_V50=\{.*?\};\s*let COLS=","const MANUAL_SITE_DECISIONS_V50=<MANUAL>; let COLS=",s,flags=re.S)
        s=re.sub(r'<small id="h1sub">.*?</small>','<small id="h1sub"><RANGE></small>',s,flags=re.S)
        s=re.sub(r"// Rows .*?\n","// <SOURCE_SCOPE>\n",s)
        s=re.sub(r"const userProvidedManual = .*?;","const userProvidedManual = <SOURCE_SCOPE>;",s)
        s=re.sub(r"// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。.*?\n","// <CURRENT_PLAN>\n",s)
        s=re.sub(r'<div id="sourceWarning\d+"[\s\S]*?</div>\n?','<div id="sourceWarning"><WARNING></div>\n',s)
        s=re.sub(r'人工方案展示 · .*?六肖含替补·无摇号','人工方案展示 · <TARGET>六肖含替补·无摇号',s)
        return s
    assert normalize_chart(chart)==normalize_chart(baseline_chart),"chart changed outside approved release scope"
    css=lambda s:re.findall(r"<style>([\s\S]*?)</style>",s,re.I)
    assert css(chart)==css(baseline_chart),"chart CSS/layout changed"
    base_ids=re.findall(r'\bid="([^"]+)"',baseline_chart)
    current_ids=re.findall(r'\bid="([^"]+)"',chart)
    expected_base_ids=set(base_ids)-{"sourceWarning345"}
    assert expected_base_ids.issubset(current_ids) and set(current_ids)-set(base_ids)=={"sourceWarning346"} and "sourceWarning345" not in current_ids,"dashboard control ids changed"

    # Landing-page disclosures and file links.
    landing=(OBS/"2026346-index.html").read_text(encoding="utf-8")
    obs_index=(OBS/"index.html").read_text(encoding="utf-8")
    root_readme=(ROOT/"README.md").read_text(encoding="utf-8")
    obs_readme=(OBS/"README.md").read_text(encoding="utf-8")
    for text in ("2026-10-13","2026-12-07至12-10","未独立核验","不代表","未找到赛前方案","2026346-build.py","2026346.sha256"):
        assert text in landing,f"landing page caveat/link missing: {text}"
    for text in ("当前346版本","条件性、非官方","来源、日期、号码—生肖映射均未独立认证","342–344"):
        assert text in root_readme,f"root README warning/current version missing: {text}"
    for text in ("346期：341–345逐期复盘","非官方人工候选","号码—生肖映射未独立核验","342–344"):
        assert text in obs_readme,f"observations README warning/current version missing: {text}"
    for text in ("346候选与341–345逐期复盘","345候选与341–344复盘（历史版本；保留）","2026345-index.html"):
        assert text in obs_index,f"observation index/history link missing: {text}"
    assert "2026345-index.html" in root_readme and "2026346-index.html" in root_readme
    stale=["等你确认","先请你确认","未发布","候选仅供确认","不会动线上页面"]
    for label,text in (("analysis",analysis),("landing",landing),("index",obs_index)):
        for phrase in stale:
            assert phrase not in text,f"stale pending-publication wording in {label}: {phrase}"
    required_files=["2026346-index.html","2026346-analysis.md","2026346-design.json","2026346-all7-draws.csv",
      "2026346-user-input-audit.csv","2026346-zodiac-ledger.csv","2026346-plan-settlement.csv",
      "2026346-plan-settlement.json","2026346-manual-audit-metadata.json","2026346-build.py",
      "2026346-verify.py","2026346-frontend-qc.js","2026346-frontend-qc.json"]
    assert all((OBS/p).is_file() for p in required_files)

    # Runtime QC is independent of the static CSV assertions and must be exactly
    # the saved JSON report generated from the checked-in inline dashboard.
    run=subprocess.run(["node",str(OBS/"2026346-frontend-qc.js")],cwd=ROOT,text=True,capture_output=True)
    assert run.returncode==0,run.stderr+run.stdout
    runtime=json.loads(run.stdout)
    saved_runtime=read_json(OBS/"2026346-frontend-qc.json")
    assert runtime==saved_runtime and runtime["status"]=="PASS_STATIC_RUNTIME_DOM_SHIM"
    assert runtime["target"]==2026346 and runtime["range"]==[2026095,2026345]
    assert runtime["manual_346_slots"]["pair"]==[9,1]
    assert runtime["manual_346_slots"]["triple"]==[9,4,0]

    history=verify_historical_345_snapshot()
    return {"status":"PASS_2026346_INDEPENDENT_REVIEW_QC","rows":len(rows),
      "latest_period":int(rows[-1]["period"]),"source_counts":dict(counts),
      "window_rows":len(ledger),"saved_plan_summary":summary,
      "unscored_missing_predraw_periods":[2026342,2026343,2026344],
      "345_settlement":{"top":"1/1","pair":"1/2","triple":"3/3","pool":"5/6","display":"4/5","reserve":"1/1 (not counted in display)"},
      "date_source_mapping_independently_verified":False,"date_conflict_disclosed":True,
      "runtime_qc":runtime,"historical_345_snapshot":history}


def write_or_check_manifest(write=False):
    path=OBS/"2026346.sha256"
    lines=[]
    for rel in sorted(MANIFEST_PATHS):
        p=ROOT/rel
        if not p.is_file(): raise AssertionError(f"SHA manifest input missing: {rel}")
        lines.append(f"{digest(p)}  {rel}")
    expected="\n".join(lines)+"\n"
    if write:
        path.write_text(expected,encoding="utf-8")
    else:
        actual=path.read_text(encoding="utf-8")
        assert actual==expected,"2026346 SHA-256 manifest mismatch"
    return len(lines)


def main():
    ap=argparse.ArgumentParser()
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument("--write-manifest",action="store_true")
    mode.add_argument("--check",action="store_true")
    args=ap.parse_args()
    result=validate()
    result["sha256_manifest_entries"]=write_or_check_manifest(write=args.write_manifest)
    result["manifest_status"]="WROTE_2026346_SHA256" if args.write_manifest else "PASS_2026346_SHA256"
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
