'use strict';
// Release QA for the 2026362 candidate (revision-7 unified tier ordering with
// retgap-split and five_absent-gap-split subklass inside tiers; folk partitions
// + freq windows retested flat and excluded; pair=Top+A, triple=Top+B+C; the
// cutoff is a K=4 state with no measured ordering edge), the 2026361 settlement
// (top miss, display 2/5, no completed column), the multi-period failure audit
// (47 lists), the K=7-aftermath + multi-dim market audit retest (incl. folk
// partitions and five rejected finer splits) and the 2026361 row on the chart.
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026362-candidate.json'),audit=json('observations/2026362-analysis-audit.json');
const freeze=json('observations/2026362-freeze-record.json'),source=json('observations/2026362-source-361.json');
const cross=json('observations/2026362-source-crosscheck.json'),settle=json('observations/2026361-settlement.json');
const priorCand=json('observations/2026361-candidate.json'),priorSettle=json('observations/2026360-settlement.json');
const corr=json('observations/2026361-strategy-correction.json');

// ---- chart data: 266 rows, latest 2026361
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,266);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-2),[2026360,'12/26',[7,13,27,14,18,11],[0,6,4,5,1,8],17,2]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026361,'12/27',[5,31,24,6,17,12],[2,0,7,1,2,7],30,1]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['虎','鼠','羊','牛','虎','羊']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'牛');
assert.equal(data.rows.at(-1)[5],n2z['30']);
assert.match(html,/新澳门 2026096–2026361 · 266期数据/);
assert.match(html,/362条件候选（依据361）/);
assert.ok(!html.includes('361条件候选（依据360）'),'stale 361 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360 \|\| r\[0\]===2026361/);
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360 \|\| r\[0\]===2026361\) \? '手工未核验'/);
assert.ok(html.includes('2026361键：362条件候选'));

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
assert.equal(decisions['2026362'],undefined);

// ---- 362 candidate records
assert.equal(cand.target_period,2026362);assert.equal(cand.analysis_cutoff_period,2026361);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1091);assert.equal(cand.input_commitment.derived_rows,1092);
assert.equal(cand.input_commitment.long_history_rows,2412);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','鼠','牛','虎','羊','龍']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','鼠','牛','虎','羊']);
assert.deepEqual(cand.selection.reserve_zodiacs,['龍']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['鼠','牛','虎','羊']);
assert.deepEqual(cand.selection.pair_zodiacs,['馬','鼠']);
assert.deepEqual(cand.selection.triple_zodiacs,['馬','牛','虎']);
assert.equal(cand.selection.display_previous_identity_count,4);
assert.deepEqual(cand.selection.display_previous_identity_overlap,['鼠','牛','虎','羊']);
assert.deepEqual(cand.selection.display_new_identities,['馬']);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,5,6,7,12,13,17,18,19,24,25,29,30,31,36,37,41,42,43,48,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,3,5,6,7,12,13,15,17,18,19,24,25,27,29,30,31,36,37,39,41,42,43,48,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','鼠','牛','虎','羊']);
// visible change vs 361
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.deepEqual(cand.selection.changes_vs_2026361.kept_in_display,['馬','鼠','牛']);
assert.deepEqual(cand.selection.changes_vs_2026361.dropped_from_display,['猴','蛇']);
assert.deepEqual(cand.selection.changes_vs_2026361.added_to_display,['虎','羊']);
assert.equal(cand.selection.changes_vs_2026361.layout_changed_to,'pair=Top+A, triple=Top+B+C (revision-7, unchanged layout; five_absent gap split refined)');
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','猴','鼠','牛','蛇']);
assert.equal(priorCand.target_period,2026361);assert.equal(priorSettle.target_period,2026360);
// ---- revision-8 replacement candidate (pre-draw correction, supersedes rev7 above)
const cand8=json('observations/2026362-candidate-rev8.json'),corr8=json('observations/2026361-revision8-correction.json');
assert.equal(cand8.revision,8);assert.equal(cand8.target_period,2026362);
assert.deepEqual(cand8.selection.display_zodiacs,['馬','鷄','豬','鼠','牛']);
assert.deepEqual(cand8.selection.reserve_zodiacs,['虎']);
assert.deepEqual(cand8.selection.pair_zodiacs,['馬','鷄']);
assert.deepEqual(cand8.selection.triple_zodiacs,['馬','豬','鼠']);
assert.deepEqual(cand8.selection.display_codes_sorted,[1,6,7,8,10,13,18,19,20,22,25,30,31,32,34,37,42,43,44,46,49]);
assert.deepEqual(cand8.selection.universe_codes_sorted,[1,5,6,7,8,10,13,17,18,19,20,22,25,29,30,31,32,34,37,41,42,43,44,46,49]);
assert.deepEqual(cand8.selection.display_previous_identity_overlap,['鼠','牛']);
assert.equal(corr8.schema_version,'2026361-revision8-correction-v1');
assert.equal(corr8.changes.length,2);

// ---- 361 source + cross-check
assert.deepEqual(source.numbers_ordered,[5,31,24,6,17,12,30]);
assert.deepEqual(source.zodiacs_ordered,['虎','鼠','羊','牛','虎','羊','牛']);
assert.equal(source.distinct_identity_count,4);
assert.equal(source.period,2026361);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026361);
assert.equal(cross.endpoints[0].observed_datetime,'2026-12-27 21:32:32');

// ---- 361 settlement (top miss, display 2/5, no completed column, pool-outside 虎)
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[5,31,24,6,17,12,30]);
assert.equal(settle.K,4);assert.equal(settle.repeat_extra_balls,3);
assert.equal(settle.distinct_identity_count,4);
assert.deepEqual(settle.actual_repeated_identities_from_360.slice().sort(),['牛','虎','鼠']);
assert.equal(settle.actual_repeated_identity_count_from_360,3);
assert.equal(s.top_hit,false);assert.equal(s.top_ball_hits,0);assert.deepEqual(s.top_number_hits,[]);
assert.deepEqual(s.pair_identity_hits,[]);assert.equal(s.pair_identity_hit_count,0);
assert.deepEqual(s.triple_identity_hits,['鼠','牛']);assert.equal(s.triple_identity_hit_count,2);
assert.deepEqual(s.display_identity_hits,['鼠','牛']);assert.equal(s.display_identity_hit_count,2);
assert.deepEqual(s.display_number_hits,[6,30,31]);assert.equal(s.display_number_hit_count,3);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.equal(s.pool_identity_hit_count,3);
assert.deepEqual(s.pool_number_hits,[6,12,24,30,31]);assert.equal(s.pool_number_hit_count,5);
assert.deepEqual(s.reserve_identity_hits,['羊']);
assert.deepEqual(s.missed_identities.slice().sort(),['虎']);
assert.deepEqual(s.pool_absent_identities.slice().sort(),['猴','蛇','馬']);

// ---- 362 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(audit.datasets.long_history.rows,2412);
assert.equal(audit.datasets.long_history.same_era_transitions,2405);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['4present_streak2p_single'].rate-0.494)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4688)<1e-3);
assert.ok(Math.abs(ct['4present_other'].rate-0.4635)<1e-3);
assert.ok(Math.abs(ct['4absent_gap2-3'].rate-0.4513)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4246)<1e-3);
assert.ok(Math.abs(audit.five_code_pooled.rate-0.5699)<0.002);
assert.ok(ct['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(ct['4absent_gap4p'].clustered_t_vs_structural<-4);
const rk=audit.ranking_at_2026362;
assert.deepEqual(rk.slice(0,6).map(r=>r.zodiac),['馬','鼠','牛','虎','羊','龍']);
assert.equal(rk[0].tier,0);assert.deepEqual(rk.slice(1,4).map(r=>r.tier),[1,2,2]);
assert.deepEqual(rk.slice(4,6).map(r=>r.tier),[2,2]);
assert.equal(rk[0].subklass3,'fiveabs_gap1');
assert.equal(rk[4].zodiac,'羊');assert.equal(rk[4].subklass2,'s1ret1');assert.equal(rk[4].retgap,1);
const st=audit.state_after_2026361;
assert.equal(st['馬'].tier,0);assert.equal(st['鼠'].tier,1);assert.equal(st['牛'].tier,2);assert.equal(st['兔'].tier,4);
assert.equal(st['馬'].streak,0);assert.equal(st['鼠'].streak,3);assert.equal(st['牛'].in_2026361,true);
assert.equal(st['馬'].in_2026361,false);assert.equal(st['羊'].subklass2,'s1ret1');
const tr=audit.track_record_published_lists;
assert.equal(tr.n,47);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026361);
assert.ok(Math.abs(tr.display_identity_hits_mean-2.660)<1e-3);
assert.ok(Math.abs(tr.uniform_null_mean-2.456)<1e-3);
assert.ok(Math.abs(tr.top_hit_rate-0.617)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.2 && tr.paired_diff_vs_null_all.t<1.9);
assert.ok(Math.abs(tr.paired_diff_vs_null_last8.diff)<0.6);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),47);
assert.equal(tr.per_period.at(-1).target,2026361);
assert.equal(tr.per_period.at(-1).hits,2);
assert.equal(tr.per_period.at(-1).pair_hits,0);
assert.equal(tr.per_period.at(-1).triple_hits,2);
const wf=audit.walk_forward;
assert.equal(wf.transitions,2405);
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.4846)<0.001);
assert.ok(Math.abs(wf.rule_mean_page_tiebreak-2.4884)<0.001);
assert.ok(Math.abs(wf.uniform_null_mean-2.3643)<0.001);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8925)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_pair-0.2427)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_triple-0.0959)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_all_three-0.0331)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[1].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2026361.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2026361.display_uniform_K_over_12_at_K7,2.9167);
// K=7 aftermath + multi-dim market audit (incl. folk partitions) presence
assert.equal(audit.k7_aftermath_analysis.events,330);
assert.ok(Math.abs(audit.k7_aftermath_analysis.P_next_is_K7_after_K7-0.1848)<1e-3);
assert.ok(Math.abs(audit.k4_aftermath_analysis.P_next_is_K4_after_K4-0.1042)<1e-3);
assert.equal(audit.multi_dim_market_audit.transitions,2405);
assert.ok(Math.abs(audit.multi_dim_market_audit.pet_vs_wild_nonfive_next['家禽'].rate-0.4621)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.gap_continuous_nonfive['8'].rate-0.3672)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K4.rev7.mean-2.2569)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K7.rev7.mean-2.5627)<1e-3);
assert.equal(audit.k7_aftermath_analysis.rule_replays_after_K7.rev7.all.n,330);
assert.ok(Math.abs(audit.k7_aftermath_analysis.rule_replays_after_K7.rev7.all.mean-2.5667)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev7.mean-2.5002)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev7.mean-audit.rule_replays_by_prevK.all.rev5.mean)<0.01);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['天肖地肖'].groups['天肖'].rate-0.4625)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['六合'].rate_spread_pp-0.0337)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.fiveabsent_gap.fgap1.rate-0.6017)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.fiveabsent_gap.fgap4.rate-0.4355)<1e-3);

// ---- multi-period failure audit (47 lists)
const fa=audit.failure_audit_multi_period;
assert.equal(fa.lists,47);
assert.deepEqual(fa.period_range,[2026309,2026361]);
const ts=fa.tier_slots_of_published_columns;
assert.deepEqual([ts.five_code.hits,ts.five_code.present],[27,41]);
assert.deepEqual([ts.streak2p_single.hits,ts.streak2p_single.present],[36,61]);
assert.deepEqual([ts.tie_present.hits,ts.tie_present.present],[16,40]);
assert.deepEqual([ts.gap2_3.hits,ts.gap2_3.present],[12,29]);
assert.deepEqual([ts.gap4p.hits,ts.gap4p.present],[0,10]);
assert.deepEqual([ts.gap1.hits,ts.gap1.present],[30,51]);
assert.deepEqual([ts.streak2p_multi.hits,ts.streak2p_multi.present],[6,9]);
const lc=fa.layout_counterfactual;
assert.equal(lc.L0_prior_coverage.completed_columns_total,43);
assert.equal(lc.L0_prior_coverage.completed_pair,12);
assert.equal(lc.L0_prior_coverage.completed_triple,2);
assert.equal(lc.L0_prior_coverage.zero_column_lists,13);
assert.equal(lc.L2_revision3.completed_columns_total,54);
assert.equal(lc.L2_revision3.completed_pair,17);
assert.equal(lc.L2_revision3.completed_triple,8);
assert.equal(lc.L2_revision3.zero_column_lists,18);
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026354));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026359));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026360));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026361));
const sub=fa.finer_class_splits;
assert.ok(Math.abs(sub.streak2p_single.rate-0.494)<1e-3);
assert.ok(Math.abs(sub.streak2p_multi.rate-0.471)<1e-3);
assert.ok(Math.abs(sub.five_present.rate-0.5775)<1e-3);
assert.ok(Math.abs(sub.five_absent.rate-0.5593)<1e-3);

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
const report=read('observations/2026362-index.html');
for(const t of ['2026362条件候选','05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛','非官方','不承诺命中',
  '馬＋鷄','馬＋豬＋鼠','修订8','27 / 41','36 / 61','16 / 40','0 / 10','361 再漏','43','54',
  '2.5667','2.4066','2.5002','2.3640','2.2569','2.2946','修订7','修订6','K=7','K=4','18.48%','13.68%','2/5','多维','六冲','家禽','天肖','2.4408','2.9125','fgap'])
  assert(report.includes(t),`362 index missing: ${t}`);
assert.ok(!report.includes('**'),'362 index must not contain markdown **');
for(const t of ['2026362条件候选（当前展示；修订8 首期','2026361已按361结算','2.44','修订8','2412期'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
assert.ok(!read('README.md').includes('\\n'),'README must not contain literal backslash-n');
for(const t of ['2026362条件候选（探索性人工方案','2026361结果与结算'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026362条件候选（当前展示','多维','0/10'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026362条件候选登记','修订7','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026361-settlement.md');
for(const t of ['05虎 31鼠 24羊 06牛 17虎 12羊 + 30牛','多期失利总结','策略纠正：修订7','2026362条件候选',
  '0/10','27 / 41','36 / 61','16 / 40','漏 23','43','54','2.5002','2.3640','2.5627','不是官方或监管认证','K=7','K=4','多维','六冲','天肖','馬＋鼠','馬＋牛＋虎','2.4408','2.9125','fgap'])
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
assert.deepEqual(runtime,{latest:2026361,count:266,target:2026362,top:'馬',pair:['馬','鷄'],triple:['馬','豬','鼠'],
  display:['馬','鷄','豬','鼠','牛'],reserve:['虎'],pool:['馬','鷄','豬','鼠','牛','虎']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s361_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count,triple_identity_hit_count:s.triple_identity_hit_count,
  reserve_hit:s.reserve_identity_hits},
  repeated_from_360:settle.actual_repeated_identities_from_360,
  track47:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  failure_audit:{tier_slots:ts,layout_counterfactual:lc},
  expected_identities_hit:audit.expected_identities_hit_2026361},null,2));
