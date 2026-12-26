'use strict';
// Release QA for the 2026360 candidate (revision-5 unified tier ordering with
// multi-dim finer-state sub-order; revision-4 K4 pagefill branch retired;
// pair=Top+A, triple=Top+B+C), the 2026359 settlement (top+pair hit, display 2/5),
// the multi-period failure audit, the K=7-aftermath + multi-dim market audit and
// the 2026359 result row appended to the chart.
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026360-candidate.json'),audit=json('observations/2026360-analysis-audit.json');
const freeze=json('observations/2026360-freeze-record.json'),source=json('observations/2026360-source-359.json');
const cross=json('observations/2026360-source-crosscheck.json'),settle=json('observations/2026359-settlement.json');
const priorCand=json('observations/2026359-candidate.json'),priorSettle=json('observations/2026358-settlement.json');
const corr=json('observations/2026359-strategy-correction.json');

// ---- chart data: 264 rows, latest 2026359
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,264);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-2),[2026358,'12/24',[23,47,46,20,2,44],[8,8,9,11,5,11],11,8]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026359,'12/25',[11,12,46,19,25,30],[8,7,9,0,6,1],20,11]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['猴','羊','鷄','鼠','馬','牛']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'豬');
assert.equal(data.rows.at(-1)[5],n2z['20']);
assert.match(html,/新澳门 2026096–2026359 · 264期数据/);
assert.match(html,/360条件候选（依据359）/);
assert.ok(!html.includes('359条件候选（依据358）'),'stale 359 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359/);
assert.match(html,/r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358 \|\| r\[0\]===2026359\) \? '手工未核验'/);
assert.ok(html.includes('2026359键：360条件候选'));

// ---- revision-3 site logic: parser accepts explicit pair/triple; entPicks prefers them
assert.ok(html.includes('explicit pair must have 2 and triple 3 zodiacs'),'pair/triple parser patch missing');
assert.ok(html.includes("(dec.pair?dec.pair.slice():[dec.roles.A,dec.roles.B])"),'entPicks t2 override missing');
assert.ok(html.includes("(dec.triple?dec.triple.slice():[dec.roles.A,dec.roles.C,dec.roles.D])"),'entPicks t3 override missing');

// ---- manual decision map: 2026359 key drives the 2026360 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026357'],{U:[6,4,7,10,2,3],top:6,A:4,B:7,C:10,D:2,pair:[6,4],triple:[6,7,10],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026358'],{U:[6,1,2,3,4,5],top:6,A:1,B:2,C:3,D:4,pair:[6,1],triple:[6,2,3],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026359'],{U:[6,11,8,9,5,7],top:6,A:11,B:8,C:9,D:5,pair:[6,11],triple:[6,8,9],top_overlap_mode:'coverage'});
assert.equal(decisions['2026360'],undefined);

// ---- 360 candidate records
assert.equal(cand.target_period,2026360);assert.equal(cand.analysis_cutoff_period,2026359);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1089);assert.equal(cand.input_commitment.derived_rows,1090);
assert.equal(cand.input_commitment.long_history_rows,2410);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','豬','猴','鷄','蛇','羊']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','豬','猴','鷄','蛇']);
assert.deepEqual(cand.selection.reserve_zodiacs,['羊']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['豬','猴','鷄','蛇']);
assert.deepEqual(cand.selection.pair_zodiacs,['馬','豬']);
assert.deepEqual(cand.selection.triple_zodiacs,['馬','猴','鷄']);
assert.equal(cand.selection.display_previous_identity_count,4);
assert.deepEqual(cand.selection.display_previous_identity_overlap,['馬','豬','猴','鷄']);
assert.deepEqual(cand.selection.display_new_identities,['蛇']);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,2,8,10,11,13,14,20,22,23,25,26,32,34,35,37,38,44,46,47,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,2,8,10,11,12,13,14,20,22,23,24,25,26,32,34,35,36,37,38,44,46,47,48,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','豬','猴','鷄','蛇']);
// visible change vs 359
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.deepEqual(cand.selection.changes_vs_2026359.kept_in_display,['馬']);
assert.deepEqual(cand.selection.changes_vs_2026359.dropped_from_display,['牛','虎','兔','龍']);
assert.deepEqual(cand.selection.changes_vs_2026359.added_to_display,['豬','猴','鷄','蛇']);
assert.equal(cand.selection.changes_vs_2026359.layout_changed_to,'pair=Top+A, triple=Top+B+C (revision-5, unchanged layout; selection sub-order changed)');
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','牛','虎','兔','龍']);
assert.equal(priorCand.target_period,2026359);assert.equal(priorSettle.target_period,2026358);

// ---- 359 source + cross-check
assert.deepEqual(source.numbers_ordered,[11,12,46,19,25,30,20]);
assert.deepEqual(source.zodiacs_ordered,['猴','羊','鷄','鼠','馬','牛','豬']);
assert.equal(source.distinct_identity_count,7);
assert.equal(source.period,2026359);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026359);
assert.equal(cross.endpoints[0].observed_datetime,'2026-12-25 21:32:32');

// ---- 359 settlement (top+pair hit, display 2/5)
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[11,12,46,19,25,30,20]);
assert.equal(settle.K,7);assert.equal(settle.repeat_extra_balls,0);
assert.equal(settle.distinct_identity_count,7);
assert.deepEqual(settle.actual_repeated_identities_from_358.slice().sort(),['猴','豬','鷄']);
assert.equal(settle.actual_repeated_identity_count_from_358,3);
assert.equal(s.top_hit,true);assert.equal(s.top_ball_hits,1);assert.deepEqual(s.top_number_hits,[25]);
assert.deepEqual(s.pair_identity_hits,['馬','牛']);assert.equal(s.pair_identity_hit_count,2);
assert.deepEqual(s.triple_identity_hits,['馬']);assert.equal(s.triple_identity_hit_count,1);
assert.deepEqual(s.display_identity_hits,['馬','牛']);assert.equal(s.display_identity_hit_count,2);
assert.deepEqual(s.display_number_hits,[25,30]);assert.equal(s.display_number_hit_count,2);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.equal(s.pool_identity_hit_count,2);
assert.deepEqual(s.pool_number_hits,[25,30]);assert.equal(s.pool_number_hit_count,2);
assert.deepEqual(s.reserve_identity_hits,[]);
assert.deepEqual(s.missed_identities.slice().sort(),['猴','羊','豬','鷄','鼠']);
assert.deepEqual(s.pool_absent_identities.slice().sort(),['兔','虎','蛇','龍']);

// ---- 360 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(audit.datasets.long_history.rows,2410);
assert.equal(audit.datasets.long_history.same_era_transitions,2403);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['4present_streak2p_single'].rate-0.4941)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4687)<1e-3);
assert.ok(Math.abs(ct['4present_other'].rate-0.4634)<1e-3);
assert.ok(Math.abs(ct['4absent_gap2-3'].rate-0.4513)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4246)<1e-3);
assert.ok(Math.abs(audit.five_code_pooled.rate-0.5697)<0.002);
assert.ok(ct['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(ct['4absent_gap4p'].clustered_t_vs_structural<-4);
const rk=audit.ranking_at_2026360;
assert.deepEqual(rk.slice(0,6).map(r=>r.zodiac),['馬','豬','猴','鷄','蛇','羊']);
assert.equal(rk[0].tier,0);assert.deepEqual(rk.slice(1,4).map(r=>r.tier),[1,1,1]);
assert.deepEqual(rk.slice(4,6).map(r=>r.tier),[2,2]);
const st=audit.state_after_2026359;
assert.equal(st['馬'].tier,0);assert.equal(st['豬'].tier,1);assert.equal(st['鼠'].tier,2);assert.equal(st['蛇'].tier,2);
assert.equal(st['馬'].streak,1);assert.equal(st['豬'].streak,3);assert.equal(st['蛇'].in_2026359,false);
assert.equal(st['馬'].in_2026359,true);
const tr=audit.track_record_published_lists;
assert.equal(tr.n,45);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026359);
assert.ok(Math.abs(tr.display_identity_hits_mean-2.667)<1e-3);
assert.ok(Math.abs(tr.uniform_null_mean-2.463)<1e-3);
assert.ok(Math.abs(tr.top_hit_rate-0.622)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.2 && tr.paired_diff_vs_null_all.t<1.9);
assert.ok(Math.abs(tr.paired_diff_vs_null_last8.diff)<0.6);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),45);
assert.equal(tr.per_period.at(-1).target,2026359);
assert.equal(tr.per_period.at(-1).hits,2);
assert.equal(tr.per_period.at(-1).pair_hits,2);
assert.equal(tr.per_period.at(-1).triple_hits,1);
const wf=audit.walk_forward;
assert.equal(wf.transitions,2403);
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.4844)<0.001);
assert.ok(Math.abs(wf.rule_mean_page_tiebreak-2.4881)<0.001);
assert.ok(Math.abs(wf.uniform_null_mean-2.3641)<0.001);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8925)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_pair-0.2427)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_triple-0.0959)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_all_three-0.0331)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[1].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2026359.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2026359.display_uniform_K_over_12_at_K7,2.9167);
// K=7 aftermath + multi-dim market audit presence
assert.equal(audit.k7_aftermath_analysis.events,329);
assert.ok(Math.abs(audit.k7_aftermath_analysis.P_next_is_K7_after_K7-0.1829)<1e-3);
assert.ok(Math.abs(audit.k4_aftermath_analysis.P_next_is_K4_after_K4-0.1042)<1e-3);
assert.equal(audit.multi_dim_market_audit.transitions,2403);
assert.ok(Math.abs(audit.multi_dim_market_audit.pet_vs_wild_nonfive_next['家禽'].rate-0.4622)<1e-3);
assert.ok(Math.abs(audit.multi_dim_market_audit.gap_continuous_nonfive['8'].rate-0.3672)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K4.rev5.mean-2.2986)<1e-3);
assert.ok(Math.abs(audit.rule_replays_by_prevK.after_K7.rev5.mean-2.5631)<0.002);
assert.ok(Math.abs(audit.rule_replays_by_prevK.all.rev5.mean-2.496)<1e-3);

// ---- multi-period failure audit
const fa=audit.failure_audit_multi_period;
assert.equal(fa.lists,45);
assert.deepEqual(fa.period_range,[2026309,2026359]);
const ts=fa.tier_slots_of_published_columns;
assert.deepEqual([ts.five_code.hits,ts.five_code.present],[26,39]);
assert.deepEqual([ts.streak2p_single.hits,ts.streak2p_single.present],[33,55]);
assert.deepEqual([ts.tie_present.hits,ts.tie_present.present],[16,39]);
assert.deepEqual([ts.gap2_3.hits,ts.gap2_3.present],[12,29]);
assert.deepEqual([ts.gap4p.hits,ts.gap4p.present],[0,10]);
assert.deepEqual([ts.gap1.hits,ts.gap1.present],[29,50]);
assert.deepEqual([ts.streak2p_multi.hits,ts.streak2p_multi.present],[6,9]);
const lc=fa.layout_counterfactual;
assert.equal(lc.L0_prior_coverage.completed_columns_total,42);
assert.equal(lc.L0_prior_coverage.completed_pair,12);
assert.equal(lc.L0_prior_coverage.completed_triple,2);
assert.equal(lc.L0_prior_coverage.zero_column_lists,12);
assert.equal(lc.L2_revision3.completed_columns_total,53);
assert.equal(lc.L2_revision3.completed_pair,17);
assert.equal(lc.L2_revision3.completed_triple,8);
assert.equal(lc.L2_revision3.zero_column_lists,17);
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026354));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026357));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026359));
const sub=fa.finer_class_splits;
assert.ok(Math.abs(sub.streak2p_single.rate-0.4941)<1e-3);
assert.ok(Math.abs(sub.streak2p_multi.rate-0.471)<1e-3);
assert.ok(Math.abs(sub.five_present.rate-0.5776)<1e-3);
assert.ok(Math.abs(sub.five_absent.rate-0.5593)<1e-3);

// ---- correction record
assert.equal(corr.schema_version,'2026359-strategy-correction-v1');
assert.equal(corr.supersedes,'revision 4 (observations/2026358-strategy-correction.json)');
assert.equal(corr.target_period,2026360);
assert.equal(corr.changes.length,4);
assert.equal(corr.changes[0].change,'ranking on K=4 states (revision-4 page-order branch retired)');
assert.equal(corr.changes[1].change,'within-tier ordering (page order -> multi-dim finer state)');
assert.equal(corr.changes[2].change,'market dimensions (audited multi-dimensionally, rejected as ordering inputs)');
assert.equal(corr.changes[3].change,'combination columns (pair/triple)');
assert.equal(corr.changes[0].evidence.after_K4_transitions,144);
assert.ok(Math.abs(corr.changes[0].evidence.rev5_after_K4.mean-2.2986)<0.001);
assert.ok(Math.abs(corr.changes[0].evidence.rev5_after_K4.null-2.2946)<0.001);
assert.equal(corr.changes[3].evidence.counterfactual_45_published_lists_completed_columns.triple.revision3,8);
assert.equal(corr.changes[3].evidence.counterfactual_45_published_lists_completed_columns.zero_column_lists.revision3,17);
assert.equal(corr.changes[3].evidence.counterfactual_45_published_lists_completed_columns.total.revision3,53);

// ---- pages, indices, links
const report=read('observations/2026360-index.html');
for(const t of ['2026360条件候选','11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬','非官方','不承诺命中',
  '馬＋豬','馬＋猴＋鷄','26 / 39','33 / 55','16 / 39','0 / 10','连漏 6 期','42','53',
  '2.5640','2.4073','2.4960','2.3641','2.2986','2.2946','修订5','修订4','K=7','K=4','18.29%','13.62%','2/5','多维','六冲','家禽','2.4408','2.9125'])
  assert(report.includes(t),`360 index missing: ${t}`);
assert.ok(!report.includes('**'),'360 index must not contain markdown **');
for(const t of ['2026360条件候选（当前展示；修订5 首期）','2026359已按359结算','2.44','修订5','2410期'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
assert.ok(!read('README.md').includes('\\n'),'README must not contain literal backslash-n');
for(const t of ['2026360条件候选（探索性人工方案','2026359结果与结算'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026360条件候选（当前展示','多维','0/10'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026360条件候选登记','修订5','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026359-settlement.md');
for(const t of ['11猴 12羊 46鷄 19鼠 25馬 30牛 + 20豬','多期失利总结','策略纠正：修订5','2026360条件候选',
  '0/10','26 / 39','33 / 55','16 / 39','漏 22','42','53','2.4960','2.3641','2.5631','不是官方或监管认证','K=7','K=4','多维','六冲','馬＋豬','馬＋猴＋鷄','2.4408','2.9125'])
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
assert.deepEqual(runtime,{latest:2026359,count:264,target:2026360,top:'馬',pair:['馬','豬'],triple:['馬','猴','鷄'],
  display:['馬','豬','猴','鷄','蛇'],reserve:['羊'],pool:['馬','豬','猴','鷄','蛇','羊']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s359_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count,triple_identity_hit_count:s.triple_identity_hit_count,
  reserve_hit:s.reserve_identity_hits},
  repeated_from_358:settle.actual_repeated_identities_from_358,
  track45:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  failure_audit:{tier_slots:ts,layout_counterfactual:lc},
  expected_identities_hit:audit.expected_identities_hit_2026359},null,2));
