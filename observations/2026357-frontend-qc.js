'use strict';
// Release QA for the 2026357 candidate (revision-2 tier rule reused), the 2026356
// settlement and the 2026356 result row appended to the chart.
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026357-candidate.json'),audit=json('observations/2026357-analysis-audit.json');
const freeze=json('observations/2026357-freeze-record.json'),source=json('observations/2026357-source-356.json');
const cross=json('observations/2026357-source-crosscheck.json'),settle=json('observations/2026356-settlement.json');
const priorCand=json('observations/2026356-candidate.json'),priorSettle=json('observations/2026355-settlement.json');
const corr=json('observations/2026355-strategy-correction.json');

// ---- chart data: 260 rows, latest 2026355
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,261);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-3),[2026354,'12/20',[6,41,2,49,23,45],[1,2,5,6,8,10],24,7]);
assert.deepEqual(data.rows.at(-2),[2026355,'12/21',[5,12,21,20,42,1],[2,7,10,11,1,6],6,1]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026356,'12/22',[39,24,37,26,41,33],[4,7,6,5,2,10],40,3]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['龍','羊','馬','蛇','虎','狗']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'兔');
assert.equal(data.rows.at(-1)[5],n2z['40']);
assert.match(html,/新澳门 2026096–2026356 · 261期数据/);
assert.match(html,/357条件候选（依据356）/);
assert.ok(!html.includes('356条件候选（依据355）'),'stale 356 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026353 \|\| r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356/);
assert.match(html,/r\[0\]===2026353 \|\| r\[0\]===2026354 \|\| r\[0\]===2026355 \|\| r\[0\]===2026356\) \? '手工未核验'/);
assert.ok(html.includes('2026356键：357条件候选'));

// ---- manual decision map: 2026355 key drives the 2026356 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026354'],{U:[6,10,1,3,0,8],top:6,A:10,B:1,C:3,D:0,top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026355'],{U:[6,2,7,10,8,11],top:6,A:2,B:7,C:10,D:8,top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026356'],{U:[6,2,7,10,3,11],top:6,A:2,B:7,C:10,D:3,top_overlap_mode:'coverage'});
assert.equal(decisions['2026357'],undefined);

// ---- 356 candidate records
assert.equal(cand.target_period,2026357);assert.equal(cand.analysis_cutoff_period,2026356);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1086);assert.equal(cand.input_commitment.derived_rows,1087);
assert.equal(cand.input_commitment.long_history_rows,2407);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','虎','羊','狗','兔','豬']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','虎','羊','狗','兔']);
assert.deepEqual(cand.selection.reserve_zodiacs,['豬']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['虎','羊','狗','兔']);
assert.deepEqual(cand.selection.pair_zodiacs,['虎','羊']);
assert.deepEqual(cand.selection.triple_zodiacs,['虎','狗','兔']);
assert.equal(cand.selection.display_previous_identity_count,5);
assert.deepEqual(cand.selection.display_new_identities,[]);
assert.equal(cand.selection.pool_new_identity_count,1);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,4,5,9,12,13,16,17,21,24,25,28,29,33,36,37,40,41,45,48,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','虎','羊','狗','兔']);
// visible change vs 356
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.deepEqual(cand.selection.changes_vs_2026356.kept_in_display,['馬','虎','羊','狗']);
assert.deepEqual(cand.selection.changes_vs_2026356.dropped_from_display,['猴']);
assert.deepEqual(cand.selection.changes_vs_2026356.added_to_display,['兔']);
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','虎','羊','狗','猴']);
assert.equal(priorCand.target_period,2026356);assert.equal(priorSettle.target_period,2026355);

// ---- 355 source + cross-check
assert.deepEqual(source.numbers_ordered,[39,24,37,26,41,33,40]);
assert.deepEqual(source.zodiacs_ordered,['龍','羊','馬','蛇','虎','狗','兔']);
assert.equal(source.distinct_zodiac_count,7);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026356);
assert.equal(cross.endpoints[0].observed_datetime,'2026-12-22 21:32:32');

// ---- 356 settlement
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[39,24,37,26,41,33,40]);
assert.equal(settle.K,7);assert.equal(settle.repeat_extra_balls,0);
assert.equal(settle.distinct_identity_count,7);
assert.deepEqual(settle.actual_repeated_identities_from_355.slice().sort(),['狗','羊','虎','馬']);
assert.equal(settle.actual_repeated_identity_count_from_355,4);
assert.equal(s.top_hit,true);assert.equal(s.top_ball_hits,1);assert.deepEqual(s.top_number_hits,[37]);
assert.deepEqual(s.pair_identity_hits.slice().sort(),['羊','虎']);assert.equal(s.pair_identity_hit_count,2);
assert.deepEqual(s.triple_identity_hits.slice().sort(),['狗','虎']);assert.equal(s.triple_identity_hit_count,2);
assert.deepEqual(s.display_identity_hits.slice().sort(),['狗','羊','虎','馬']);assert.equal(s.display_identity_hit_count,4);
assert.deepEqual(s.display_number_hits,[24,33,37,41]);assert.equal(s.display_number_hit_count,4);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.equal(s.pool_identity_hit_count,4);
assert.deepEqual(s.pool_number_hits,[24,33,37,41]);assert.equal(s.pool_number_hit_count,4);
assert.deepEqual(s.reserve_identity_hits,[]);
assert.deepEqual(s.missed_identities.slice().sort(),['兔','蛇','龍']);
assert.deepEqual(s.pool_absent_identities.slice().sort(),['猴','豬']);

// ---- 357 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
assert.equal(audit.datasets.long_history.rows,2407);
assert.equal(audit.datasets.long_history.same_era_transitions,2400);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['4present_streak2p_single'].rate-0.4944)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4689)<1e-3);
assert.ok(Math.abs(ct['4present_other'].rate-0.463)<1e-3);
assert.ok(Math.abs(ct['4absent_gap2-3'].rate-0.4516)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4243)<1e-3);
assert.ok(Math.abs(audit.five_code_pooled.rate-0.5696)<0.002);
assert.ok(ct['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(ct['4absent_gap4p'].clustered_t_vs_structural<-4);
const rk=audit.ranking_at_2026357;
assert.deepEqual(rk.slice(0,6).map(r=>r.zodiac),['馬','虎','羊','狗','兔','豬']);
assert.equal(rk[0].tier,0);assert.deepEqual(rk.slice(1,4).map(r=>r.tier),[1,1,1]);
assert.deepEqual(rk.slice(4,7).map(r=>r.tier),[2,2,2]);
const st=audit.state_after_2026356;
assert.equal(st['兔'].tier,2);assert.equal(st['猴'].tier,3);assert.equal(st['豬'].tier,2);
assert.equal(st['馬'].streak,3);assert.equal(st['狗'].streak,4);
const tr=audit.track_record_published_lists;
assert.equal(tr.n,42);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026356);
assert.ok(Math.abs(tr.display_identity_hits_mean-2.738)<1e-3);
assert.ok(Math.abs(tr.uniform_null_mean-2.47)<1e-3);
assert.ok(Math.abs(tr.top_hit_rate-0.619)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.8 && tr.paired_diff_vs_null_all.t<2.3);
assert.ok(Math.abs(tr.paired_diff_vs_null_last8.diff)<0.3);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),42);
assert.equal(tr.per_period.at(-1).target,2026356);
assert.equal(tr.per_period.at(-1).hits,4);
const wf=audit.walk_forward;
assert.equal(wf.transitions,2400);
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.4846)<0.01);
assert.ok(Math.abs(wf.uniform_null_mean-2.3641)<0.01);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_any_column-0.6924)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2026357.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2026357.display_uniform_K_over_12_at_K7,2.9167);
// correction record untouched
assert.equal(corr.bug.rows_mislabeled,1971);

// ---- pages, indices, links
const report=read('observations/2026357-index.html');
for(const t of ['2026357候选与356复盘','39龍 24羊 37馬 26蛇 41虎 33狗 + 40兔','非官方','不保证命中',
  'Top 单点','虎 是 A 位','4/5','4/21','4/25','0.8395','不是官方或监管认证','K=7','2/2 全中','0.12pp','虎 ＋ 狗 ＋ 兔'])
  assert(report.includes(t),`357 index missing: ${t}`);
assert.ok(!report.includes('**'),'357 index must not contain markdown **');
for(const t of ['2026357条件候选（当前展示；沿用修订2 规则）','2026356已发布候选结算与失手复盘','2.74','规则未变','2407期'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
assert.ok(!read('README.md').includes('\\n'),'README must not contain literal backslash-n');
for(const t of ['2026357条件候选（探索性人工方案','2026356结果与结算'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026357条件候选（当前展示','356结算与失手复盘'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026357条件候选登记','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026356-settlement.md');
for(const t of ['39龍、24羊、37馬、26蛇、41虎、33狗 + 40兔','2026357 条件候选','档位','走前向回放','不是官方或监管认证','K=7','虎 ＋ 羊','虎 ＋ 狗 ＋ 兔','0.12pp'])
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
assert.deepEqual(runtime,{latest:2026356,count:261,target:2026357,top:'馬',pair:['虎','羊'],triple:['虎','狗','兔'],
  display:['馬','虎','羊','狗','兔'],reserve:['豬'],pool:['馬','虎','羊','狗','兔','豬']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s356_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count,triple_identity_hit_count:s.triple_identity_hit_count},
  repeated_from_355:settle.actual_repeated_identities_from_355,
  track42:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  expected_identities_hit:audit.expected_identities_hit_2026357},null,2));
