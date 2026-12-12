#!/usr/bin/env python3
"""Independent, offline-first validator for the initial 347 lock and amendment-01.

This implementation is separate from both builders: it recomputes source rows,
settlements, window statistics, amendment scores, chart wiring and immutable
pre-registration checks. It does not mutate source data. `--write-report` saves
an updated validation receipt.
"""
from __future__ import annotations
import argparse,csv,gzip,hashlib,json,re,subprocess
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1];OBS=ROOT/'observations';DATA=OBS/'2026347-all7-draws.csv'
BASE_COMMIT='158d9e5edb043d5e564ff7c278dc33f5bcdd6608'
ZODIACS=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
WINDOWS=[5,10,20,35,45,100,250]
AMENDMENT_WEIGHTS={5:.07,10:.10,20:.20,35:.20,45:.18,100:.15,250:.10}
BALL_TO_ZOD={1:'馬',2:'蛇',3:'龍',4:'兔',5:'虎',6:'牛',7:'鼠',8:'豬',9:'狗',10:'鷄',11:'猴',12:'羊',13:'馬',14:'蛇',15:'龍',16:'兔',17:'虎',18:'牛',19:'鼠',20:'豬',21:'狗',22:'鷄',23:'猴',24:'羊',25:'馬',26:'蛇',27:'龍',28:'兔',29:'虎',30:'牛',31:'鼠',32:'豬',33:'狗',34:'鷄',35:'猴',36:'羊',37:'馬',38:'蛇',39:'龍',40:'兔',41:'虎',42:'牛',43:'鼠',44:'豬',45:'狗',46:'鷄',47:'猴',48:'羊',49:'馬'}
CODES={'鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
 '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
 '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
EXPECTED={'狗','鷄','牛','龍','鼠','馬'}

def digest_bytes(data):return hashlib.sha256(data).hexdigest()
def digest(p):return digest_bytes(Path(p).read_bytes())
def read_json(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def read_csv(p):
    with Path(p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write_json(p,obj):
    Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def balls(r):return [int(r[f'ball_{i}']) for i in range(1,8)]
def zods(r):return [r[f'zodiac_{i}'] for i in range(1,8)]
def ordered(items):return [z for z in ZODIACS if z in set(items)]
def md5_check(obj):
    x=dict(obj);x['self_md5']=''
    return hashlib.md5(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2).encode()).hexdigest()
def standardized_trend_rank(lmap,weights):
    scores={z:0.0 for z in ZODIACS};components={}
    for w in WINDOWS:
        db={z:int(lmap[(w,z)]['delta_ball_count']) for z in ZODIACS}
        da={z:int(lmap[(w,z)]['delta_appearance_periods']) for z in ZODIACS}
        def zscore(d):
            vals=list(d.values());mu=sum(vals)/len(vals)
            sd=(sum((x-mu)**2 for x in vals)/len(vals))**.5
            assert sd>0
            return {z:(d[z]-mu)/sd for z in ZODIACS}
        zb=zscore(db);za=zscore(da)
        components[w]={z:.5*(zb[z]+za[z]) for z in ZODIACS}
        for z in ZODIACS:scores[z]+=weights[w]*components[w][z]
    ranking=sorted(ZODIACS,key=lambda z:(-scores[z],ZODIACS.index(z)))
    return scores,ranking,components
def parse_chart(chart):
    m=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order',chart,re.S)
    assert m,'chart DATA block missing'
    d=json.loads(m.group(1))
    q=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=',chart,re.S)
    assert q,'manual v5.0 decision object missing'
    return d,json.loads(q.group(1))
def markdown_table(text,header):
    lines=text.splitlines()
    try:i=lines.index(header)+1
    except ValueError:raise AssertionError('table header not found: '+header)
    rows=[]
    for line in lines[i:]:
        if not line.startswith('|'):
            if rows:break
            continue
        c=[x.strip() for x in line.strip().strip('|').split('|')]
        if c and all(set(x)<=set('-:') for x in c):continue
        rows.append(c)
    return rows

def verify_release_manifest(ignore_report_hash=False):
    path=OBS/'2026347.sha256';assert path.is_file(),'347 release SHA manifest missing'
    lines=path.read_text(encoding='utf-8').splitlines();entries=[]
    for line in lines:
        digest_hex,rel=line.split('  ',1)
        assert re.fullmatch(r'[0-9a-f]{64}',digest_hex),('malformed SHA-256',line)
        assert rel!='observations/2026347.sha256' and not rel.startswith('/') and '..' not in Path(rel).parts
        entries.append((rel,digest_hex))
    names=[x[0] for x in entries]
    assert names==sorted(set(names)),'manifest paths must be sorted and unique'
    for rel,expected in entries:
        p=ROOT/rel;assert p.is_file(),('manifest path missing',rel)
        if ignore_report_hash and rel=='observations/2026347-verify-report.json':continue
        assert digest(p)==expected,('release SHA-256 mismatch',rel)
    required={'README.md','zodiac_trend.html','observations/README.md','observations/index.html',
      'pre-registration/README.md','pre-registration/2026347.json','observations/2026347-all7-draws.csv',
      'observations/2026347-user-input-audit.csv','observations/2026347-source-verification.json',
      'observations/2026347-forward-period-check.json','observations/2026347-build.py',
      'observations/2026347-source-verify.py','observations/2026347-verify.py',
      'observations/2026347-frontend-qc.js','observations/2026347-frontend-qc.json',
      'observations/2026347-design.json','observations/2026347-analysis.md','observations/2026347-index.html',
      'observations/2026347-zodiac-ledger.csv','observations/2026347-plan-settlement.csv',
      'observations/2026347-plan-settlement.json','observations/2026347-amendment-01-build.py',
      'observations/2026347-amendment-01-analysis.md','observations/2026347-amendment-01-index.html',
      'observations/2026347-amendment-01-score.json','observations/2026347-amendment-01-forward-check.json',
      'observations/2026347-prepublish-status-check.json',
      'pre-registration/2026347-amendment-01.json','observations/2026346.sha256',
      'observations/archive/2026347-revision0/README.md',
      'observations/archive/2026347-revision0/2026347-v0-release.sha256',
      'observations/archive/2026347-revision0/snapshot-index.json',
      'observations/archive/2026347-revision0/snapshot/zodiac_trend.html',
      'observations/archive/2026347-revision0/snapshot/observations/2026347-index.html',
      'observations/archive/2026347-revision0/snapshot/observations/2026347-analysis.md',
      'observations/archive/2026347-revision0/snapshot/observations/2026347-design.json',
      'observations/archive/2026347-revision0/snapshot/observations/2026347-verify-report.json',
      'observations/archive/2026347-revision0/snapshot/observations/2026347-frontend-qc.json',
      'observations/archive/2026347-revision0/snapshot/observations/2026347.sha256',
      'observations/archive/2026347-revision0/snapshot/pre-registration/2026347.json',
      'observations/archive/2026346-release-snapshot/ORIGINAL-2026346.sha256',
      'observations/archive/2026346-release-snapshot/shared-root-README.md',
      'observations/archive/2026347-sources/kj-history-2033.html.gz',
      'observations/archive/2026347-step1/2026346-all7-draws-pre-step1.csv',
      'observations/archive/2026347/zodiac_trend.html'}
    if (OBS/'2026347-verify-report.json').is_file():required.add('observations/2026347-verify-report.json')
    assert required.issubset(set(names)),('manifest missing required release paths',sorted(required-set(names)))
    return {'entries':len(entries),'status':'PASS','verify_report_included':'observations/2026347-verify-report.json' in names}

def verify_history_manifest():
    manifest=OBS/'2026346.sha256'
    pinned=subprocess.check_output(['git','show',f'{BASE_COMMIT}:observations/2026346.sha256'],cwd=ROOT)
    assert manifest.read_bytes()==pinned,'historical 346 SHA manifest file changed'
    archive=OBS/'archive/2026346-release-snapshot'
    entries=manifest.read_text(encoding='utf-8').splitlines();used_archive=[];resolved={}
    for line in entries:
        expected,rel=line.split('  ',1)
        raw=subprocess.check_output(['git','show',f'{BASE_COMMIT}:{rel}'],cwd=ROOT)
        assert digest_bytes(raw)==expected,(rel,'pinned Git tree disagrees with historical SHA')
        current=ROOT/rel
        if current.is_file() and digest(current)==expected:
            resolved[rel]=rel;continue
        snaprel='shared-root-README.md' if rel=='README.md' else rel
        snap=archive/snaprel
        assert snap.is_file() and digest(snap)==expected,(rel,'current/snapshot does not preserve 346 SHA')
        resolved[rel]=f'observations/archive/2026346-release-snapshot/{snaprel}';used_archive.append(rel)
    assert (archive/'ORIGINAL-2026346.sha256').read_bytes()==pinned
    summary=read_json(archive/'revalidation.json')
    assert summary['status']=='PASS_346_RELEASE_SNAPSHOT_REVALIDATED' and summary['source_commit']==BASE_COMMIT
    assert summary['manifest_entries']==len(entries) and len(summary['items'])==len(entries)
    itemmap={x['path']:x for x in summary['items']}
    assert set(itemmap)=={line.split('  ',1)[1] for line in entries}
    for line in entries:
        expected,rel=line.split('  ',1)
        assert itemmap[rel]['sha256']==expected and itemmap[rel]['verified_copy']==resolved[rel]
    return {'status':'PASS','entries':len(entries),'shared_files_snapshot_count':len(used_archive),'snapshotted_paths':used_archive}

def verify_v0_snapshot():
    base='8892727fe473e8972f8b5eedd8b07f6fc2638f71'
    a=OBS/'archive/2026347-revision0';manifest=a/'2026347-v0-release.sha256'
    pinned=subprocess.check_output(['git','show',f'{base}:observations/2026347.sha256'],cwd=ROOT)
    assert manifest.read_bytes()==pinned,'archived v0 manifest differs from the pre-amendment commit'
    idx=read_json(a/'snapshot-index.json');assert idx['source_commit']==base
    for rel,h in idx['checksums'].items():
        p=a/'snapshot'/rel;assert p.is_file() and digest(p)==h,(rel,'v0 snapshot checksum mismatch')
    entries=manifest.read_text(encoding='utf-8').splitlines()
    for line in entries:
        h,rel=line.split('  ',1);raw=subprocess.check_output(['git','show',f'{base}:{rel}'],cwd=ROOT)
        assert digest_bytes(raw)==h,(rel,'v0 manifest does not match pinned pre-amendment tree')
    return {'status':'PASS_INITIAL_347_VERSION_PRESERVED','manifest_entries':len(entries),
      'snapshotted_paths':len(idx['snapshotted_paths']),'source_commit':base}

def validate(write_report=False):
    base=read_csv(OBS/'2026346-all7-draws.csv');rows=read_csv(OBS/'2026347-all7-draws.csv')
    audit=read_csv(OBS/'2026347-user-input-audit.csv')
    expected_fields=['period','date','source',*(f'ball_{i}' for i in range(1,8)),*(f'zodiac_{i}' for i in range(1,8)),'distinct_zodiacs','repeat_extra_balls']
    assert len(base)==1076 and base[0]['period']=='2024001' and base[-1]['period']=='2026345'
    assert digest(OBS/'2026346-all7-draws.csv')=='e8a602f4f9500b09c45180cb00161825c283d9540e25fc752130c40890a1343f'
    backup=OBS/'archive/2026347-step1/2026346-all7-draws-pre-step1.csv'
    assert backup.is_file() and digest(backup)==digest(OBS/'2026346-all7-draws.csv')
    assert len(rows)==1077 and list(rows[0])==expected_fields and rows[0]['period']=='2024001' and rows[-1]['period']=='2026346'
    ids=[int(r['period']) for r in rows]
    assert ids==sorted(set(ids)) and ids[0]==2024001 and ids[-1]==2026346
    by={int(r['period']):r for r in rows}
    src=read_json(OBS/'2026347-source-verification.json')
    assert src['agreement'].startswith('PASS:') and src['official_or_regulatory_certification'] is False
    source_records={int(r['period']):r for r in src['records']}
    assert set(source_records)==set(range(2026341,2026347))
    source_counts=Counter(r['source'] for r in rows)
    assert source_counts==Counter({'local_csv_mixed_source_unverified':1067,'user_provided_unverified':4,'user_screenshot_crosschecked_two_sources':6})
    for r in rows:
        n=balls(r);z=zods(r)
        assert len(n)==len(z)==7 and all(1<=x<=49 for x in n) and all(s in ZODIACS for s in z)
        assert int(r['distinct_zodiacs'])==len(set(z)) and int(r['repeat_extra_balls'])==7-len(set(z))
        if int(r['period'])>=2026048:assert [BALL_TO_ZOD[x] for x in n]==z,r['period']
    # Preserve all source values while upgrading only the 341–345 date/source fields and appending 346.
    old_by={int(r['period']):r for r in base}
    assert set(old_by).issubset(by)
    for p,old in old_by.items():
        new=by[p]
        for k in expected_fields:
            if 2026341<=p<=2026345 and k in ('date','source'):continue
            assert old[k]==new[k],(p,k,'unexpected change to prior source row')
    for p in range(2026341,2026347):
        s=source_records[p];r=by[p]
        assert r['date']==s['date'] and balls(r)==s['numbers'] and zods(r)==s['zodiacs']
        assert r['source']=='user_screenshot_crosschecked_two_sources'
    assert by[2026346]['date']=='2026-12-12' and balls(by[2026346])==[30,15,36,20,5,47,18]
    assert zods(by[2026346])==['牛','龍','羊','豬','虎','猴','牛']
    # Source snapshots and actual response hashes.
    capture=OBS/'archive/2026347-sources';page=gzip.decompress((capture/'kj-history-2033.html.gz').read_bytes())
    assert digest_bytes(page)==src['sources'][1]['page_sha256']==src['captures']['archive_uncompressed_sha256']
    assert digest(capture/'kj-history-2033.html.gz')==src['captures']['archive_gzip_sha256']
    assert len(page)==src['sources'][1]['page_bytes']
    for p,s in source_records.items():
        raw=(capture/f'api-{p}.json').read_bytes();assert digest_bytes(raw)==s['api_response_sha256']
        obj=json.loads(raw);d=obj['data'][0]
        assert int(d['expect'])==p and d['openTime'][:10]==s['date']
        assert [int(x) for x in d['openCode'].split(',')]==s['numbers']
        api_z=['鷄' if z in ('雞','鶏') else z for z in d['zodiac'].split(',')]
        assert api_z==s['zodiacs']
    assert src['sources'][0]['http_statuses']=={str(p):200 for p in range(2026341,2026347)}
    assert src['sources'][1]['http_status']==200
    # User screenshots: their hashes are recorded, dates are visible for 341–344 only.
    expected_shots={'image-4.png':'92e88cd8d84be640281407ea9ab245cb9dcca9cd179e905b4559602f826f528a',
      'image-5.png':'7c6f14e98a4e6439819caf5783aaf15f9a497efc0f1169f46d115bd7d89934a1',
      'image-6.png':'e58c8cf639ae4cffa3740497a814cce6e49707b4b5fed4ff176c3aef52d8e910'}
    assert {x['file']:x['sha256'] for x in src['user_screenshot_transcription']['screenshots']}==expected_shots
    assert [x['periods'] for x in src['user_screenshot_transcription']['screenshots']]==[[2026341,2026342,2026343,2026344],[2026345],[2026346]]
    assert src['user_screenshot_transcription']['dates_visible_for_periods']==[2026341,2026342,2026343,2026344]
    assert src['user_screenshot_transcription']['dates_not_visible_for_periods']==[2026345,2026346]
    # Audit rows independently bind screenshots, parsed records and dates.
    assert [int(r['period']) for r in audit]==list(range(2026337,2026347))
    au={int(r['period']):r for r in audit}
    for p in range(2026341,2026347):
        a=au[p];s=source_records[p]
        assert a['date_crosschecked']==s['date']
        assert a['verification_sources']=='macaujc history JSON endpoint + kj.10260 historical archive'
        assert a['api_response_sha256']==s['api_response_sha256'] and a['archive_page_sha256']==s['archive_page_sha256']
        assert a['screenshot_sha256']==expected_shots['image-4.png' if p<=2026344 else ('image-5.png' if p==2026345 else 'image-6.png')]
        assert [int(a[f'ball_{i}']) for i in range(1,7)]+[int(a['ball_7_special'])]==s['numbers']
        assert [a[f'zodiac_{i}'] for i in range(1,7)]+[a['zodiac_7_special']]==s['zodiacs']
    # Independently recompute all seven windows and the full-history counts.
    ledger=read_csv(OBS/'2026347-zodiac-ledger.csv');expected=[]
    for w in WINDOWS:
        cur=rows[-w:];prev=rows[-2*w:-w]
        def tally(chunk):
            bc=Counter();pc=Counter()
            for q in chunk:
                z=zods(q);bc.update(z);pc.update(set(z))
            return bc,pc
        cb,cp=tally(cur);pb,pp=tally(prev)
        ct=Counter(q['source'] for q in cur);pt=Counter(q['source'] for q in prev)
        for z in ZODIACS:
            expected.append({'window_draws':str(w),'current_start':cur[0]['period'],'current_end':cur[-1]['period'],
              'previous_start':prev[0]['period'],'previous_end':prev[-1]['period'],'zodiac':z,
              'current_ball_count':str(cb[z]),'current_appearance_periods':str(cp[z]),
              'previous_ball_count':str(pb[z]),'previous_appearance_periods':str(pp[z]),
              'delta_ball_count':str(cb[z]-pb[z]),'delta_appearance_periods':str(cp[z]-pp[z]),
              'current_user_or_screenshot_rows':str(sum(v for k,v in ct.items() if k!='local_csv_mixed_source_unverified')),
              'previous_user_or_screenshot_rows':str(sum(v for k,v in pt.items() if k!='local_csv_mixed_source_unverified')),
              'current_crosschecked_rows':str(ct['user_screenshot_crosschecked_two_sources']),
              'previous_crosschecked_rows':str(pt['user_screenshot_crosschecked_two_sources'])})
    assert ledger==expected and len(ledger)==84,'window ledger mismatch'
    lmap={(int(r['window_draws']),r['zodiac']):r for r in ledger}
    all_b=Counter(z for r in rows for z in zods(r));all_p=Counter(z for r in rows for z in set(zods(r)))
    analysis=(OBS/'2026347-analysis.md').read_text(encoding='utf-8')
    h='|生肖|'+'|'.join(f'近{w}球数/出镜期' for w in WINDOWS)+'|全史球数/出镜期|'
    freq=markdown_table(analysis,h);assert len(freq)==12
    for r in freq:
        z=r[0];want=[f"{lmap[(w,z)]['current_ball_count']}/{lmap[(w,z)]['current_appearance_periods']}" for w in WINDOWS]+[f'{all_b[z]}/{all_p[z]}']
        assert r[1:]==want,(z,r[1:],want)
    hd='|生肖|'+'|'.join(f'Δ近{w}球/出镜期' for w in WINDOWS)+'|'
    delta=markdown_table(analysis,hd);assert len(delta)==12
    for r in delta:
        z=r[0];want=[f"{int(lmap[(w,z)]['delta_ball_count']):+d}/{int(lmap[(w,z)]['delta_appearance_periods']):+d}" for w in WINDOWS]
        assert r[1:]==want,(z,r[1:],want)
    # Verify all six settlement rows for the published 346 candidate; retain prior archived settlements.
    oldset=read_csv(OBS/'2026346-plan-settlement.csv');newset=read_csv(OBS/'2026347-plan-settlement.csv')
    expected_old=[]
    for r in oldset:
        q={**r,'number_hits_in_display':'','note':''}
        if 2026341<=int(r['target_period'])<=2026345:q['source']='user_screenshot_crosschecked_two_sources'
        expected_old.append(q)
    assert len(oldset)==21 and len(newset)==27 and newset[:21]==expected_old
    draw346=by[2026346];actual=set(zods(draw346));actual_num=set(balls(draw346))
    design346=read_json(OBS/'2026346-design.json')['proposal']
    choices={'top':[design346['top_zodiac']],'pair':design346['pair_zodiacs'],'triple':design346['triple_zodiacs'],
      'pool':design346['universe_zodiacs'],'display':design346['display_zodiacs_in_chart_order'],
      'reserve':design346['undisplayed_reserve_zodiacs']}
    got=newset[21:]
    assert [r['slot'] for r in got]==list(choices)
    for r in got:
        c=choices[r['slot']];hit=[z for z in c if z in actual];miss=[z for z in c if z not in actual]
        assert r['target_period']=='2026346' and r['version']=='346-published-predraw' and r['settled']=='True'
        assert r['chosen_zodiacs']=='、'.join(c) and r['actual_unique_zodiacs']=='、'.join(ordered(actual))
        assert r['hit_zodiacs']=='、'.join(hit) and r['missed_zodiacs']=='、'.join(miss)
        assert int(r['hits'])==len(hit) and int(r['slots'])==len(c)
    expected_hits={s:(h,n) for s,h,n in [('top',0,1),('pair',1,2),('triple',1,3),('pool',2,6),('display',2,5),('reserve',0,1)]}
    for r in got:assert (int(r['hits']),int(r['slots']))==expected_hits[r['slot']]
    shown=set(n for z in choices['display'] for n in CODES[z])
    assert sorted(actual_num&shown)==[15,18,30] and sorted(set(balls(draw346)[:6])&shown)==[15,30]
    assert balls(draw346)[6] in shown
    settlement_json=read_json(OBS/'2026347-plan-settlement.json')
    assert settlement_json['target_period']==2026347 and settlement_json['analysis_cutoff_period']==2026346
    assert settlement_json['input_rows']==1077 and settlement_json['source_counts']==dict(source_counts)
    assert settlement_json['published_346_candidate_settlement']['settlement']['pool']['hit_count']==2
    assert settlement_json['published_346_candidate_settlement']['all_seven_number_hits_in_display']==[15,18,30]
    # Candidate and self-check locked to current input and two-source evidence.
    pre=read_json(ROOT/'pre-registration/2026347.json')
    assert pre['self_md5']==md5_check(pre) and pre['target_period']==2026347 and pre['analysis_cutoff_period']==2026346
    assert pre['input_commitment']['sha256']==digest(DATA) and pre['input_commitment']['source_verification_sha256']==digest(OBS/'2026347-source-verification.json')
    assert pre['pre_draw_freshness_check']['api_result_count']==0 and pre['pre_draw_freshness_check']['archive_period_347_absent'] is True
    freshness_path=OBS/'2026347-forward-period-check.json';freshness=read_json(freshness_path)
    assert digest(freshness_path)==pre['pre_draw_freshness_check']['sha256']
    assert freshness['status']=='PASS_347_NO_RESULT_PRESENT_BEFORE_PREREGISTRATION'
    assert freshness['api_http_status']==200 and freshness['api_result_count']==0
    assert freshness['archive_http_status']==200 and freshness['period_347_absent_from_archive'] is True
    assert freshness['checked_at_hong_kong']==pre['pre_draw_freshness_check']['checked_at_hong_kong']
    created=datetime.fromisoformat(pre['created']);checked=datetime.fromisoformat(freshness['checked_at_hong_kong'])
    assert created>=checked and created.date().isoformat()=='2026-12-12'
    assert created.time().isoformat()>'21:32:32' # 346 draw was complete before the 347 lock.
    candidate_detail=pre['candidate'];cand=candidate_detail['proposal'];design=read_json(OBS/'2026347-design.json')['proposal']
    assert all(design[k]==v for k,v in cand.items()) and set(cand['universe_zodiacs'])==EXPECTED
    assert cand['top_zodiac']=='狗' and cand['pair_zodiacs']==['鷄','牛']
    assert cand['triple_zodiacs']==['鷄','龍','鼠']
    assert cand['display_zodiacs_in_chart_order']==['狗','鷄','牛','龍','鼠']
    assert cand['undisplayed_reserve_zodiacs']==['馬']
    shown=sorted(n for z in cand['display_zodiacs_in_chart_order'] for n in CODES[z])
    pool=sorted(n for z in cand['universe_zodiacs'] for n in CODES[z])
    assert shown==candidate_detail['display_codes_sorted']==design['display_codes_sorted'] and len(shown)==20 and len(set(shown))==20
    assert pool==candidate_detail['universe_codes_sorted']==design['universe_codes_sorted'] and len(pool)==25
    assert candidate_detail['number_codes_2026_map']==design['number_codes_2026_map']=={z:CODES[z] for z in cand['universe_zodiacs']}
    # Verify additive pre-draw amendment-01 without changing the original registration.
    amend=read_json(ROOT/'pre-registration/2026347-amendment-01.json')
    assert amend['self_md5']==md5_check(amend) and amend['target_period']==2026347
    assert amend['revision']=='amendment-01' and amend['analysis_cutoff_period']==2026346
    assert amend['original_registration']['path']=='pre-registration/2026347.json'
    assert amend['original_registration']['retained_unchanged'] is True
    assert amend['original_registration']['self_md5']==pre['self_md5']
    assert amend['original_registration']['sha256']==digest(ROOT/'pre-registration/2026347.json')
    assert amend['input_commitment']['sha256']==digest(DATA)
    assert amend['input_commitment']['source_verification_sha256']==digest(OBS/'2026347-source-verification.json')
    fresh1=OBS/'2026347-amendment-01-forward-check.json';fresh1j=read_json(fresh1)
    assert amend['freshness_check']['sha256']==digest(fresh1)
    assert fresh1j['status']=='PASS_347_STILL_UNOPENED_BEFORE_AMENDMENT_01'
    assert fresh1j['api_http_status']==200 and fresh1j['api_result_count']==0
    assert fresh1j['archive_http_status']==200 and fresh1j['period_347_absent_from_archive'] is True
    assert amend['freshness_check']['checked_at_hong_kong']==fresh1j['checked_at_hong_kong']
    assert datetime.fromisoformat(amend['created'])>=datetime.fromisoformat(fresh1j['checked_at_hong_kong'])
    prepublish_path=OBS/'2026347-prepublish-status-check.json';prepublish=read_json(prepublish_path)
    assert prepublish['status']=='PASS_347_ABSENT_AT_PUBLICATION_PRECHECK' and prepublish['target_period']==2026347
    api_check=prepublish['sources']['api'];archive_check=prepublish['sources']['historical_archive']
    assert api_check['http_status']==200 and api_check['result'] is True and api_check['record_count']==0 and api_check['period_347_present'] is False
    assert archive_check['http_status']==200 and archive_check['period_347_present'] is False
    assert datetime.fromisoformat(prepublish['checked_at_utc'])>=datetime.fromisoformat(amend['created']).astimezone(timezone.utc)
    assert datetime.fromisoformat(prepublish['started_at_utc'])<=datetime.fromisoformat(prepublish['checked_at_utc'])
    assert 'not proof' in prepublish['note'] and 'not' in prepublish['note']
    score_path=OBS/'2026347-amendment-01-score.json'
    assert amend['score_report']['path']=='observations/2026347-amendment-01-score.json'
    assert amend['score_report']['sha256']==digest(score_path),'amendment must pin the exact score report it references'
    score_doc=read_json(score_path)
    assert score_doc['input']['sha256']==digest(DATA) and score_doc['candidate']==amend['candidate']
    score,rank,components=standardized_trend_rank(lmap,AMENDMENT_WEIGHTS)
    assert rank==['狗','牛','鷄','龍','馬','羊','鼠','蛇','兔','猴','豬','虎']
    expected_rank=[{'rank':i+1,'zodiac':z,'score':round(score[z],6)} for i,z in enumerate(rank)]
    assert score_doc['balanced_ranking']==expected_rank==amend['balanced_ranking']
    assert score_doc['weights']=={str(k):v for k,v in AMENDMENT_WEIGHTS.items()}
    for profile_name,profile in amend['sensitivity_profiles'].items():
        pw={int(k):v for k,v in profile['weights'].items()}
        ps,pr,_=standardized_trend_rank(lmap,pw)
        assert profile['ranking']==pr and set(profile['top6_set'])==set(pr[:6])
        assert set(pr[:6])==set(rank[:6])
        assert all(abs(profile['scores'][z]-round(ps[z],6))<1e-9 for z in ZODIACS)
    cp=amend['candidate']['proposal']
    assert cp=={'universe_zodiacs':['狗','牛','鷄','龍','馬','羊'],'top_zodiac':'狗','A_zodiac':'牛','B_zodiac':'鷄',
      'C_zodiac':'龍','D_zodiac':'馬','pair_zodiacs':['牛','鷄'],'triple_zodiacs':['牛','龍','馬'],
      'shared_pair_triple_identity':'牛','display_zodiacs_in_chart_order':['狗','牛','鷄','龍','馬'],
      'undisplayed_reserve_zodiacs':['羊'],'selection_rule':cp['selection_rule']}
    shown1=sorted(n for z in cp['display_zodiacs_in_chart_order'] for n in CODES[z])
    pool1=sorted(n for z in cp['universe_zodiacs'] for n in CODES[z])
    assert shown1==amend['candidate']['display_codes_sorted']==[1,3,6,9,10,13,15,18,21,22,25,27,30,33,34,37,39,42,45,46,49]
    assert len(shown1)==21 and len(set(shown1))==21
    assert pool1==amend['candidate']['universe_codes_sorted'] and len(pool1)==25
    assert amend['candidate']['display_code_count']==21 and amend['candidate']['pool_code_count']==25
    v0=pre['candidate']['proposal']
    assert set(v0['universe_zodiacs'])-set(cp['universe_zodiacs'])=={'鼠'}
    assert set(cp['universe_zodiacs'])-set(v0['universe_zodiacs'])=={'羊'}
    snapshot_status=verify_v0_snapshot()
    original_snapshot=OBS/'archive/2026347-revision0/snapshot/pre-registration/2026347.json'
    assert original_snapshot.is_file() and digest(original_snapshot)==digest(ROOT/'pre-registration/2026347.json')
    assert digest(original_snapshot)==amend['original_registration']['sha256'],'current original lock must equal the immutable v0 snapshot'
    # The live chart has exactly the source-backed 251 periods and the matching manual slots.
    chart=(ROOT/'zodiac_trend.html').read_text(encoding='utf-8');d,decisions=parse_chart(chart);cr=d['rows']
    assert len(cr)==251 and cr[0][0]==2026096 and cr[-1][0]==2026346
    for r in cr:
        full=by[int(r[0])];date=full['date'][5:].replace('-','/') if full['date'] else '--/--'
        expect=[int(r[0]),date,balls(full)[:6],[ZODIACS.index(z) for z in zods(full)[:6]],balls(full)[6],ZODIACS.index(zods(full)[6])]
        assert r==expect,(r[0],r,expect)
    drow=decisions['2026346']
    assert drow=={'U':[1,4,6,7,9,10],'top':10,'A':1,'B':9,'C':4,'D':6,'top_overlap_mode':'coverage'}
    assert '2026347' not in str(decisions) and 'sourceWarning347' not in chart and 'sourceWarning346' not in chart
    assert '来源/日期提示' not in chart and '2026-12-12项目时点更正' not in chart
    assert '新澳门 2026096–2026346 · 251期数据' in chart
    assert '<a href="observations/2026347-amendment-01-index.html" class="review-link">347修订</a>' in chart
    assert 'userProvidedManual = r[0]>=2026334 && r[0]<=2026340;' in chart
    assert '人工方案展示 · 347覆盖型·六肖含替补·无摇号' in chart
    # New public index/report surfaces, disclosures, key links, no premature 347 result.
    home=(OBS/'2026347-index.html').read_text(encoding='utf-8');obsidx=(OBS/'index.html').read_text(encoding='utf-8')
    rootread=(ROOT/'README.md').read_text(encoding='utf-8');obsread=(OBS/'README.md').read_text(encoding='utf-8')
    smoke=read_json(OBS/'2026347-frontend-qc.json')
    assert smoke['status']=='FRONTEND_RUNTIME_SMOKE_PASS' and smoke['periods']==251 and smoke['latest_period']==2026346 and smoke['next_period']==2026347
    assert smoke['views']==['number','zodiac'] and smoke['ranges']==[50,100,250]
    assert smoke['candidate_ui']=={'top':'狗','pair':['牛','鷄'],'triple':['牛','龍','馬'],
      'display':['狗','牛','鷄','龍','馬'],'reserve':['羊']}
    assert smoke['source_date_prompt_removed'] is True and smoke['review_provenance_retained'] is True
    assert smoke['external_network']=='not used'
    for s in ('2026347开奖前预注册候选','狗','鷄','牛','龍','鼠','馬','不等于官方','2026-12-12 21:32:32','15、30','18'):
        assert s in home,s
    assert '条件性' in rootread and '341–346' in home and '不等于官方/监管认证' in home
    currentpage=(OBS/'2026347-amendment-01-index.html').read_text(encoding='utf-8')
    amendment_analysis=(OBS/'2026347-amendment-01-analysis.md').read_text(encoding='utf-8')
    revision_utc=datetime.fromisoformat(amend['created']).astimezone(timezone.utc).isoformat(timespec='seconds')
    method_timing_phrase='评分权重/规则是在查看截至346的数据后'
    assert method_timing_phrase in currentpage and method_timing_phrase in amendment_analysis
    assert '不是在查看数据前预注册' in currentpage and '并非在查看数据前预注册' in amendment_analysis
    assert '未做样本外验证' in rootread and '查看346截点数据后' in rootread
    assert revision_utc in currentpage and revision_utc in amendment_analysis
    assert all(f'**{z}（' in amendment_analysis for z in ZODIACS),'all 12 zodiac-level tradeoff rationales must be present'
    assert '逐肖取舍理由' in currentpage and '## 四、逐肖取舍' in amendment_analysis
    for href in re.findall(r'\]\(([^)]+)\)',amendment_analysis):
        if href.startswith(('http:','https:','mailto:','#','javascript:')):continue
        assert (OBS/href.split('#',1)[0]).resolve().is_file(),f'broken amendment analysis link {href}'
    assert '当前版本入口' in rootread and '347候选修订01与346复盘' in rootread
    assert '347期：原始锁定与修订01' in obsread and '347候选修订01与346复盘' in obsidx
    assert '当前候选为347修订01' in obsidx and 'amendment-01' in obsidx
    assert '版本提示' in home and '当前网站采用开奖前修订01' in home
    assert '来源/日期提示' not in chart and '旧346版有关2026-10-13时点的未来日期提示已过时' not in chart
    assert '来源与日期边界' in home and '不等于官方/监管认证' in home
    assert '337–340及1067条本地混合记录仍未独立核验' in home
    assert '当前候选（修订01）' in currentpage and '展示21码' in currentpage
    assert '牛 ＋ 鷄' in currentpage and '牛 ＋ 龍 ＋ 馬' in currentpage and '替补' in currentpage
    assert '../pre-registration/2026347.json' in currentpage and '../pre-registration/2026347-amendment-01.json' in currentpage
    assert '不等于官方/监管认证' in currentpage and '历史频数' in currentpage
    # Verify all relative links on both the original and amended 347 pages resolve.
    for page,label in ((home,'original 347 page'),(currentpage,'amendment-01 page')):
        for href in re.findall(r'href="([^"]+)"',page):
            if href.startswith(('http:','https:','mailto:','#','javascript:')):continue
            path=(OBS/href.split('#',1)[0]).resolve()
            assert path.is_file(),f'broken {label} link {href}'
    assert not any(int(r['period'])>=2026347 for r in rows)
    hist=verify_history_manifest();release_manifest=verify_release_manifest(ignore_report_hash=write_report)
    report={'status':'PASS_2026347_INDEPENDENT_VALIDATION','rows':len(rows),'latest_period':int(rows[-1]['period']),
      'source_counts':dict(source_counts),'source_crosscheck_periods':sorted(source_records),
      'window_rows_independently_recomputed':len(ledger),'candidate':cand,'candidate_revision_01':cp,
      'revision_01_created':amend['created'],'revision_01_self_md5':amend['self_md5'],
      'revision_01_balanced_ranking':amend['balanced_ranking'],'revision_01_created_utc':revision_utc,
      'revision_01_method_timing_disclosed':'PASS_POST_DATA_EXPLORATORY_NOT_OUT_OF_SAMPLE_VALIDATED',
      'revision_01_score_report_sha256_commitment':'PASS','original_registration_preserved':True,
      'original_registration_v0_snapshot_sha256':'PASS','revision_01_freshness_check':fresh1j['status'],
      'prepublish_status_check':{'status':prepublish['status'],'checked_at_utc':prepublish['checked_at_utc'],
        'api_sha256':api_check['response_sha256'],'archive_sha256':archive_check['response_sha256']},
      'revision_0_snapshot':snapshot_status,
      'settlement_346':{r['slot']:f"{r['hits']}/{r['slots']}" for r in got},
      'pre_registration_created':pre['created'],'pre_registration_self_md5':pre['self_md5'],
      'chart_range':[cr[0][0],cr[-1][0]],'archive_link_check':'PASS','historical_346_SHA':hist,
      'release_manifest':release_manifest,'dashboard_source_date_prompt_removed':smoke['source_date_prompt_removed'],
      'provenance_retained_in_review':smoke['review_provenance_retained'],
      'official_certification':False,'future_347_result_included':False}
    if write_report:
        write_json(OBS/'2026347-verify-report.json',report)
    return report

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true')
    args=ap.parse_args();print(json.dumps(validate(args.write_report),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
