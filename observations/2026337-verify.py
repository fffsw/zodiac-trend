#!/usr/bin/env python3
import csv,hashlib,json,math
from pathlib import Path
p=Path(__file__).resolve().parent
with (p/"2026337-display-review.csv").open(encoding="utf-8-sig",newline="") as f:r=list(csv.DictReader(f))
assert len(r)==43 and r[-1]["period"]=="2026336"
assert r[-1]["first_six_ordered_numbers"]=="33 25 17 42 07 46" and r[-1]["special_separate"]=="02蛇"
assert (r[-1]["single_missing"],r[-1]["pair_hit"],r[-1]["pair_complete"],r[-1]["triple_hit"],r[-1]["complete_columns"])==("蛇","狗 鷄","yes","虎","1")
with (p/"2026337-design.json").open(encoding="utf-8") as f:d=json.load(f)
assert d["target"]==2026337 and d["single"]=="龍" and d["pair"]==["蛇","鼠"] and d["triple"]==["蛇","兔","豬"]
assert d["overlap"]["shared_zodiac"]=="蛇" and d["unique_formal_sign_count"]==5 and d["reserves"]==[]
with (p/"2026337-zodiac-profile.csv").open(encoding="utf-8-sig",newline="") as f:z=list(csv.DictReader(f))
assert len(z)==12 and len({x["zodiac"] for x in z})==12
counts=[sum(int(x["complete_columns"])==i for x in r) for i in range(4)]
assert counts==[18,20,4,1]
print(json.dumps({"status":"PASS_OFFLINE_337_RELEASE_CONTENT","rows":len(r),"zodiac_profiles":len(z),"complete_columns_0_to_3":counts,"official_source_or_predraw":"not authenticated","target_337_result_used":False},ensure_ascii=False))
