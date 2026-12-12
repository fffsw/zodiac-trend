#!/usr/bin/env python3
"""Historical builder for the original 2026347 v0 lock.

After amendment-01, do not use --build to restore the superseded candidate. Use 2026347-amendment-01-build.py for the current site candidate. The original registration remains untouched.

Modes are separate gates: preview -> backup/write -> pre-register -> build.
This repository uses observations/*.csv (ascending rows, UTF-8 BOM/LF) and an
inline self-contained HTML dashboard, not the older SOP's data/ CRLF layout.
No Git push/deploy operation is performed here.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, re, shutil, subprocess, sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations'
BASE=OBS/'2026346-all7-draws.csv'
BASE_AUDIT=OBS/'2026346-user-input-audit.csv'
SOURCE=OBS/'2026347-source-verification.json'
DATA=OBS/'2026347-all7-draws.csv'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
WINDOWS=(5,10,20,35,45,100,250)
FIELDS=['period','date','source',*(f'ball_{i}' for i in range(1,8)),*(f'zodiac_{i}' for i in range(1,8)),'distinct_zodiacs','repeat_extra_balls']
BASELINE_COMMIT='158d9e5edb043d5e564ff7c278dc33f5bcdd6608'
BASELINE_346_SHA256='e8a602f4f9500b09c45180cb00161825c283d9540e25fc752130c40890a1343f'
CROSSCHECK='user_screenshot_crosschecked_two_sources'
SOURCE_NAMES='macaujc history JSON endpoint + kj.10260 historical archive'
MAP={1:'馬',2:'蛇',3:'龍',4:'兔',5:'虎',6:'牛',7:'鼠',8:'豬',9:'狗',10:'鷄',11:'猴',12:'羊',13:'馬',14:'蛇',15:'龍',16:'兔',17:'虎',18:'牛',19:'鼠',20:'豬',21:'狗',22:'鷄',23:'猴',24:'羊',25:'馬',26:'蛇',27:'龍',28:'兔',29:'虎',30:'牛',31:'鼠',32:'豬',33:'狗',34:'鷄',35:'猴',36:'羊',37:'馬',38:'蛇',39:'龍',40:'兔',41:'虎',42:'牛',43:'鼠',44:'豬',45:'狗',46:'鷄',47:'猴',48:'羊',49:'馬'}
MAP_CODES={'鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
 '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
 '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
CANDIDATE={'universe_zodiacs':['狗','鷄','牛','龍','鼠','馬'],
 'top_zodiac':'狗','A_zodiac':'鷄','B_zodiac':'牛','C_zodiac':'龍','D_zodiac':'鼠',
 'pair_zodiacs':['鷄','牛'],'triple_zodiacs':['鷄','龍','鼠'],
 'shared_pair_triple_identity':'鷄','display_zodiacs_in_chart_order':['狗','鷄','牛','龍','鼠'],
 'undisplayed_reserve_zodiacs':['馬'],
 'selection_note':'A fresh review at the 2026346 cutoff: dog is positive across the main 20/35/45 and background 100/250 windows; chicken and ox retain multi-window support; dragon/rat are lower-confidence trio slots; horse is held as the unshown reserve because its window directions conflict and its 2026 map has five numbers. Similarity to the prior 346 list is not used as evidence.'}
AUTH_SCOPE='User directed a full historical-workflow review, selection, and live publication using the supplied draw data.'


def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(path): return sha_bytes(Path(path).read_bytes())
def read_json(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def read_csv(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def write_json(path,obj):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def csv_bytes(rows,fields):
    import io
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
    return ('\ufeff'+f.getvalue()).encode('utf-8')
def write_csv(path,rows,fields):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(csv_bytes(rows,fields))
def numbers(r): return [int(r[f'ball_{i}']) for i in range(1,8)]
def zodiacs(r): return [r[f'zodiac_{i}'] for i in range(1,8)]
def ordered_unique(vals): return [z for z in ORDER if z in set(vals)]
def fmt_balls(r): return '、'.join(f"{int(r[f'ball_{i}']):02d}{r[f'zodiac_{i}']}" for i in range(1,7))+' ＋ '+f"{int(r['ball_7']):02d}{r['zodiac_7']}"
def record_map():
    e=read_json(SOURCE)
    assert e['agreement'].startswith('PASS:') and e['official_or_regulatory_certification'] is False
    recs={int(x['period']):x for x in e['records']}
    assert set(recs)==set(range(2026341,2026347))
    return e,recs

def prepare_rows():
    evidence,recs=record_map();base=read_csv(BASE)
    assert len(base)==1076 and base[0]['period']=='2024001' and base[-1]['period']=='2026345'
    assert sha(BASE)==BASELINE_346_SHA256, 'published 346 base CSV changed from pinned release'
    assert list(base[0])==FIELDS and len({r['period'] for r in base})==len(base)
    by={int(r['period']):dict(r) for r in base}
    assert min(by)==2024001 and max(by)==2026345
    for p in range(2026341,2026346):
        src=recs[p];r=by[p]
        assert numbers(r)==src['numbers'] and zodiacs(r)==src['zodiacs'],p
        r['date']=src['date'];r['source']=CROSSCHECK
    src=recs[2026346]
    ball=src['numbers'];zod=src['zodiacs']
    assert ball==[30,15,36,20,5,47,18] and zod==['牛','龍','羊','豬','虎','猴','牛']
    assert all(MAP[n]==z for n,z in zip(ball,zod))
    by[2026346]={'period':'2026346','date':src['date'],'source':CROSSCHECK,
      **{f'ball_{i}':str(n) for i,n in enumerate(ball,1)},
      **{f'zodiac_{i}':z for i,z in enumerate(zod,1)},
      'distinct_zodiacs':str(len(set(zod))),'repeat_extra_balls':str(7-len(set(zod)))}
    out=[by[p] for p in sorted(by)]
    assert len(out)==1077 and [int(r['period']) for r in out]==sorted(by) and out[-1]['period']=='2026346'
    for r in out:
        b=numbers(r);z=zodiacs(r)
        assert len(b)==len(z)==7 and all(1<=x<=49 for x in b) and all(x in ORDER for x in z)
        assert int(r['distinct_zodiacs'])==len(set(z)) and int(r['repeat_extra_balls'])==7-len(set(z))
        if int(r['period'])>=2026048: assert [MAP[n] for n in b]==z,r['period']
    return evidence,recs,base,out

def preview():
    ev,recs,base,rows=prepare_rows();r=rows[-1]
    obj={'status':'STEP1_PREVIEW_PASS_NO_WRITE','period':2026346,'date':r['date'],'seven_balls':fmt_balls(r),
      'numbers':numbers(r),'zodiacs':zodiacs(r),'distinct_zodiacs':int(r['distinct_zodiacs']),
      'repeat_extra_balls':int(r['repeat_extra_balls']),'two_source_agreement':ev['agreement'],
      'baseline_rows':len(base),'expected_rows_after_write':len(rows),'baseline_sha256':sha(BASE),
      'expected_new_csv_sha256':sha_bytes(csv_bytes(rows,FIELDS)),
      'api_response_sha256':recs[2026346]['api_response_sha256'],
      'archive_page_sha256':ev['sources'][1]['page_sha256'],
      'note':'Preview only. No files written. Screenshot itself has no visible date for period 346; the date is from both web records.'}
    print(json.dumps(obj,ensure_ascii=False,indent=2))
    return obj

def audit_rows(evidence,recs,base_audit):
    audit=[dict(x) for x in base_audit]
    assert [int(r['period']) for r in audit]==list(range(2026337,2026346))
    shot_hash={p:s['sha256'] for s in evidence['user_screenshot_transcription']['screenshots'] for p in s['periods']}
    for r in audit:
        p=int(r['period'])
        if 2026341<=p<=2026345:
            src=recs[p]
            assert [int(r[f'ball_{i}']) for i in range(1,7)]+[int(r['ball_7_special'])]==src['numbers']
            assert [r[f'zodiac_{i}'] for i in range(1,7)]+[r['zodiac_7_special']]==src['zodiacs']
            r['source_status']='user screenshot; two-source cross-checked (not official certification)'
            r['date_crosschecked']=src['date']
            if p<=2026344: r['date_shown']=src['date']
            else: r['date_shown']='not visible in screenshot'
            r['verification_sources']=SOURCE_NAMES
            r['api_response_sha256']=src['api_response_sha256']
            r['archive_page_sha256']=src['archive_page_sha256']
            r['screenshot_sha256']=shot_hash[p]
    src=recs[2026346];cc=Counter(src['zodiacs'])
    new={'period':'2026346','source_status':'user screenshot; two-source cross-checked (not official certification)',
      'date_shown':'not visible in screenshot','date_crosschecked':src['date'],
      **{f'ball_{i}':f'{n:02d}' for i,n in enumerate(src['numbers'][:6],1)},
      **{f'zodiac_{i}':z for i,z in enumerate(src['zodiacs'][:6],1)},
      'ball_7_special':f"{src['numbers'][6]:02d}",'zodiac_7_special':src['zodiacs'][6],
      'distinct_zodiac_count':str(len(cc)),'unique_zodiacs':'、'.join(ordered_unique(src['zodiacs'])),
      'repeat_extra_balls':str(7-len(cc)),'repeated_zodiacs':'、'.join(f'{z}×{cc[z]}' for z in ORDER if cc[z]>1) or '无',
      'verification_sources':SOURCE_NAMES,'api_response_sha256':src['api_response_sha256'],
      'archive_page_sha256':src['archive_page_sha256'],'screenshot_sha256':shot_hash[2026346]}
    audit.append(new)
    fields=list(audit[0])
    for key in ('date_crosschecked','verification_sources','api_response_sha256','archive_page_sha256','screenshot_sha256'):
        if key not in fields: fields.append(key)
    for r in audit:
        for key in fields: r.setdefault(key,'')
    return audit,fields

def write_step1():
    ev,recs,base,rows=prepare_rows();base_csv=csv_bytes(base,FIELDS);new_csv=csv_bytes(rows,FIELDS)
    backup=OBS/'archive/2026347-step1/2026346-all7-draws-pre-step1.csv'
    target=DATA
    backup.parent.mkdir(parents=True,exist_ok=True)
    if backup.exists():
        assert backup.read_bytes()==base_csv,'pre-step1 backup exists but differs; refusing overwrite'
    else: backup.write_bytes(base_csv)
    audit,audit_fields=audit_rows(ev,recs,read_csv(BASE_AUDIT))
    if target.exists():
        assert target.read_bytes()==new_csv,'347 data file exists but differs; refusing overwrite'
    else: target.write_bytes(new_csv)
    audit_path=OBS/'2026347-user-input-audit.csv'
    if audit_path.exists(): assert read_csv(audit_path)==audit,'audit exists but differs; refusing overwrite'
    else: write_csv(audit_path,audit,audit_fields)
    receipt={'status':'STEP1_WRITE_PASS','period':2026346,'date':rows[-1]['date'],'seven_balls':fmt_balls(rows[-1]),
      'baseline_path':'observations/2026346-all7-draws.csv','baseline_rows':len(base),
      'baseline_sha256':sha_bytes(base_csv),'backup_path':'observations/archive/2026347-step1/2026346-all7-draws-pre-step1.csv',
      'backup_sha256':sha(backup),'written_path':'observations/2026347-all7-draws.csv','written_rows':len(rows),
      'written_sha256':sha(target),'source_verification_sha256':sha(SOURCE),
      'api_response_sha256':recs[2026346]['api_response_sha256'],'archive_page_sha256':ev['sources'][1]['page_sha256'],
      'audit_path':'observations/2026347-user-input-audit.csv','write_time_hong_kong':datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds'),
      'note':'Dual-source evidence and append preview passed before the verified 346 row was written. 346 date is not visible in its screenshot.'}
    receipt_path=OBS/'2026347-step1-receipt.json'
    if receipt_path.exists(): assert read_json(receipt_path)==receipt,'step1 receipt exists but differs'
    else: write_json(receipt_path,receipt)
    print(json.dumps(receipt,ensure_ascii=False,indent=2))

def ledger_for(rows):
    out=[]
    for n in WINDOWS:
        cur=rows[-n:];prev=rows[-2*n:-n]
        def counts(part):
            balls=Counter();periods=Counter()
            for r in part:
                z=zodiacs(r);balls.update(z);periods.update(set(z))
            return balls,periods
        cb,ca=counts(cur);pb,pa=counts(prev)
        cs=Counter(r['source'] for r in cur);ps=Counter(r['source'] for r in prev)
        for z in ORDER:
            out.append({'window_draws':n,'current_start':cur[0]['period'],'current_end':cur[-1]['period'],
              'previous_start':prev[0]['period'],'previous_end':prev[-1]['period'],'zodiac':z,
              'current_ball_count':cb[z],'current_appearance_periods':ca[z],
              'previous_ball_count':pb[z],'previous_appearance_periods':pa[z],
              'delta_ball_count':cb[z]-pb[z],'delta_appearance_periods':ca[z]-pa[z],
              'current_user_or_screenshot_rows':sum(v for k,v in cs.items() if k!='local_csv_mixed_source_unverified'),
              'previous_user_or_screenshot_rows':sum(v for k,v in ps.items() if k!='local_csv_mixed_source_unverified'),
              'current_crosschecked_rows':cs[CROSSCHECK],'previous_crosschecked_rows':ps[CROSSCHECK]})
    return out

def candidate_detail():
    dis=CANDIDATE['display_zodiacs_in_chart_order'];pool=CANDIDATE['universe_zodiacs']
    dc=sorted(n for z in dis for n in MAP_CODES[z]);uc=sorted(n for z in pool for n in MAP_CODES[z])
    assert len(dc)==20 and len(set(dc))==20 and len(uc)==25 and len(set(uc))==25
    return {'proposal':CANDIDATE,'display_codes_sorted':dc,'universe_codes_sorted':uc,
      'number_codes_2026_map':{z:MAP_CODES[z] for z in pool},
      'shared_identity_risk':'If 鷄 is absent, the shared-A pair and triple columns are both incomplete.'}

def self_md5(obj):
    q=dict(obj);q['self_md5']=''
    return hashlib.md5(json.dumps(q,ensure_ascii=False,sort_keys=True,indent=2).encode('utf-8')).hexdigest()

def check_next_period_unopened():
    import urllib.request
    url='https://history.macaumarksix.com/history/macaujc2/expect/2026347'
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; preregistration freshness check)'})
    with urllib.request.urlopen(req,timeout=30) as r:
        status=r.status;raw=r.read()
    obj=json.loads(raw.decode('utf-8'))
    assert status==200 and obj.get('result') is True and obj.get('data')==[], '347 API already has a result; do not preregister after draw'
    # Fresh capture from the second endpoint; period 347 must not occur in the published archive.
    arc_url='https://kj.10260.net/kj/history/2033.html'
    req=urllib.request.Request(arc_url,headers={'User-Agent':'Mozilla/5.0 (compatible; preregistration freshness check)'})
    with urllib.request.urlopen(req,timeout=45) as r: ar_status=r.status;araw=r.read()
    page=araw.decode('utf-8','replace')
    assert ar_status==200 and not re.search(r'第\s*2026347\s*期',page), 'archive already shows 347; do not preregister after draw'
    checked=datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds')
    result={'status':'PASS_347_NO_RESULT_PRESENT_BEFORE_PREREGISTRATION','checked_at_hong_kong':checked,
      'api_url':url,'api_http_status':status,'api_response_sha256':sha_bytes(raw),'api_result_count':len(obj['data']),
      'archive_url':arc_url,'archive_http_status':ar_status,'archive_page_sha256':sha_bytes(araw),
      'period_347_absent_from_archive':True,'note':'A freshness check, not an independent official draw-time proof.'}
    path=OBS/'2026347-forward-period-check.json'
    if path.exists(): assert read_json(path)==result,'forward-period freshness record already exists and differs'
    else: write_json(path,result)
    return result

def preregister():
    rows=read_csv(DATA);assert len(rows)==1077 and rows[-1]['period']=='2026346'
    target=ROOT/'pre-registration/2026347.json'
    if target.exists(): raise FileExistsError(f'pre-registration already exists; refusing overwrite: {target}')
    freshness=check_next_period_unopened()
    ev=read_json(SOURCE);led=ledger_for(rows);L={(int(x['window_draws']),x['zodiac']):x for x in led}
    detail=candidate_detail();created=datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds')
    obj={'schema_version':'manual-forward-prereg-v1','period':2026347,'target_period':2026347,
      'analysis_cutoff_period':2026346,'created':created,'timezone':'Asia/Hong_Kong',
      'status':'locked_before_2026347_result; nonofficial conditional candidate',
      'authorization_scope':AUTH_SCOPE,
      'input_commitment':{'path':'observations/2026347-all7-draws.csv','rows':len(rows),'latest_period':2026346,
        'sha256':sha(DATA),'source_verification_path':'observations/2026347-source-verification.json','source_verification_sha256':sha(SOURCE)},
      'pre_draw_freshness_check':{'path':'observations/2026347-forward-period-check.json','sha256':sha(OBS/'2026347-forward-period-check.json'),
        'checked_at_hong_kong':freshness['checked_at_hong_kong'],'api_result_count':0,'archive_period_347_absent':True},
      'source_evidence_status':ev['agreement'],
      'method':{'ball_count':7,'repeat_handling':'repeated balls count individually; appearance periods deduplicate zodiac within each draw',
        'windows':list(WINDOWS),'comparison':'current N draws versus immediately preceding non-overlapping N draws',
        'selection_rule':'20/35/45 primary; 10 short-term caution; 100/250 background; qualitative human heuristic, not probability model'},
      'window_observations_at_lock':{z:{str(n):{'delta_balls':int(L[(n,z)]['delta_ball_count']),
        'delta_appearance_periods':int(L[(n,z)]['delta_appearance_periods'])} for n in WINDOWS} for z in ORDER},
      'candidate':detail,'self_md5':''}
    obj['self_md5']=self_md5(obj);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('x',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({'status':'STEP0_PREREG_PASS','path':'pre-registration/2026347.json','created':created,
      'target_period':2026347,'cutoff':2026346,'data_sha256':obj['input_commitment']['sha256'],
      'candidate':CANDIDATE,'self_md5':obj['self_md5'],'note':'MD5 is a self-check only, not a digital signature or trusted timestamp.'},ensure_ascii=False,indent=2))

def verify_prereg():
    r=read_json(ROOT/'pre-registration/2026347.json')
    assert r['target_period']==r['period']==2026347 and r['analysis_cutoff_period']==2026346
    assert r['candidate']['proposal']==CANDIDATE and r['self_md5']==self_md5(r)
    assert r['input_commitment']['sha256']==sha(DATA) and r['input_commitment']['source_verification_sha256']==sha(SOURCE)
    assert r['input_commitment']['latest_period']==2026346
    assert r['pre_draw_freshness_check']['api_result_count']==0 and r['pre_draw_freshness_check']['archive_period_347_absent'] is True
    return r

def settlement():
    old=read_csv(OBS/'2026346-plan-settlement.csv');assert len(old)==21
    for r in old:
        if 2026341<=int(r['target_period'])<=2026345:r['source']=CROSSCHECK
    actual=read_csv(DATA)[-1];actual_z=set(zodiacs(actual));actual_n=set(numbers(actual))
    plan={'top':['狗'],'pair':['鷄','牛'],'triple':['鷄','龍','鼠'],
      'pool':['狗','鷄','牛','龍','鼠','馬'],'display':['狗','鷄','牛','龍','鼠'],'reserve':['馬']}
    out=[]
    for slot,choices in plan.items():
        hits=[z for z in choices if z in actual_z];miss=[z for z in choices if z not in actual_z]
        codes=sorted(n for z in plan['display'] for n in MAP_CODES[z]) if slot=='display' else []
        number_hits=sorted(actual_n&set(codes)) if codes else []
        number_note='15、30；另中第7球特码18' if slot=='display' else ''
        out.append({'target_period':'2026346','version':'346-published-predraw','slot':slot,
          'chosen_zodiacs':'、'.join(choices),'actual_unique_zodiacs':'、'.join(ordered_unique(actual_z)),
          'hit_zodiacs':'、'.join(hits),'missed_zodiacs':'、'.join(miss),'hits':str(len(hits)),
          'slots':str(len(choices)),'settled':'True','source':CROSSCHECK,
          'number_hits_in_display':number_note,'note':'18 is the seventh/special ball; all seven counted in review.' if slot=='display' else ''})
    return old+out,plan,actual,actual_z,actual_n

def build_tables(rows,ledger):
    L={(int(r['window_draws']),r['zodiac']):r for r in ledger}
    ranges=[]
    for n in WINDOWS:
        cur=rows[-n:];prev=rows[-2*n:-n]
        cu=sum(r['source']!='local_csv_mixed_source_unverified' for r in cur)
        pu=sum(r['source']!='local_csv_mixed_source_unverified' for r in prev)
        cc=sum(r['source']==CROSSCHECK for r in cur);pc=sum(r['source']==CROSSCHECK for r in prev)
        ranges.append(f"|{n}|{cur[0]['period']}–{cur[-1]['period']}|{prev[0]['period']}–{prev[-1]['period']}|{cu}/{n}|{pu}/{n}|{cc}/{n}|{pc}/{n}|")
    balls=Counter(z for r in rows for z in zodiacs(r));appears=Counter(z for r in rows for z in set(zodiacs(r)))
    cur=['|生肖|'+'|'.join(f'近{n}球数/出镜期' for n in WINDOWS)+'|全史球数/出镜期|','|---|'+'|'.join(['---:']*(len(WINDOWS)+1))+'|']
    for z in ORDER:
        vals=[f"{L[(n,z)]['current_ball_count']}/{L[(n,z)]['current_appearance_periods']}" for n in WINDOWS]
        cur.append('|'+z+'|'+'|'.join(vals+[f'{balls[z]}/{appears[z]}'])+'|')
    delta=['|生肖|'+'|'.join(f'Δ近{n}球/出镜期' for n in WINDOWS)+'|','|---|'+'|'.join(['---:']*len(WINDOWS))+'|']
    for z in ORDER:
        vals=[f"{int(L[(n,z)]['delta_ball_count']):+d}/{int(L[(n,z)]['delta_appearance_periods']):+d}" for n in WINDOWS]
        delta.append('|'+z+'|'+'|'.join(vals)+'|')
    draw=['|期号|日期（341–346双源交叉核对）|7球顺序（+后为第7球）|独肖|独肖数|重复与额外球|与上一期交集|赛前方案状态|','|---:|---|---|---|---:|---|---|---|']
    by={int(r['period']):r for r in rows}
    status={2026341:'有v1/v2；按最后赛前v2结算',2026342:'无可核实赛前方案；不计预测命中率',2026343:'无可核实赛前方案；不计预测命中率',2026344:'无可核实赛前方案；不计预测命中率',2026345:'已发布候选；按原方案结算',2026346:'已发布候选；按原方案结算'}
    for p in range(2026341,2026347):
        r=by[p];z=zodiacs(r);c=Counter(z);uniq=ordered_unique(z);prev=set(zodiacs(by[p-1]))
        rep='、'.join(f'{s}×{c[s]}' for s in ORDER if c[s]>1) or '无'
        ov='、'.join(s for s in ORDER if s in set(uniq)&prev) or '无'
        draw.append(f"|{p}|{r['date']}|`{fmt_balls(r)}`|{'、'.join(uniq)}|{len(uniq)}|{rep}；额外{7-len(uniq)}|{ov}|{status[p]}|")
    return '\n'.join(ranges),'\n'.join(cur),'\n'.join(delta),'\n'.join(draw)

def settlement_json(rows,all_settle,plan,actual,actual_z,actual_n,prereg,source_evidence):
    actual_code=set(n for z in plan['display'] for n in MAP_CODES[z])
    by={int(r['period']):r for r in rows};periods=[]
    for p in range(2026341,2026347):
        r=by[p];z=zodiacs(r);c=Counter(z);u=ordered_unique(z)
        periods.append({'period':p,'date':r['date'],'numbers':numbers(r),'zodiacs':z,'unique_zodiacs':u,
          'distinct_zodiac_count':len(u),'repeat_extra_balls':7-len(u),'repeated_zodiacs':{s:c[s] for s in ORDER if c[s]>1},
          'intersection_with_previous':ordered_unique(set(u)&set(zodiacs(by[p-1]))),
          'saved_plan_status':('last saved v2' if p==2026341 else 'no saved predraw plan' if p in (2026342,2026343,2026344) else 'published plan settled')})
    return {'schema_version':'2026347-seven-ball-review-v1','target_period':2026347,'analysis_cutoff_period':2026346,
      'input_rows':len(rows),'source_counts':dict(Counter(r['source'] for r in rows)),
      'counting_method':'All seven balls count; duplicate balls increase ball count; appearances deduplicate within each period.',
      'source_verification_path':'2026347-source-verification.json','source_verification_sha256':sha(SOURCE),
      'official_or_regulatory_certification':False,'periods':periods,
      'published_346_candidate_settlement':{'source':'2026346-design.json; candidate frozen before 346 result',
        'target_period':2026346,'actual_date':actual['date'],'actual_open_time':source_evidence['records'][-1]['openTime'],
        'balls':numbers(actual),'zodiacs':zodiacs(actual),'unique_zodiacs':ordered_unique(actual_z),
        'distinct_count':len(actual_z),'repeat_extra_balls':1,'repeated_zodiacs':['牛×2'],
        'settlement':{r['slot']:{'selection':r['chosen_zodiacs'].split('、'),'hits':r['hit_zodiacs'].split('、') if r['hit_zodiacs'] else [],
          'missed':r['missed_zodiacs'].split('、') if r['missed_zodiacs'] else [],'hit_count':int(r['hits']),'slot_count':int(r['slots'])} for r in all_settle if r['target_period']=='2026346'},
        'display_number_codes':sorted(actual_code),'all_seven_number_hits_in_display':sorted(actual_n&actual_code),
        'main_ball_hits_in_display':sorted(set(numbers(actual)[:6])&actual_code),
        'special_number_hit_in_display':numbers(actual)[6] in actual_code,
        'source_status':'User screenshot transcription cross-matched to two web endpoints; not official/regulatory certification.'},
      'next_period_candidate':CANDIDATE,
      'pre_registration':{'path':'pre-registration/2026347.json','created':prereg['created'],'self_md5':prereg['self_md5'],
        'data_sha256':prereg['input_commitment']['sha256']},
      'window_ranges':{str(n):{'current':[rows[-n]['period'],rows[-1]['period']],
        'previous':[rows[-2*n]['period'],rows[-n-1]['period']]} for n in WINDOWS},
      'date_warning_correction':'The 346 package used 2026-10-13 as a session reference date. At the 2026-12-12 project clock, 341–346 dates have passed and now match both endpoints; 345/346 screenshots do not show dates, so those dates come from the two web records. Historical 346 files and original SHA list remain frozen.'}

def candidate_settlement_346(rows):
    out,plan,actual,actual_z,actual_n=settlement();return out,plan,actual,actual_z,actual_n

def report_text(rows,ledger,settles,plan,actual,actual_z,actual_n,prereg,ev):
    windows,curtable,deltatable,drawtable=build_tables(rows,ledger)
    source_counts=dict(Counter(r['source'] for r in rows))
    actual_u=ordered_unique(actual_z)
    byslot={r['slot']:r for r in settles if r['target_period']=='2026346'}
    display_codes=sorted(n for z in plan['display'] for n in MAP_CODES[z]);universe_codes=sorted(n for z in plan['pool'] for n in MAP_CODES[z])
    explanations={
     '鼠':'35期+8/+2、250期+14/+5；20期球数持平但出镜+3，45/100期为+1/-4和-7/-6，信号混合，作为较低置信度三肖位。',
     '牛':'20/35/45/100期球数差+8/+5/+1/+2、出镜差+7/+6/+4/0；250期球数-3但出镜+3，作为二肖搭档有中期支撑。',
     '虎':'20期持平，35/45/100期球数差-8/-17/-4，250期+4；中窗偏弱、长窗小正。',
     '兔':'10期+2/+1，20期球数-1而出镜+1；35/45/100/250球数差-11/-1/-3/0，短窗与中长窗不一致。',
     '龍':'35/45/250期球数差+5/+7/+25、出镜差+2/+3/+20；20/100为-2/-2和-2/-3，方向混合，属低置信度三肖位。',
     '蛇':'10/45/100期球数+4/+1/+5、出镜+2/0/+9；250期-31/-25，窗口冲突明显，本轮不列池。',
     '馬':'45/250期+9/+9、+34/+23，但20/35/100球数-3/-3/-6，现行映射有5个号码；保留第六池位但不展示，作为替补。',
     '羊':'20/35期+3/+3、+2/+3，45/100转负、250期-36/-16；短中长方向不一致。',
     '猴':'20期+1/+3，但35/45/100/250期球数差-5/-9/-8/-30；346单期出现不作延续性证据，本轮不列池。',
     '鷄':'35/45/100/250期球数差+3/+6/+11/+24、出镜+3/+3/+10/+16；近20为-3/-2，短窗略弱，基于中长期连续性列共享A。',
     '狗':'20/35/45/100/250期球数差+3/+16/+13/+10/+2，出镜差+3/+11/+8/+9/+7；近10期-3/-2是明确短期警示，但多窗口方向相对一致，作为启发式top。',
     '豬':'20/35/45期球数差-4/-6/-7、出镜-4/-7/-6；100期+6/+10，250期略负，近期中段偏弱。'}
    rationale='\n'.join(f'- **{z}：**{explanations[z]}' for z in ORDER)
    rows_md=[]
    for slot,label in [('top','top'),('pair','二肖'),('triple','三肖'),('pool','六肖池'),('display','展示5肖'),('reserve','未展示替补')]:
        r=byslot[slot];rows_md.append(f"|{label}|{r['chosen_zodiacs'] or '—'}|{r['hit_zodiacs'] or '—'}|{r['missed_zodiacs'] or '—'}|{r['hits']}/{r['slots']}|")
    return f'''# 2026341–2026346逐期复盘与2026347候选（非官方观察）

> **状态：**346结果已按两个网页端点核对并按已发布候选结算；347候选已在346截点、347结果出现前预注册。候选只是条件性人工排序，不保证命中、中奖或收益。
>
> **来源/日期更正：**2026346用户截图读为`30牛、15龍、36羊、20豬、05虎、47猴＋18牛`，截图没有日期。2026341–344截图可见日期，345/346截图无日期；六期的期号、日期、七球顺序及生肖标签均与macaujc历史JSON和kj.10260历史档案交叉匹配一致。这个一致性核对不代表官方或监管认证。上一版346资料以2026-10-13为参考日期，把之后截图日期标为时点冲突；当前项目时点为2026-12-12，现已更正当期说明，但不回写346历史文件或原SHA。

## 一、346结果与原候选结算

2026346：**30牛、15龍、36羊、20豬、05虎、47猴 ＋ 18牛**。六个独肖为牛、虎、龍、羊、猴、豬；牛×2，额外重复球1。与345独肖交集为牛、龍、猴（3肖）。

|栏目|346开奖前已发布选择|命中|漏项|结算|
|---|---|---|---|---:|
{chr(10).join(rows_md)}

展示20码命中`15、30`（平码）及`18`（第七球特码），按七球口径共3/20。结算只按346赛前发布名单，不回改原候选；历史开奖频率不改变未来开奖概率。

## 二、341–346七球结构及赛前方案状态

{drawtable}

- 341只按最后保存的赛前v2计分；v1留作版本审计。342–344无可核实的开奖前方案，不补造预测成绩。
- 345按当时已发布方案：top狗1/1、二肖牛/鼠1/2、三肖牛/鷄/龍3/3、六肖池5/6、展示4/5、替补馬1/1（不计展示）。
- 346按已发布原方案结算；347候选不参考346结果作为延续性预测依据。

## 三、统计口径、来源边界和窗口

- 每期七球全计；重复球逐个计入球数，出镜期按每期生肖去重，额外重复球=`7−独肖数`。
- 每个N窗与紧邻、互不重叠的前N期比较。窗口彼此相关；差值不是独立证据、赔率或概率。
- 1077行输入由1067条本地混合来源记录（未独立核验）、337–340四条用户提供记录（未独立核验）、341–346六条用户截图记录（号码/标签与两个网页端点匹配）组成。两网页来源可能共用上游；不宣称官方认证。
- 2026生肖映射中馬有5个号码，其余各4个；跨映射时期的全史球数需谨慎解释。

|窗口|当前窗|紧邻前窗|当前窗用户/截图行|前窗用户/截图行|当前双源行|前窗双源行|
|---:|---|---|---:|---:|---:|---:|
{windows}

## 四、十二生肖多窗口账本

每格为**球数/出镜期**；最后一列为1077期混合来源全史描述统计。

{curtable}

变化表为**当前窗−紧邻前窗**的球数差/出镜期差。

{deltatable}

### 逐肖观察（20/35/45主窗；10短期提醒；100/250背景）

{rationale}

**边界：**近期历史窗口相关、数据来源混合、映射制度会影响统计；任何正负差都不意味着下一期开奖概率改变。

## 五、2026347开奖前候选与理由

- **六肖池：狗、鷄、牛、龍、鼠、馬。**
- **top：狗；二肖：鷄＋牛；三肖：鷄＋龍＋鼠。**二/三肖共享鷄。
- **展示5肖：狗、鷄、牛、龍、鼠；未展示替补：馬。**替补不算展示；共享鷄带来二、三栏共同缺失风险。
- **展示20码：**`{' '.join(f'{n:02d}' for n in display_codes)}`。
- **六肖池映射25码：**`{' '.join(f'{n:02d}' for n in universe_codes)}`。
- 预注册文件：[`pre-registration/2026347.json`](../pre-registration/2026347.json)，截止346；其中锁定数据SHA、来源证据SHA、窗口差、候选和Asia/Hong_Kong时间。self-MD5是完整性校验，不是数字签名或可信时间戳。

### 取舍摘要

- **狗top：**20/35/45/100/250期球数与出镜差均为正；近10期走弱，所以只是启发式排序。
- **鷄为共享A：**35/45/100/250持续正向，但近20转负；共享位一旦缺失，二肖/三肖同时受影响。
- **牛作二肖搭档：**20/35/45/100中期支持，250期球数略负、出镜略正。
- **龍与鼠列三肖：**龍35/45/250较强但20/100转负；鼠35/250正、20出镜正但45/100偏弱，均属低置信度。
- **馬作为替补：**45/250较强，但20/35/100走弱且有5码映射；不进5肖展示。
- **猴不列池：**346单期结果不作为下一期信号，主要考虑35/45/100/250窗持续偏负。

这是一份条件性人工排序，不是经样本外验证的预测模型，也不构成投注建议或收益承诺。

## 六、发布与复现资料

本次不改写346历史候选、报告或原SHA；新增346赛后结算与347开奖前预注册，更新当前走势图/总索引。发布按审阅后的普通Git提交、快进推送和上线后双次内容核验完成，不运行会删除`.git`或强推的旧部署脚本。

- [347复盘首页](2026347-index.html) · [候选JSON](2026347-design.json) · [开奖前预注册](../pre-registration/2026347.json)
- [1077期七球底表](2026347-all7-draws.csv) · [来源审计](2026347-user-input-audit.csv) · [双源核验](2026347-source-verification.json) · [原始网页快照](archive/2026347-sources/README.md)
- [12生肖账本](2026347-zodiac-ledger.csv) · [341–346逐栏结算](2026347-plan-settlement.csv) · [机器可读结算](2026347-plan-settlement.json)
- [构建器](2026347-build.py) · [独立复算器](2026347-verify.py) · [前端smoke](2026347-frontend-qc.js) · [SHA-256清单](2026347.sha256)
- [346历史首页](2026346-index.html) · [345历史首页](2026345-index.html)
'''

def build_index_html(design,settlement_obj,source_evidence):
    p=design['proposal'];codes=' '.join(f'{n:02d}' for n in p['display_codes_sorted'])
    s=settlement_obj['published_346_candidate_settlement']['settlement']
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="2026346双源交叉核对后的赛后复盘与2026347开奖前预注册候选。非官方观察，不构成中奖保证。">
<title>347候选与346复盘 · 非官方观察</title>
<style>
:root{{--ink:#172033;--muted:#65728a;--line:#dce3ee;--paper:#fff;--bg:#f3f6fb;--accent:#174ea6;--amber:#fff5df;--red:#9f2b28;--redbg:#fff0ef;--shadow:0 12px 34px rgba(22,39,73,.08)}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI","Noto Sans TC","PingFang TC",sans-serif}}a{{color:var(--accent);text-decoration:none}}a:hover{{text-decoration:underline}}.wrap{{max-width:1080px;margin:auto;padding:24px 20px 56px}}header{{background:linear-gradient(135deg,#102b5c,#1b58a4 62%,#3e8dcb);color:#fff;padding:32px 24px;border-radius:20px;box-shadow:var(--shadow)}}h1{{font-size:clamp(26px,4vw,38px);line-height:1.2;margin:0 0 10px}}.subtitle{{color:#e3edff;margin:0}}.status{{display:inline-flex;margin-bottom:12px;padding:4px 10px;border:1px solid #ffffff55;border-radius:999px;font-size:13px}}.card{{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:22px;margin:16px 0;box-shadow:var(--shadow)}}h2{{font-size:22px;margin:0 0 12px}}h3{{font-size:17px;margin:18px 0 8px}}.warn{{background:var(--redbg);border:1px solid #f0c3c0;border-left:5px solid var(--red);border-radius:12px;padding:16px 18px;color:#522321}}.note{{background:var(--amber);border:1px solid #f1dfb3;border-radius:12px;padding:14px 16px;color:#5e4b1e}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}.pick{{border:1px solid var(--line);border-radius:12px;padding:15px;background:#fbfcff}}.pick b{{display:block;font-size:14px;color:var(--muted);margin-bottom:4px}}.pick strong{{font-size:19px}}.codes{{font:600 16px/1.8 ui-monospace,monospace;background:#f5f7fb;border:1px solid var(--line);border-radius:12px;padding:14px}}.links{{display:flex;flex-wrap:wrap;gap:9px 18px}}.links a{{font-weight:600}}.muted,.source{{color:var(--muted);font-size:14px}}table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}}th{{background:#f6f8fc}}@media(max-width:600px){{.wrap{{padding:12px}}.card{{padding:17px}}header{{padding:24px 18px}}table{{font-size:12px}}td,th{{padding:7px 6px}}}}
</style></head><body><main class="wrap">
<header><div class="status">非官方观察 · 开奖前预注册 · 条件性人工候选</div><h1>2026346赛后复盘<br>与2026347候选</h1><p class="subtitle">七球逐球计数 · 双源交叉核对 · 第七球单列但计入七球</p><p><a style="color:#fff" href="../zodiac_trend.html">← 打开七球走势图</a></p></header>
<section class="card warn"><strong>来源与日期边界</strong><br>2026341–346的期号、日期、七球次序及生肖标签与macaujc历史JSON、kj.10260历史档案交叉一致；341–344截图显示日期，345/346截图未显示日期，日期来自网页端点。跨源一致不等于官方/监管认证。337–340及1067条本地混合记录仍未独立核验。346历史报告中相对2026-10-13的未来日期提示现已过时，本页按2026-12-12项目时点更正，历史文件与SHA保留。</section>
<section class="card"><h2>2026347开奖前预注册候选</h2><div class="grid"><div class="pick"><b>六肖池</b><strong>{' · '.join(p['universe_zodiacs'])}</strong></div><div class="pick"><b>top</b><strong>{p['top_zodiac']}</strong><div class="source">09 · 21 · 33 · 45</div></div><div class="pick"><b>二肖</b><strong>{' ＋ '.join(p['pair_zodiacs'])}</strong></div><div class="pick"><b>三肖</b><strong>{' ＋ '.join(p['triple_zodiacs'])}</strong></div><div class="pick"><b>展示5肖</b><strong>{' · '.join(p['display_zodiacs_in_chart_order'])}</strong></div><div class="pick"><b>未展示替补</b><strong>{'、'.join(p['undisplayed_reserve_zodiacs'])}</strong></div></div><h3>展示20码（升序）</h3><div class="codes">{codes}</div><p class="muted">二肖/三肖共享鷄；若鷄不出现，两栏都会受影响。方案锁定截止346，不表示概率优势或中奖保证。</p></section>
<section class="card"><h2>346结果：按已发布346方案原样结算</h2><p><strong>2026-12-12 21:32:32</strong>：30牛、15龍、36羊、20豬、05虎、47猴 ＋ 18牛。独肖牛、虎、龍、羊、猴、豬；牛×2，额外重复球1。</p><table><thead><tr><th>栏目</th><th>赛前选择</th><th>命中</th><th>漏项</th><th>结算</th></tr></thead><tbody><tr><td>top</td><td>狗</td><td>—</td><td>狗</td><td>{s['top']['hit_count']}/{s['top']['slot_count']}</td></tr><tr><td>二肖</td><td>鷄、牛</td><td>牛</td><td>鷄</td><td>{s['pair']['hit_count']}/{s['pair']['slot_count']}</td></tr><tr><td>三肖</td><td>鷄、龍、鼠</td><td>龍</td><td>鷄、鼠</td><td>{s['triple']['hit_count']}/{s['triple']['slot_count']}</td></tr><tr><td>六肖池</td><td>狗、鷄、牛、龍、鼠、馬</td><td>牛、龍</td><td>狗、鷄、鼠、馬</td><td>{s['pool']['hit_count']}/{s['pool']['slot_count']}</td></tr><tr><td>展示5肖</td><td>狗、鷄、牛、龍、鼠</td><td>牛、龍</td><td>狗、鷄、鼠</td><td>{s['display']['hit_count']}/{s['display']['slot_count']}</td></tr><tr><td>未展示替补</td><td>馬</td><td>—</td><td>馬</td><td>{s['reserve']['hit_count']}/{s['reserve']['slot_count']}（不计展示）</td></tr></tbody></table><p class="muted">展示20码按七球口径中15、30及特码18，共3/20；平码中2码。该复盘不回写346赛前候选。</p></section>
<section class="card"><h2>12生肖多窗口复盘</h2><p>按近N期与紧邻、非重叠前N期比较；每格同时看球数与出镜期数。重复球逐个计数、每期出镜去重。窗口相关，差值只是描述统计。</p><p class="muted">完整频数表、变化表与逐肖审阅见<a href="2026347-analysis.md">完整报告</a>、<a href="2026347-zodiac-ledger.csv">CSV账本</a>。</p></section>
<section class="card"><h2>复算、预注册与发布附件</h2><div class="links"><a href="2026347-analysis.md">完整复盘/候选分析</a><a href="2026347-design.json">候选定义</a><a href="../pre-registration/2026347.json">开奖前预注册</a><a href="2026347-all7-draws.csv">1077期七球底表</a><a href="2026347-user-input-audit.csv">337–346来源审计</a><a href="2026347-zodiac-ledger.csv">12肖多窗口账本</a><a href="2026347-plan-settlement.csv">341–346逐栏结算</a><a href="2026347-plan-settlement.json">机器可读结算</a><a href="2026347-source-verification.json">双源核验记录</a><a href="archive/2026347-sources/README.md">来源原始快照</a><a href="2026347-build.py">构建/复算脚本</a><a href="2026347-verify.py">独立验证器</a><a href="2026347-frontend-qc.js">页面smoke</a><a href="2026347-frontend-qc.json">smoke结果</a><a href="2026347-verify-report.json">独立验证报告</a><a href="2026347.sha256">SHA-256清单</a></div><p class="muted">self-MD5与SHA-256是完整性校验，不是数字签名或可信时间戳；历史频率不改变未来概率。</p></section></main></body></html>'''

def preserve_346_release_assets():
    manifest=ROOT/'observations/2026346.sha256';baseline=BASELINE_COMMIT
    original=subprocess.check_output(['git','show',f'{baseline}:observations/2026346.sha256'],cwd=ROOT)
    assert manifest.read_bytes()==original,'346 original SHA file changed; stop'
    entries=[];snaproot=OBS/'archive/2026346-release-snapshot';snaproot.mkdir(parents=True,exist_ok=True)
    for line in original.decode().splitlines():
        h,rel=line.split('  ',1);base_bytes=subprocess.check_output(['git','show',f'{baseline}:{rel}'],cwd=ROOT)
        assert sha_bytes(base_bytes)==h,(rel,'baseline SHA mismatch')
        now=(ROOT/rel).read_bytes()
        if sha_bytes(now)!=h:
            # The snapshot folder's own README.md is descriptive; keep the historical site-root README separately.
            snaprel='shared-root-README.md' if rel=='README.md' else rel
            snap=snaproot/snaprel
            snap.parent.mkdir(parents=True,exist_ok=True)
            if snap.exists(): assert snap.read_bytes()==base_bytes,(rel,'snapshot conflict')
            else: snap.write_bytes(base_bytes)
            resolution=f'observations/archive/2026346-release-snapshot/{snaprel}'
            assert sha(snap)==h
        else: resolution=rel
        entries.append({'path':rel,'sha256':h,'verified_copy':resolution})
    snaproot=OBS/'archive/2026346-release-snapshot';snaproot.mkdir(parents=True,exist_ok=True)
    sha_copy=snaproot/'ORIGINAL-2026346.sha256'
    if sha_copy.exists(): assert sha_copy.read_bytes()==original
    else: sha_copy.write_bytes(original)
    summary={'status':'PASS_346_RELEASE_SNAPSHOT_REVALIDATED','source_commit':baseline,
      'original_manifest_path':'observations/2026346.sha256','manifest_entries':len(entries),
      'items':entries,'note':'Current shared entry points advance in this release; changed bytes are frozen at their 346 release SHA in this additive snapshot. The original 346 SHA manifest remains byte-identical.'}
    write_json(snaproot/'revalidation.json',summary)
    (snaproot/'README.md').write_text('# 2026346历史发布快照\n\n本目录冻结346发布时共享入口的原始文件。根目录历史README另存为`shared-root-README.md`，避免与本目录说明README冲突。原SHA清单的34项由`revalidation.json`逐项核验；未变文件核验当前路径，已推进文件核验原SHA副本。原版清单复制为`ORIGINAL-2026346.sha256`；仓库中的`observations/2026346.sha256`未改写。\n',encoding='utf-8')
    return summary

def write_release_manifest():
    """Write a deterministic SHA-256 inventory for the additive 347 release."""
    core=[
      'README.md','zodiac_trend.html','observations/README.md','observations/index.html',
      'pre-registration/README.md','pre-registration/2026347.json',
      'observations/2026346-all7-draws.csv','observations/2026346-user-input-audit.csv',
      'observations/2026346-plan-settlement.csv','observations/2026346-design.json','observations/2026346.sha256',
      'observations/2026347-all7-draws.csv','observations/2026347-user-input-audit.csv',
      'observations/2026347-step1-receipt.json','observations/2026347-source-verification.json',
      'observations/2026347-forward-period-check.json','observations/2026347-source-verify.py',
      'observations/2026347-build.py','observations/2026347-verify.py','observations/2026347-frontend-qc.js',
      'observations/2026347-frontend-qc.json','observations/2026347-design.json',
      'observations/2026347-manual-audit-metadata.json','observations/2026347-analysis.md',
      'observations/2026347-index.html','observations/2026347-zodiac-ledger.csv',
      'observations/2026347-plan-settlement.csv','observations/2026347-plan-settlement.json']
    paths=set()
    for rel in core:
        p=ROOT/rel
        assert p.is_file(),f'release manifest prerequisite missing: {rel}'
        paths.add(rel)
    optional='observations/2026347-verify-report.json'
    if (ROOT/optional).is_file():paths.add(optional)
    for folder in ('observations/archive/2026346-release-snapshot','observations/archive/2026347-sources',
                   'observations/archive/2026347-step1','observations/archive/2026347'):
        p=ROOT/folder;assert p.is_dir(),f'release archive missing: {folder}'
        paths.update(x.relative_to(ROOT).as_posix() for x in p.rglob('*') if x.is_file())
    manifest='observations/2026347.sha256'
    lines=[f"{sha(ROOT/rel)}  {rel}" for rel in sorted(paths) if rel!=manifest]
    (ROOT/manifest).write_text(chr(10).join(lines)+chr(10),encoding='utf-8')
    return len(lines)

def build():
    prereg=verify_prereg();rows=read_csv(DATA);assert rows[-1]['period']=='2026346'
    ev,recs=record_map();ledger=ledger_for(rows)
    write_csv(OBS/'2026347-zodiac-ledger.csv',ledger,list(ledger[0]))
    all_settles,plan,actual,actual_z,actual_n=settlement()
    settle_fields=list(all_settles[0])
    for x in ('number_hits_in_display','note'):
        if x not in settle_fields:settle_fields.append(x)
    for r in all_settles:
        for x in ('number_hits_in_display','note'):r.setdefault(x,'')
    write_csv(OBS/'2026347-plan-settlement.csv',all_settles,settle_fields)
    settle_obj=settlement_json(rows,all_settles,plan,actual,actual_z,actual_n,prereg,ev)
    write_json(OBS/'2026347-plan-settlement.json',settle_obj)
    detail=candidate_detail()
    design={'schema_version':'2026347-user-authorized-manual-candidate-v1','target_period':2026347,
      'analysis_cutoff_period':2026346,'publication_authorized':True,'authorization_scope':AUTH_SCOPE,
      'status':'pre-registered nonofficial conditional candidate',
      'pre_registration':{'path':'../pre-registration/2026347.json','created':prereg['created'],
        'self_md5':prereg['self_md5'],'input_sha256':prereg['input_commitment']['sha256']},
      'proposal':{**CANDIDATE,'number_codes_2026_map':detail['number_codes_2026_map'],
        'display_codes_sorted':detail['display_codes_sorted'],'universe_codes_sorted':detail['universe_codes_sorted'],
        'site_engine_format':'v5.0 shared-A manual slots: top, A/B pair, A/C/D triple; one pool identity is reserve.',
        'shared_identity_risk':detail['shared_identity_risk']},
      'analysis_method':{'counting':'All seven balls included; repeats count individually; appearance periods deduplicate within each draw.',
        'windows':list(WINDOWS),'comparison':'current N draws vs immediately preceding non-overlapping N draws',
        'selection_logic':'20/35/45 primary; 10 short-term caution; 100/250 background; qualitative human judgment only.',
        'limits':'Correlated windows, mixed historical provenance, mapping changes, and no demonstrated predictive edge.'},
      'source_counts':dict(Counter(r['source'] for r in rows)),
      'source_warnings':['1067 older local mixed-source rows remain unverified; 337–340 user-provided rows are not independently cross-checked.',
        '341–346 match period/date/ordered seven balls/zodiac labels across the macaujc endpoint and kj.10260 archive after glyph normalization.',
        'The sources can share upstream data and do not establish operator/regulator certification.',
        'Dates are visible in screenshots for 341–344 only; 345/346 dates are endpoint-derived.']}
    write_json(OBS/'2026347-design.json',design)
    write_json(OBS/'2026347-manual-audit-metadata.json',{'schema_version':'2026347-manual-audit-metadata-v1',
      'target_period':2026347,'analysis_cutoff_period':2026346,'publication_authorized':True,
      'authorization_scope':AUTH_SCOPE,'candidate':CANDIDATE,'source_counts':dict(Counter(r['source'] for r in rows)),
      'source_verification_path':'2026347-source-verification.json','source_verification_sha256':sha(SOURCE),
      'official_or_regulatory_certification':False,'previous_346_release_preserved_at':BASELINE_COMMIT,
      'previous_346_files_overwritten':False,'prohibited_legacy_deploy_script_executed':False})
    report=report_text(rows,ledger,all_settles,plan,actual,actual_z,actual_n,prereg,ev)
    (OBS/'2026347-analysis.md').write_text(report,encoding='utf-8')
    (OBS/'2026347-index.html').write_text(build_index_html(design,settle_obj,ev),encoding='utf-8')
    # Update inline dashboard DATA with independently cross-checked 341–346 dates/balls.
    chart_path=ROOT/'zodiac_trend.html';old=chart_path.read_text(encoding='utf-8')
    m=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order',old,re.S);assert m,'chart DATA object missing'
    d=json.loads(m.group(1));assert d['rows'][-1][0] in (2026345,2026346)
    idx={int(x[0]):x for x in d['rows']}
    for p in range(2026341,2026346):
        src=recs[p];r=idx[p]
        assert r[2]==src['numbers'][:6] and r[3]==[ORDER.index(z) for z in src['zodiacs'][:6]]
        assert r[4]==src['numbers'][6] and r[5]==ORDER.index(src['zodiacs'][6])
        r[1]=src['date'][5:].replace('-','/')
    newrow=[2026346,'12/12',recs[2026346]['numbers'][:6],
      [ORDER.index(z) for z in recs[2026346]['zodiacs'][:6]],recs[2026346]['numbers'][6],ORDER.index(recs[2026346]['zodiacs'][6])]
    if d['rows'][-1][0]==2026345:d['rows'].append(newrow)
    else:assert d['rows'][-1]==newrow,'chart already has different 346 row'
    d['rows']=sorted(d['rows'],key=lambda x:x[0])[-251:]
    assert len(d['rows'])==251 and d['rows'][0][0]==2026096 and d['rows'][-1]==newrow
    chart_text=old[:m.start(1)]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+old[m.end(1):]
    chart_text=re.sub(r'(<small id="h1sub">).*?(</small>)',r'\g<1>新澳门 2026096–2026346 · 251期数据\g<2>',chart_text,count=1)
    if 'class="review-link"' not in chart_text:
        marker='  <span class="opt-label">视图</span>'
        assert marker in chart_text
        chart_text=chart_text.replace(marker,'  <a href="observations/2026347-index.html" class="review-link">347复盘</a>'+chr(10)+marker,1)
    # User requested removing the source/date warning banner from the live chart.
    # Full provenance remains in the 347 review and audit artifacts.
    chart_text=re.sub(r'<div id="sourceWarning(?:346|347)"[^>]*>.*?</div>','',chart_text,count=1,flags=re.S)
    assert not re.search(r'<div id="sourceWarning(?:346|347)"',chart_text)
    chart_text=chart_text.replace('const userProvidedManual = r[0]>=2026334 && r[0]<=2026345;','const userProvidedManual = r[0]>=2026334 && r[0]<=2026340;')
    chart_text=chart_text.replace('人工方案展示 · 346覆盖型·六肖含替补·无摇号','人工方案展示 · 347覆盖型·六肖含替补·无摇号')
    dm=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=',chart_text,re.S);assert dm,'manual v5.0 mapping missing'
    dec=json.loads(dm.group(1));desired={'U':[0,1,4,6,9,10],'top':10,'A':9,'B':1,'C':4,'D':0,'top_overlap_mode':'coverage'}
    if '2026346' in dec:assert dec['2026346']==desired
    else:dec['2026346']=desired
    chart_text=chart_text[:dm.start(1)]+json.dumps(dec,ensure_ascii=False,separators=(',',':'))+chart_text[dm.end(1):]
    chart_text=re.sub(r'// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。[^\n]*',
      '// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。2026345键对应346候选；2026346键对应347候选：狗为top，鷄/牛为二，鷄/龍/鼠为三，馬为未展示替补。',chart_text,count=1)
    chart_path.write_text(chart_text,encoding='utf-8')
    archive_chart=OBS/'archive/2026347/zodiac_trend.html';archive_chart.parent.mkdir(parents=True,exist_ok=True);archive_chart.write_bytes(chart_text.encode('utf-8'))
    # Current README landing sections only; historical period-specific reports remain untouched.
    rootread=ROOT/'README.md';txt=rootread.read_text(encoding='utf-8')
    txt=txt.replace('**当前版本入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [346候选与341–345复盘](https://fffsw.github.io/zodiac-trend/observations/2026346-index.html)。',
      '**当前版本入口**：[走势图（347候选）](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [347候选与346复盘](https://fffsw.github.io/zodiac-trend/observations/2026347-index.html)。')
    oldbullet='- 本次复盘输入为本地混合来源未核验1067期（2024001–2026336）＋337–340四期用户／页面记录＋341–344四期用户截图，共1075期。341–344号码、生肖、日期及官方来源未独立核验；截图日期标为2026-12-07至12-10，与当前系统日期2026-10-13冲突。故四期在走势图日期留空、标作用户截图未核验；345方案只在“截图记录准确”的情景下讨论，不宣称这些开奖在当前日期已经发生。'
    newbullet='- 345历史发布时的输入快照为1067条本地混合来源记录＋337–340四条用户记录＋341–344四张截图。原版以2026-10-13为参考时点，故当时把截图日期写作冲突；到2026-12-12，341–346期号、日期、顺序及生肖标签已与macaujc和kj.10260两个端点交叉核对一致。此一致性不是官方认证；345旧报告及SHA保留为历史版本。'
    txt=txt.replace(oldbullet,newbullet)
    start=txt.index('## 当前346版本') if '## 当前346版本' in txt else txt.index('## 当前347版本')
    end=txt.index('## 345历史版本',start)
    current=f'''## 当前347版本（开奖前已预注册；非官方、条件性）

- **347候选：**六肖狗、鷄、牛、龍、鼠、馬；top狗；二肖鷄＋牛；三肖鷄＋龍＋鼠；展示5肖狗、鷄、牛、龍、鼠，馬为未展示替补。展示20码`{' '.join(f'{n:02d}' for n in detail['display_codes_sorted'])}`。完整理由与风险见[347复盘首页](observations/2026347-index.html)和[完整分析](observations/2026347-analysis.md)。
- 347候选已在开奖前登记于[`pre-registration/2026347.json`](pre-registration/2026347.json)，截止346。数据SHA、来源证据SHA、窗口指标、候选与Asia/Hong_Kong时点均记录；self-MD5不是签名或可信时间戳。
- 346为`30牛、15龍、36羊、20豬、05虎、47猴＋18牛`。341–346期号、日期、顺序及标签与macaujc历史JSON、kj.10260归档相符，但非官方/监管认证。341–344日期见用户截图，345–346日期来自网页端点；337–340与1067条本地旧记录仍未独立核验。
- 346原候选结算：top狗0/1、二肖鷄/牛1/2、三肖鷄/龍/鼠1/3、六肖池2/6、展示2/5、替补馬0/1；20码中15、30及特码18共3/20。见[结算CSV/JSON](observations/2026347-plan-settlement.csv)和[完整结算](observations/2026347-plan-settlement.json)。
- [双源记录](observations/2026347-source-verification.json) · [1077期底表](observations/2026347-all7-draws.csv) · [来源审计](observations/2026347-user-input-audit.csv) · [12肖账本](observations/2026347-zodiac-ledger.csv) · [SHA清单](observations/2026347.sha256)。
- [构建器](observations/2026347-build.py) · [独立验证器](observations/2026347-verify.py) · [前端smoke](observations/2026347-frontend-qc.js) · [独立验证报告](observations/2026347-verify-report.json) · [smoke结果](observations/2026347-frontend-qc.json)。旧346页面、报告和SHA清单保留；本版在[更正说明](observations/2026347-analysis.md)更新其过时日期提示。

## 346历史发布（保留；赛后在347复盘中结算）

346原始候选页与SHA保留于[346历史首页](observations/2026346-index.html)、[346完整分析](observations/2026346-analysis.md)、[346原SHA](observations/2026346.sha256)。历史文件不回写；共享入口的346发布原貌由`observations/archive/2026346-release-snapshot/`按原SHA保全。

'''
    rootread.write_text(txt[:start]+current+txt[end:],encoding='utf-8')
    obsread=OBS/'README.md';txt=obsread.read_text(encoding='utf-8')
    start=txt.index('## 346期：') if '## 346期：' in txt else txt.index('## 347期：')
    end=txt.index('## 345历史发布页',start)
    cur=f'''## 347期：346赛后复盘与开奖前候选（非官方）

- **候选：**六肖狗、鷄、牛、龍、鼠、馬；top狗；二肖鷄＋牛；三肖鷄＋龍＋鼠；展示狗、鷄、牛、龍、鼠，馬为替补。展示20码`{' '.join(f'{n:02d}' for n in detail['display_codes_sorted'])}`。候选开奖前登记于`../pre-registration/2026347.json`。
- **346双源复核及结算：**30牛、15龍、36羊、20豬、05虎、47猴＋18牛，2026-12-12 21:32:32；top0/1、二肖1/2、三肖1/3、六肖池2/6、展示2/5、替补0/1；展示20码命中15、30和特码18。
- [347首页](2026347-index.html) · [完整分析](2026347-analysis.md) · [来源核验](2026347-source-verification.json) · [预注册](../pre-registration/2026347.json)。
- [1077期底表](2026347-all7-draws.csv) · [337–346来源审计](2026347-user-input-audit.csv) · [多窗口账本](2026347-zodiac-ledger.csv) · [逐栏结算](2026347-plan-settlement.csv) · [SHA](2026347.sha256)。
- [构建器](2026347-build.py) · [独立验证器](2026347-verify.py) · [前端smoke](2026347-frontend-qc.js) · [独立验证报告](2026347-verify-report.json) · [smoke结果](2026347-frontend-qc.json)。341–346交叉一致不等于官方认证；337–340和1067条本地旧数据仍未独立核验。

## 346历史发布页（保留）

[346历史首页](2026346-index.html) · [346完整分析](2026346-analysis.md) · [346原SHA](2026346.sha256)。346候选原貌不改；后续赛后结算另列于347报告。\n\n'''
    obsread.write_text(txt[:start]+cur+txt[end:],encoding='utf-8')
    # Current preregistration index is additive; old period files remain untouched.
    pread=ROOT/'pre-registration/README.md';txt=pread.read_text(encoding='utf-8')
    block='## 2026347：346截点的开奖前候选\n\n- [预注册JSON](2026347.json) · [统计与复盘](../observations/2026347-analysis.md) · [候选设计](../observations/2026347-design.json) · [双源核验](../observations/2026347-source-verification.json)。目标347，输入截止346；self-MD5不是可信时间戳或数字签名。\n\n'
    if '## 2026347：' in txt:
        txt=re.sub(r'## 2026347：[\s\S]*?(?=\n2026310：)',block.rstrip(chr(10))+chr(10),txt,count=1)
    else:
        marker='\n\n2026310：'
        assert marker in txt
        txt=txt.replace(marker,'\n\n'+block+'2026310：',1)
    pread.write_text(txt,encoding='utf-8')
    # Update only the first/current card in the observations landing page.
    landing=OBS/'index.html';txt=landing.read_text(encoding='utf-8')
    txt=txt.replace('当前候选为346（用户已授权发布）','当前候选为347（已开奖前预注册；非官方、条件性）')
    txt=txt.replace('341–345逐球复盘','341–346逐球复盘')
    pat=r'(<header>[\s\S]*?</header>\s*<main>\s*)<section class="card">[\s\S]*?</section>'
    card=f'''<section class="card">
<h2>347候选与346赛后复盘（当前；非官方、条件性）</h2>
<p><strong>预注册：</strong>347候选于开奖前按346期截点锁定。六肖狗、鷄、牛、龍、鼠、馬；top狗；二肖鷄＋牛；三肖鷄＋龍＋鼠；展示狗、鷄、牛、龍、鼠，馬为未展示替补。展示20码 <code>{' '.join(f'{n:02d}' for n in detail['display_codes_sorted'])}</code>。</p>
<p><strong>346结算：</strong>30牛、15龍、36羊、20豬、05虎、47猴＋18牛；双源记录日期2026-12-12。原方案top0/1、二肖1/2、三肖1/3、池2/6、展示2/5、替补0/1；展示号码中15、30和特码18。</p>
<p><strong>来源边界：</strong>341–346与macaujc历史JSON及kj.10260归档交叉一致，但不代表官方认证；337–340及1067条旧数据未独立核验。旧346的10月13日时点提示已在本版更正，历史文件保留。</p>
<ul><li><a href="2026347-index.html">347复盘首页</a> · <a href="2026347-analysis.md">完整报告</a> · <a href="../pre-registration/2026347.json">开奖前预注册</a> · <a href="../zodiac_trend.html">走势图</a></li><li><a href="2026347-source-verification.json">双源记录</a> · <a href="2026347-zodiac-ledger.csv">多窗口账本</a> · <a href="2026347-all7-draws.csv">1077期底表</a> · <a href="2026347-plan-settlement.csv">结算CSV</a> · <a href="2026347-verify-report.json">独立验证报告</a> · <a href="2026347-frontend-qc.json">smoke结果</a> · <a href="2026347.sha256">SHA-256</a></li></ul>
<p class="muted">346历史页、报告与原SHA保留：<a href="2026346-index.html">346首页</a> · <a href="2026346-analysis.md">346报告</a> · <a href="2026346.sha256">346 SHA</a>。345及更早档案仍在下方。</p>
</section>'''
    new,count=re.subn(pat,lambda m:m.group(1)+card,txt,count=1);assert count==1,'could not replace current observations card'
    landing.write_text(new,encoding='utf-8')
    hist=preserve_346_release_assets()
    manifest_entries=write_release_manifest()
    summary={'status':'BUILT_2026347_RELEASE','rows':len(rows),'latest_period':rows[-1]['period'],
      'source_counts':dict(Counter(r['source'] for r in rows)),'candidate':CANDIDATE,
      'display_codes':detail['display_codes_sorted'],'universe_codes':detail['universe_codes_sorted'],
      'settlement_346':{r['slot']:f"{r['hits']}/{r['slots']}" for r in all_settles if r['target_period']=='2026346'},
      'chart_periods':[d['rows'][0][0],d['rows'][-1][0]],'prereg_self_md5':prereg['self_md5'],
      'historical_346_manifest_entries_revalidated':hist['manifest_entries'],'release_manifest_entries':manifest_entries}
    print(json.dumps(summary,ensure_ascii=False,indent=2))

def main():
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--step1-preview',action='store_true');g.add_argument('--step1-write',action='store_true')
    g.add_argument('--preregister',action='store_true');g.add_argument('--build',action='store_true')
    a=ap.parse_args()
    if a.build and (ROOT/'pre-registration/2026347-amendment-01.json').exists():
        ap.error('the original v0 builder is frozen after amendment-01; refusing to overwrite the active revision. Use 2026347-amendment-01-build.py for read-only manifest refreshes and release verification.')
    if a.step1_preview:preview()
    elif a.step1_write:write_step1()
    elif a.preregister:preregister()
    else:build()
if __name__=='__main__':main()
