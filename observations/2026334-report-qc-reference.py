#!/usr/bin/env python3
"""Check report and index against the independently-audited 40+3 records and 18 candidate designs."""
from pathlib import Path
from html.parser import HTMLParser
import csv,hashlib,json,re
R=Path('/home/user');A=R/'archive/task307_333_review_334';Q=A/'analysis';S=A/'stage';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rev=J(Q/'retrospective.json');audit=J(Q/'candidate_audit.json');rp=R/'333期复盘_334期方案与逐期核验.md';ip=S/'2026334-index.html';report=rp.read_text();page=ip.read_text();checks=[]
def ck(v,m):
 if not v:raise AssertionError(m)
 checks.append(m)
fmt=lambda s:''.join(s['required'])+' '+str(s['present_count'])+'/'+str(s['needed_count'])+'（中'+(''.join(s['present']) or '—')+'；缺'+(''.join(s['missing']) or '—')+'）'
for x in rev['historical_outcomes']:
 found=[line for line in report.splitlines() if line.startswith('| '+str(x['period'])[-3:]+' |')];ck(len(found)==1 and all(fmt(s) in found[0] for s in x['slots']) and found[0].endswith('| '+str(x['complete_columns'])+' |'),str(x['period'])+' retained markdown details')
for x in rev['unpublished_reconstructions']:
 found=[line for line in report.splitlines() if line.startswith('| '+str(x['period'])[-3:]+' |')];ck(len(found)==1 and all(fmt(s) in found[0] for s in x['slots']) and found[0].endswith('| '+str(x['complete_columns'])+' |'),str(x['period'])+' separately reconstructed markdown details')
for x in audit['candidates']:
 found=[line for line in report.splitlines() if line.startswith('| '+x['id']+' |')];w=x['posthoc_fixed_windows'];ck(len(found)==1 and f"{x['single']} / {''.join(x['pair'])} / {''.join(x['triple'])}" in found[0] and '| '+str(x['posthoc_333']['complete_columns'])+' |' in found[0] and '／'.join(str(w[str(k)]['complete_0_1_2_3'][0]) for k in (35,40,45)) in found[0],x['id']+' posthoc markdown candidate')
class Tables(HTMLParser):
 def __init__(self):super().__init__();self.table=None;self.row=None;self.cell=None;self.rows={'history':[],'recon':[]};self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a':self.links.append(a.get('href'))
  if tag=='table':self.table=a.get('id')
  if tag=='tr' and self.table in self.rows and 'data-period' in a:self.row={'period':int(a['data-period']),'cells':[]}
  if tag=='td' and self.row is not None:self.cell=''
 def handle_data(self,s):
  if self.cell is not None:self.cell+=s
 def handle_endtag(self,tag):
  if tag=='td' and self.cell is not None:self.row['cells'].append(self.cell);self.cell=None
  if tag=='tr' and self.row is not None:self.rows[self.table].append(self.row);self.row=None
  if tag=='table':self.table=None
p=Tables();p.feed(page)
for name,src in [('history',rev['historical_outcomes']),('recon',rev['unpublished_reconstructions'])]:
 ck(len(p.rows[name])==len(src),name+' index table length')
 for a,b in zip(p.rows[name],src):ck(a['period']==b['period'] and a['cells']==[str(b['period'])[-3:]]+[fmt(s) for s in b['slots']]+[str(b['complete_columns'])],name+' index period '+str(b['period']))
expect=['333实际盘不是零栏','第七不进入正码栏目结算','不同生肖的缺失仍可','不证明赛前','不会直接同时','19期因0路','20期因1／2路','其中4期','37.7588%／54.2386%／7.9659%／0.0366%','KK02为9／10／13','KK06为9／10／12','17／18／4／1','319、322、324','133对','2／9／45／47／27／3／0','未认证','不能保证']
for x in expect:ck(x in report.replace('**',''),'required honest disclosure: '+x)
for x in ['334人工栏位','333实际盘：1个完整栏','37.7588%／54.2386%／7.9659%／0.0366%','12／13／16','9／10／13','19、20期','其中4期','17／18／4／1','单列3份事后重建','官方来源','未查询334不证明赛前']:
 ck(x in page,'index key disclosure: '+x)
for l in re.findall(r'\]\(([^)]+)\)',report):
 if not l.startswith(('https://','http://','#')):ck((R/l).is_file(),'local report link '+l)
ck(len(p.links)>=18 and '2026334-verify.py' in p.links and '2026333-index.html' in p.links and '2026332-index.html' in p.links,'index evidence and prior release links')
ck(not re.search(r'<(?:script|img|iframe|object|embed)\b',page,re.I) and not re.search(r'<link\b[^>]*href=',page,re.I),'standalone index has inline style and no external assets')
ck(J(Q/'candidate_independent_qc.json')['audit_sha256']==H(Q/'candidate_audit.json') and J(Q/'review_independent_qc.json')['retrospective_sha256']==H(Q/'retrospective.json'),'audited input hashes still match')
out={'status':'PASS','checks_count':len(checks),'checks':checks,'report_sha256':H(rp),'index_sha256':H(ip),'scope':'Report arithmetic and disclosure consistency, not official source, target timing or actual odds.'};q=Q/'report_qc.json';assert not q.exists();q.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('status','checks_count','report_sha256','index_sha256')},ensure_ascii=False,indent=2))
