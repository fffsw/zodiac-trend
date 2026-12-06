#!/usr/bin/env python3
import csv, hashlib, json, re
from pathlib import Path
p=Path(__file__).resolve().parent; repo=p.parent
html=(repo/'zodiac_trend.html').read_text(encoding='utf8')
obs=(p/'2026339-index.html').read_text(encoding='utf8')
readme=(p/'README.md').read_text(encoding='utf8')
idx=(p/'index.html').read_text(encoding='utf8')
# Parse rolling site dataset and the current manual decision.
data=json.loads(html.split('const DATA=',1)[1].split(', ZN=DATA.order',1)[0])
assert len(data['rows'])==250 and data['rows'][0][0]==2026089 and data['rows'][-1][0]==2026338
r=data['rows'][-1]
assert r==[2026338,'--/--',[2,22,19,9,46,40],[5,9,0,10,9,3],42,1]
manual=json.loads(html.split('const MANUAL_SITE_DECISIONS_V50=',1)[1].split(';',1)[0])
d=manual['2026338']
assert d=={'U':[0,3,4,5,9,10],'top':10,'A':0,'B':5,'C':9,'D':4,'top_overlap_mode':'coverage'}
assert len(d['U'])==6 and len(set(d['U']))==6 and d['top'] not in [d['A'],d['B'],d['C'],d['D']]
assert d['A'] in d['U'] and d['B'] in d['U'] and d['C'] in d['U'] and d['D'] in d['U']
assert '2026338' in html and '339覆盖型' in html
assert '339二三共享鼠' in html
# Confirm source disclosure and no 339 result use are explicit in the public assets.
for t in ['338为用户提供','未独立核验','非官方','339开奖结果未查询或使用']:
    assert t in obs, t
for t in ['339','非官方','339结果未查询或使用']:
    assert t in readme, t
assert '339' in idx
# Ensure the 339 ledger covers exactly 45 historical issues through 338.
with (p/'2026339-tail45-ledger.csv').open(encoding='utf-8-sig',newline='') as f: ledger=list(csv.DictReader(f))
assert len(ledger)==45
periods=[int(x['period']) for x in ledger]
assert periods[0]==2026294 and periods[-1]==2026338
# Validate published design and settlement JSON.
design=json.loads((p/'2026339-design.json').read_text(encoding='utf8'))
assert design['target']==2026339 and design['input_period']==2026338
assert design['status']=='USER_CONFIRMED_339_NONOFFICIAL_OBSERVATION_NOT_PREDRAW'
assert design['formal_preregistration'] is False and design['339_result_queried_or_used'] is False
settle=json.loads((p/'2026339-338-settlement.json').read_text(encoding='utf8'))
assert settle['period']==2026338 and settle['settlement']['complete_columns']==1
assert settle['settlement']['seventh_not_counted'] is True
# Check release manifest entries; manifest excludes itself.
for line in (p/'2026339.sha256').read_text(encoding='utf8').splitlines():
    h,rel=line.split('  ',1)
    assert hashlib.sha256((repo/rel).read_bytes()).hexdigest()==h,rel
print(json.dumps({'status':'PASS_338_INPUT_339_NONOFFICIAL_DISPLAY','site_rows':len(data['rows']),'range':[data['rows'][0][0],data['rows'][-1][0]],'target':2026339,'record_period':2026338,'339_result_queried_or_used':False,'formal_preregistration':False,'source_authentication':False},ensure_ascii=False))
