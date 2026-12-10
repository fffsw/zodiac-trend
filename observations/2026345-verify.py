#!/usr/bin/env python3
"""Independent offline validation for the 2026345 nonofficial review package."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/"observations"
Z=["鼠","牛","虎","兔","龍","蛇","馬","羊","猴","鷄","狗","豬"]
MAP={1:"馬",2:"蛇",3:"龍",4:"兔",5:"虎",6:"牛",7:"鼠",8:"豬",9:"狗",10:"鷄",11:"猴",12:"羊",
13:"馬",14:"蛇",15:"龍",16:"兔",17:"虎",18:"牛",19:"鼠",20:"豬",21:"狗",22:"鷄",23:"猴",24:"羊",
25:"馬",26:"蛇",27:"龍",28:"兔",29:"虎",30:"牛",31:"鼠",32:"豬",33:"狗",34:"鷄",35:"猴",36:"羊",
37:"馬",38:"蛇",39:"龍",40:"兔",41:"虎",42:"牛",43:"鼠",44:"豬",45:"狗",46:"鷄",47:"猴",48:"羊",49:"馬"}
WINDOWS=(5,10,20,35,45,100,250)
MANIFEST_PATHS=[
    "README.md","zodiac_trend.html","observations/index.html",
    "observations/2026345-index.html","observations/2026345-analysis.md",
    "observations/2026345-all7-draws.csv","observations/2026345-user-input-audit.csv",
    "observations/2026345-zodiac-ledger.csv","observations/2026345-plan-settlement.csv",
    "observations/2026345-v2-fixed-list-stress.csv","observations/2026345-plan-settlement.json",
    "observations/2026345-design.json","observations/2026345-manual-audit-metadata.json",
    "observations/2026345-build.py","observations/2026345-frontend-qc.js",
    "observations/2026345-frontend-qc.json","observations/2026345-verify.py",
    "observations/2026341-index.html","observations/2026341-saved-plan-review.csv",
    "observations/2026341.sha256",
]


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_manifest(write=False):
    path=OBS/"2026345.sha256"
    lines=[]
    for rel in sorted(MANIFEST_PATHS):
        p=ROOT/rel
        if not p.is_file(): raise AssertionError(f"manifest input missing: {rel}")
        lines.append(f"{digest(p)}  {rel}")
    expected="\n".join(lines)+"\n"
    if write:
        path.write_text(expected,encoding="utf-8")
    else:
        actual=path.read_text(encoding="utf-8")
        assert actual==expected,"SHA-256 manifest mismatch"
    return len(lines)


def validate():
    rows=read_csv(OBS/"2026345-all7-draws.csv")
    audit=read_csv(OBS/"2026345-user-input-audit.csv")
    assert len(rows)==1075 and rows[0]["period"]=="2024001" and rows[-1]["period"]=="2026344"
    assert len({r["period"] for r in rows})==1075
    assert [int(r["period"]) for r in audit]==list(range(2026337,2026345))
    source_counts=Counter(r["source"] for r in rows)
    assert source_counts=={"local_csv_mixed_source_unverified":1067,
                           "user_provided_unverified":4,
                           "user_provided_screenshot_unverified":4},source_counts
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
    # Verify unchanged pre-341 history against the published frozen base.
    base=read_csv(OBS/"2026341-all7-draws.csv")
    assert len(base)==1071 and base[-1]["period"]=="2026340"
    # The issue sequence resets by year, so compare the preserved base by period key.
    base_by={int(r["period"]):r for r in base}
    assert len(base_by)==1071
    for p,old in base_by.items():
        new=by[p]
        assert [new[f"ball_{i}"] for i in range(1,8)]==[old[f"ball_{i}"] for i in range(1,8)]
        assert [new[f"zodiac_{i}"] for i in range(1,8)]==[old[f"zodiac_{i}"] for i in range(1,8)]
        assert new["source"]==old["source"] and new["date"]==old["date"]
    # The screenshot-supplied rows intentionally keep dates blank in the chart/source table.
    for p in range(2026341,2026345):
        assert by[p]["source"]=="user_provided_screenshot_unverified" and by[p]["date"]==""

    # Independently reproduce the seven multi-window rows per zodiac.
    expected=[]
    for n in WINDOWS:
        cur=rows[-n:]; prev=rows[-2*n:-n]
        cb=Counter(z for r in cur for z in (r[f"zodiac_{i}"] for i in range(1,8)))
        ca=Counter(z for r in cur for z in {r[f"zodiac_{i}"] for i in range(1,8)})
        pb=Counter(z for r in prev for z in (r[f"zodiac_{i}"] for i in range(1,8)))
        pa=Counter(z for r in prev for z in {r[f"zodiac_{i}"] for i in range(1,8)})
        for z in Z:
            expected.append((str(n),cur[0]["period"],cur[-1]["period"],prev[0]["period"],prev[-1]["period"],z,
                             cb[z],ca[z],pb[z],pa[z],cb[z]-pb[z],ca[z]-pa[z]))
    ledger=read_csv(OBS/"2026345-zodiac-ledger.csv")
    assert len(ledger)==len(expected)==84
    for r,e in zip(ledger,expected):
        actual=(r["window_draws"],r["current_start"],r["current_end"],r["previous_start"],r["previous_end"],r["zodiac"],
                int(r["current_ball_count"]),int(r["current_appearance_periods"]),int(r["previous_ball_count"]),
                int(r["previous_appearance_periods"]),int(r["delta_ball_count"]),int(r["delta_appearance_periods"]))
        assert actual==e,(actual,e)
    # Every zodiac in both Markdown tables must agree with the independent CSV ledger.
    analysis=(OBS/"2026345-analysis.md").read_text(encoding="utf-8")
    md_lines=analysis.splitlines()
    def table_after(heading):
        at=md_lines.index(heading)+1
        table=[]
        for line in md_lines[at:]:
            if not line.startswith("|"):
                if table: break
                continue
            cells=[c.strip() for c in line.strip().strip("|").split("|")]
            if cells and all(set(c)<=set("-:") for c in cells): continue
            table.append(cells)
        return table
    count_table=table_after("### 当前计数（球数／出镜期）")
    assert len(count_table)==13 and count_table[0][0]=="生肖"
    all_balls=Counter(z for r in rows for z in (r[f"zodiac_{i}"] for i in range(1,8)))
    all_periods=Counter(z for r in rows for z in {r[f"zodiac_{i}"] for i in range(1,8)})
    ledger_by={(int(r["window_draws"]),r["zodiac"]):r for r in ledger}
    for line in count_table[1:]:
        z=line[0]
        assert z in Z and len(line)==9
        values=[tuple(map(int,x.split("/"))) for x in line[1:8]]+[(all_balls[z],all_periods[z])]
        expected_values=[(int(ledger_by[(n,z)]["current_ball_count"]),int(ledger_by[(n,z)]["current_appearance_periods"])) for n in WINDOWS]+[(all_balls[z],all_periods[z])]
        assert values==expected_values,f"Markdown current counts mismatch for {z}: {values} != {expected_values}"
    assert {r[0] for r in count_table[1:]}==set(Z)
    delta_table=table_after("### 对紧邻前窗的球数变化 Δ")
    assert len(delta_table)==13 and delta_table[0][0]=="生肖"
    for line in delta_table[1:]:
        z=line[0]
        vals=[int(x) for x in line[1:]]
        exp=[int(ledger_by[(n,z)]["delta_ball_count"]) for n in WINDOWS]
        assert len(vals)==7 and vals==exp,f"Markdown deltas mismatch for {z}"
    monkey={r["window_draws"]:r for r in ledger if r["zodiac"]=="猴"}
    assert {n:int(monkey[str(n)]["delta_ball_count"]) for n in WINDOWS}=={5:0,10:-4,20:3,35:-7,45:-7,100:-9,250:-28}

    # Check saved-plan file counts and the manually calculated 341 settlement.
    old_plans=read_csv(OBS/"2026341-saved-plan-review.csv")
    assert len(old_plans)==29
    summary={
        "top":sum(r["top_hit"]=="true" for r in old_plans),
        "pair_at_least_one":sum(int(r["pair_hit_count"])>0 for r in old_plans),
        "pair_full":sum(int(r["pair_hit_count"])==int(r["pair_size"]) for r in old_plans),
        "triple_at_least_one":sum(int(r["triple_hit_count"])>0 for r in old_plans),
        "triple_full":sum(int(r["triple_hit_count"])==int(r["triple_size"]) for r in old_plans),
        "pool_hit_slots":sum(int(r["universe_hit_count"]) for r in old_plans),
        "pool_slots":sum(int(r["universe_size"]) for r in old_plans),
    }
    assert summary=={"top":18,"pair_at_least_one":25,"pair_full":9,"triple_at_least_one":29,
                     "triple_full":1,"pool_hit_slots":93,"pool_slots":172},summary
    actual341={by[2026341][f"zodiac_{i}"] for i in range(1,8)}
    assert actual341=={"鼠","牛","兔","馬","鷄"}
    assert sum(z in actual341 for z in ["鼠"])==1
    assert sum(z in actual341 for z in ["牛","虎"])==1
    assert sum(z in actual341 for z in ["牛","猴","兔"])==2

    settlements=read_csv(OBS/"2026345-plan-settlement.csv")
    unknown=[r for r in settlements if r["target_period"] in {"2026342","2026343","2026344"}]
    assert len(unknown)==3 and all(r["settled"]=="False" and r["version"]=="no_saved_predraw_plan_found" for r in unknown)
    stress=read_csv(OBS/"2026345-v2-fixed-list-stress.csv")
    assert [(int(r["v2_pool_hit_count"]),int(r["v2_display_hit_count"])) for r in stress]==[(3,3),(4,3),(1,1),(3,2)]
    assert [r["is_predraw_settlement"] for r in stress]==["True","False","False","False"]

    design=json.loads((OBS/"2026345-design.json").read_text(encoding="utf-8"))
    proposal=design["proposal"]
    assert design["target_period"]==2026345 and design["analysis_cutoff_period"]==2026344
    assert proposal["universe_zodiacs"]==["鼠","牛","龍","馬","鷄","狗"]
    assert proposal["top_zodiac"]=="狗" and proposal["pair_zodiacs"]==["牛","鼠"]
    assert proposal["triple_zodiacs"]==["牛","鷄","龍"] and proposal["undisplayed_reserve_zodiacs"]==["馬"]
    codes=proposal["display_codes_sorted"]
    assert len(codes)==20 and len(set(codes))==20 and codes==sorted(codes)
    assert codes==[3,6,7,9,10,15,18,19,21,22,27,30,31,33,34,39,42,43,45,46]
    metadata=json.loads((OBS/"2026345-manual-audit-metadata.json").read_text(encoding="utf-8"))
    assert metadata["publication_authorized"] is True and metadata["date_conflict"] is True
    assert metadata["official_source_date_mapping_and_predraw_status_independently_verified"] is False
    assert metadata["screenshot_dates_shown"]["2026344"]=="2026-12-10"

    # Source/history caveats and release links must remain visible in both pages.
    analysis=(OBS/"2026345-analysis.md").read_text(encoding="utf-8")
    page=(OBS/"2026345-index.html").read_text(encoding="utf-8")
    index=(OBS/"index.html").read_text(encoding="utf-8")
    chart=(ROOT/"zodiac_trend.html").read_text(encoding="utf-8")
    for text in ("2026-10-13","2026-12-07","猴","没有找到342、343、344各自的开奖前方案","29条方案核对表"):
        assert text in analysis,f"analysis disclosure missing {text}"
    for text in ("2026-10-13","2026-12-07","狗 · 鼠 · 牛 · 鷄 · 龍","342–344未找到赛前保存方案"):
        assert text in page,f"index page disclosure missing {text}"
    assert "2026345-index.html" in index and "日期留空" in index
    assert "2026094–2026344" in chart and "手工未核验" in chart
    assert 'id="sourceWarning345"' in chart and "2026-12-07至12-10" in chart
    assert "人工方案展示 · 345覆盖型·六肖含替补·无摇号" in chart

    # Guard the historic dashboard layout: only data, plan, date/source scope,
    # target label, and a clearly disclosed warning may change.
    baseline=(OBS/"archive/2026340-v1-all7/zodiac_trend-before-341.html").read_text(encoding="utf-8")
    def normalized(s):
        s=re.sub(r"const DATA=\{.*?\}, ZN=DATA\.order", "const DATA=<DATA>, ZN=DATA.order", s, flags=re.S)
        s=re.sub(r"const MANUAL_SITE_DECISIONS_V50=\{.*?\};\s*let COLS=", "const MANUAL_SITE_DECISIONS_V50=<MANUAL>; let COLS=", s, flags=re.S)
        s=re.sub(r'<small id="h1sub">.*?</small>', '<small id="h1sub"><RANGE></small>', s, flags=re.S)
        s=re.sub(r"// (?:User-provided manual rows|Rows) .*?\n", "// <SOURCE_SCOPE>\n", s)
        s=re.sub(r"const userProvidedManual = .*?;", "const userProvidedManual = <SOURCE_SCOPE>;", s)
        s=re.sub(r"// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。.*?\n", "// <CURRENT_PLAN>\\n", s)
        s=re.sub(r'<div id="sourceWarning345"[\s\S]*?</div>\n?', '', s)
        s=re.sub(r'人工方案展示 · .*?六肖含替补·无摇号', '人工方案展示 · <TARGET>六肖含替补·无摇号', s)
        return s
    assert normalized(chart)==normalized(baseline),"dashboard changed outside approved data/plan/source notice scope"
    css=lambda s:re.findall(r"<style>([\s\S]*?)</style>",s,re.I)
    assert css(chart)==css(baseline),"dashboard CSS/layout changed"
    base_ids=re.findall(r'\bid="([^"]+)"',baseline)
    current_ids=re.findall(r'\bid="([^"]+)"',chart)
    assert set(base_ids).issubset(current_ids) and set(current_ids)-set(base_ids)=={"sourceWarning345"},"dashboard controls changed beyond source warning"

    # Run the exact inline dashboard runtime under the release's minimal DOM shim.
    p=subprocess.run(["node",str(OBS/"2026345-frontend-qc.js")],cwd=ROOT,text=True,capture_output=True)
    if p.returncode: raise AssertionError("frontend QC failed: "+p.stderr+p.stdout)
    runtime=json.loads(p.stdout)
    assert runtime["status"]=="PASS_STATIC_RUNTIME_DOM_SHIM" and runtime["target"]==2026345
    return {"status":"PASS_2026345_INDEPENDENT_REVIEW_QC",
            "rows":len(rows),"latest_period":int(rows[-1]["period"]),"source_counts":dict(source_counts),
            "windows":len(ledger),"monkey_deltas":{n:int(monkey[str(n)]["delta_ball_count"]) for n in WINDOWS},
            "saved_plan_summary":summary,"screenshot_rows_unverified":4,
            "date_conflict_disclosed":True,"dashboard_runtime":runtime}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--write-manifest",action="store_true")
    ap.add_argument("--check",action="store_true")
    args=ap.parse_args()
    result=validate()
    manifest_count=check_manifest(write=args.write_manifest)
    if args.check and args.write_manifest: raise SystemExit("choose either --check or --write-manifest")
    result["sha256_manifest_entries"]=manifest_count
    if args.write_manifest:
        result["manifest_status"]="WROTE_2026345_SHA256"
    else:
        result["manifest_status"]="PASS_2026345_SHA256"
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
