'use strict';
// Release QA for the 2026359 candidate (revision-4 K4 contingency: previous draw
// K=4 -> page-order fill, Top still five-code single, pair=Top+A, triple=Top+B+C),
// the 2026358 settlement (total wipeout), the multi-period failure audit, the
// K=4-aftermath analysis and the 2026358 result row appended to the chart.
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026359-candidate.json'),audit=json('observations/2026359-analysis-audit.json');
const freeze=json('observations/2026359-freeze-record.json'),source=json('observations/2026359-source-358.json');
const cross=json('observations/2026359-source-crosscheck.json'),settle=json('observations/2026358-settlement.json');
const priorCand=json('observations/2026358-candidate.json'),priorSettle=json('observations/2026357-settlement.json');
const corr=json('observations/2026358-strategy-correction.json');

// ---- chart data: 263 rows, latest 2026358
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,263);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-2),[2026357,'12/23',[2,24,25,27,14,44],[5,7,6,4,5,11],45,10]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026358,'12/24',[23,47,46,20,2,44],[8,8,9,11,5,11],11,8]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['猴','猴','鷄','豬','蛇','豬']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'猴');
assert.equal(data.rows.at(-1)[5],n2z['11']);
assert.match(html,/新澳门 2026096–2026358 · 263期数据/);
assert.match(html,/359条件候选（依据358）/);
assert.ok(!html.includes('358条件候选（依据357）'),'stale 358 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026353 \|\| r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358/);
assert.match(html,/r\[0\]===2026353 \|\| r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356 \|\| r\[0\]===2026357 \|\| r\[0\]===2026358\) \? '手工未核验'/);
assert.ok(html.includes('2026358键：359条件候选'));

// ---- revision-3 site logic: parser accepts explicit pair/triple; entPicks prefers them
assert.ok(html.includes('explicit pair must have 2 and triple 3 zodiacs'),'pair/triple parser patch missing');
assert.ok(html.includes("(dec.pair?dec.pair.slice():[dec.roles.A,dec.roles.B])"),'entPicks t2 override missing');
assert.ok(html.includes("(dec.triple?dec.triple.slice():[dec.roles.A,dec.roles.C,dec.roles.D])"),'entPicks t3 override missing');

// ---- manual decision map: 2026358 key drives the 2026359 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026356'],{U:[6,2,7,10,3,11],top:6,A:2,B:7,C:10,D:3,top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026357'],{U:[6,4,7,10,2,3],top:6,A:4,B:7,C:10,D:2,pair:[6,4],triple:[6,7,10],top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026358'],{U:[6,1,2,3,4,5],top:6,A:1,B:2,C:3,D:4,pair:[6,1],triple:[6,2,3],top_overlap_mode:'coverage'});
assert.equal(decisions['2026359'],undefined);

// ---- 359 candidate records
assert.equal(cand.target_period,2026359);assert.equal(cand.analysis_cutoff_period,2026358);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1088);assert.equal(cand.input_commitment.derived_rows,1089);
assert.equal(cand.input_commitment.long_history_rows,2409);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','牛','虎','兔','龍','蛇']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','牛','虎','兔','龍']);
assert.deepEqual(cand.selection.reserve_zodiacs,['蛇']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['牛','虎','兔','龍']);
assert.deepEqual(cand.selection.pair_zodiacs,['馬','牛']);
assert.deepEqual(cand.selection.triple_zodiacs,['馬','虎','兔']);
assert.equal(cand.selection.display_previous_identity_count,0);
assert.deepEqual(cand.selection.display_previous_identity_overlap,[]);
assert.deepEqual(cand.selection.display_new_identities,['馬','牛','虎','兔','龍']);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,3,4,5,6,13,15,16,17,18,25,27,28,29,30,37,39,40,41,42,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,2,3,4,5,6,13,14,15,16,17,18,25,26,27,28,29,30,37,38,39,40,41,42,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','牛','虎','兔','龍']);
// visible change vs 358
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.deepEqual(cand.selection.changes_vs_2026358.kept_in_display,['馬','虎']);
assert.deepEqual(cand.selection.changes_vs_2026358.dropped_from_display,['龍','羊','狗']);
assert.deepEqual(cand.selection.changes_vs_2026358.added_to_display,['牛','兔']);
assert.equal(cand.selection.changes_vs_2026358.layout_changed_to,'pair=Top+A, triple=Top+B+C (revision-4 K4 branch, unchanged)');
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','龍','羊','狗','虎']);
assert.equal(priorCand.target_period,2026358);assert.equal(priorSettle.target_period,2026357);

// ---- 358 source + cross-check
assert.deepEqual(source.numbers_ordered,[23,47,46,20,2,44,11]);
assert.deepEqual(source.zodiacs_ordered,['猴','猴','鷄','豬','蛇','豬','猴']);
assert.equal(source.distinct_identity_count,4);
assert.equal(source.period,2026358);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026358);
assert.equal(cross.endpoints[0].observed_datetime,'2026-12-24 21:32:32');

// ---- 358 settlement (total wipeout)
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[23,47,46,20,2,44,11]);
assert.equal(settle.K,4);assert.equal(settle.repeat_extra_balls,3);
assert.equal(settle.distinct_identity_count,4);
assert.deepEqual(settle.actual_repeated_identities_from_357.slice().sort(),['蛇','豬']);
assert.equal(settle.actual_repeated_identity_count_from_357,2);
assert.equal(s.top_hit,false);assert.equal(s.top_ball_hits,0);assert.deepEqual(s.top_number_hits,[]);
assert.deepEqual(s.pair_identity_hits,[]);assert.equal(s.pair_identity_hit_count,0);
assert.deepEqual(s.triple_identity_hits,[]);assert.equal(s.triple_identity_hit_count,0);
assert.deepEqual(s.display_identity_hits,[]);assert.equal(s.display_identity_hit_count,0);
assert.deepEqual(s.display_number_hits,[]);assert.equal(s.display_number_hit_count,0);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.equal(s.pool_identity_hit_count,0);
assert.deepEqual(s.pool_number_hits,[]);assert.equal(s.pool_number_hit_count,0);
assert.deepEqual(s.reserve_identity_hits,[]);
assert.deepEqual(s.missed_identities.slice().sort(),['猴','蛇','豬','鷄']);
assert.deepEqual(s.pool_absent_identities.slice().sort(),['兔','狗','羊','虎','馬','龍']);

// ---- 359 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(audit.datasets.long_history.rows,2409);
assert.equal(audit.datasets.long_history.same_era_transitions,2402);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['4present_streak2p_single'].rate-0.4942)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4688)<1e-3);
assert.ok(Math.abs(ct['4present_other'].rate-0.4632)<1e-3);
assert.ok(Math.abs(ct['4absent_gap2-3'].rate-0.4513)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4244)<1e-3);
assert.ok(Math.abs(audit.five_code_pooled.rate-0.5695)<0.002);
assert.ok(ct['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(ct['4absent_gap4p'].clustered_t_vs_structural<-4);
const rk=audit.ranking_at_2026359;
assert.deepEqual(rk.slice(0,6).map(r=>r.zodiac),['馬','牛','虎','兔','龍','蛇']);
assert.equal(rk[0].tier,0);assert.deepEqual(rk.slice(1,4).map(r=>r.tier),[3,3,3]);
assert.deepEqual(rk.slice(4,6).map(r=>r.tier),[2,1]);
const st=audit.state_after_2026358;
assert.equal(st['馬'].tier,0);assert.equal(st['牛'].tier,3);assert.equal(st['鼠'].tier,4);assert.equal(st['蛇'].tier,1);
assert.equal(st['馬'].streak,0);assert.equal(st['馬'].gap,1);assert.equal(st['蛇'].in_2026358,true);
const tr=audit.track_record_published_lists;
assert.equal(tr.n,44);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026358);
assert.ok(Math.abs(tr.display_identity_hits_mean-2.682)<1e-3);
assert.ok(Math.abs(tr.uniform_null_mean-2.453)<1e-3);
assert.ok(Math.abs(tr.top_hit_rate-0.614)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.4 && tr.paired_diff_vs_null_all.t<2.0);
assert.ok(Math.abs(tr.paired_diff_vs_null_last8.diff)<0.3);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),44);
assert.equal(tr.per_period.at(-1).target,2026358);
assert.equal(tr.per_period.at(-1).hits,0);
assert.equal(tr.per_period.at(-1).pair_hits,0);
assert.equal(tr.per_period.at(-1).triple_hits,0);
const wf=audit.walk_forward;
assert.equal(wf.transitions,2402);
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.4838)<0.001);
assert.ok(Math.abs(wf.rule_mean_page_tiebreak-2.4879)<0.001);
assert.ok(Math.abs(wf.uniform_null_mean-2.3638)<0.001);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8925)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_pair-0.2427)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_triple-0.0959)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_all_three-0.0331)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[1].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2026358.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2026358.display_uniform_K_over_12_at_K7,2.9167);

// ---- multi-period failure audit
const fa=audit.failure_audit_multi_period;
assert.equal(fa.lists,44);
assert.deepEqual(fa.period_range,[2026309,2026358]);
const ts=fa.tier_slots_of_published_columns;
assert.deepEqual([ts.five_code.hits,ts.five_code.present],[25,38]);
assert.deepEqual([ts.streak2p_single.hits,ts.streak2p_single.present],[33,55]);
assert.deepEqual([ts.tie_present.hits,ts.tie_present.present],[16,39]);
assert.deepEqual([ts.gap2_3.hits,ts.gap2_3.present],[11,26]);
assert.deepEqual([ts.gap4p.hits,ts.gap4p.present],[0,10]);
assert.deepEqual([ts.gap1.hits,ts.gap1.present],[29,49]);
assert.deepEqual([ts.streak2p_multi.hits,ts.streak2p_multi.present],[6,9]);
const lc=fa.layout_counterfactual;
assert.equal(lc.L0_prior_coverage.completed_columns_total,41);
assert.equal(lc.L0_prior_coverage.completed_pair,12);
assert.equal(lc.L0_prior_coverage.completed_triple,2);
assert.equal(lc.L0_prior_coverage.zero_column_lists,12);
assert.equal(lc.L2_revision3.completed_columns_total,51);
assert.equal(lc.L2_revision3.completed_pair,16);
assert.equal(lc.L2_revision3.completed_triple,8);
assert.equal(lc.L2_revision3.zero_column_lists,17);
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026355));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026356));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026357));
assert.ok(fa.d_slot_revision2.miss_periods.includes(2026358));
const sub=fa.finer_class_splits;
assert.ok(Math.abs(sub.streak2p_single.rate-0.4942)<1e-3);
assert.ok(Math.abs(sub.streak2p_multi.rate-0.4706)<1e-3);
assert.ok(Math.abs(sub.five_present.rate-0.5776)<1e-3);
assert.ok(Math.abs(sub.five_absent.rate-0.5589)<1e-3);

// ---- correction record
assert.equal(corr.schema_version,'2026358-strategy-correction-v1');
assert.equal(corr.supersedes,'revision 3 (observations/2026357-strategy-correction.json)');
assert.equal(corr.target_period,2026359);
assert.equal(corr.changes.length,2);
assert.equal(corr.changes[0].change,'ranking on K=4 states (new conditional branch)');
assert.equal(corr.changes[1].change,'combination columns (pair/triple)');
assert.ok(Math.abs(corr.changes[0].evidence.rule_replay_after_k4_display_hits-2.273)<0.001);
assert.ok(Math.abs(corr.changes[0].evidence.uniform_null_after_k4-2.29)<0.001);
assert.equal(corr.changes[1].evidence.counterfactual_44_published_lists_completed_columns.triple.revision3,8);
assert.equal(corr.changes[1].evidence.counterfactual_44_published_lists_completed_columns.zero_column_lists.revision3,17);

// ---- pages, indices, links
const report=read('observations/2026359-index.html');
for(const t of ['2026359条件候选','23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴','非官方','不承诺命中',
  '馬＋牛','馬＋虎＋兔','25 / 38','33 / 55','16 / 39','0 / 10','连漏 4 期','41','51',
  '2.2727','2.2902','2.4879','2.3638','修订4','K=4','10.49%','0/5','0/6','2.4408','2.9125'])
  assert(report.includes(t),`359 index missing: ${t}`);
assert.ok(!report.includes('**'),'359 index must not contain markdown **');
for(const t of ['2026359条件候选（当前展示；修订4 首期）','2026358已按358结算','2.44','修订4','2409期'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
assert.ok(!read('README.md').includes('\\n'),'README must not contain literal backslash-n');
for(const t of ['2026359条件候选（探索性人工方案','2026358结果与结算'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026359条件候选（当前展示','K=4 走势分析','0/10'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026359条件候选登记','修订4','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026358-settlement.md');
for(const t of ['23猴 47猴 46鷄 20豬 02蛇 44豬 + 11猴','多期失利总结','策略纠正：修订4','2026359条件候选',
  '0/10','3/3','25/38','33/55','16/39','21/38','41','51','2.4879','2.3638','1.38%','不是官方或监管认证','K=4','馬＋牛','馬＋虎＋兔','2.4408','2.9125'])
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
assert.deepEqual(runtime,{latest:2026358,count:263,target:2026359,top:'馬',pair:['馬','牛'],triple:['馬','虎','兔'],
  display:['馬','牛','虎','兔','龍'],reserve:['蛇'],pool:['馬','牛','虎','兔','龍','蛇']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s358_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count,triple_identity_hit_count:s.triple_identity_hit_count,
  reserve_hit:s.reserve_identity_hits},
  repeated_from_357:settle.actual_repeated_identities_from_357,
  track44:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  failure_audit:{tier_slots:ts,layout_counterfactual:lc},
  expected_identities_hit:audit.expected_identities_hit_2026358},null,2));
