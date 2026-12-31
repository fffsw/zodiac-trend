'use strict';
// Release QA for the 2026365 candidate (revision-7 unified tier ordering with
// retgap-split and five_absent-gap-split subklass inside tiers; folk partitions
// + freq windows retested flat and excluded; pair=Top+A, triple=Top+B+C; the
// cutoff is a K=4 state with no measured ordering edge), the 2026364 settlement
// (top miss, display 2/5, no completed column), the multi-period failure audit
// (47 lists), the K=7-aftermath + multi-dim market audit retest (incl. folk
// partitions and five rejected finer splits) and the 2026364 row on the chart.
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026365-candidate.json'),audit=json('observations/2026365-analysis-audit.json');
const freeze=json('observations/2026365-freeze-record.json'),source=json('observations/2026365-source-364.json');
const cross=json('observations/2026365-source-crosscheck.json'),settle=json('observations/2026364-settlement.json');
const priorCand=json('observations/2026364-candidate.json'),priorSettle=json('observations/2026363-settlement.json');
const corr=json('observations/2026361-strategy-correction.json');

// ---- chart data: 269 rows, latest 2026364
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,269);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-2),[2026363,'12/29',[37,40,46,25,1,9],[6,3,9,6,6,10],7,0]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026364,'12/30',[25,41,14,45,5,17],[6,2,5,10,2,2],42,1]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['馬','虎','蛇','狗','虎','虎']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'牛');
assert.equal(data.rows.at(-1)[5],n2z['42']);
assert.match(html,/新澳门 2026096–2026364 · 269期数据/);
assert.match(html,/365条件候选（依据364）/);
assert.ok(!html.includes('364条件候选（依据363）'),'stale 364 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360 \|\| r\[0\]===2026361 \|\| r\[0\]===2026362 \|\| r\[0\]===2026363 \|\| r\[0\]===2026364/);
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360 \|\| r\[0\]===2026361 \|\| r\[0\]===2026362 \|\| r\[0\]===2026363 \|\| r\[0\]===2026364\) \? '手工未核验'/);
assert.ok(html.includes('2026364键：365条件候选'));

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
assert.equal(decisions['2026365'],undefined);

// ---- 362 candidate records
assert.equal(cand.target_period,2026365);assert.equal(cand.analysis_cutoff_period,2026364);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1094);assert.equal(cand.input_commitment.derived_rows,1095);
assert.equal(cand.input_commitment.long_history_rows,2415);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','狗','牛','鼠','兔','鷄']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','狗','牛','鼠','兔']);
assert.deepEqual(cand.selection.reserve_zodiacs,['鷄']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['狗','牛','鼠','兔']);
assert.deepEqual(cand.selection.pair_zodiacs,['馬','狗']);
assert.deepEqual(cand.selection.triple_zodiacs,['馬','牛','鼠']);
assert.equal(cand.selection.display_previous_identity_count,3);
assert.deepEqual(cand.selection.display_previous_identity_overlap,['馬','狗','牛']);
assert.deepEqual(cand.selection.display_new_identities,['鼠','兔']);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,4,6,7,9,13,16,18,19,21,25,28,30,31,33,37,40,42,43,45,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,4,6,7,9,10,13,16,18,19,21,22,25,28,30,31,33,34,37,40,42,43,45,46,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','狗','牛','鼠','兔']);
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.deepEqual(cand.selection.changes_vs_2026364.kept_in_display,['馬','兔','鼠','牛']);
assert.deepEqual(cand.selection.changes_vs_2026364.dropped_from_display,['鷄']);
assert.deepEqual(cand.selection.changes_vs_2026364.added_to_display,['狗']);
assert.equal(cand.selection.changes_vs_2026364.layout_changed_to,'pair=Top+A, triple=Top+B+C (unchanged layout; revision-7 unified on this K5 cutoff)');
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','兔','鷄','鼠','牛']);
assert.equal(priorCand.target_period,2026364);assert.equal(priorSettle.target_period,2026363);
// ---- 364 settlement has no counterfactual block (plain settled list this cycle)
assert.equal(settle.candidate_version_scored,'observations/2026364-candidate.json');
assert.equal(settle.superseded_revision7_counterfactual,undefined);

// ---- 364 source + cross-check
assert.deepEqual(source.numbers_ordered,[25,41,14,45,5,17,42]);
assert.deepEqual(source.zodiacs_ordered,['馬','虎','蛇','狗','虎','虎','牛']);
assert.equal(source.distinct_identity_count,5);
assert.equal(source.period,2026364);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026364);
assert.equal(cross.endpoints[0].observed_datetime,'2026-12-30 21:32:32');

// ---- 364 settlement (top hit third straight, display 2/5, pool-outside 虎蛇狗)
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[25,41,14,45,5,17,42]);
assert.equal(settle.K,5);assert.equal(settle.repeat_extra_balls,2);
assert.equal(settle.distinct_identity_count,5);
assert.deepEqual(settle.actual_repeated_identities_from_363.slice().sort(),['狗','馬']);
assert.equal(settle.actual_repeated_identity_count_from_363,2);
assert.equal(s.top_hit,true);assert.equal(s.top_ball_hits,1);assert.deepEqual(s.top_number_hits,[25]);
assert.deepEqual(s.pair_identity_hits,['馬']);assert.equal(s.pair_identity_hit_count,1);
assert.deepEqual(s.triple_identity_hits,['馬']);assert.equal(s.triple_identity_hit_count,1);
assert.deepEqual(s.display_identity_hits,['馬','牛']);assert.equal(s.display_identity_hit_count,2);
assert.deepEqual(s.display_number_hits,[25,42]);assert.equal(s.display_number_hit_count,2);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.equal(s.pool_identity_hit_count,2);
assert.deepEqual(s.pool_number_hits,[25,42]);assert.equal(s.pool_number_hit_count,2);
assert.deepEqual(s.reserve_identity_hits,[]);
assert.deepEqual(s.missed_identities.slice().sort(),['狗','虎','蛇']);
assert.deepEqual(s.pool_absent_identities.slice().sort(),['兔','鷄','鼠','龍']);

// ---- 365 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(audit.datasets.long_history.rows,2415);
assert.equal(audit.datasets.long_history.same_era_transitions,2408);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['4present_streak2p_single'].rate-0.4937)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4687)<1e-3);
assert.ok(Math.abs(ct['4present_other'].rate-0.4634)<1e-3);
assert.ok(Math.abs(ct['4absent_gap2-3'].rate-0.4514)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4248)<1e-3);
assert.ok(Math.abs(audit.five_code_pooled.rate-0.5702)<0.002);
assert.ok(ct['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(ct['4absent_gap4p'].clustered_t_vs_structural<-4);
const rk=audit.ranking_at_2026365;
assert.deepEqual(rk.slice(0,6).map(r=>r.zodiac),['馬','狗','牛','鼠','兔','鷄']);
assert.equal(rk[0].tier,0);assert.deepEqual(rk.slice(1,4).map(r=>r.tier),[1,2,2]);
assert.deepEqual(rk.slice(4,6).map(r=>r.tier),[2,2]);
assert.equal(rk[0].subklass3,'five_present');
assert.equal(rk[2].zodiac,'牛');assert.equal(rk[2].subklass2,'s1ret1');assert.equal(rk[2].retgap,1);
const st=audit.state_after_2026364;
assert.equal(st['馬'].tier,0);assert.equal(st['狗'].tier,1);assert.equal(st['牛'].tier,2);assert.equal(st['蛇'].tier,2);
assert.equal(st['馬'].streak,3);assert.equal(st['狗'].streak,2);assert.equal(st['狗'].in_2026364,true);
assert.equal(st['馬'].in_2026364,true);assert.equal(st['牛'].subklass2,'s1ret1');
const tr=audit.track_record_published_lists;
assert.equal(tr.n,50);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026364);
assert.ok(Math.abs(tr.display_identity_hits_mean-2.660)<1e-3);
assert.ok(Math.abs(tr.uniform_null_mean-2.450)<1e-3);
assert.ok(Math.abs(tr.top_hit_rate-0.640)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.2 && tr.paired_diff_vs_null_all.t<1.9);
assert.ok(Math.abs(tr.paired_diff_vs_null_last8.diff)<0.6);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),50);
assert.equal(tr.per_period.at(-1).target,2026364);
assert.equal(tr.per_period.at(-1).hits,2);
assert.equal(tr.per_period.at(-1).pair_hits,1);
assert.equal(tr.per_period.at(-1).triple_hits,1);
const wf=audit.walk_forward;
assert.equal(wf.transitions,2408);
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.4838)<0.001);
assert.ok(Math.abs(wf.rule_mean_page_tiebreak-2.4888)<0.001);
assert.ok(Math.abs(wf.uniform_null_mean-2.3640)<0.001);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8925)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_pair-0.2427)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_triple-0.0959)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_all_three-0.0331)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[1].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2026364.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2026364.display_uniform_K_over_12_at_K7,2.9167);
// K=7 aftermath + multi-dim market audit (incl. folk partitions) presence
assert.equal(audit.k7_aftermath_analysis.events,331);
assert.ok(Math.abs(audit.k7_aftermath_analysis.P_next_is_K7_after_K7-0.1843)<1e-3);
assert.ok(Math.abs(audit.k4_aftermath_analysis.P_next_is_K4_after_K4-0.1034)<1e-3);
assert.equal(audit.multi_dim_market_audit.transitions,2408);
assert.ok(Math.abs(audit.multi_dim_market_audit.pet_vs_wild_nonfive_next['家禽'].rate-0.4621)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.gap_continuous_nonfive['8'].rate-0.3672)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K4.rev7.mean-2.2552)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K7.rev7.mean-2.5610)<1e-3);
assert.equal(audit.k7_aftermath_analysis.rule_replays_after_K7.rev7.all.n,331);
assert.ok(Math.abs(audit.k7_aftermath_analysis.rule_replays_after_K7.rev7.all.mean-2.5650)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev7.mean-2.4996)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev7.mean-audit.rule_replays_by_prevK.all.rev5.mean)<0.01);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['天肖地肖'].groups['天肖'].rate-0.4626)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['六合'].rate_spread_pp-0.0335)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.fiveabsent_gap.fgap1.rate-0.6024)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.fiveabsent_gap.fgap4.rate-0.4355)<1e-3);

// ---- multi-period failure audit (50 lists)
const fa=audit.failure_audit_multi_period;
assert.equal(fa.lists,50);
assert.deepEqual(fa.period_range,[2026309,2026364]);
const ts=fa.tier_slots_of_published_columns;
assert.deepEqual([ts.five_code.hits,ts.five_code.present],[30,44]);
assert.deepEqual([ts.streak2p_single.hits,ts.streak2p_single.present],[36,65]);
assert.deepEqual([ts.tie_present.hits,ts.tie_present.present],[16,43]);
assert.deepEqual([ts.gap2_3.hits,ts.gap2_3.present],[14,31]);
assert.deepEqual([ts.gap4p.hits,ts.gap4p.present],[0,10]);
assert.deepEqual([ts.gap1.hits,ts.gap1.present],[32,53]);
assert.deepEqual([ts.streak2p_multi.hits,ts.streak2p_multi.present],[7,10]);
const lc=fa.layout_counterfactual;
assert.equal(lc.L0_prior_coverage.completed_columns_total,47);
assert.equal(lc.L0_prior_coverage.completed_pair,13);
assert.equal(lc.L0_prior_coverage.completed_triple,2);
assert.equal(lc.L0_prior_coverage.zero_column_lists,13);
assert.equal(lc.L2_revision3.completed_columns_total,58);
assert.equal(lc.L2_revision3.completed_pair,18);
assert.equal(lc.L2_revision3.completed_triple,8);
assert.equal(lc.L2_revision3.zero_column_lists,18);
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026354));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026359));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026360));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026361));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026362));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026363));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026364));
const sub=fa.finer_class_splits;
assert.ok(Math.abs(sub.streak2p_single.rate-0.4937)<1e-3);
assert.ok(Math.abs(sub.streak2p_multi.rate-0.471)<1e-3);
assert.ok(Math.abs(sub.five_present.rate-0.5781)<1e-3);
assert.ok(Math.abs(sub.five_absent.rate-0.5597)<1e-3);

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
const report=read('observations/2026365-index.html');
for(const t of ['2026365条件候选','25馬 41虎 14蛇 45狗 05虎 17虎 + 42牛','非官方',
  '馬＋狗','馬＋牛＋鼠','上期K=5','修订8的K4分支','K4分支休眠','2/5','多维','六冲','家禽','2408','修订8','修订7'])
  assert(report.includes(t),`365 index missing: ${t}`);
assert.ok(!report.includes('**'),'365 index must not contain markdown **');
for(const t of ['2026365条件候选（当前展示','2415期','修订8','2.44'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
assert.ok(!read('README.md').includes('\\n'),'README must not contain literal backslash-n');
for(const t of ['2026365条件候选（探索性人工方案','2026364结果与结算'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026365条件候选（当前展示','2408','0/10'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026365条件候选登记','修订7','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026364-settlement.md');
for(const t of ['25馬 41虎 14蛇 45狗 05虎 17虎 + 42牛','非官方或监管认证','2026365条件候选',
  '馬＋狗','馬＋牛＋鼠','30/44','36/65','16/43','0/10','2408','遗漏','天肖','六冲','2.4408','修订8','修订7','K=7','K=5','完整栏'])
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
assert.deepEqual(runtime,{latest:2026364,count:269,target:2026365,top:'馬',pair:['馬','狗'],triple:['馬','牛','鼠'],
  display:['馬','狗','牛','鼠','兔'],reserve:['鷄'],pool:['馬','狗','牛','鼠','兔','鷄']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s364_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count,triple_identity_hit_count:s.triple_identity_hit_count,
  reserve_hit:s.reserve_identity_hits},
  repeated_from_363:settle.actual_repeated_identities_from_363,
  track50:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  failure_audit:{tier_slots:ts,layout_counterfactual:lc},
  expected_identities_hit:audit.expected_identities_hit_2026364},null,2));
