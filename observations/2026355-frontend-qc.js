'use strict';
// Release QA for the 2026355 candidate (revision 2: corrected selection strategy), the 2026354 settlement
// and the 2026354 result row appended to the chart. Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026355-candidate.json'),audit=json('observations/2026355-analysis-audit.json');
const freeze=json('observations/2026355-freeze-record.json'),source=json('observations/2026355-source-354.json');
const corr=json('observations/2026355-strategy-correction.json');
const cross=json('observations/2026355-source-crosscheck.json'),settle=json('observations/2026354-settlement.json');
const priorCand=json('observations/2026354-candidate.json'),priorAudit=json('observations/2026354-analysis-audit.json');
const priorSettle=json('observations/2026353-settlement-v2.json');

// ---- chart data: 259 rows, latest 2026354 (user screenshot)
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,259);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-3),[2026352,'12/18',[31,2,23,12,44,17],[0,5,8,7,11,2],16,3]);
assert.deepEqual(data.rows.at(-2),[2026353,'12/19',[34,46,43,16,42,31],[9,9,0,3,1,0],21,10]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026354,'12/20',[6,41,2,49,23,45],[1,2,5,6,8,10],24,7]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['牛','虎','蛇','馬','猴','狗']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'羊');
assert.equal(data.rows.at(-1)[5],n2z['24']);
assert.match(html,/新澳门 2026096–2026354 · 259期数据/);
assert.match(html,/355条件候选（依据354）/);
assert.ok(!html.includes('354条件候选（依据353）'),'stale 354 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026353 \|\| r\[0\]===2026354/);
assert.match(html,/r\[0\]===2026354\) \? '手工未核验'/);
assert.ok(html.includes('355条件候选·修订2')||html.includes('修订2'),'chart missing rev2 comment');

// ---- manual decision map: 2026354 key drives the 2026355 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026353'],{U:[6,9,0,7,3,5],top:6,A:9,B:0,C:7,D:3,top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026354'],{U:[6,10,1,3,0,8],top:6,A:10,B:1,C:3,D:0,top_overlap_mode:'coverage'});
assert.equal(decisions['2026355'],undefined);

// ---- 355 candidate records
assert.equal(cand.target_period,2026355);assert.equal(cand.analysis_cutoff_period,2026354);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1084);assert.equal(cand.input_commitment.derived_rows,1085);
assert.equal(cand.input_commitment.long_history_rows,2405);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','狗','牛','兔','鼠','猴']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','狗','牛','兔','鼠']);
assert.deepEqual(cand.selection.reserve_zodiacs,['猴']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['狗','牛','兔','鼠']);
assert.deepEqual(cand.selection.pair_zodiacs,['狗','牛']);
assert.deepEqual(cand.selection.triple_zodiacs,['狗','兔','鼠']);
assert.equal(cand.selection.display_previous_identity_count,3);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,4,6,7,9,13,16,18,19,21,25,28,30,31,33,37,40,42,43,45,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,4,6,7,9,11,13,16,18,19,21,23,25,28,30,31,33,35,37,40,42,43,45,47,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','狗','牛','兔','鼠']);
assert.equal(freeze.revision,2);
// the rule changed: pair and triple must differ from 354, and 354 candidate must be untouched
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
// revision 2 must differ from revision 1 in C slot, reserve and triple
assert.deepEqual(cand.selection.revision1_published_before_correction.display_zodiacs,['馬','狗','牛','鷄','鼠']);
assert.equal(cand.selection.revision1_published_before_correction.C_zodiac,'鷄');
assert.equal(cand.revision,2);
assert.deepEqual(cand.selection.pair_zodiacs,['狗','牛']);
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','鷄','鼠','羊','兔']);
assert.equal(priorCand.target_period,2026354);assert.equal(priorAudit.target_period,2026354);
assert.equal(priorSettle.target_period,2026353);

// ---- 354 source + cross-check + audit numbers
assert.deepEqual(source.numbers_ordered,[6,41,2,49,23,45,24]);
assert.deepEqual(source.zodiacs_ordered,['牛','虎','蛇','馬','猴','狗','羊']);
assert.deepEqual(source.distinct_zodiacs,['牛','狗','猴','羊','虎','蛇','馬']);
assert.equal(source.distinct_zodiac_count,7);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026354);
// ---- strategy correction record (era-accurate code map, clustered t, rev2 rule)
assert.equal(corr.target_period,2026355);assert.equal(corr.is_original_preregistration,false);
assert.equal(corr.rows,2405);
assert.equal(corr.era_map_from_data.length,7);
assert.deepEqual(corr.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(corr.era_map_from_data.at(-1).first_period,2026048);
assert.equal(corr.era_map_from_data.at(-2).last_period,2026047);
assert.equal(corr.bug.rows_mislabeled,1971);
assert.ok(Math.abs(corr.five_code_pooled.rate-0.5692)<1e-3);
assert.ok(Math.abs(corr.class_table_era_corrected.five_present.rate-0.5771)<1e-3);
assert.ok(Math.abs(corr.class_table_era_corrected.five_absent.rate-0.5589)<1e-3);
assert.ok(Math.abs(corr.class_table_era_corrected['4present_streak2p_single'].rate-0.4939)<1e-3);
assert.ok(Math.abs(corr.class_table_era_corrected['4absent_gap1'].rate-0.4691)<1e-3);
assert.ok(Math.abs(corr.class_table_era_corrected['4absent_gap2-3'].rate-0.4515)<1e-3);
assert.ok(Math.abs(corr.class_table_era_corrected['4absent_gap4p'].rate-0.4243)<1e-3);
assert.ok(corr.class_table_era_corrected['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(corr.class_table_era_corrected['4absent_gap4p'].clustered_t_vs_structural<-4);
assert.ok(Math.abs(corr.class_table_era_corrected['4absent_gap1'].rate-corr.class_table_era_corrected['4present_other'].rate)<0.01);
assert.ok(Math.abs(corr.walk_forward.rev2_corrected_mean-2.4837)<0.002);
assert.ok(Math.abs(corr.walk_forward.rev1_published_mean-2.4771)<0.002);
assert.ok(Math.abs(corr.walk_forward.rev2_minus_rev1.mean_diff)<0.02);
assert.deepEqual(corr.picks_2026355.display_zodiacs,['馬','狗','牛','兔','鼠']);
assert.deepEqual(corr.picks_2026355.triple_zodiacs,['狗','兔','鼠']);
assert.equal(corr.picks_2026355.display_code_count,21);
assert.equal(corr.picks_2026355.universe_code_count,25);
assert.deepEqual(corr.picks_2026355.display_codes_sorted,cand.selection.display_codes_sorted);
assert.ok(Math.abs(corr.layout_uniform.P_any_column-0.6924)<1e-3);
assert.ok(Math.abs(corr.expected_identity_hits_uniform.display-2.4408)<1e-3);
assert.ok(Math.abs(corr.expected_identity_hits_uniform.pool-2.9125)<1e-3);
assert.deepEqual(cand.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
const st=audit.class_table_same_year_long_history;
assert.ok(Math.abs(st.five_present.rate-0.5730)<1e-3);
assert.ok(Math.abs(st.old4_streak2p_single.rate-0.4944)<1e-3);
assert.ok(Math.abs(st.new4_gap4p.rate-0.4234)<1e-3);
const tr=audit.track_record_published_lists;
assert.equal(tr.n,40);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026354);
assert.equal(tr.display_identity_hits_mean,2.7);
assert.equal(tr.uniform_null_mean,2.458);
assert.equal(tr.top_hit_rate,0.6);
assert.ok(tr.paired_diff_vs_null_all40.t>1.5 && tr.paired_diff_vs_null_all40.t<2.0);
assert.ok(tr.paired_diff_vs_null_last8.diff<0);
const wf=audit.class_rule_vs_354_convention.walk_forward_expanding;
assert.ok(Math.abs(wf.class.mean-2.454)<0.01);assert.ok(Math.abs(wf.conv_354.mean-2.467)<0.01);
assert.ok(Math.abs(wf.uniform_null-2.363)<0.01);
const exp=audit.expected_identities_hit_2026355;
assert.ok(Math.abs(exp.display_class_model-2.501)<0.02);
assert.ok(Math.abs(exp.display_uniform_7_of_49_with_class_rates_prior_draw_K-2.9167)<0.01);
assert.ok(Math.abs(audit.layout_baselines[0].uniform_expected_columns-0.8395)<1e-3);

// ---- 354 settlement
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[6,41,2,49,23,45,24]);
assert.deepEqual(settle.actual_repeated_identities_from_353,['牛','狗']);
assert.equal(settle.actual_repeated_identity_count_from_353,2);
assert.equal(s.top_hit,true);assert.equal(s.top_ball_hits,1);
assert.deepEqual(s.pair_identity_hits,[]);assert.equal(s.pair_identity_hit_count,0);
assert.deepEqual(s.triple_identity_hits,['羊']);assert.equal(s.triple_identity_hit_count,1);
assert.deepEqual(s.display_identity_hits,['馬','羊']);assert.equal(s.display_identity_hit_count,2);
assert.deepEqual(s.display_number_hits,[24,49]);assert.equal(s.display_number_hit_count,2);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.deepEqual(s.pool_identity_hits,['馬','羊','蛇']);assert.equal(s.pool_identity_hit_count,3);
assert.deepEqual(s.pool_number_hits,[2,24,49]);assert.equal(s.pool_number_hit_count,3);
assert.deepEqual(s.reserve_identity_hits,['蛇']);

// ---- pages, indices, links
const report=read('observations/2026355-index.html');
for(const t of ['2026355候选与354复盘','06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊','非官方','不保证命中',
  'Top 单点','狗 是 A 位','2/5','2/21','3/25','0.8395','不是官方或监管认证',
  '修订2：选肖策略已纠正','1971','聚类','狗＋兔＋鼠','猴','2026048'])
  assert(report.includes(t),`355 index missing: ${t}`);
assert.ok(!report.includes('visibly'));
for(const t of ['2026355条件候选（当前展示；修订2·策略已纠正）','2026354已发布候选结算与近40期失利审计','2.70','策略纠正（修订2）','狗＋兔＋鼠'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
for(const t of ['2026355条件候选（探索性人工方案','2026354结果复盘与近40期失利审计','修订2·策略已纠正','猴替补'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026355条件候选（当前展示','354结算与近40期失利审计','修订2·策略已纠正'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026355条件候选登记','非预注册','修订2'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026354-settlement.md');
for(const t of ['06牛、41虎、02蛇、49馬','2026355 条件候选与近 40 期失利审计','状态类','走前向回放','不是官方或监管认证',
  '修订2；策略已纠正','码表','聚类','狗＋兔＋鼠','2026048'])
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
assert.deepEqual(runtime,{latest:2026354,count:259,target:2026355,top:'馬',pair:['狗','牛'],triple:['狗','兔','鼠'],
  display:['馬','狗','牛','兔','鼠'],reserve:['猴'],pool:['馬','狗','牛','兔','鼠','猴']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s354_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count},
  repeated_from_353:settle.actual_repeated_identities_from_353,
  track40:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  expected_identities_hit:exp},null,2));
