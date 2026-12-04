#!/usr/bin/env python3
import csv,json,hashlib,re
from pathlib import Path
p=Path(__file__).resolve().parent; repo=p.parent
with (p/"2026338-display-review.csv").open(encoding="utf-8-sig",newline="") as f: ledger=list(csv.DictReader(f))
with (p/"2026338-zodiac-profile.csv").open(encoding="utf-8-sig",newline="") as f: profile=list(csv.DictReader(f))
design=json.loads((p/"2026338-design.json").read_text(encoding="utf8"))
settle=json.loads((p/"2026338-337-settlement.json").read_text(encoding="utf8"))
html=(p/"2026338-zodiac-trend-at-cc59c67.html").read_text(encoding="utf8")
assert len(ledger)==44 and ledger[-1]["period"]=="2026337"
assert ledger[-1]["first_six_ordered_numbers"]=="48 03 26 33 25 11" and ledger[-1]["special_separate"]=="02蛇"
assert ledger[-1]["single_hit"]=="龍" and ledger[-1]["single_complete"]=="yes"
assert ledger[-1]["pair_hit"]=="蛇" and ledger[-1]["pair_missing"]=="鼠" and ledger[-1]["pair_complete"]=="no"
assert ledger[-1]["triple_hit"]=="蛇" and ledger[-1]["triple_missing"]=="兔 豬" and ledger[-1]["triple_complete"]=="no"
assert [sum(int(r["complete_columns"])==i for r in ledger) for i in range(4)]==[18,21,4,1]
assert len(profile)==12 and len({r["zodiac"] for r in profile})==12
monkey=next(r for r in profile if r["zodiac"]=="猴")
assert monkey["total_first_six_balls"]=="533" and monkey["periods_present_all"]=="453"
assert design["target"]==2026338 and design["proposal"]["single"]=="兔"
assert design["proposal"]["pair"]==["龍","鼠"] and design["proposal"]["triple"]==["龍","蛇","牛"]
assert design["overlap"]["shared_zodiac"]=="龍" and design["proposal"]["reserves"]==[]
assert design["publication_authorized"] and design["input_disclosure"]["338_result_queried_or_used"] is False
assert settle["period"]==2026337 and settle["settlement"]["complete_columns"]==1
assert settle["settlement"]["special_separate_not_counted"] is True
assert "338交叉栏" in html and "338二三共享龍" in html and "337二三共享蛇" not in html
assert "r[0]===2026337" in html and "人工5肖6槽·338交叉栏·无摇号" in html
manual=json.loads(html.split("const MANUAL_SITE_DECISIONS_V50=",1)[1].split(";",1)[0])
assert manual["2026337"]["mode"]=="overlap5" and manual["2026337"]["pair"]==[4,0] and manual["2026337"]["triple"]==[4,5,1]
# SHA256 manifest excludes itself; paths are relative to the repository root.
for line in (p/"2026338.sha256").read_text(encoding="utf8").splitlines():
 h,rel=line.split("  ",1); assert hashlib.sha256((repo/rel).read_bytes()).hexdigest()==h,rel
print(json.dumps({"status":"PASS_338_PUBLIC_RELEASE_CONTENT","ledger_rows":len(ledger),"zodiac_profiles":len(profile),"monkey":{"balls":monkey["total_first_six_balls"],"periods":monkey["periods_present_all"]},"complete_column_distribution_0_to_3":[18,21,4,1],"plan":"single 兔; pair 龍鼠; triple 龍蛇牛; no reserves","shared":"龍","official_337_source_or_date_authenticated":False,"338_result_used":False},ensure_ascii=False))
