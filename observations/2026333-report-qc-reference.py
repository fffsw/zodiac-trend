#!/usr/bin/env python3
"""Independently check the 332 review and 333 report/index against the audit artifacts."""
from pathlib import Path
from html import escape
import hashlib,json,re
R=Path('/home/user');A=R/'archive/task306_332_review_333';Q=A/'analysis';S=A/'stage';I=A/'input';B=A/'before';P=R/'332期复盘_333期方案与逐期核验.md';X=S/'2026333-index.html';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text());r=J(Q/'retrospective.json');a=J(Q/'candidate_audit.json');u=J(I/'user-332-image-transcription.json');choice=J(I/'user-333-structure-selection.json');cls=J(Q/'classification_clarification.json');t=P.read_text();h=X.read_text();checks=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 checks.append(m)
ck(J(Q/'candidate_independent_qc.json')['status']==J(Q/'review_independent_qc.json')['status']=='PASS' and H(Q/'candidate_audit.json')==J(Q/'candidate_independent_qc.json')['audit_sha256'] and H(Q/'retrospective.json')==J(Q/'review_independent_qc.json')['retrospective_sha256'],'independent candidate and retrospective artifacts match their pass receipts')
ck(H(I/'user-332-screenshot.png')==H(R/'uploads/image-3.png')==u['input_screenshot_sha256'] and choice['selected_option_id']=='fully_disjoint' and not a['target_333_result_queried_or_used'],'screenshot and explicit user structure selection preserved; no 333 outcome')
for s in ['22鷄、07鼠、16兔、09狗、35猴、42牛','第七为**13馬**','截图不是独立官方认证','330、329的球次仍按顺序推定','没有查询或使用333结果，但不能据此证明赛前','无法保证命中或收益','单馬0/1、二虎牛1/2缺虎、三虎鷄羊1/3缺虎羊','331缺狗使二狗牛、三狗兔蛇同断','332换成虎后缺虎','二狗牛2/2','它不是332实际发布案','4个1栏、12个零栏','六个正式生肖互不重叠，不设替补','**狗、蛇**','**龍、兔、豬**','只保留馬','狗、兔2肖','不是因为连续两次13馬在第七','不等于不会双断或零栏','无0路时','无1路时','无2路时','必要条件','13,983,816','38.5598%','0.3295%','37.7588%','0.0366%','80.6007%','79.5069%','不是实际胜率、预测优势或收益保证','旧案零栏**10／12／15**次，新案**11／12／15**次','JJ03为**9／11／15**次','21.8859%','12.0158%','不是盲测','21个相关结构并非21次独立试验','**17／17／4／1**','319、322、324是结果已知后的事后重建','31份留存盘有明确全集','14期前六出现全集内未分配正式栏位的生肖','31期前六出现全集外生肖','字段实指数到的全集内候补','本地核验ZIP与部分本地分析目录在当前工作区快照缺失']:
 ck(s in t,'report discloses '+s)
for s in ['单馬、二狗蛇、三龍兔豬','没有替补','单馬0/1、二虎牛1/2缺虎、三虎鷄羊1/3缺虎羊','13馬是第七','331缺狗、332缺虎','不是实际332发布','新333案事后套332仍零栏','无0路','无1路','无2路','37.7588%','0.0366%','JJ03为9／11／15次','不是盲测','39份混合来源留存盘','17／17／4／1','319、322、324是事后重建','14期前六出现全集内未分配正式栏的候补','31期前六出现全集外生肖','不能保证命中或收益']:
 ck(s in h,'index discloses '+s)
def cell(s):return f"{''.join(s['required'])} {s['present_count']}/{s['needed_count']}（中{''.join(s['present']) or '—'}；缺{''.join(s['missing']) or '—'}）"
for group in (r['historical_outcomes'],r['unpublished_reconstructions']):
 for x in group:
  row='<tr><td>'+str(x['period']%1000)+'</td>'+''.join('<td>'+escape(cell(v))+'</td>' for v in x['slots'])+'<td>'+str(x['complete_columns'])+'</td></tr>';ck(h.count(row)==1,f"HTML {x['period']} exact per-column hits/misses")
  frag=' | '+' | '.join(cell(v) for v in x['slots'])+' | '+str(x['complete_columns'])+' |';ck(any(line.startswith('| '+str(x['period']%1000)+' |') and line.endswith(frag) for line in t.splitlines()),f"report {x['period']} exact per-column hits/misses")
for x in r['candidate_counterfactuals']:
 frag=' | '+' | '.join(cell(v) for v in x['slots'])+' | '+str(x['complete_columns'])+' |';line=next((line for line in t.splitlines() if line.startswith('| '+x['id']+' |')),None);ck(line is not None and line.endswith(frag) and ('实际332发布' in line)==x['actual_332_release'] and (x['id'] not in ('T14','T15') or '未发布的理论结构' in line),x['id']+' 332 post-hoc row with actual/non-release label')
for x in a['candidates']:
 lines=[line for line in t.splitlines() if line.startswith('| '+x['id'])];v=x['uniform_model'];expectslots=x['single']+'／'+''.join(x['pair'])+'／'+''.join(x['triple'])+'／'+(''.join(x['reserves']) or '无');ck(len(lines)==1 and expectslots in lines[0] and f"{v['distribution_percent'][0]:.4f}%" in lines[0] and f"{v['distribution_percent'][3]:.4f}%" in lines[0] and lines[0].endswith(' | '+str(x['posthoc_332']['complete_columns'])+' | '+str(x['posthoc_fixed_windows']['45']['complete_0_1_2_3'][0])+' |'),x['id']+' 333 alternative/model/hindsight row')
for link in re.findall(r'\]\(([^)]+)\)',t):
 if not link.startswith(('http://','https://','#','mailto:')):ck((R/link).is_file(),'local report link '+link)
old=J(B/'manual-decisions-through-332.json')['decisions'];new=J(S/'data/manual_site_decisions.json')['decisions'];v=new['2026333'];ck(len(old)==21 and len(new)==22 and all(new[k]==x for k,x in old.items()) and v['slot_mode']=='disjoint6' and v['universe_zodiac']==['馬','狗','蛇','龍','兔','豬'] and v['top_zodiac']=='馬' and v['pair_zodiac']==['狗','蛇'] and v['triple_zodiac']==['龍','兔','豬'] and v['reserves_zodiac']==[] and v['target']==2026333,'staged 333 decision matches report; all older records unchanged')
known=[x for x in r['historical_outcomes'] if x['universe_zodiacs'] is not None];ck(cls['status']=='PASS_PREPUBLICATION_CLARIFICATION' and len(known)==cls['known_universe_records']==31 and sum(bool(x['reserve_hits']) for x in known)==cls['known_universe_periods_with_unallocated_inside_universe_in_six']==14 and sum(bool(x['outside_universe_hits']) for x in known)==cls['known_universe_periods_with_outside_universe_in_six']==31 and H(Q/'retrospective.json')==cls['source_retrospective_sha256_unchanged'],'clarify ambiguous raw JSON noncolumn key; reserve-inside and outside counted separately')
ck(t.count('（结构对照，不上线）')==2 and 'JJ16' in t and 'JJ17' in t and 'JJ00（332实际旧案）' in t and 'JJ01（333选案）' in t,'old shared and merely pair-triple-disjoint alternatives not mislabeled as chosen')
for path in (P,X):
 txt=path.read_text();ck('\r' not in txt and all(not line.endswith((' ','\t')) for line in txt.splitlines()),path.name+' clean whitespace')
out={'status':'PASS','checks_count':len(checks),'checks':checks,'report_sha256':H(P),'index_sha256':H(X),'classification_clarification_sha256':H(Q/'classification_clarification.json'),'target_333_result_queried_or_used':False,'scope':'Report arithmetic, labels, links and disclosure; not official source, actual draw timing, predicted success or safety.'};p=Q/'report_qc.json';assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':out['status'],'checks_count':len(checks),'report_sha256':out['report_sha256'],'index_sha256':out['index_sha256']},ensure_ascii=False,indent=2))
