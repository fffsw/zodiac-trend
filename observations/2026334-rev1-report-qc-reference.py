#!/usr/bin/env python3
"""Verify revision report and index tables against audited records."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,re
R=Path('/home/user');A=R/'archive/task308_334_revision';Q=A/'analysis';S=A/'stage';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=J(Q/'missed_identity_audit.json');a=J(Q/'revision_candidate_audit.json');rp=R/'333期漏选复盘与334期修订版.md';ip=S/'2026334-rev1-index.html';report=rp.read_text();page=ip.read_text();checks=[]
def ck(v,s):
 if not v:raise AssertionError(s)
 checks.append(s)
fmt=lambda x:'、'.join(x) if x else '—';prev=lambda x:'未知' if x is None else fmt(x)
for x in m['records']:
 f=[s for s in report.splitlines() if s.startswith('| '+str(x['period'])[-3:]+' |')];cols=[str(x['period'])[-3:],fmt(x['previous_normal_six']),fmt(x['actual_repeat_previous_six']),fmt(x['actual_repeat_selected']),fmt(x['actual_repeat_not_selected']),fmt(x['actual_unshown_identities']),prev(x['prior_formal_retained_in_current_formal']),str(x['complete_columns'])];ck(len(f)==1 and [v.strip() for v in f[0].strip('|').split('|')]==cols,'markdown 40-row period '+str(x['period']))
for x in a['candidates']:
 f=[s for s in report.splitlines() if s.startswith('| '+x['id'])];w=x['posthoc_fixed_windows'];ck(len(f)==1 and f"{x['single']} / {''.join(x['pair'])} / {''.join(x['triple'])}" in f[0] and f"| {x['prior_formal_retained_count']} | {x['same_column_retained_count']} | {x['prior_normal_retained_count']} |" in f[0] and '／'.join(str(w[str(k)]['complete_0_1_2_3'][0]) for k in (35,40,45)) in f[0],x['id']+' markdown comparison')
class Tables(HTMLParser):
 def __init__(self):super().__init__();self.table=None;self.row=None;self.cell=None;self.rows={'history':[],'candidates':[]};self.links=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='a':self.links.append(d.get('href'))
  if tag=='table':self.table=d.get('id')
  if tag=='tr' and self.table in self.rows and ('data-period' in d or 'data-candidate' in d):self.row={'key':d.get('data-period',d.get('data-candidate')),'cells':[]}
  if tag=='td' and self.row is not None:self.cell=''
 def handle_data(self,s):
  if self.cell is not None:self.cell+=s
 def handle_endtag(self,tag):
  if tag=='td' and self.cell is not None:self.row['cells'].append(self.cell);self.cell=None
  if tag=='tr' and self.row is not None:self.rows[self.table].append(self.row);self.row=None
  if tag=='table':self.table=None
p=Tables();p.feed(page);ck(len(p.rows['history'])==40 and len(p.rows['candidates'])==14,'index table sizes')
for x,y in zip(p.rows['history'],m['records']):ck(x['key']==str(y['period']) and x['cells']==[str(y['period'])[-3:],fmt(y['actual_repeat_previous_six']),fmt(y['actual_repeat_selected']),fmt(y['actual_repeat_not_selected']),fmt(y['actual_unshown_identities']),prev(y['prior_formal_retained_in_current_formal']),str(y['complete_columns'])],'index period '+str(y['period']))
for x,y in zip(p.rows['candidates'],a['candidates']):
 w=y['posthoc_fixed_windows'];ck(x['key']==y['id'] and x['cells']==[y['id']+('（选案）' if y['id']=='LL01' else ''),y['single']+' / '+''.join(y['pair'])+' / '+''.join(y['triple']),str(y['prior_formal_retained_count']),str(y['same_column_retained_count']),str(y['prior_normal_retained_count']),str(y['posthoc_333']['complete_columns']),'／'.join(str(w[str(k)]['complete_0_1_2_3'][0]) for k in (35,40,45))],'index candidate '+y['id'])
required=['只重复一个馬太少','馬、狗、蛇、兔，4肖','馬、龍、蛇，3肖','鼠、牛、狗3肖','上期实际正码','JJ13包含鼠','JJ15包含牛','没有证明鼠当时更不可能','没有证据解释随机开奖','没有0路','零重生肖','必要而非充分','LL08为 **7／8／10**','LL11把333六个已开生肖原样','37.7588%／54.2386%／7.9659%／0.0366%','初版零栏69.2294%','LL02零栏51.6449%','91次','52次','33期','319、322、324','不证明这次修订发生在开奖前','不能保证命中']
for s in required:ck(s in report.replace('**','') if '**' not in s else s in report,'report disclosure '+s)
for s in ['334修订栏位','狗、蛇','兔、鼠、牛','未认证','未查询334结果不证明赛前','52次未选','LL11复制已知333结果','不是盲测','不是实际胜率','没有0路','零重']:
 ck(s in page,'index disclosure '+s)
for link in re.findall(r'\]\(([^)]+)\)',report):
 if not link.startswith(('https://','http://','#')):ck((R/link).is_file(),'local report link '+link)
ck('2026334-index.html' in p.links and '2026334-rev1-verify.py' in p.links and '2026334-rev1-analysis.md' in p.links and len(p.links)>=15,'index evidence, verifier and labeled initial archive')
ck(not re.search(r'<(?:script|img|iframe|object|embed)\b',page,re.I) and not re.search(r'<link\b[^>]*href=',page,re.I),'index is standalone with inline styling')
ck(J(Q/'independent_analysis_qc.json')['candidate_audit_sha256']==H(Q/'revision_candidate_audit.json') and J(Q/'independent_analysis_qc.json')['missed_audit_sha256']==H(Q/'missed_identity_audit.json'),'independent audit hashes still match')
out={'status':'PASS','checks_count':len(checks),'checks':checks,'report_sha256':H(rp),'index_sha256':H(ip),'scope':'Consistency and disclosure only; not official source, timing, probability or future performance.'};p=Q/'report_qc.json';assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('status','checks_count','report_sha256','index_sha256')},ensure_ascii=False,indent=2))
