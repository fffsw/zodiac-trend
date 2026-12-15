#!/usr/bin/env python3
"""Independent offline-first validation for the 2026349 archive-replay release.

Recomputes the source rows, v5.0 window ledgers, exact 7-of-49 combinatorics,
348 settlement, source provenance commitments, chart wiring and immutable 348
snapshot checks. It never modifies release inputs. Pass --write-report to save
its deterministic JSON receipt; SHA manifest validation runs when the manifest
exists.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, json, math, re, subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations'; PRE=ROOT/'pre-registration'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP={
 '鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
 '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
 '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
WINDOWS=[10,20,35,40,45,60,100,250]
AGE_BLOCKS=[('0–9',10),('10–19',10),('20–29',10),('30–34',5),('35–39',5),('40–44',5)]
EXPECTED={
 'universe':['龍','牛','狗','鷄','馬','羊'],'top':'龍','A':'牛','B':'狗','C':'鷄','D':'馬',
 'pair':['牛','狗'],'triple':['牛','鷄','馬'],'display':['龍','牛','狗','鷄','馬'],'reserve':['羊']}

def sha_bytes(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def sha_file(p:Path)->str:return sha_bytes(p.read_bytes())
def readj(p:Path):return json.loads(p.read_text(encoding='utf-8'))
def readcsv(p:Path):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def ballrow(r):return [int(r[f'ball_{i}']) for i in range(1,8)]
def zodiacrow(r):return [r[f'zodiac_{i}'] for i in range(1,8)]
def q_hit(k):return 1-math.comb(49-k,7)/math.comb(49,7)
def utc_stamp(local_iso):
    return datetime.fromisoformat(local_iso).astimezone(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
def ordered_unique(xs):
    seen=set();out=[]
    for x in xs:
        if x not in seen:seen.add(x);out.append(x)
    return out

def verify_manifest():
    manifest=OBS/'2026349.sha256'
    if not manifest.exists():return {'status':'NOT_YET_CREATED','entries':0}
    entries=[]
    for line in manifest.read_text(encoding='utf-8').splitlines():
        h,rel=line.split('  ',1)
        assert re.fullmatch(r'[0-9a-f]{64}',h),('malformed manifest SHA',rel)
        path=Path(rel)
        assert not path.is_absolute() and '..' not in path.parts and rel!='observations/2026349.sha256',('unsafe manifest path',rel)
        target=ROOT/path;assert target.is_file(),('manifest file missing',rel)
        assert sha_file(target)==h,('manifest SHA mismatch',rel)
        entries.append((rel,h))
    names=[x[0] for x in entries]
    assert names==sorted(set(names)),'manifest paths must be sorted and unique'
    required={
      'README.md','observations/README.md','observations/index.html','pre-registration/README.md','zodiac_trend.html',
      'observations/2026348-settlement.json','observations/2026348-settlement.md',
      'observations/2026349-all7-draws.csv','observations/2026349-analysis.md','observations/2026349-build.py',
      'observations/2026349-candidate.json','observations/2026349-forward-period-check.json',
      'observations/2026349-frontend-qc.js','observations/2026349-frontend-qc.json','observations/2026349-index.html',
      'observations/2026349-manual-decisions.json','observations/2026349-metrics.json','observations/2026349-number-routes.csv',
      'observations/2026349-release-build.py','observations/2026349-source-note.json','observations/2026349-user-input-audit.csv',
      'observations/2026349-zodiac-ledger.csv','observations/2026349-verify.py','observations/2026349-verify-report.json',
      'observations/archive/2026349-sources/2026348-source-verification.json',
      'observations/archive/2026349-sources/api-2026348.json',
      'observations/archive/2026349-sources/api-2026349-before-lock.json',
      'observations/archive/2026349-sources/kj-history-2033.html.gz',
      'observations/archive/2026349-sources/kj-history-2033-before-349.html.gz',
      'observations/archive/2026348-release-snapshot/2026348-original.sha256',
      'observations/archive/2026348-release-snapshot/snapshot-index.json',
      'pre-registration/2026349.json'}
    assert required.issubset(set(names)),('manifest missing release paths',sorted(required-set(names)))
    return {'status':'PASS','entries':len(entries)}

def verify_input_and_sources():
    p=OBS/'2026349-all7-draws.csv';rows=readcsv(p)
    fields=['period','date','source']+[f'ball_{i}' for i in range(1,8)]+[f'zodiac_{i}' for i in range(1,8)]+['distinct_zodiacs','repeat_extra_balls']
    with p.open(encoding='utf-8-sig',newline='') as f:assert csv.DictReader(f).fieldnames==fields
    assert len(rows)==1079 and int(rows[0]['period'])==2024001 and int(rows[-1]['period'])==2026348
    periods=[int(r['period']) for r in rows]
    assert periods==sorted(set(periods)),'period rows must be unique and in archive sequence order'
    for r in rows:
        nums=ballrow(r);zods=zodiacrow(r)
        assert len(nums)==7 and len(set(nums))==7 and all(1<=n<=49 for n in nums)
        assert all(z in ORDER for z in zods)
        assert int(r['distinct_zodiacs'])==len(set(zods))
        assert int(r['repeat_extra_balls'])==7-len(set(zods))
    row347=next(r for r in rows if int(r['period'])==2026347)
    assert row347['date']=='' and ballrow(row347)==[46,15,49,4,41,32,2]
    assert zodiacrow(row347)==['鷄','龍','馬','兔','虎','豬','蛇']
    assert 'issue_visible' in row347['source'] and 'date_absent' in row347['source']
    row348=rows[-1]
    assert row348['date']=='2026-12-14' and ballrow(row348)==[43,12,15,31,17,26,23]
    assert zodiacrow(row348)==['鼠','羊','龍','鼠','虎','蛇','猴']
    candidate=readj(OBS/'2026349-candidate.json')
    assert candidate['input_commitment']['rows']==len(rows) and candidate['input_commitment']['latest_period']==2026348
    assert candidate['input_commitment']['sha256']==sha_file(p)
    source=readj(OBS/'2026349-source-note.json')
    assert source['date_visible_in_image'] is False and source['screenshot_issue_visible_in_image'] is False
    assert source['screenshot_file_embedded_in_repository'] is False
    assert source['user_screenshot_path']=='conversation_attachment:image-8.png'
    prior=source['previous_period_347_screenshot']
    assert prior['issue_2026347_visible'] is True and prior['draw_date_visible'] is False
    assert prior['file_embedded_in_repository'] is False
    assert prior['transcribed_result']['main_six']==[
      {'number':46,'zodiac':'鷄','wave_as_seen':'紅'},{'number':15,'zodiac':'龍','wave_as_seen':'藍'},
      {'number':49,'zodiac':'馬','wave_as_seen':'綠'},{'number':4,'zodiac':'兔','wave_as_seen':'藍'},
      {'number':41,'zodiac':'虎','wave_as_seen':'藍'},{'number':32,'zodiac':'豬','wave_as_seen':'綠'}]
    assert prior['transcribed_result']['special']=={'number':2,'zodiac':'蛇','wave_as_seen':'紅'}
    assert source['independent_or_official_certification'] is False
    audit=readcsv(OBS/'2026349-user-input-audit.csv')
    assert len(audit)==2
    a={int(x['period']):x for x in audit}
    assert a[2026347]['screenshot_issue_visible']=='yes' and a[2026347]['screenshot_date_visible']=='no'
    assert a[2026347]['screenshot_sha256']==prior['sha256']
    assert '2026347' in a[2026347]['transcription'] or a[2026347]['period_mapping_basis'].find('2026347')>=0
    assert a[2026348]['screenshot_issue_visible']=='no' and a[2026348]['screenshot_date_visible']=='no'
    # The earlier screenshot bytes are available in the current workspace for this run; future offline runs need only the recorded digest.
    uploaded=Path('/home/user/uploads/image-7.png')
    if uploaded.exists():assert sha_file(uploaded)==prior['sha256']
    return rows,candidate,source,{
      'input_sha256':sha_file(p),'rows':len(rows),'latest_period':periods[-1],
      'period_347_screenshot_issue_visible':prior['issue_2026347_visible'],
      'period_347_screenshot_date_visible':prior['draw_date_visible'],
      'period_348_screenshot_issue_and_date_visible':False}

def verify_crosschecks_and_freshness(source):
    folder=OBS/'archive/2026349-sources'
    meta=readj(folder/'2026348-source-verification.json')
    api_path=folder/'api-2026348.json';api_raw=api_path.read_bytes();api=json.loads(api_raw)
    gz_path=folder/'kj-history-2033.html.gz';page_raw=gzip.decompress(gz_path.read_bytes())
    assert api['result'] is True and len(api['data'])==1
    rec=api['data'][0]
    assert rec['expect']=='2026348' and rec['openTime']=='2026-12-14 21:32:32'
    assert [int(x) for x in rec['openCode'].split(',')]==[43,12,15,31,17,26,23]
    assert rec['zodiac'].split(',')==['鼠','羊','龍','鼠','虎','蛇','猴']
    assert meta['strict_archive_parse']['ordered_numbers']==[43,12,15,31,17,26,23]
    assert meta['strict_archive_parse']['ordered_zodiacs']==['鼠','羊','龍','鼠','虎','蛇','猴']
    assert meta['strict_archive_parse']['matches_api_and_screenshot_transcription'] is True
    assert source['crosscheck_record_path']=='observations/archive/2026349-sources/2026348-source-verification.json'
    freshness=readj(OBS/'2026349-forward-period-check.json')
    fapi_path=folder/'api-2026349-before-lock.json';fapi_raw=fapi_path.read_bytes();fapi=json.loads(fapi_raw)
    fgz_path=folder/'kj-history-2033-before-349.html.gz';fpage_raw=gzip.decompress(fgz_path.read_bytes())
    assert freshness['target_period']==2026349 and freshness['archive_replay'] is True
    assert freshness['checked_at_utc']==utc_stamp(freshness['checked_at_hong_kong'])
    assert freshness['status']=='PASS_BOTH_CAPTURED_ENDPOINTS_HAVE_NO_2026349_RESULT_AT_RETRIEVAL'
    assert freshness['api']['http_status']==200 and freshness['api']['result'] is True and freshness['api']['result_count']==0
    assert fapi.get('result') is True and fapi.get('data')==[]
    assert freshness['api']['response_sha256']==sha_bytes(fapi_raw)
    assert freshness['archive']['http_status']==200 and freshness['archive']['period_text_2026349_present'] is False
    assert freshness['archive']['period_heading_2026349_present'] is False
    assert freshness['archive']['response_sha256_uncompressed']==sha_bytes(fpage_raw)
    plain=' '.join(re.sub(r'<[^>]*>',' ',fpage_raw.decode('utf-8','replace')).split())
    assert '2026349' not in plain
    assert freshness['archive']['response_sha256_gzip']==sha_file(fgz_path)
    assert source['freshness_check_path']=='observations/2026349-forward-period-check.json'
    return {'348_crosscheck':'PASS_API_AND_ARCHIVE_ORDERED_RESULT','349_freshness':'PASS_TWO_CAPTURED_ENDPOINTS_EMPTY',
      'freshness_checked_at_hong_kong':freshness['checked_at_hong_kong'],
      'api_response_sha256':freshness['api']['response_sha256'],
      'archive_response_sha256':freshness['archive']['response_sha256_uncompressed']}

def verify_candidate_and_manual_decisions(rows,candidate):
    s=candidate['selection'];assert candidate['target_period']==2026349 and candidate['analysis_cutoff_period']==2026348
    for key,val in [('universe_zodiacs',EXPECTED['universe']),('top_zodiac',EXPECTED['top']),('A_zodiac',EXPECTED['A']),('B_zodiac',EXPECTED['B']),
                    ('C_zodiac',EXPECTED['C']),('D_zodiac',EXPECTED['D']),('pair_zodiacs',EXPECTED['pair']),('triple_zodiacs',EXPECTED['triple']),
                    ('display_zodiacs',EXPECTED['display']),('reserve_zodiacs',EXPECTED['reserve'])]:assert s[key]==val,(key,s[key])
    assert s['top_overlap_mode']=='coverage' and s['top_separate_from_A_to_D'] is True
    assert s['display_identity_count']==5 and s['display_code_count']==21 and s['universe_code_count']==25
    expected_display=sorted(n for z in EXPECTED['display'] for n in MAP[z])
    expected_universe=sorted(n for z in EXPECTED['universe'] for n in MAP[z])
    assert s['display_codes_sorted']==expected_display and s['universe_codes_sorted']==expected_universe
    assert s['number_codes_2026_map']=={z:MAP[z] for z in EXPECTED['universe']}
    prev=rows[-1];prev_ids=ordered_unique(zodiacrow(prev))
    assert candidate['previous_draw']['period']==2026348
    assert candidate['previous_draw']['numbers']==ballrow(prev) and candidate['previous_draw']['zodiacs']==zodiacrow(prev)
    assert candidate['previous_draw']['distinct_identities']==prev_ids
    decision=readj(OBS/'2026349-manual-decisions.json')
    assert decision['manual_audit_status'].startswith('PASS: 12 zodiac review')
    assert decision['top_overlap_mode']=='coverage' and decision['universe_zodiac']==EXPECTED['universe']
    assert decision['derived_v5_groups']['union_equals_universe'] is True
    assert decision['derived_v5_groups']['cands_display']==EXPECTED['display']
    assert decision['derived_v5_groups']['pool_A_to_D_then_reserve']==['牛','狗','鷄','馬','羊']
    reviews=decision['zodiac_review'];assert list(reviews.keys())==ORDER
    assert len(reviews)==12 and all(reviews[z]['manual_reason'].strip() for z in ORDER)
    expected_prev_ids=prev_ids
    prv=decision['previous_draw_review']
    assert prv['distinct_identities']==expected_prev_ids and prv['identity_count']==6 and prv['no_fixed_carryover_quota'] is True
    assert set(prv['zodiac_by_zodiac'])==set(expected_prev_ids)
    assert all(prv['zodiac_by_zodiac'][z].strip() for z in expected_prev_ids)
    assert prv['ball_counts']['鼠']==2 and sum(prv['ball_counts'].values())==7
    assert set(decision['slot_rationale'])=={'top','A','B','C','D'}
    assert set(decision['reserve_rationale'])=={'羊'}
    assert set(decision['nonselected_zodiac_rationale'])==set(ORDER)
    assert all(reviews[z]['previous_draw_identity']==(z in expected_prev_ids) for z in ORDER)
    # Role and status mapping, not a rank or synthesized score.
    roles={'龍':'top','牛':'A','狗':'B','鷄':'C','馬':'D'}
    for z in ORDER:
        if z in roles:assert reviews[z]['status']=='displayed' and reviews[z]['slot_role']==roles[z]
        elif z=='羊':assert reviews[z]['status']=='universe_reserve' and reviews[z]['slot_role'] is None
        else:assert reviews[z]['status']=='not_selected' and reviews[z]['slot_role'] is None
    ctx=decision['archive_replay_context'];fresh=readj(OBS/'2026349-forward-period-check.json')
    assert ctx['user_selected']=='archive_replay'
    assert ctx['repository_base_commit']=='d2a4f17' and 'reconstructs' in ctx['meaning']
    assert ctx['repository_commit_time_utc']=='2026-12-14T11:55:05Z'
    assert ctx['freshness_capture_time_hong_kong']==fresh['checked_at_hong_kong']
    assert ctx['freshness_capture_time_utc']==fresh['checked_at_utc']==utc_stamp(fresh['checked_at_hong_kong'])
    assert fresh['checked_at_utc'].startswith('2026-12-14T') and fresh['checked_at_hong_kong'].startswith('2026-12-15T')
    assert '2026-12-15' in ctx['timezone_interpretation'] and '2026-12-14 UTC' in ctx['timezone_interpretation']
    assert 'not be backdated' in ctx['meaning'] and 'trusted clock' in ctx['meaning']
    assert 'system_calendar_reference' not in ctx
    return {'manual_reviews':12,'prev_identities':expected_prev_ids,'top_overlap_mode':'coverage',
      'selection':{'universe':EXPECTED['universe'],'top':EXPECTED['top'],'pair':EXPECTED['pair'],'triple':EXPECTED['triple'],
        'display':EXPECTED['display'],'reserve':EXPECTED['reserve']}}

def recompute_metrics(rows):
    m=readj(OBS/'2026349-metrics.json');assert m['input_rows']==len(rows) and m['latest_period']==2026348
    for n in WINDOWS:
        cur=rows[-n:];prev=rows[-2*n:-n];rec=m['windows'][str(n)]
        assert rec['current_periods']==[int(cur[0]['period']),int(cur[-1]['period'])]
        assert rec['previous_periods']==[int(prev[0]['period']),int(prev[-1]['period'])]
        for z in ORDER:
            def counts(part):return sum(zodiacrow(r).count(z) for r in part),sum(z in zodiacrow(r) for r in part)
            cb,ca=counts(cur);pb,pa=counts(prev);x=rec['zodiacs'][z];k=len(MAP[z])
            assert x['current_balls']==cb and x['previous_balls']==pb and x['delta_balls']==cb-pb,(n,z,'balls')
            assert x['current_appearance_periods']==ca and x['previous_appearance_periods']==pa and x['delta_appearance_periods']==ca-pa,(n,z,'appearances')
            assert x['four_code_equivalent_delta_balls']==round((cb-pb)*4/k,6)
            expected=(ca-pa)*q_hit(4)/q_hit(k)
            assert abs(x['four_code_equivalent_delta_appearance_periods']-round(expected,6))<1e-9
    # Six age blocks partition the latest 45 row observations, newest first.
    end=len(rows)
    for z in ORDER:
        for label,size in AGE_BLOCKS:
            part=rows[end-size:end];x=m['last_45_age_blocks'][z][label]
            assert x['periods']==[int(part[0]['period']),int(part[-1]['period'])] and x['draws']==size
            assert x['balls']==sum(zodiacrow(r).count(z) for r in part)
            assert x['appearance_periods']==sum(z in zodiacrow(r) for r in part)
            end-=size
        end=len(rows)
    route_rows=readcsv(OBS/'2026349-number-routes.csv');assert len(route_rows)==49
    route_map={(r['zodiac'],int(r['number'])):r for r in route_rows}
    assert len(route_map)==49
    for z in ORDER:
        summary=m['routes'][z];counts={}
        gaps={}
        for number in MAP[z]:
            occ=[i for i,r in enumerate(rows) if number in ballrow(r)]
            gap=len(rows)-1-occ[-1] if occ else None
            counts[str(number)]=sum(number in ballrow(r) for r in rows[-45:])
            gaps[str(number)]=gap
            rr=route_map[(z,number)]
            assert int(rr['gap_draws_as_of_348'])==gap
            assert int(rr['last_hit_period'])==int(rows[occ[-1]]['period'])
            for n in WINDOWS:assert int(rr[f'w{n}_balls'])==sum(number in ballrow(r) for r in rows[-n:])
        assert summary['window_45_ball_counts_by_number']==counts and summary['route_gaps_draws']==gaps
        total=sum(counts.values());top2=sum(sorted(counts.values(),reverse=True)[:2])
        assert summary['window_45_total_balls']==total
        assert summary['top_two_route_share']==round(top2/total,6)
        assert summary['routes_gap_at_least_10']==sum(g is None or g>=10 for g in gaps.values())
    # CSV views of the same ledger should not drift.
    ledger=readcsv(OBS/'2026349-zodiac-ledger.csv');assert len(ledger)==12
    lm={r['zodiac']:r for r in ledger};assert set(lm)==set(ORDER)
    for z in ORDER:
        for n in WINDOWS:
            x=m['windows'][str(n)]['zodiacs'][z];r=lm[z]
            for suffix,value in [('current_balls',x['current_balls']),('previous_balls',x['previous_balls']),('delta_balls',x['delta_balls']),
                                 ('current_periods',x['current_appearance_periods']),('previous_periods',x['previous_appearance_periods']),('delta_periods',x['delta_appearance_periods'])]:
                assert int(r[f'w{n}_{suffix}'])==value,(z,n,suffix)
    return {'windows_recomputed':len(WINDOWS),'zodiac_window_cells':len(WINDOWS)*len(ORDER),
      'age_cells_recomputed':len(AGE_BLOCKS)*len(ORDER),'number_routes_recomputed':len(route_rows)}

def exact_columns(top,A,B,C,D):
    total=math.comb(49,7);role={'top':1,'A':2,'B':4,'C':8,'D':16}
    role_mask={z:0 for z in ORDER}
    for z,bit in [(top,role['top']),(A,role['A']),(B,role['B']),(C,role['C']),(D,role['D'])]:role_mask[z]|=bit
    dp={(0,0):1}
    for z in ORDER:
        nxt=defaultdict(int);k=len(MAP[z]);rm=role_mask[z]
        for (used,mask),ways in dp.items():
            for x in range(min(k,7-used)+1):
                nxt[(used+x,mask|(rm if x else 0))]+=ways*math.comb(k,x)
        dp=nxt
    hist=[0,0,0,0];marg={'top':0,'pair':0,'triple':0}
    for (used,mask),ways in dp.items():
        if used!=7:continue
        complete=[bool(mask&1),bool(mask&2 and mask&4),bool(mask&2 and mask&8 and mask&16)]
        count=sum(complete);hist[count]+=ways
        for name,ok in zip(marg,complete):marg[name]+=ways if ok else 0
    assert sum(hist)==total
    return {'denominator':total,'histogram':hist,'marginal_ways':marg}

def verify_probabilities(candidate):
    pa=candidate['probability_audit'];sel=candidate['selection']
    for key,top in [('selected_coverage_architecture','龍'),('concentrated_alternative','牛')]:
        calc=exact_columns(top,sel['A_zodiac'],sel['B_zodiac'],sel['C_zodiac'],sel['D_zodiac'])
        stored=pa[key];assert stored['denominator']==calc['denominator']
        dist=stored['distribution_complete_columns_0_1_2_3']
        for i,ways in enumerate(calc['histogram']):
            x=dist[str(i)];assert x['ways']==ways
            assert abs(x['probability']-ways/calc['denominator'])<1e-12
            assert abs(x['percent']-100*ways/calc['denominator'])<1e-10
        for name,ways in calc['marginal_ways'].items():
            x=stored['individual_column_completion'][name]
            assert x['ways']==ways and abs(x['probability']-ways/calc['denominator'])<1e-12
    display=len(sel['display_codes_sorted']);universe=len(sel['universe_codes_sorted']);total=math.comb(49,7)
    pdisp=1-math.comb(49-display,7)/total;puniv=1-math.comb(49-universe,7)/total
    reserve=pa['reserve_opportunity_cost']
    assert reserve['extra_ways_covered_only_when_reserve_is_added']==math.comb(49-display,7)-math.comb(49-universe,7)==837936
    assert abs(reserve['incremental_probability']-(puniv-pdisp))<1e-12
    assert abs(pa['display_any_number_probability']-pdisp)<1e-12 and abs(pa['universe_any_number_probability']-puniv)<1e-12
    assert abs(pa['shared_A_absence_risk']['probability_absent']-math.comb(45,7)/total)<1e-12
    return {'denominator':total,'coverage_complete_column_ways':exact_columns('龍','牛','狗','鷄','馬')['histogram'],
      'display_code_coverage':pdisp,'universe_code_coverage':puniv,'reserve_incremental_ways':reserve['extra_ways_covered_only_when_reserve_is_added']}

def verify_settlement_and_preservation(rows):
    old_manifest=OBS/'2026348.sha256';snap=OBS/'archive/2026348-release-snapshot'
    idx=readj(snap/'snapshot-index.json');original=(snap/'2026348-original.sha256').read_bytes()
    assert old_manifest.read_bytes()==original
    assert idx['manifest_entries']==11 and idx['release_period']==2026348
    for line in original.decode().splitlines():
        expected,rel=line.split('  ',1)
        # Root README is frozen under snapshot/README.md; all other files retain their path below snapshot/.
        snaprel='README.md' if rel=='README.md' else rel
        copy=snap/'snapshot'/snaprel
        assert copy.is_file() and sha_file(copy)==expected,(rel,'frozen snapshot mismatch')
        live=ROOT/rel
        if rel=='observations/2026348-candidate.json':assert live.is_file() and sha_file(live)==expected
    cand=readj(OBS/'2026348-candidate.json');actual=rows[-1];actual_ids=set(zodiacrow(actual));actual_nums=set(ballrow(actual))
    got=readj(OBS/'2026348-settlement.json')
    assert got['result']['numbers']==ballrow(actual) and got['result']['zodiacs']==zodiacrow(actual)
    expected_top=cand['selection']['top_zodiac'];pair=cand['selection']['pair_zodiacs'];triple=cand['selection']['triple_zodiacs']
    assert got['settlement']['top']['hits']==([expected_top] if expected_top in actual_ids else [])
    assert got['settlement']['pair']['hits']==[z for z in pair if z in actual_ids]
    assert got['settlement']['triple']['hits']==[z for z in triple if z in actual_ids]
    assert got['settlement']['pair']['complete_column'] is False and got['settlement']['triple']['complete_column'] is False
    assert got['settlement']['top']['complete_column'] is True
    assert got['settlement']['display_number_hits']==[n for n in ballrow(actual) if n in set(cand['selection']['display_codes_sorted'])]
    assert got['settlement']['display_number_count']==21 and got['settlement']['display_number_hit_count']==2
    assert got['transition_347_to_348']['same_number_overlap']==[15]
    assert got['transition_347_to_348']['shared_identity_count']==3
    assert got['candidate_integrity']['candidate_sha256']==sha_file(OBS/'2026348-candidate.json')
    return {'348_candidate_preserved':True,'348_manifest_entries':11,'settlement_top':'1/1','pair':'1/2 incomplete','triple':'1/3 incomplete','display_numbers':'2/21'}

def verify_prereg_and_rendering(candidate,source):
    pre=readj(PRE/'2026349.json');x=dict(pre);given=x.pop('self_md5');x['self_md5']=''
    computed=hashlib.md5(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2).encode()).hexdigest()
    assert given==computed
    assert pre['target_period']==2026349 and pre['analysis_cutoff_period']==2026348
    assert pre['input_commitment']['sha256']==candidate['input_commitment']['sha256']
    assert pre['input_commitment']['source_note_sha256']==sha_file(OBS/'2026349-source-note.json'),'preregistration source-note commitment is stale'
    assert pre['input_commitment']['348_source_verification_sha256']==sha_file(OBS/'archive/2026349-sources/2026348-source-verification.json')
    assert pre['pre_draw_freshness_check']['sha256']==sha_file(OBS/'2026349-forward-period-check.json')
    fresh=readj(OBS/'2026349-forward-period-check.json')
    assert pre['created_utc']==utc_stamp(pre['created'])
    assert pre['pre_draw_freshness_check']['checked_at_utc']==utc_stamp(pre['pre_draw_freshness_check']['checked_at_hong_kong'])
    assert pre['archive_replay_context']==candidate['archive_replay_context']
    assert pre['archive_replay_context']['freshness_capture_time_utc']==fresh['checked_at_utc']
    report=(OBS/'2026349-analysis.md').read_text(encoding='utf-8')
    assert '截图可见期号2026347' in report
    assert '2026-12-14' in report and '不等于官方/监管认证' in report
    assert '用户明确选择；不倒签' in report and 'UTC+08时区' in report
    assert '当前系统日历' not in report and 'later-dated' not in report
    assert pre['created'] in report and pre['created_utc'] in report
    assert 'W35/W40/W45' in report and 'W60/W100/W250' in report and 'PREV逐身份复核' in report
    assert '不合成分数' in report and '不使用LCG' in report or '不合成分数' in report and '不排序前N' in report
    for z in ORDER:assert f'**{z}（' in report
    page=(OBS/'2026349-index.html').read_text(encoding='utf-8')
    assert '2026349' in page and '2026348' in page and '归档回放' in page
    chart=(ROOT/'zodiac_trend.html').read_text(encoding='utf-8')
    assert 'sourceWarning' not in chart and '来源/日期提示' not in chart
    assert '349人工候选' in chart and '348结算' in chart
    dm=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;',chart,re.S);assert dm
    data=json.loads(dm.group(1));assert len(data['rows'])==253 and data['rows'][-1][0]==2026348
    assert data['rows'][-2][0]==2026347 and data['rows'][-2][2]==[46,15,49,4,41,32]
    assert data['rows'][-2][4:6]==[2,5] and data['rows'][-2][1]=='--/--'
    assert data['rows'][-1][2]==[43,12,15,31,17,26] and data['rows'][-1][4:6]==[23,8]
    manual=json.loads(re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS=',chart,re.S).group(1))
    assert manual['2026348']=={'U':[4,1,10,9,6,7],'top':4,'A':1,'B':10,'C':9,'D':6,'top_overlap_mode':'coverage'}
    qc=readj(OBS/'2026349-frontend-qc.json');assert qc['status']=='FRONTEND_RUNTIME_SMOKE_PASS'
    return {'preregistration_self_md5':'PASS','source_note_commitment':'PASS','chart_periods':len(data['rows']),
      'chart_latest_period':data['rows'][-1][0],'chart_candidate_key':'2026348 → 2026349','frontend_smoke':'PASS'}

def main(write_report=False):
    rows,candidate,source,input_summary=verify_input_and_sources()
    source_summary=verify_crosschecks_and_freshness(source)
    selection_summary=verify_candidate_and_manual_decisions(rows,candidate)
    metric_summary=recompute_metrics(rows)
    probability_summary=verify_probabilities(candidate)
    settlement_summary=verify_settlement_and_preservation(rows)
    rendering_summary=verify_prereg_and_rendering(candidate,source)
    manifest_summary={'status':'DEFERRED_UNTIL_AFTER_REPORT_WRITE'} if write_report else verify_manifest()
    report={
      'schema_version':'2026349-independent-verification-v1','status':'PASS_2026349_INDEPENDENT_ARCHIVE_REPLAY_VALIDATION',
      'scope':'Offline recomputation and byte-integrity checks; not official result certification, digital signature, trusted timestamp, or evidence of predictive edge.',
      'input':input_summary,'sources':source_summary,'selection':selection_summary,'metrics':metric_summary,
      'probabilities':probability_summary,'settlement_and_preservation':settlement_summary,
      'preregistration_and_rendering':rendering_summary}
    if write_report:(OBS/'2026349-verify-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if not write_report:report['sha_manifest']=manifest_summary
    return report

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    print(json.dumps(main(a.write_report),ensure_ascii=False,indent=2))
