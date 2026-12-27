'use strict';
// Release QA for the 2026361 candidate (revision-6 unified tier ordering with
// retgap-split subklass inside tiers; folk partitions + freq20 tested flat and
// excluded; pair=Top+A, triple=Top+B+C), the 2026360 settlement (top hit,
// display 3/5, D-slot hit ending the 354-359 miss run), the multi-period
// failure audit (46 lists), the K=7-aftermath + multi-dim market audit
// (incl. folk partitions) and the 2026360 result row appended to the chart.
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026361-candidate.json'),audit=json('observations/2026361-analysis-audit.json');
const freeze=json('observations/2026361-freeze-record.json'),source=json('observations/2026361-source-360.json');
const cross=json('observations/2026361-source-crosscheck.json'),settle=json('observations/2026360-settlement.json');
const priorCand=json('observations/2026360-candidate.json'),priorSettle=json('observations/2026359-settlement.json');
const corr=json('observations/2026360-strategy-correction.json');

// ---- chart data: 265 rows, latest 2026360
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,265);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-2),[2026359,'12/25',[11,12,46,19,25,30],[8,7,9,0,6,1],20,11]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026360,'12/26',[7,13,27,14,18,11],[0,6,4,5,1,8],17,2]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['鼠','馬','龍','蛇','牛','猴']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'虎');
assert.equal(data.rows.at(-1)[5],n2z['17']);
assert.match(html,/新澳门 2026096–2026360 · 265期数据/);
assert.match(html,/361条件候选（依据360）/);
assert.ok(!html.includes('360条件候选（依据359）'),'stale 360 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360/);
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359 \|\| r\[0\]===2026360\) \? '手工未核验'/);
assert.ok(html.includes('2026360键：361条件候选'));

// ---- revision-3 site logic: parser accepts explicit pair/triple; entPicks prefers them
assert.ok(html.includes('explicit pair must have 2 and triple 3 zodiacs'),'pair/triple parser patch missing');
assert.ok(html.includes("(dec.pair?dec.pair.slice():[dec.roles.A,dec.roles.B])"),'entPicks t2 override missing');
assert.ok(html.includes("(dec.triple?dec.triple.slice():[dec.roles.A,dec.roles.C,dec.roles.D])"),'entPicks t3 override missing');

// ---- manual decision map: 2026360 key drives the 2026361 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026357'],{U:[6,4,7,10,2,3],top:6,A:4,B:7,C:10,D:2,pair:[6,4],triple:[6,7,10],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026358'],{U:[6,1,2,3,4,5],top:6,A:1,B:2,C:3,D:4,pair:[6,1],triple:[6,2,3],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026359'],{U:[6,11,8,9,5,7],top:6,A:11,B:8,C:9,D:5,pair:[6,11],triple:[6,8,9],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026360'],{U:[6,8,0,1,5,7],top:6,A:8,B:0,C:1,D:5,pair:[6,8],triple:[6,0,1],top_overlap_mode:'coverage'});
assert.equal(decisions['2026361'],undefined);

// ---- 361 candidate records
assert.equal(cand.target_period,2026361);assert.equal(cand.analysis_cutoff_period,2026360);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1090);assert.equal(cand.input_commitment.derived_rows,1091);
assert.equal(cand.input_commitment.long_history_rows,2411);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','猴','鼠','牛','蛇','羊']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','猴','鼠','牛','蛇']);
assert.deepEqual(cand.selection.reserve_zodiacs,['羊']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['猴','鼠','牛','蛇']);
assert.deepEqual(cand.selection.pair_zodiacs,['馬','猴']);
assert.deepEqual(cand.selection.triple_zodiacs,['馬','鼠','牛']);
assert.equal(cand.selection.display_previous_identity_count,5);
assert.deepEqual(cand.selection.display_previous_identity_overlap,['馬','猴','鼠','牛','蛇']);
assert.deepEqual(cand.selection.display_new_identities,[]);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,2,6,7,11,13,14,18,19,23,25,26,30,31,35,37,38,42,43,47,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,2,6,7,11,12,13,14,18,19,23,24,25,26,30,31,35,36,37,38,42,43,47,48,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','猴','鼠','牛','蛇']);
// visible change vs 360
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.deepEqual(cand.selection.changes_vs_2026360.kept_in_display,['馬','猴','蛇']);
assert.deepEqual(cand.selection.changes_vs_2026360.dropped_from_display,['豬','鷄']);
assert.deepEqual(cand.selection.changes_vs_2026360.added_to_display,['鼠','牛']);
assert.equal(cand.selection.changes_vs_2026360.layout_changed_to,'pair=Top+A, triple=Top+B+C (revision-6, unchanged layout; subklass split refined)');
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','豬','猴','鷄','蛇']);
assert.equal(priorCand.target_period,2026360);assert.equal(priorSettle.target_period,2026359);

// ---- 360 source + cross-check
assert.deepEqual(source.numbers_ordered,[7,13,27,14,18,11,17]);
assert.deepEqual(source.zodiacs_ordered,['鼠','馬','龍','蛇','牛','猴','虎']);
assert.equal(source.distinct_identity_count,7);
assert.equal(source.period,2026360);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026360);
assert.equal(cross.endpoints[0].observed_datetime,'2026-12-26 21:32:32');

// ---- 360 settlement (top hit, display 3/5, D-slot hit ends 354-359 miss run)
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[7,13,27,14,18,11,17]);
assert.equal(settle.K,7);assert.equal(settle.repeat_extra_balls,0);
assert.equal(settle.distinct_identity_count,7);
assert.deepEqual(settle.actual_repeated_identities_from_359.slice().sort(),['牛','猴','馬','鼠']);
assert.equal(settle.actual_repeated_identity_count_from_359,4);
assert.equal(s.top_hit,true);assert.equal(s.top_ball_hits,1);assert.deepEqual(s.top_number_hits,[13]);
assert.deepEqual(s.pair_identity_hits,['馬']);assert.equal(s.pair_identity_hit_count,1);
assert.deepEqual(s.triple_identity_hits,['馬','猴']);assert.equal(s.triple_identity_hit_count,2);
assert.deepEqual(s.display_identity_hits,['馬','猴','蛇']);assert.equal(s.display_identity_hit_count,3);
assert.deepEqual(s.display_number_hits,[11,13,14]);assert.equal(s.display_number_hit_count,3);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.equal(s.pool_identity_hit_count,3);
assert.deepEqual(s.pool_number_hits,[11,13,14]);assert.equal(s.pool_number_hit_count,3);
assert.deepEqual(s.reserve_identity_hits,[]);
assert.deepEqual(s.missed_identities.slice().sort(),['牛','虎','鼠','龍']);
assert.deepEqual(s.pool_absent_identities.slice().sort(),['羊','豬','鷄']);

// ---- 361 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(audit.datasets.long_history.rows,2411);
assert.equal(audit.datasets.long_history.same_era_transitions,2404);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['4present_streak2p_single'].rate-0.494)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4688)<1e-3);
assert.ok(Math.abs(ct['4present_other'].rate-0.4635)<1e-3);
assert.ok(Math.abs(ct['4absent_gap2-3'].rate-0.4513)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4246)<1e-3);
assert.ok(Math.abs(audit.five_code_pooled.rate-0.5699)<0.002);
assert.ok(ct['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(ct['4absent_gap4p'].clustered_t_vs_structural<-4);
const rk=audit.ranking_at_2026361;
assert.deepEqual(rk.slice(0,6).map(r=>r.zodiac),['馬','猴','鼠','牛','蛇','羊']);
assert.equal(rk[0].tier,0);assert.deepEqual(rk.slice(1,4).map(r=>r.tier),[1,1,1]);
assert.deepEqual(rk.slice(4,6).map(r=>r.tier),[2,2]);
assert.equal(rk[4].zodiac,'蛇');assert.equal(rk[4].subklass2,'s1ret1');assert.equal(rk[4].retgap,1);
const st=audit.state_after_2026360;
assert.equal(st['馬'].tier,0);assert.equal(st['猴'].tier,1);assert.equal(st['蛇'].tier,2);assert.equal(st['兔'].tier,4);
assert.equal(st['馬'].streak,2);assert.equal(st['猴'].streak,3);assert.equal(st['蛇'].in_2026360,true);
assert.equal(st['馬'].in_2026360,true);assert.equal(st['蛇'].subklass2,'s1ret1');
const tr=audit.track_record_published_lists;
assert.equal(tr.n,46);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026360);
assert.ok(Math.abs(tr.display_identity_hits_mean-2.674)<1e-3);
assert.ok(Math.abs(tr.uniform_null_mean-2.473)<1e-3);
assert.ok(Math.abs(tr.top_hit_rate-0.630)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.2 && tr.paired_diff_vs_null_all.t<1.9);
assert.ok(Math.abs(tr.paired_diff_vs_null_last8.diff)<0.6);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),46);
assert.equal(tr.per_period.at(-1).target,2026360);
assert.equal(tr.per_period.at(-1).hits,3);
assert.equal(tr.per_period.at(-1).pair_hits,1);
assert.equal(tr.per_period.at(-1).triple_hits,2);
const wf=audit.walk_forward;
assert.equal(wf.transitions,2404);
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.4846)<0.001);
assert.ok(Math.abs(wf.rule_mean_page_tiebreak-2.4884)<0.001);
assert.ok(Math.abs(wf.uniform_null_mean-2.3643)<0.001);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8925)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_pair-0.2427)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_triple-0.0959)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_all_three-0.0331)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[1].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2026360.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2026360.display_uniform_K_over_12_at_K7,2.9167);
// K=7 aftermath + multi-dim market audit (incl. folk partitions) presence
assert.equal(audit.k7_aftermath_analysis.events,330);
assert.ok(Math.abs(audit.k7_aftermath_analysis.P_next_is_K7_after_K7-0.1854)<1e-3);
assert.ok(Math.abs(audit.k4_aftermath_analysis.P_next_is_K4_after_K4-0.1042)<1e-3);
assert.equal(audit.multi_dim_market_audit.transitions,2404);
assert.ok(Math.abs(audit.multi_dim_market_audit.pet_vs_wild_nonfive_next['家禽'].rate-0.4621)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.gap_continuous_nonfive['8'].rate-0.3672)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K4.rev6.mean-2.2708)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K7.rev6.mean-2.5675)<1e-3);
assert.equal(audit.k7_aftermath_analysis.rule_replays_after_K7.rev6.all.n,329);
assert.ok(Math.abs(audit.k7_aftermath_analysis.rule_replays_after_K7.rev6.all.mean-2.5714)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev6.mean-2.4929)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev6.mean-audit.rule_replays_by_prevK.all.rev5.mean)<0.01);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['天肖地肖'].groups['天肖'].rate-0.4625)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.folk_partitions['六合'].rate_spread_pp-0.0337)<1e-3);

// ---- multi-period failure audit (46 lists)
const fa=audit.failure_audit_multi_period;
assert.equal(fa.lists,46);
assert.deepEqual(fa.period_range,[2026309,2026360]);
const ts=fa.tier_slots_of_published_columns;
assert.deepEqual([ts.five_code.hits,ts.five_code.present],[27,40]);
assert.deepEqual([ts.streak2p_single.hits,ts.streak2p_single.present],[34,58]);
assert.deepEqual([ts.tie_present.hits,ts.tie_present.present],[16,39]);
assert.deepEqual([ts.gap2_3.hits,ts.gap2_3.present],[12,29]);
assert.deepEqual([ts.gap4p.hits,ts.gap4p.present],[0,10]);
assert.deepEqual([ts.gap1.hits,ts.gap1.present],[30,51]);
assert.deepEqual([ts.streak2p_multi.hits,ts.streak2p_multi.present],[6,9]);
const lc=fa.layout_counterfactual;
assert.equal(lc.L0_prior_coverage.completed_columns_total,43);
assert.equal(lc.L0_prior_coverage.completed_pair,12);
assert.equal(lc.L0_prior_coverage.completed_triple,2);
assert.equal(lc.L0_prior_coverage.zero_column_lists,12);
assert.equal(lc.L2_revision3.completed_columns_total,54);
assert.equal(lc.L2_revision3.completed_pair,17);
assert.equal(lc.L2_revision3.completed_triple,8);
assert.equal(lc.L2_revision3.zero_column_lists,17);
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026354));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026359));
assert.ok(!fa.d_slot_revision2.miss_periods.includes(2026360));
const sub=fa.finer_class_splits;
assert.ok(Math.abs(sub.streak2p_single.rate-0.494)<1e-3);
assert.ok(Math.abs(sub.streak2p_multi.rate-0.471)<1e-3);
assert.ok(Math.abs(sub.five_present.rate-0.5779)<1e-3);
assert.ok(Math.abs(sub.five_absent.rate-0.5593)<1e-3);

// ---- correction record (revision 6)
assert.equal(corr.schema_version,'2026360-strategy-correction-v1');
assert.equal(corr.supersedes,'revision 5 (observations/2026359-strategy-correction.json)');
assert.equal(corr.target_period,2026361);
assert.equal(corr.changes.length,3);
assert.equal(corr.changes[0].change,'within-tier ordering (streak1_return split by return gap)');
assert.equal(corr.changes[1].change,'market folk partitions and freq20 window (tested this cycle, rejected as ordering inputs)');
assert.equal(corr.changes[2].change,'combination columns (pair/triple)');
assert.ok(Math.abs(corr.changes[0].evidence.rev6_replay_all.mean-2.4929)<0.001);
assert.ok(Math.abs(corr.changes[0].evidence.subklass2_rates_full_history.s1ret1-0.4695)<1e-3);
assert.equal(corr.changes[2].evidence.counterfactual_46_published_lists_completed_columns.triple.revision3,8);
assert.equal(corr.changes[2].evidence.counterfactual_46_published_lists_completed_columns.zero_column_lists.revision3,17);
assert.equal(corr.changes[2].evidence.counterfactual_46_published_lists_completed_columns.total.revision3,54);

// ---- pages, indices, links
const report=read('observations/2026361-index.html');
for(const t of ['2026361条件候选','07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎','非官方','不承诺命中',
  '馬＋猴','馬＋鼠＋牛','27 / 40','34 / 58','16 / 39','0 / 10','连漏 6 期','43','54',
  '2.5714','2.4088','2.4929','2.3643','2.2708','2.2946','修订6','修订5','K=7','K=4','18.54%','13.65%','3/5','多维','六冲','家禽','天肖','2.4408','2.9125'])
  assert(report.includes(t),`361 index missing: ${t}`);
assert.ok(!report.includes('**'),'361 index must not contain markdown **');
for(const t of ['2026361条件候选（当前展示；修订6 首期）','2026360已按360结算','2.44','修订6','2411期'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
assert.ok(!read('README.md').includes('\\n'),'README must not contain literal backslash-n');
for(const t of ['2026361条件候选（探索性人工方案','2026360结果与结算'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026361条件候选（当前展示','多维','0/10'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026361条件候选登记','修订6','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026360-settlement.md');
for(const t of ['07鼠 13馬 27龍 14蛇 18牛 11猴 + 17虎','多期失利总结','策略纠正：修订6','2026361条件候选',
  '0/10','27 / 40','34 / 58','16 / 39','漏 22','43','54','2.4929','2.3643','2.5675','不是官方或监管认证','K=7','K=4','多维','六冲','天肖','馬＋猴','馬＋鼠＋牛','2.4408','2.9125'])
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
assert.deepEqual(runtime,{latest:2026360,count:265,target:2026361,top:'馬',pair:['馬','猴'],triple:['馬','鼠','牛'],
  display:['馬','猴','鼠','牛','蛇'],reserve:['羊'],pool:['馬','猴','鼠','牛','蛇','羊']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s360_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count,triple_identity_hit_count:s.triple_identity_hit_count,
  reserve_hit:s.reserve_identity_hits},
  repeated_from_359:settle.actual_repeated_identities_from_359,
  track46:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  failure_audit:{tier_slots:ts,layout_counterfactual:lc},
  expected_identities_hit:audit.expected_identities_hit_2026360},null,2));
