#!/usr/bin/env python3
"""Clarify the earlier noncolumn label; separate unallocated-inside-U from outside-U, before publication."""
from pathlib import Path
import hashlib,json
R=Path('/home/user');A=R/'archive/task306_332_review_333';Q=A/'analysis';P=R/'332期复盘_333期方案与逐期核验.md';X=A/'stage/2026333-index.html';G=R/'scripts/task306_make_333_report.py';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();v=json.loads((Q/'retrospective.json').read_text());rows=[x for x in v['historical_outcomes'] if x['universe_zodiacs'] is not None];assert len(rows)==31 and len(v['historical_outcomes'])==39 and v['reserve_universe_scope']['retained_periods_with_noncolumn_hits']==14
inside=sum(bool(x['reserve_hits']) for x in rows);outside=sum(bool(x['outside_universe_hits']) for x in rows);either=sum(bool(x['reserve_hits'] or x['outside_universe_hits']) for x in rows);assert (inside,outside,either)==(14,31,31)
old1='31份留存盘有明确全集，8份（291—298）全集未知；14期在已知全集中出现非栏目肖。未知全集不能当无替补，非栏目肖不能自动补栏。'
new1='31份留存盘有明确全集，8份（291—298）全集未知。在这31份中，14期前六出现全集内未分配正式栏位的生肖（候补）；31期前六出现全集外生肖，两组可以重叠。未知全集不能当无替补，候补与全集外生肖都不能自动补栏。原始复盘JSON的“noncolumn_hits”字段实指数到的全集内候补，并非所有非栏目肖；本句明确区分。'
old2='31份有明确全集，291—298共8份全集未知；14期有非栏目肖在前六出现，不能自动补栏。'
new2='31份有明确全集，291—298共8份全集未知；14期前六出现全集内未分配正式栏的候补，31期前六出现全集外生肖，两组可重叠，均不能自动补栏。'
before={str(p.relative_to(R)):H(p) for p in (P,X,G)};assert not (Q/'classification_clarification.json').exists()
for p,changes in ((P,[(old1,new1)]),(X,[(old2,new2)]),(G,[(old1,new1),(old2,new2)])):
 s=p.read_text();
 for a,b in changes:assert s.count(a)==1,(str(p),a);s=s.replace(a,b)
 p.write_text(s,encoding='utf8')
out={'status':'PASS_PREPUBLICATION_CLARIFICATION','reason':'The initial report/index and the raw retrospective JSON field used imprecise non-column wording. Fourteen counts only universe-inside unallocated reserve hits; outside-universe hits were separately counted, not excluded from the wider term noncolumn.','retained_records_total':39,'known_universe_records':31,'unknown_universe_records':8,'known_universe_periods_with_unallocated_inside_universe_in_six':inside,'known_universe_periods_with_outside_universe_in_six':outside,'known_universe_periods_with_either_in_six':either,'scope':'Source versions and labels as retained, not source or pre-draw authentication; the two 14 and 31 groups overlap. All counted identities are first-six only and neither type substitutes into a formal column.','before_sha256':before,'after_sha256':{str(p.relative_to(R)):H(p) for p in (P,X,G)},'source_retrospective_sha256_unchanged':H(Q/'retrospective.json'),'target_333_result_queried_or_used':False};(Q/'classification_clarification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps(out,ensure_ascii=False,indent=2))
