'use strict';
// Release QA for the 2027002 cycle: manual 366 list settled against the
// 2027001 draw (Top hit, triple complete, display 3/5, reserve hit; machine
// candidate superseded pre-draw and scored only as counterfactual), the
// revision-7 machine reference for 2027002 (retained, superseded by the
// standing manual-selection instruction), the manual v2 published picks
// （鼠牛馬龍虎＋鷄）, the 52-list failure audit / track record, multi-dim
// market audit retest on 2410 transitions, and the 2027001 chart row (271).
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2027002-candidate.json'),audit=json('observations/2027002-analysis-audit.json');
const freeze=json('observations/2027002-freeze-record.json'),source=json('observations/2027002-source-001.json');
const cross=json('observations/2027002-source-crosscheck.json'),settle=json('observations/2027001-settlement.json');
const priorCand=json('observations/2026366-manual-revision.json'),priorSettle=json('observations/2026365-settlement.json');
const corr=json('observations/2026361-strategy-correction.json');

// ---- chart data: 271 rows, latest 2027001
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,271);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-2),[2026365,'12/31',[38,7,35,19,42,36],[5,0,8,0,1,7],41,2]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2027001,'01/01',[19,34,39,27,13,28],[0,9,4,4,6,3],43,0]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['鼠','鷄','龍','龍','馬','兔']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'鼠');
assert.equal(data.rows.at(-1)[5],n2z['43']);
assert.match(html,/新澳门 2026096–2027001 · 271期数据/);
assert.match(html,/2027002条件候选（依据2027001）/);
assert.ok(!html.includes('366条件候选（依据365）'),'stale 366 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360 \|\| r\[0\]===2026361 \|\| r\[0\]===2026362 \|\| r\[0\]===2026363 \|\| r\[0\]===2026364 \\|\\| r\\[0\\]===2026365/);
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360 \|\| r\[0\]===2026361 \|\| r\[0\]===2026362 \|\| r\[0\]===2026363 \|\| r\[0\]===2026364 \\|\\| r\\[0\\]===2026365\) \? '手工未核验'/);
assert.ok(html.includes('2027001键：2027002条件候选'));
assert.ok(html.includes('r[0]===2027001'),'2027001 manual-row marker missing');
assert.ok(html.includes('手工未核验'),'manual-row date label missing');

// ---- revision-3 site logic: parser accepts explicit pair/triple; entPicks prefers them
assert.ok(html.includes('explicit pair must have 2 and triple 3 zodiacs'),'pair/triple parser patch missing');
assert.ok(html.includes("(dec.pair?dec.pair.slice():[dec.roles.A,dec.roles.B])"),'entPicks t2 override missing');
assert.ok(html.includes("(dec.triple?dec.triple.slice():[dec.roles.A,dec.roles.C,dec.roles.D])"),'entPicks t3 override missing');

// ---- manual decision map: 2026361 key drives the 2026362 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026357'],{U:[6,4,7,10,2,3],top:6,A:4,B:7,C:10,D:2,pair:[6,4],triple:[6,7,10],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026358'],{U:[6,1,2,3,4,5],top:6,A:1,B:2,C:3,D:4,pair:[6,1],triple:[6,2,3],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026359'],{U:[6,11,8,9,5,7],top:6,A:11,B:8,C:9,D:5,pair:[6,11],triple:[6,8,9],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026360'],{U:[6,8,0,1,5,7],top:6,A:8,B:0,C:1,D:5,pair:[6,8],triple:[6,0,1],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026361'],{U:[6,9,11,0,1,2],top:6,A:9,B:11,C:0,D:1,pair:[6,9],triple:[6,11,0],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026362'],{U:[6,1,4,8,0,2],top:6,A:1,B:4,C:8,D:0,pair:[6,1],triple:[6,4,8],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026363'],{U:[6,3,9,0,1,4],top:6,A:3,B:9,C:0,D:1,pair:[6,3],triple:[6,9,0],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026364'],{U:[6,10,1,0,3,9],top:6,A:10,B:1,C:0,D:3,pair:[6,10],triple:[6,1,0],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026365'],{U:[9,10,6,4,2,3],top:9,A:10,B:6,C:4,D:2,pair:[9,10],triple:[9,6,4],top_overlap_mode:'coverage'}); // manual picks (machine candidate superseded pre-draw)
assert.deepEqual(decisions['2027001'],{U:[0,1,6,4,2,9],top:0,A:1,B:6,C:4,D:2,pair:[0,1],triple:[0,6,4],top_overlap_mode:'coverage'}); // manual v2 picks (machine reference superseded pre-draw)
assert.equal(decisions['2027002'],undefined);

// ---- 2027002 machine-reference candidate records (superseded by manual v2)
assert.equal(cand.target_period,2027002);assert.equal(cand.analysis_cutoff_period,2027001);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1096);assert.equal(cand.input_commitment.derived_rows,1097);
assert.equal(cand.input_commitment.long_history_rows,2417);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','鼠','牛','虎','蛇','羊']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','鼠','牛','虎','蛇']);
assert.deepEqual(cand.selection.reserve_zodiacs,['羊']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['鼠','牛','虎','蛇']);
assert.deepEqual(cand.selection.pair_zodiacs,['馬','鼠']);
assert.deepEqual(cand.selection.triple_zodiacs,['馬','牛','虎']);
assert.equal(cand.selection.display_previous_identity_count,2);
assert.deepEqual(cand.selection.display_previous_identity_overlap,['馬','鼠']);
assert.deepEqual(cand.selection.display_new_identities,['牛','虎','蛇']);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,2,5,6,7,13,14,17,18,19,25,26,29,30,31,37,38,41,42,43,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,2,5,6,7,12,13,14,17,18,19,24,25,26,29,30,31,36,37,38,41,42,43,48,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','鼠','牛','虎','蛇']);
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.deepEqual(cand.selection.changes_vs_manual366.kept_in_display,['馬','虎']);
assert.deepEqual(cand.selection.changes_vs_manual366.dropped_from_display,['鷄','狗','龍']);
assert.deepEqual(cand.selection.changes_vs_manual366.added_to_display,['鼠','牛','蛇']);
assert.equal(cand.selection.changes_vs_manual366.layout_changed_to,'pair=Top+A, triple=Top+B+C (unchanged layout; machine reference on this K5 cutoff)');
assert.deepEqual(priorCand.selection.display_zodiacs,['鷄','狗','馬','龍','虎']);
assert.equal(priorCand.target_period,2026366);assert.equal(priorSettle.target_period,2026365);
// ---- 2027001 settlement scores the manual list; machine list is counterfactual only
assert.equal(settle.candidate_version_scored,'observations/2026366-manual-revision.json (manual selection)');
assert.equal(settle.machine_counterfactual_superseded_list.top_hit,true);
assert.equal(settle.machine_counterfactual_superseded_list.display_identity_hit_count,2);
assert.equal(settle.machine_counterfactual_superseded_list.pool_identity_hit_count,2);
assert.deepEqual(settle.machine_counterfactual_superseded_list.reserve_identity_hits,[]);

// ---- 2027001 source + cross-check
assert.deepEqual(source.numbers_ordered,[19,34,39,27,13,28,43]);
assert.deepEqual(source.zodiacs_ordered,['鼠','鷄','龍','龍','馬','兔','鼠']);
assert.equal(source.distinct_identity_count,5);
assert.equal(source.period,2027001);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2027001);
assert.equal(cross.endpoints[0].observed_datetime,'2027-01-01 21:32:32');

// ---- 2027001 manual settlement (top hit, triple complete, display 3/5, pool-outside 鼠)
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[19,34,39,27,13,28,43]);
assert.equal(settle.K,5);assert.equal(settle.repeat_extra_balls,2);
assert.equal(settle.distinct_identity_count,5);
assert.deepEqual(settle.actual_repeated_identities_from_365.slice().sort(),['鼠']);
assert.equal(settle.actual_repeated_identity_count_from_365,1);
assert.equal(s.top_hit,true);assert.equal(s.top_ball_hits,1);assert.deepEqual(s.top_number_hits,[34]);
assert.deepEqual(s.pair_identity_hits,['鷄']);assert.equal(s.pair_identity_hit_count,1);
assert.deepEqual(s.triple_identity_hits,['鷄','馬','龍']);assert.equal(s.triple_identity_hit_count,3);
assert.deepEqual(s.display_identity_hits,['鷄','馬','龍']);assert.equal(s.display_identity_hit_count,3);
assert.deepEqual(s.display_number_hits,[13,27,34,39]);assert.equal(s.display_number_hit_count,4);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.equal(s.pool_identity_hit_count,4);
assert.deepEqual(s.pool_number_hits,[13,27,28,34,39]);assert.equal(s.pool_number_hit_count,5);
assert.deepEqual(s.reserve_identity_hits,['兔']);
assert.deepEqual(s.missed_identities.slice().sort(),['鼠']);
assert.deepEqual(s.pool_absent_identities.slice().sort(),['狗','虎']);

// ---- 2027002 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(audit.datasets.long_history.rows,2417);
assert.equal(audit.datasets.long_history.same_era_transitions,2410);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['five_present'].rate-0.5777)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4685)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4248)<1e-3);
const st=audit.state_after_2027001;
assert.equal(st['馬'].tier,0);assert.equal(st['馬'].streak,1);assert.equal(st['馬'].in_2027001,true);
assert.equal(st['馬'].subklass2,'five_present');assert.equal(st['牛'].subklass2,'gap1');assert.equal(st['牛'].in_2027001,false);
assert.equal(st['鼠'].streak,2);assert.equal(st['鼠'].subklass2,'streak2p_multi');assert.equal(st['鼠'].in_2027001,true);
const tr=audit.track_record_published_lists;
assert.equal(tr.n,52);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2027001);
assert.ok(Math.abs(tr.display_identity_hits_mean-2.654)<1e-3);
assert.ok(Math.abs(tr.uniform_null_mean-2.444)<1e-3);
assert.ok(Math.abs(tr.top_hit_rate-0.635)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.4 && tr.paired_diff_vs_null_all.t<2.1);
assert.ok(Math.abs(tr.paired_diff_vs_null_last8.diff)<0.6);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),52);
assert.equal(tr.per_period.at(-1).target,2027001);
assert.equal(tr.per_period.at(-1).hits,3);
assert.equal(tr.per_period.at(-1).pair_hits,1);
assert.equal(tr.per_period.at(-1).triple_hits,3);
const wf=audit.walk_forward;
assert.equal(wf.transitions,2410);
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.4834)<0.001);
assert.ok(Math.abs(wf.rule_mean_page_tiebreak-2.4888)<0.001);
assert.ok(Math.abs(wf.uniform_null_mean-2.3639)<0.001);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8925)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_pair-0.2427)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_triple-0.0959)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_all_three-0.0331)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[1].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2027001.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2027001.display_uniform_K_over_12_at_K7,2.9167);
// K=7 aftermath + multi-dim market audit (incl. folk partitions) presence
assert.equal(audit.k7_aftermath_analysis.events,331);
assert.ok(Math.abs(audit.k7_aftermath_analysis.P_next_is_K7_after_K7-0.1843)<1e-3);
assert.ok(Math.abs(audit.k4_aftermath_analysis.P_next_is_K4_after_K4-0.1034)<1e-3);
assert.equal(audit.multi_dim_market_audit.transitions,2410);
assert.ok(Math.abs(audit.multi_dim_market_audit.pet_vs_wild_nonfive_next['家禽'].rate-0.4620)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.gap_continuous_nonfive['8'].rate-0.3672)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K4.rev7.mean-2.2552)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K7.rev7.mean-2.5610)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K6.rev7.mean-2.5249)<1e-3);assert.equal(audit.rule_replays_by_prevK.after_K6.rev7.n,1124);
assert.equal(audit.k7_aftermath_analysis.rule_replays_after_K7.rev7.all.n,331);
assert.ok(Math.abs(audit.k7_aftermath_analysis.rule_replays_after_K7.rev7.all.mean-2.5650)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev7.mean-2.4992)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev7.mean-audit.rule_replays_by_prevK.all.rev5.mean)<0.01);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['天肖地肖'].groups['天肖'].rate-0.4623)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['六合'].rate_spread_pp-0.0336)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.fiveabsent_gap.fgap1.rate-0.6031)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.fiveabsent_gap.fgap4.rate-0.4355)<1e-3);

// ---- multi-period failure audit (52 lists)
const fa=audit.failure_audit_multi_period;
assert.equal(fa.lists,52);
assert.deepEqual(fa.period_range,[2026309,2027001]);
const ts=fa.tier_slots_of_published_columns;
assert.deepEqual([ts.five_code.hits,ts.five_code.present],[31,46]);
assert.deepEqual([ts.streak2p_single.hits,ts.streak2p_single.present],[36,67]);
assert.deepEqual([ts.tie_present.hits,ts.tie_present.present],[17,44]);
assert.deepEqual([ts.gap2_3.hits,ts.gap2_3.present],[16,33]);
assert.deepEqual([ts.gap4p.hits,ts.gap4p.present],[0,10]);
assert.deepEqual([ts.gap1.hits,ts.gap1.present],[33,56]);
assert.deepEqual([ts.streak2p_multi.hits,ts.streak2p_multi.present],[7,10]);
const lc=fa.layout_counterfactual;
assert.equal(lc.L0_prior_coverage.completed_columns_total,48);
assert.equal(lc.L0_prior_coverage.completed_pair,13);
assert.equal(lc.L0_prior_coverage.completed_triple,2);
assert.equal(lc.L0_prior_coverage.zero_column_lists,14);
assert.equal(lc.L2_revision3.completed_columns_total,60);
assert.equal(lc.L2_revision3.completed_pair,18);
assert.equal(lc.L2_revision3.completed_triple,9);
assert.equal(lc.L2_revision3.zero_column_lists,19);
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026354));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026359));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026360));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026361));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026362));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026363));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026364));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026365));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2027001));
const sub=fa.finer_class_splits;
assert.ok(Math.abs(sub.streak2p_single.rate-0.4933)<1e-3);
assert.ok(Math.abs(sub.streak2p_multi.rate-0.471)<1e-3);
assert.ok(Math.abs(sub.five_present.rate-0.5777)<1e-3);
assert.ok(Math.abs(sub.five_absent.rate-0.5602)<1e-3);

// ---- correction record (revision 7)
assert.equal(corr.schema_version,'2026361-strategy-correction-v1');
assert.equal(corr.supersedes,'revision 6 (observations/2026360-strategy-correction.json)');
assert.equal(corr.target_period,2026362);
assert.equal(corr.changes.length,3);
assert.equal(corr.changes[0].change,'five_absent split by absence gap (fiveabs_gap1/gap2/gap3p; gap>=3 placed in tier 2)');
assert.equal(corr.changes[1].change,'additional finer splits tested this cycle (rejected: small-sample or flat)');
assert.equal(corr.changes[2].change,'combination columns (pair/triple)');
assert.ok(Math.abs(corr.changes[0].evidence.rev7_replay_all.mean-2.5002)<0.001);
assert.ok(Math.abs(corr.changes[0].evidence.subklass3_rates_full_history.fiveabs_gap1-0.6017)<1e-3);
assert.equal(corr.changes[2].evidence.counterfactual_47_published_lists_completed_columns.triple.revision3,8);
assert.equal(corr.changes[2].evidence.counterfactual_47_published_lists_completed_columns.zero_column_lists.revision3,18);
assert.equal(corr.changes[2].evidence.counterfactual_47_published_lists_completed_columns.total.revision3,54);

// ---- pages, indices, links
const report=read('observations/2027002-index.html');
for(const t of ['人工挑选','19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠','非官方',
  '鼠＋牛','鼠＋馬＋龍','K=5','2410','修订7','被废止的机器'])
  assert(report.includes(t),`2027002 index missing: ${t}`);
assert.ok(!report.includes('**'),'2027002 index must not contain markdown **');
for(const t of ['2027002条件候选（当前展示','2410期对','人工挑选','2.44'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
assert.ok(!read('README.md').includes('\\n'),'README must not contain literal backslash-n');
for(const t of ['2027002条件候选（人工挑选','2027001复盘与分析'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2027002条件候选（当前展示','人工挑选','21/46'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2027002条件候选登记','修订7','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2027001-settlement.md');
for(const t of ['19鼠 34鷄 39龍 27龍 13馬 28兔 + 43鼠','非官方或监管认证','2027002人工',
  '鼠＋牛','鼠＋馬＋龍','31/46','33/56','17/44','0/10','2410','2.4408','修订8','修订7','K=5','完整栏','five_present','33/52'])
  assert(md.includes(t),`settlement md missing ${t}`);
for(const m of report.matchAll(/href="([^"]+)"/g)){
  const href=m[1];if(/^(https?:|#|mailto:)/.test(href))continue;
  assert(fs.existsSync(path.resolve(obs,href)),`broken local report link ${href}`);
}

// ---- execute app definitions without DOM startup, then score runtime roles independently
const scripts=[...html.matchAll(/<script\b(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)];assert.equal(scripts.length,1);
const boot='bindPred(); bindCtrl(); render(); scrollEnd(); tick(); bindEnt(); renderEnt(); bindDraw(); updRanges();';
const cut=scripts[0][1].lastIndexOf(boot);assert(cut>0,'dashboard startup sentinel missing');
const ctx=vm.createContext({console,document:{},window:{},localStorage:{getItem(){return null;},setItem(){},removeItem(){}}});
vm.runInContext(scripts[0][1].slice(0,cut),ctx,{filename:'zodiac_trend.html:definitions',timeout:15000});
const runtime=JSON.parse(vm.runInContext(`JSON.stringify((()=>{const p=entPicks_v50(),d=_manualDecisionV50(),q=_manualPoolsV50(d);
  return {latest:ALL.at(-1)[0],count:ALL.length,target:ALL.at(-1)[0]+1,top:ZN[p.top],pair:p.t2.map(i=>ZN[i]),
    triple:p.t3.map(i=>ZN[i]),display:p.cands.map(i=>ZN[i]),reserve:q.reserves.map(i=>ZN[i]),pool:d.U.map(i=>ZN[i])};})())`,ctx));
assert.deepEqual(runtime,{latest:2027001,count:271,target:2027002,top:'鼠',pair:['鼠','牛'],triple:['鼠','馬','龍'],
  display:['鼠','牛','馬','龍','虎'],reserve:['鷄'],pool:['鼠','牛','馬','龍','虎','鷄']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s2027001_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count,triple_identity_hit_count:s.triple_identity_hit_count,
  reserve_hit:s.reserve_identity_hits},
  repeated_from_365:settle.actual_repeated_identities_from_365,
  track52:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  failure_audit:{tier_slots:ts,layout_counterfactual:lc},
  expected_identities_hit:audit.expected_identities_hit_2027001},null,2));
