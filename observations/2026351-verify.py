#!/usr/bin/env python3
"""Independent QA for period 350 settlement and forward 351 release."""
from __future__ import annotations
import csv,hashlib,json,math,re,sys,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OBS=ROOT/'observations'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
WINDOWS=[10,20,35,40,45,60,100,250]
MAP={'鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
 '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
 '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
EXPECTED_NUMBERS=[15,39,37,7,23,20,17];EXPECTED_ZODIACS=['龍','龍','馬','鼠','猴','豬','虎']
EXPECTED_CODES=[1,3,6,9,10,13,15,18,21,22,25,27,30,33,34,37,39,42,45,46,49]
EXPECTED_UNIVERSE_CODES=[1,3,6,7,9,10,13,15,18,19,21,22,25,27,30,31,33,34,37,39,42,43,45,46,49]

def check(ok,msg):
 if not ok:raise AssertionError(msg)
def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read_rows(path):
 with Path(path).open(encoding='utf-8-sig',newline='') as f:
  d=csv.DictReader(f);rows=[]
  for raw in d:rows.append({'period':int(raw['period']),'date':raw['date'],'source':raw['source'],
   'numbers':[int(raw[f'ball_{i}']) for i in range(1,8)],'zodiacs':[raw[f'zodiac_{i}'] for i in range(1,8)]})
 return rows
def present(rows,z):return sum(z in r['zodiacs'] for r in rows)
def balls(rows,z):return sum(r['zodiacs'].count(z) for r in rows)
def col(selection,identities):
 hits=[z for z in selection if z in identities]
 return {'selection':selection,'hits':hits,'missed':[z for z in selection if z not in identities],
  'hit_identity_count':len(hits),'identity_count':len(selection),'complete_column':len(hits)==len(selection)}
def q(k):return 1-math.comb(49-k,7)/math.comb(49,7)
def exact_structure(selection):
 columns=[{selection['top_zodiac']},set(selection['pair_zodiacs']),set(selection['triple_zodiacs'])]
 dp={(0,0):1}
 for i,z in enumerate(ORDER):
  k=len(MAP[z]);nxt={}
  for (used,mask),ways in dp.items():
   for take in range(min(k,7-used)+1):
    key=(used+take,mask|((1<<i) if take else 0))
    nxt[key]=nxt.get(key,0)+ways*math.comb(k,take)
  dp=nxt
 hist={str(i):0 for i in range(4)};individual={'top':0,'pair':0,'triple':0};a_absent=0
 for (used,mask),ways in dp.items():
  if used!=7:continue
  if not(mask&(1<<ORDER.index(selection['A_zodiac']))):a_absent+=ways
  complete=[]
  for col in columns:
   cm=sum(1<<ORDER.index(z) for z in col)
   complete.append((mask&cm)==cm)
  hist[str(sum(complete))]+=ways
  for name,ok in zip(individual,complete):
   if ok:individual[name]+=ways
 return {'denominator':math.comb(49,7),'distribution':hist,'individual':individual,'shared_A_absence_ways':a_absent}

def main():
 base=read_rows(OBS/'2026351-all7-draws.csv')
 check(len(base)==1081,'input row count must be 1081')
 periods=[r['period'] for r in base]
 check(periods[-1]==2026350 and periods[-2]==2026349,'latest input periods mismatch')
 check(all(periods[i]<periods[i+1] for i in range(len(periods)-1)),'period rows are not strictly ordered')
 check(len(set(periods))==len(periods),'duplicate period')
 for ix,r in enumerate(base):
  check(len(r['numbers'])==7 and len(set(r['numbers']))==7,f'draw {r["period"]}: seven distinct numbers required')
  check(all(1<=n<=49 for n in r['numbers']),f'draw {r["period"]}: number outside 01–49')
  check(all(z in ORDER for z in r['zodiacs']),f'draw {r["period"]}: unknown zodiac identity')
  if r['period']>=2026048:check(r['zodiacs']==[next(z for z,v in MAP.items() if n in v) for n in r['numbers']],f'draw {r["period"]}: 2026 zodiac-map mismatch')
 latest=base[-1]
 check(latest['period']==2026350 and latest['numbers']==EXPECTED_NUMBERS and latest['zodiacs']==EXPECTED_ZODIACS,'2026350 result transcription mismatch')
 check(latest['date']=='2026-12-16' and latest['source']=='user_provided_screenshot_issue_and_datetime_visible','2026350 source row missing provenance')
 input_hash=sha(OBS/'2026351-all7-draws.csv')
 cand=load(OBS/'2026351-candidate.json');s=cand['selection']
 check(cand['input_commitment']=={'path':'observations/2026351-all7-draws.csv','rows':1081,'latest_period':2026350,'sha256':input_hash},'candidate input commitment mismatch')
 src=load(OBS/'2026351-source-note.json')['period_350_result']
 shot=OBS/'archive/2026351-sources/2026350-result-user-screenshot.png'
 check(shot.is_file() and sha(shot)==src['screenshot_sha256'],'archived user screenshot hash mismatch')
 check(src['issue_visible'] is True and src['displayed_issue']=='2026350' and src['displayed_draw_datetime']=='2026-12-16 21:32:32','screenshot metadata mismatch')
 check(src['numbers_in_display_order']==EXPECTED_NUMBERS and src['zodiacs_in_display_order']==EXPECTED_ZODIACS,'screenshot transcription note mismatch')
 check(src['independent_endpoint_crosscheck'] is False,'source disclosure must not claim an endpoint check')
 check(set(s['universe_zodiacs'])=={'馬','龍','狗','鷄','牛','鼠'} and len(s['universe_zodiacs'])==6,'351 universe mismatch')
 check(s['top_zodiac']=='馬' and s['A_zodiac']=='龍' and s['B_zodiac']=='狗' and s['C_zodiac']=='鷄' and s['D_zodiac']=='牛','351 role assignments mismatch')
 check(s['pair_zodiacs']==['龍','狗'] and s['triple_zodiacs']==['龍','鷄','牛'],'351 combination columns mismatch')
 check(s['display_zodiacs']==['馬','龍','狗','鷄','牛'] and s['reserve_zodiacs']==['鼠'],'351 display/reserve mismatch')
 check(s['display_codes_sorted']==EXPECTED_CODES and s['universe_codes_sorted']==EXPECTED_UNIVERSE_CODES,'351 sorted code sets mismatch')
 check(s['display_code_count']==21 and s['universe_code_count']==25 and s['top_overlap_mode']=='coverage','351 display/count/mode mismatch')
 check(set(s['display_zodiacs'])|set(s['reserve_zodiacs'])==set(s['universe_zodiacs']),'351 display+reserve does not equal universe')
 check(cand['previous_draw']['distinct_identities']==sorted(set(EXPECTED_ZODIACS),key=ORDER.index),'PREV identities fail within-draw deduplication')
 check(cand['previous_draw']['ball_counts_by_zodiac']['龍']==2,'repeated dragon balls must count as two balls but one identity')
 # Independently recompute all eight non-overlapping current-vs-previous windows.
 metrics=load(OBS/'2026351-metrics.json');window_mismatches=[]
 for n in [10,20,35,40,45,60,100,250]:
  current=base[-n:];previous=base[-2*n:-n];rec=metrics['windows'][str(n)]
  check(rec['current_periods']==[current[0]['period'],current[-1]['period']],f'W{n} current endpoints mismatch')
  check(rec['previous_periods']==[previous[0]['period'],previous[-1]['period']],f'W{n} previous endpoints mismatch')
  for z in ORDER:
   cb,pb=balls(current,z),balls(previous,z);ca,pa=present(current,z),present(previous,z)
   x=rec['zodiacs'][z]
   expected={'current_balls':cb,'previous_balls':pb,'delta_balls':cb-pb,'current_appearance_periods':ca,
    'previous_appearance_periods':pa,'delta_appearance_periods':ca-pa,
    'four_code_equivalent_delta_balls':round((cb-pb)*4/len(MAP[z]),6),
    'four_code_equivalent_delta_appearance_periods':round((ca-pa)*q(4)/q(len(MAP[z])),6)}
   for k,v in expected.items():check(x[k]==v,f'W{n} {z} {k} mismatch: {x[k]} != {v}')
  check(sum(rec['zodiacs'][z]['delta_balls'] for z in ORDER)==0,f'W{n} ball deltas must sum to zero')
 # Independently recompute route concentration and the six age blocks.
 for z in ORDER:
  counts={n:sum(n in r['numbers'] for r in base[-45:]) for n in MAP[z]}
  route=metrics['routes'][z]
  check(route['window_45_ball_counts_by_number']=={str(n):counts[n] for n in MAP[z]},f'{z} W45 route counts mismatch')
  total=sum(counts.values());share=sum(sorted(counts.values(),reverse=True)[:2])/total if total else 0
  check(route['top_two_route_share']==round(share,6),f'{z} route top-two share mismatch')
  check(sum(counts.values())==balls(base[-45:],z),f'{z} route totals do not equal zodiac balls')
 # Re-settle the immutable 350 candidate against the screenshot result.
 freeze=OBS/'archive/2026350-release-snapshot';snap=freeze/'snapshot'
 check(freeze.is_dir() and snap.is_dir(),'350 release snapshot is missing')
 old_hash=load(freeze/'snapshot-index.json');check(old_hash['manifest_entries']==87,'350 original snapshot should contain 87 release files')
 for entry in old_hash['entries']:
  frozen=snap/entry['path'];check(frozen.is_file() and sha(frozen)==entry['sha256'],f'350 frozen file changed: {entry["path"]}')
 orig_manifest=freeze/'2026350-original.sha256'
 manifest_map={}
 for line in orig_manifest.read_text(encoding='utf-8').splitlines():
  digest,rel=line.split('  ',1);manifest_map[rel]=digest
 indexed={entry['path']:entry['sha256'] for entry in old_hash['entries']}
 check(manifest_map==indexed,'frozen original 350 manifest entries differ from the archived snapshot inventory')
 check(sha(orig_manifest)=='5aa2715f69761a4c635e15e57459f13e4987d4f80679a8cbe97d16aebcb436a8','frozen original 350 manifest hash mismatch')
 oldcand=load(snap/'observations/2026350-candidate.json')
 check(sha(snap/'observations/2026350-candidate.json')==sha(OBS/'2026350-candidate.json'),'live-root historical 350 candidate differs from the frozen release')
 old=oldcand['selection'];ids=set(latest['zodiacs']);numbers=latest['numbers']
 result=load(OBS/'2026350-settlement.json');sett=result['settlement']
 check(result['result']['numbers']==EXPECTED_NUMBERS and result['result']['zodiacs']==EXPECTED_ZODIACS,'350 settlement result mismatch')
 for key,selection in [('top',[old['top_zodiac']]),('pair',old['pair_zodiacs']),('triple',old['triple_zodiacs']),('universe',old['universe_zodiacs']),('display',old['display_zodiacs']),('reserve',old['reserve_zodiacs'])]:
  check(sett[key]==col(selection,ids),f'350 {key} identity settlement mismatch')
 check(sett['top']['hits']==['馬'] and sett['pair']['hit_identity_count']==0 and sett['triple']['hits']==['龍'],'350 principal prediction settlement counts mismatch')
 check(sett['universe']['hits']==['馬','龍','鼠'] and sett['universe']['hit_identity_count']==3,'350 universe should hit three distinct identities')
 check(sett['display']['hits']==['馬','龍'] and sett['display']['hit_identity_count']==2,'350 display hit mismatch')
 check(sett['reserve']['hits']==['鼠'] and sett['reserve']['hit_identity_count']==1,'350 reserve mouse hit must be credited')
 display_codes=set(old['display_codes_sorted']);universe_codes=set(old['universe_codes_sorted'])
 dh=[n for n in numbers if n in display_codes];uh=[n for n in numbers if n in universe_codes]
 check(sett['display_number_hits']==dh and sett['display_number_hit_count']==3 and len(display_codes)==21,'350 21-number settlement mismatch')
 check(sett['universe_number_hits']==uh and sett['universe_number_hit_count']==4 and len(universe_codes)==25,'350 25-number settlement mismatch')
 check(sett['pair_complete'] is False and sett['triple_complete'] is False,'350 pair/triple should both be incomplete')
 # The forward registration, JSON, manual-review audit and page all freeze the same plan.
 prereg=load(ROOT/'pre-registration/2026351.json');manual=load(OBS/'2026351-manual-decisions.json')
 check(prereg['target_period']==2026351 and prereg['analysis_cutoff_period']==2026350,'pre-registration target/cutoff mismatch')
 check(prereg['candidate']==s and manual['universe_zodiacs']==s['universe_zodiacs'],'candidate/preregistration/manual decision mismatch')
 pristine=dict(prereg);expected_md5=pristine['self_md5'];pristine['self_md5']=''
 check(hashlib.md5(json.dumps(pristine,ensure_ascii=False,sort_keys=True,indent=2).encode()).hexdigest()==expected_md5,'pre-registration self-MD5 mismatch')
 check(set(manual['zodiac_review'])==set(ORDER),'manual file must review all 12 zodiacs')
 check(set(manual['previous_draw_review']['distinct_identities'])==set(EXPECTED_ZODIACS),'manual PREV audit must cover the six deduplicated identities')
 check(manual['previous_draw_review']['ball_counts']['龍']==2,'manual PREV audit must preserve duplicate dragon ball count')
 check(manual['observed_350_failure_review']['original_shared_A']=='牛' and manual['observed_350_failure_review']['A_absent_in_350'] is True,'350 shared-A failure review missing')
 # Verify that the initial 351 publication is preserved, and that the new source review is a separate record.
 initial=OBS/'archive/2026351-initial-release';initial_index=load(initial/'snapshot-index.json')
 check(initial_index['source_commit']=='732a5fd0bd0ac37baae6409ada847cc9bafa6a29','initial 351 release commit mismatch')
 check(initial_index['entry_count']==16 and len(initial_index['entries'])==16,'initial 351 snapshot inventory mismatch')
 for entry in initial_index['entries']:
  frozen=initial/entry['path'];check(frozen.is_file() and sha(frozen)==entry['sha256'],f'initial 351 snapshot changed: {entry["path"]}')
 snapshot_list=initial/'snapshot-files.sha256'
 expected_snapshot_list='\n'.join(f"{entry['sha256']}  {entry['path']}" for entry in sorted(initial_index['entries'],key=lambda x:x['path']))+'\n'
 check(snapshot_list.read_text(encoding='utf-8')==expected_snapshot_list,'initial 351 snapshot checksum list mismatch')
 old_candidate=load(initial/'snapshot/observations/2026351-candidate.json')
 check(sha(initial/'snapshot/observations/2026351.sha256')=='e1dcee2f3107986119256b40a33ea245b6c239975e68d62157ad390107813752','initial 351 manifest hash mismatch')
 check((ROOT/'pre-registration/2026351.json').read_bytes()==(initial/'snapshot/pre-registration/2026351.json').read_bytes(),'original 351 pre-registration changed from initial release snapshot')
 reforecast=load(ROOT/'pre-registration/2026351-reforecast.json');source_review=load(OBS/'2026351-reforecast-evidence.json')
 revision=load(OBS/'2026351-reforecast-v2.json');candidate_v2=load(OBS/'2026351-candidate-v2.json');revision_register=load(ROOT/'pre-registration/2026351-reforecast-v2.json')
 check(reforecast['record_type']=='post-publication source reassessment' and reforecast['target_period']==2026351,'reforecast record type/target mismatch')
 check(reforecast['is_original_preregistration'] is False and reforecast['is_official_draw_status_confirmation'] is False,'reforecast must remain separate from original pre-registration and official status')
 check(reforecast['selection_unchanged'] is True and reforecast['candidate']==s==old_candidate['selection'],'reforecast candidate differs from original/current candidate')
 check(reforecast['original_candidate_sha256']==sha(initial/'snapshot/observations/2026351-candidate.json'),'reforecast original candidate hash mismatch')
 check(sha(OBS/'2026351-candidate.json')==sha(initial/'snapshot/observations/2026351-candidate.json'),'initial live-root candidate was overwritten')
 check(revision['record_type']=='append-only post-publication candidate revision' and revision['target_period']==2026351,'v2 revision record type/target mismatch')
 check(revision['is_original_preregistration'] is False and revision['is_official_draw_status_confirmation'] is False,'v2 revision must remain separate from original lock and status confirmation')
 check(revision['original_candidate_sha256']==sha(initial/'snapshot/observations/2026351-candidate.json'),'v2 original-candidate provenance hash mismatch')
 check(revision['original_preregistration_sha256']==sha(ROOT/'pre-registration/2026351.json'),'v2 original-preregistration provenance hash mismatch')
 check(revision['input_sha256']==input_hash==cand['input_commitment']['sha256'],'v2 input hash does not match frozen 351 data')
 current=revision['candidate']
 check(candidate_v2['record_type']=='standalone revised candidate; not an original or prospective preregistration' and candidate_v2['selection']==current,'standalone v2 candidate mismatch')
 check(candidate_v2['is_original_preregistration'] is False and candidate_v2['is_official_draw_status_confirmation'] is False,'standalone v2 candidate must not claim to be an original lock or status confirmation')
 check(candidate_v2['prior_candidate_sha256']==sha(initial/'snapshot/observations/2026351-candidate.json') and candidate_v2['input_commitment']['sha256']==input_hash,'standalone v2 candidate provenance mismatch')
 check(current['universe_zodiacs']==s['universe_zodiacs'] and current['top_zodiac']=='馬','v2 must preserve the six-member pool and Top')
 check(current['A_zodiac']=='狗' and current['B_zodiac']=='龍' and current['C_zodiac']=='鷄' and current['D_zodiac']=='牛','v2 A-D assignments mismatch')
 check(current['pair_zodiacs']==['狗','龍'] and current['triple_zodiacs']==['狗','鷄','牛'],'v2 pair/triple mismatch')
 check(set(current['display_zodiacs'])==set(s['display_zodiacs']) and current['display_zodiacs']==['馬','狗','龍','鷄','牛'] and current['reserve_zodiacs']==s['reserve_zodiacs'],'v2 display membership/order or reserve mismatch')
 check(current['display_codes_sorted']==s['display_codes_sorted'] and current['universe_codes_sorted']==s['universe_codes_sorted'],'v2 code sets should be unchanged')
 check(revision['selection_change']['changed'] is True and revision['selection_change']['universe_unchanged'] is True,'v2 must record the actual append-only role revision')
 check(revision['selection_change']['roles']['A']=={'from':'龍','to':'狗'} and revision['selection_change']['roles']['B']=={'from':'狗','to':'龍'},'v2 role-change log mismatch')
 check(len(revision['all_12_zodiac_review'])==12 and {x['zodiac'] for x in revision['all_12_zodiac_review']}==set(ORDER),'v2 must retain a fresh review for all 12 identities')
 for item in revision['all_12_zodiac_review']:
  z=item['zodiac']
  for n in WINDOWS:
   check(item['primary_windows'].get(str(n))==metrics['windows'][str(n)]['zodiacs'][z] if n in (35,40,45) else item['short_windows'].get(str(n))==metrics['windows'][str(n)]['zodiacs'][z] if n in (10,20) else item['context_windows'].get(str(n))==metrics['windows'][str(n)]['zodiacs'][z],f'v2 {z} W{n} review metrics mismatch')
 check(revision['external_forum_overlap']['overlap_count']==3 and set(revision['external_forum_overlap']['overlap_with_current_six'])=={'鼠','龍','鷄'},'forum relevance/overlap comparison mismatch')
 check(revision['external_sources']['external_forecast_weight']==0,'unverified external material must not receive forecast weight')
 structure=exact_structure(current);recorded_structure=revision['exact_structural_baseline']['current_revision']
 check(recorded_structure['denominator']==structure['denominator']==math.comb(49,7),'v2 structural baseline denominator mismatch')
 check({k:v['ways'] for k,v in recorded_structure['distribution_complete_columns_0_1_2_3'].items()}==structure['distribution'],'v2 exact column distribution mismatch')
 check({k:v['ways'] for k,v in recorded_structure['individual_column_completion'].items()}==structure['individual'],'v2 exact individual column counts mismatch')
 check(recorded_structure['shared_A_absence_ways']==structure['shared_A_absence_ways'],'v2 shared-anchor absence count mismatch')
 check(revision['exact_structural_baseline']['same_complete_column_distribution'] is True,'v2 structural comparison to initial release missing')
 check(revision_register['record_type'].startswith('post-publication candidate revision') and revision_register['is_original_preregistration'] is False,'revision register incorrectly claims to be the initial preregistration')
 check(revision_register['candidate']==current and revision_register['current_candidate_path']=='observations/2026351-candidate-v2.json' and revision_register['revision_record_path']=='observations/2026351-reforecast-v2.json','revision register/current candidate mismatch')
 check(revision_register['current_candidate_sha256']==sha(OBS/'2026351-candidate-v2.json'),'revision register current-candidate hash mismatch')
 check('未核实' in reforecast['draw_status'] and source_review['decision']['external_forecast_weight']==0,'reforecast status/weight disclosure missing')
 check(source_review['decision']['selection_unchanged'] is True and len(source_review['sources'])>=6,'external source review record incomplete')
 check(len({item['url'] for item in source_review['sources']})==len(source_review['sources']),'duplicate source record in external source review')
 check(any('bet.hkjc.com' in item['url'] for item in source_review['sources']),'official HKJC period-boundary source missing')
 gate=source_review['release_gate'];timeline=source_review['project_target']['timeline_check']
 check(gate['publication_allowed'] is True and gate['status']=='APPROVED_FOR_DEPLOYMENT_WITH_TEMPORAL_CAVEAT','user-authorized publication status missing')
 check('用户明确授权' in gate['authorization_basis'] and not gate['blockers'] and len(gate['caveats'])>=2,'publication authorization/caveats not recorded')
 check(timeline['project_review_date']=='2026-10-13' and timeline['screenshot_timestamp_is_future_relative_to_review_date'] is True,'timeline discrepancy not recorded')
 check(src['displayed_draw_datetime']==timeline['user_screenshot_timestamp_for_2026350'],'timeline warning does not match the archived screenshot metadata')
 check(reforecast['publication_status']==gate['status'] and reforecast['review_context_date']=='2026-10-13','reforecast record lacks the publication gate/context date')
 check(reforecast['publication_authorization']==gate['authorization_basis'] and reforecast['publication_blockers']==[],'reforecast record does not carry through user authorization')
 landing_review=(OBS/'2026351-index.html').read_text(encoding='utf-8')
 public_review=(OBS/'2026351-reforecast.md').read_text(encoding='utf-8')
 check('首次公开来源复核（历史记录）' in landing_review and '本地12肖复核与候选修订 v2' in landing_review and '开奖状态未能独立确认' in landing_review,'351 landing page lacks current revision/source-status distinction')
 check('用户明确授权发布' in landing_review and '2026-12-16' in landing_review,'351 landing page lacks authorization/chronology caveat')
 current_report=(OBS/'2026351-reforecast-v2.md').read_text(encoding='utf-8')
 archive_record=(OBS/'archive/2026351-reforecast-v2-release/README.md').read_text(encoding='utf-8')
 check('候选JSON' in archive_record and '初次发布快照' in archive_record and '350结算' in archive_record,'v2 archive index must separate current candidate from initial and 350 records')
 check('狗＋鷄＋牛' in current_report and 'Top马为何保留' in current_report and '论坛独有兔、蛇、猴' in current_report,'v2 report lacks actual candidate, Top, or external-source assessment')
 check('不宣称本地351待开奖或已结算' in current_report and 'W35/W40/W45' in current_report,'v2 report lacks status caveat or primary-window basis')
 check('26/133' in public_review and '不宣称2026351仍待开奖' in public_review and '保留原v5.0候选' in public_review,'source-review report status or period-boundary wording missing')
 check('APPROVED_FOR_DEPLOYMENT_WITH_TEMPORAL_CAVEAT' in public_review and '2026-12-16 21:32:32' in public_review and '日期仍只作为用户截图' in public_review,'source report lacks explicit user-authorized chronology caveat')
 # Exact structural distribution is internally exhaustive; do not treat it as an empirical forecast.
 audit=cand['probability_audit'];den=math.comb(49,7)
 check(audit['denominator']==den,'uniform structural baseline denominator mismatch')
 selected=cand['manual_architecture_comparison']['selected_coverage_top_馬']
 alt=cand['manual_architecture_comparison']['concentrated_alternative_top_狗']
 for name,model in [('coverage',selected),('concentrated',alt)]:
  check(sum(model['distribution_complete_columns_0_1_2_3'][str(k)]['ways'] for k in range(4))==den,f'{name} exact distribution not exhaustive')
  check(abs(sum(model['distribution_complete_columns_0_1_2_3'][str(k)]['probability'] for k in range(4))-1)<1e-12,f'{name} probabilities do not sum to one')
 # Dashboard code, source banner constraint, and release landing-page links.
 chart=(ROOT/'zodiac_trend.html').read_text(encoding='utf-8')
 match=re.search(r'const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;',chart,re.S);check(match is not None,'dashboard DATA block not found')
 data=json.loads(match.group(1));check(len(data['rows'])==255 and data['rows'][-1][0]==2026350,'dashboard latest period/row count mismatch')
 check(data['rows'][-1]==[2026350,'12/16',[15,39,37,7,23,20],[4,4,6,0,8,11],17,2],'dashboard 350 row mismatch')
 check('新澳门 2026096–2026350 · 255期数据' in chart,'dashboard range label stale')
 check('observations/2026351-index.html' in chart and 'observations/2026350-settlement.md' in chart,'dashboard review links missing')
 check('sourceWarning' not in chart and '来源/日期提示横幅' not in chart,'forbidden source/date chart banner found')
 config=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS=',chart,re.S);check(config is not None,'dashboard v5 manual map missing')
 plan=json.loads(config.group(1)).get('2026350');check(plan=={'U':[6,4,10,9,1,0],'top':6,'A':10,'B':4,'C':9,'D':1,'top_overlap_mode':'coverage'},'dashboard runtime 351 reforecast v2 mapping mismatch')
 analysis=(OBS/'2026351-analysis.md').read_text(encoding='utf-8');landing=(OBS/'2026351-index.html').read_text(encoding='utf-8')
 check('展示位与六肖池的边界' in analysis and '共享A“牛”缺席' in analysis,'350 failure analysis missing the required root causes')
 check('共享A仍有共同失手风险' in landing,'351 landing page must disclose common-anchor risk')
 # Validate local navigation links in every updated entry/report/dashboard surface.
 link_files=['README.md','observations/README.md','observations/index.html','observations/2026351-index.html',
  'observations/2026351-analysis.md','observations/2026351-reforecast.md','observations/2026351-reforecast-v2.md','observations/2026351-reforecast-v2.json','observations/2026351-candidate-v2.json','observations/archive/2026351-reforecast-v2-release/README.md','observations/2026350-settlement.md',
  'pre-registration/2026351-reforecast-v2.json',
  'observations/archive/2026351-initial-release/README.md','pre-registration/README.md','zodiac_trend.html']
 checked_links=0
 for rel in link_files:
  page=ROOT/rel;text=page.read_text(encoding='utf-8')
  links=re.findall(r'\[[^\]]*\]\(([^)]+)\)',text) if page.suffix=='.md' else re.findall(r'\bhref=["\']([^"\']+)',text)
  for raw in links:
   raw=raw.strip().split()[0].strip('<>');url=urllib.parse.urlsplit(raw)
   if url.scheme or raw.startswith('//') or not url.path:continue
   dest=(page.parent/urllib.parse.unquote(url.path)).resolve()
   check(dest.exists(),f'broken local link in {rel}: {raw}')
   checked_links+=1
 # Report all reproducibility-critical facts for the release bundle.
 summary={'status':'PASS_2026351_LOCAL_REFORECAST_V2_TECHNICAL_VALIDATION','publication_status':revision['publication_status'],'publication_allowed':True,'publication_blockers':[],'review_context_date':revision['review_context_date'],'checks':[
  '1081 source rows and seven-ball 2026350 screenshot transcription',
  '2026-map consistency for 2026048–2026350 and screenshot bytes SHA-256',
  'independent recomputation of all 8 windows, 45-period routes and code calibration',
  'immutable 87-file 2026350 freeze snapshot and original manifest',
  'independent settlement: Top 1/1, pair 0/2, triple 1/3, Universe 3/6, display 2/5, reserve 1/1, codes 3/21 and 4/25',
  'initial 351 candidate and original pre-registration are byte-identical to the initial release snapshot',
  'v2 append-only revision independently checked against all eight windows for all 12 zodiacs; A-D, pair/triple, display, reserve and 21/25-code sets cross-checked',
  'exact uniform 7-of-49 column-structure distribution recomputed; it is not treated as predictive accuracy',
  'forum 351 group overlap explicitly compared (3/6), but unverified same-issue forecast receives zero weight; other source period/status claims remain unverified',
  'local 2026351 draw status not asserted; chronology caveat retained as screenshot metadata only',
  'dashboard current v2 mapping, no source/date banner, and landing-page review links',
  f'{checked_links} relative links verified across {len(link_files)} updated pages'],
  'latest_period':2026350,'target_period':2026351,'source_rows':len(base),
  'screenshot_sha256':src['screenshot_sha256'],'candidate_input_sha256':input_hash,
  'initial_candidate_sha256':sha(initial/'snapshot/observations/2026351-candidate.json'),
  'v2_candidate_sha256':sha(OBS/'2026351-candidate-v2.json'),
  'v2_revision_record_sha256':sha(OBS/'2026351-reforecast-v2.json'),
  'original_preregistration_sha256':sha(ROOT/'pre-registration/2026351.json'),
  'frozen_350_manifest_entries':old_hash['manifest_entries'],'frozen_350_manifest_sha256':sha(freeze/'2026350-original.sha256'),
  'local_links_verified':checked_links,
  'settlement':{'top':'1/1','pair':'0/2','triple':'1/3','universe':'3/6','display':'2/5','reserve':'1/1','display_numbers':'3/21','universe_numbers':'4/25'},
  'initial_candidate':{'universe':s['universe_zodiacs'],'top':s['top_zodiac'],'pair':s['pair_zodiacs'],'triple':s['triple_zodiacs'],'display':s['display_zodiacs'],'reserve':s['reserve_zodiacs']},
  'candidate':{'universe':current['universe_zodiacs'],'top':current['top_zodiac'],'A':current['A_zodiac'],'B':current['B_zodiac'],'C':current['C_zodiac'],'D':current['D_zodiac'],'pair':current['pair_zodiacs'],'triple':current['triple_zodiacs'],'display':current['display_zodiacs'],'reserve':current['reserve_zodiacs'],'display_codes':len(current['display_codes_sorted']),'universe_codes':len(current['universe_codes_sorted'])},
  'exact_column_structure':revision['exact_structural_baseline']['current_revision']['distribution_complete_columns_0_1_2_3'],
  'external_forum_overlap':revision['external_forum_overlap'],
  'caveat':'Nonofficial local-period candidate; draw status is unverified. Per user authorization, publish only with the 2026350 screenshot timestamp (2026-12-16) disclosed as unverified source metadata relative to the 2026-10-13 review date. Do not assert pending/settled status or conflate with HKJC 26/133; historical windows do not alter independent draw odds.'}
 out=OBS/'2026351-verify-report.json';out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':
 try:main()
 except Exception as e:
  print(f'VERIFY_FAIL: {type(e).__name__}: {e}',file=sys.stderr);raise
