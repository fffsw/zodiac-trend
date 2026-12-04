#!/usr/bin/env python3
"""Offline checks for the current 339 seven-ball release bundle.

Run from any directory with: python3 observations/2026339-verify.py
To refresh the release manifest after intentional edits: add --write-sha.
The manifest is relative to the repository root and excludes itself.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MANIFEST = HERE / "2026339.sha256"
MANIFEST_PATHS = [
    "README.md", "index.html", "zodiac_trend.html",
    "observations/README.md", "observations/index.html",
    "observations/2026339-index.html", "observations/2026339-analysis.md",
    "observations/2026339-design.json", "observations/2026339-manual-audit-metadata.json",
    "observations/2026339-all7-draws.csv", "observations/2026339-all7-zodiac-profile.csv",
    "observations/2026339-all7-intersections.csv", "observations/2026339-all7-draw-structure-summary.json",
    "observations/2026339-all7-reanalysis.py", "observations/2026339-frontend-qc.js",
    "observations/2026339-frontend-qc.json", "observations/2026339-verify.py",
    "observations/archive/2026339-v1-sixball/README.md",
    "observations/archive/2026339-v1-sixball/2026339-index.html",
    "observations/archive/2026339-v1-sixball/2026339-analysis.md",
    "observations/archive/2026339-v1-sixball/2026339-design.json",
    "observations/archive/2026339-v1-sixball/2026339-338-settlement.json",
    "observations/archive/2026339-v1-sixball/2026339-tail45-ledger.csv",
    "observations/archive/2026339-v1-sixball/2026339-zodiac-profile.csv",
    "observations/archive/2026339-v1-sixball/2026339-number-route-audit.csv",
    "observations/archive/2026339-v1-sixball/2026339-prev7-overlap.csv",
    "observations/archive/2026339-v1-sixball/2026339-draw-structure-summary.json",
    "observations/archive/2026339-v1-sixball/2026339-manual-audit-metadata.json",
    "observations/archive/2026339-v1-sixball/2026339-verify-v1-sixball.py",
    "observations/archive/2026339-v1-sixball/2026339-frontend-qc.json",
    "observations/archive/2026339-v1-sixball/2026339-v1-sixball-decision.json",
    "observations/archive/2026339-v1-sixball/ORIGINAL-2026339-root-manifest.sha256",
    "observations/archive/2026339-v1-sixball/zodiac_trend-before-all7.html",
]
ZODIAC_ORDER = ["鼠", "牛", "虎", "兔", "龍", "蛇", "馬", "羊", "猴", "鷄", "狗", "豬"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def refresh_manifest():
    lines = []
    for rel in MANIFEST_PATHS:
        path = ROOT / rel
        if not path.is_file():
            raise SystemExit(f"manifest path missing: {rel}")
        lines.append(f"{sha(path)}  {rel}")
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")


def check_manifest():
    if not MANIFEST.exists():
        raise AssertionError("current SHA-256 manifest is missing")
    seen = set()
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected, rel = line.split("  ", 1)
        assert rel not in seen, f"duplicate manifest path: {rel}"
        seen.add(rel)
        path = ROOT / rel
        assert path.is_file(), f"manifest file missing: {rel}"
        assert sha(path) == expected, f"SHA-256 mismatch: {rel}"
    assert seen == set(MANIFEST_PATHS), "manifest path set is incomplete or contains unexpected files"
    return len(seen)


def main():
    if "--write-sha" in sys.argv:
        refresh_manifest()
        print(json.dumps({"status":"WROTE_SHA256_MANIFEST", "entries":len(MANIFEST_PATHS)},ensure_ascii=False))
        return

    # Reproduce generated data products from the bundled 1069-row seven-ball CSV.
    proc = subprocess.run(
        [sys.executable, str(HERE / "2026339-all7-reanalysis.py"), "--check"],
        cwd=ROOT, text=True, capture_output=True, check=True,
    )
    generation_status = json.loads(proc.stdout)

    # Verify source ledger and row-by-row arithmetic; 339 is intentionally absent.
    with (HERE / "2026339-all7-draws.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1069 and rows[0]["period"] == "2024001" and rows[-1]["period"] == "2026338"
    assert sum(r["source"] == "local_csv_mixed_source_unverified" for r in rows) == 1067
    assert [r["period"] for r in rows[-2:]] == ["2026337", "2026338"]
    for r in rows:
        balls = [int(r[f"ball_{i}"]) for i in range(1,8)]
        zods = [r[f"zodiac_{i}"] for i in range(1,8)]
        assert all(1 <= n <= 49 for n in balls) and len(set(balls)) == 7
        assert all(z in ZODIAC_ORDER for z in zods)
        assert int(r["distinct_zodiacs"]) == len(set(zods))
        assert int(r["repeat_extra_balls"]) == 7-len(set(zods))
    assert "2026339" not in {r["period"] for r in rows}

    design = json.loads((HERE / "2026339-design.json").read_text(encoding="utf-8"))
    meta = json.loads((HERE / "2026339-manual-audit-metadata.json").read_text(encoding="utf-8"))
    summary = json.loads((HERE / "2026339-all7-draw-structure-summary.json").read_text(encoding="utf-8"))
    expected = {
        "universe_zodiacs":["鼠","虎","馬","蛇","鷄","狗"],
        "top_zodiac":"狗", "A_zodiac":"蛇", "B_zodiac":"鼠", "C_zodiac":"鷄", "D_zodiac":"馬",
        "pair_zodiacs":["蛇","鼠"], "triple_zodiacs":["蛇","鷄","馬"],
        "unique_display_zodiacs":["狗","蛇","鼠","鷄","馬"], "undisplayed_reserve_zodiacs":["虎"],
    }
    for key, value in expected.items():
        assert design["proposal"][key] == value, f"current JSON proposal mismatch: {key}"
    assert design["analysis_basis"] == "all seven ball positions counted equally; the special-number and special-zodiac labels are presentation-only and carry no separate statistical weight"
    assert design["result_2026339_queried_or_used"] is False
    assert meta["result_2026339_queried_or_used"] is False and meta["publication_authorized"] is True
    assert meta["analysis_basis"].startswith("all seven ball positions carry equal weight")
    assert summary["result_2026339_queried_or_used"] is False
    assert summary["current_candidate"]["universe_code_count_2026_map"] == 25
    assert summary["current_candidate"]["display_code_count_2026_map"] == 21
    assert summary["current_candidate"]["shared_pair_triple_identity"] == "蛇"
    assert summary["recent250_draw_structure"]["distinct_zodiac_count_observed"] == {"1":0,"2":0,"3":0,"4":13,"5":73,"6":128,"7":36}
    assert summary["recent250_draw_structure"]["draws_with_any_repeated_zodiac"] == 214
    recent_pairs = summary["adjacent_period_identity_intersections"]["recent_250_pairs"]
    assert recent_pairs["histogram_0_to_7"] == {"0":3,"1":18,"2":70,"3":90,"4":60,"5":9,"6":0,"7":0}
    assert recent_pairs["three_or_four_count"] == 150
    adjacency = summary["zodiac_ring_adjacency_recent250"]
    assert adjacency["draws_with_at_least_one_adjacent_identity_pair"] == 243
    assert adjacency["mean_adjacent_ring_edges_per_draw"] == 2.536
    assert abs(adjacency["uniform_model_at_least_one_adjacent_pair_probability"] - 0.9714499263474158) < 1e-14

    # The site's 250 rows must match the audit CSV, and its manual decision must be the
    # new all-seven proposal. The front-end now scores and renders every ball equally.
    chart = (ROOT / "zodiac_trend.html").read_text(encoding="utf-8")
    m = re.search(r'const DATA=(\{"rows":.*?\}), ZN=DATA\.order, ALL=DATA\.rows;', chart)
    assert m, "chart DATA not found"
    chart_data = json.loads(m.group(1))
    chart_rows = chart_data["rows"]
    assert len(chart_rows) == 250 and chart_rows[0][0] == 2026089 and chart_rows[-1][0] == 2026338
    audit_by_period = {int(r["period"]):r for r in rows}
    for cr in chart_rows:
        rr = audit_by_period[cr[0]]
        assert [int(rr[f"ball_{i}"]) for i in range(1,7)] == cr[2]
        assert int(rr["ball_7"]) == cr[4]
        assert [ZODIAC_ORDER.index(rr[f"zodiac_{i}"]) for i in range(1,7)] == cr[3]
        assert ZODIAC_ORDER.index(rr["zodiac_7"]) == cr[5]
    m = re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=', chart, re.S)
    assert m, "chart manual-decision object not found"
    manual = json.loads(m.group(1))
    current = manual["2026338"]
    assert current == {"U":[0,2,6,5,9,10],"top":10,"A":5,"B":0,"C":9,"D":6,"top_overlap_mode":"coverage"}
    assert "function commOne(r){const n=[...r[2],r[4]]" in chart
    assert "new Set([...r[3],r[5]])" in chart
    assert "r[2].includes(i)||r[4]===i" in chart
    assert "for(const z of [...r[3],r[5]])cnt[z+1]++" in chart
    assert "const inP=r[2].includes(n), inS=r[4]===n;" in chart
    assert "class=\"dn ${inS?'sp':''}\"" in chart
    assert "class=\"zch sp\" title=\"特码生肖\"" in chart
    assert ".dn.sp{background:#16a34a}" in chart and ".zch.sp{background:#16a34a}" in chart
    assert "class=\"spc\"" in chart and "class=\"zsp\"" in chart
    assert '<div class="entnote">' not in chart, "removed extra bottom note has reappeared"
    assert "339覆盖型·六肖含替补·无摇号" in chart

    # Historical proposal remains visibly distinct and has its own original materials.
    archive = HERE / "archive" / "2026339-v1-sixball"
    old_design = json.loads((archive / "2026339-design.json").read_text(encoding="utf-8"))
    assert old_design["proposal"]["universe"] == ["鼠","兔","龍","蛇","鷄","狗"]
    assert old_design["proposal"]["top"] == "狗"
    assert old_design["proposal"]["A"] == "鼠" and old_design["proposal"]["B"] == "蛇"
    assert old_design["proposal"]["C"] == "鷄" and old_design["proposal"]["D"] == "龍"
    assert old_design["proposal"]["reserve"] == ["兔"]
    assert "历史存档" in (archive / "2026339-index.html").read_text(encoding="utf-8")
    assert "历史档案" in (archive / "README.md").read_text(encoding="utf-8")

    # Current public navigation and disclosure must lead to the new version.
    current_page = (HERE / "2026339-index.html").read_text(encoding="utf-8")
    obs_index = (HERE / "index.html").read_text(encoding="utf-8")
    obs_readme = (HERE / "README.md").read_text(encoding="utf-8")
    analysis = (HERE / "2026339-analysis.md").read_text(encoding="utf-8")
    root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for text in [current_page, obs_index, obs_readme, analysis, root_readme]:
        assert "七球" in text
        assert "未核验" in text or "未独立核验" in text or "not independently" in text
        assert "不保证" in text or "不能证明" in text or "not" in text.lower()
    assert "339开奖结果未查询或使用" in current_page
    assert "archive/2026339-v1-sixball" in current_page
    assert "前六球结算，第七球单独保存" not in obs_index

    # Re-run the actual inline chart script in a minimal DOM shim if Node is installed.
    node_status = "SKIPPED_NODE_NOT_INSTALLED"
    node = shutil.which("node")
    if node:
        proc = subprocess.run([node, str(HERE / "2026339-frontend-qc.js")], cwd=ROOT,
                              text=True, capture_output=True, check=True)
        runtime = json.loads(proc.stdout)
        assert runtime["status"] == "PASS_STATIC_RUNTIME_DOM_SHIM"
        assert runtime["ball_338_indicators"] == {
            "sum":180,"odd":2,"even":5,"r0":2,"r1":4,"r2":1,
            "sp":42,"sz":1,"zodCount":6,"repeatExtras":1,
        }
        assert runtime["restored_special_display"]["number_markers"] == "green"
        assert runtime["restored_special_display"]["zodiac_markers"] == "green"
        assert runtime["manual_339_slots"]["pair"] == [5,0]
        node_status = runtime["status"]
    qc = json.loads((HERE / "2026339-frontend-qc.json").read_text(encoding="utf-8"))
    assert qc["status"] == "PASS_STATIC_RUNTIME_DOM_SHIM"

    manifest_entries = check_manifest()
    result = {
        "status":"PASS_339_ALL7_RELEASE_CONTENT",
        "data_rows":len(rows),
        "site_rows":len(chart_rows),
        "current_plan":"六肖鼠虎馬蛇鷄狗；top狗；A蛇/B鼠/C鷄/D馬；二蛇鼠；三蛇鷄馬；虎为未展示替补",
        "recent250_repeat_draws":"214/250",
        "recent250_pairs_3_or_4_identity_overlap":"150/250",
        "recent250_zodiac_ring_adjacency":"243/250",
        "frontend_runtime_qc":node_status,
        "sha_manifest_entries":manifest_entries,
        "result_2026339_queried_or_used":False,
        "historical_six_ball_plan_archived":True,
        "external_source_authentication":False,
    }
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
