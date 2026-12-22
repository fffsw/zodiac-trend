'use strict';
// Release QA for the 2026356 candidate (revision-2 tier rule reused), the 2026355
// settlement (revision 2 scored) and the 2026355 result row appended to the chart.
// Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026356-candidate.json'),audit=json('observations/2026356-analysis-audit.json');
const freeze=json('observations/2026356-freeze-record.json'),source=json('observations/2026356-source-355.json');
const cross=json('observations/2026356-source-crosscheck.json'),settle=json('observations/2026355-settlement.json');
const priorCand=json('observations/2026355-candidate.json'),priorSettle=json('observations/2026354-settlement.json');
const corr=json('observations/2026355-strategy-correction.json');

// ---- chart data: 260 rows, latest 2026355
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,260);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-3),[2026353,'12/19',[34,46,43,16,42,31],[9,9,0,3,1,0],21,10]);
assert.deepEqual(data.rows.at(-2),[2026354,'12/20',[6,41,2,49,23,45],[1,2,5,6,8,10],24,7]);
// row = [period, date, six main numbers, six main zodiac indexes, special number, special zodiac index]
assert.deepEqual(data.rows.at(-1),[2026355,'12/21',[5,12,21,20,42,1],[2,7,10,11,1,6],6,1]);
const n2z=data.n2z;
assert.deepEqual(data.rows.at(-1)[2].map(n=>data.order[n2z[String(n)]]),['虎','羊','狗','豬','牛','馬']);
assert.deepEqual(data.rows.at(-1)[3],data.rows.at(-1)[2].map(n=>n2z[String(n)]));
assert.equal(data.order[n2z[String(data.rows.at(-1)[4])]],'牛');
assert.equal(data.rows.at(-1)[5],n2z['6']);
assert.match(html,/新澳门 2026096–2026355 · 260期数据/);
assert.match(html,/356条件候选（依据355）/);
assert.ok(!html.includes('355条件候选（依据354）'),'stale 355 label still present');
assert.ok(!html.includes('review-link'));
assert.ok(!/href="observations\//.test(html));
assert.match(html,/r\[0\]===2026353 \|\| r\[0\]===2026354 \|\| r\[0\]===2026355/);
assert.match(html,/r\[0\]===2026353 \|\| r\[0\]===2026354 \|\| r\[0\]===2026355\) \? '手工未核验'/);
assert.ok(html.includes('2026355键：356条件候选'));

// ---- manual decision map: 2026355 key drives the 2026356 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026354'],{U:[6,10,1,3,0,8],top:6,A:10,B:1,C:3,D:0,top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026355'],{U:[6,2,7,10,8,11],top:6,A:2,B:7,C:10,D:8,top_overlap_mode:'coverage'});
assert.equal(decisions['2026356'],undefined);

// ---- 356 candidate records
assert.equal(cand.target_period,2026356);assert.equal(cand.analysis_cutoff_period,2026355);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1085);assert.equal(cand.input_commitment.derived_rows,1086);
assert.equal(cand.input_commitment.long_history_rows,2406);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','虎','羊','狗','猴','豬']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','虎','羊','狗','猴']);
assert.deepEqual(cand.selection.reserve_zodiacs,['豬']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['虎','羊','狗','猴']);
assert.deepEqual(cand.selection.pair_zodiacs,['虎','羊']);
assert.deepEqual(cand.selection.triple_zodiacs,['虎','狗','猴']);
assert.equal(cand.selection.display_previous_identity_count,4);
assert.deepEqual(cand.selection.display_new_identities,['猴']);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,5,9,11,12,13,17,21,23,24,25,29,33,35,36,37,41,45,47,48,49]);
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.deepEqual(freeze.selection.display_zodiacs,['馬','虎','羊','狗','猴']);
// visible change vs 355
assert.notDeepEqual(cand.selection.pair_zodiacs,priorCand.selection.pair_zodiacs);
assert.notDeepEqual(cand.selection.triple_zodiacs,priorCand.selection.triple_zodiacs);
assert.deepEqual(cand.selection.changes_vs_2026355.kept_in_display,['馬','狗']);
assert.deepEqual(cand.selection.changes_vs_2026355.dropped_from_display,['牛','兔','鼠']);
assert.deepEqual(cand.selection.changes_vs_2026355.added_to_display,['虎','羊','猴']);
assert.deepEqual(priorCand.selection.display_zodiacs,['馬','狗','牛','兔','鼠']);
assert.equal(priorCand.target_period,2026355);assert.equal(priorSettle.target_period,2026354);

// ---- 355 source + cross-check
assert.deepEqual(source.numbers_ordered,[5,12,21,20,42,1,6]);
assert.deepEqual(source.zodiacs_ordered,['虎','羊','狗','豬','牛','馬','牛']);
assert.deepEqual(source.distinct_zodiacs,['牛','狗','羊','虎','豬','馬']);
assert.equal(source.distinct_zodiac_count,6);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_screenshot,true);
assert.equal(cross.endpoints[0].observed_issue,2026355);
assert.equal(cross.endpoints[0].observed_datetime,'2026-12-21 21:32:32');

// ---- 355 settlement (revision 2 scored)
const s=settle.settlement;
assert.deepEqual(settle.numbers_ordered,[5,12,21,20,42,1,6]);
assert.equal(settle.K,6);assert.equal(settle.repeat_extra_balls,1);
assert.deepEqual(settle.distinct_identities,['牛','狗','羊','虎','豬','馬']);
assert.deepEqual(settle.actual_repeated_identities_from_354,['牛','狗','羊','虎','馬']);
assert.equal(settle.actual_repeated_identity_count_from_354,5);
assert.equal(s.top_hit,true);assert.equal(s.top_ball_hits,1);assert.deepEqual(s.top_number_hits,[1]);
assert.deepEqual(s.pair_identity_hits,['狗','牛']);assert.equal(s.pair_identity_hit_count,2);
assert.deepEqual(s.triple_identity_hits,['狗']);assert.equal(s.triple_identity_hit_count,1);
assert.deepEqual(s.display_identity_hits,['馬','狗','牛']);assert.equal(s.display_identity_hit_count,3);
assert.deepEqual(s.display_number_hits,[1,6,21,42]);assert.equal(s.display_number_hit_count,4);
assert.equal(s.display_code_count,21);assert.equal(s.display_number_hit_expectation_uniform,3);
assert.deepEqual(s.pool_identity_hits,['馬','狗','牛']);assert.equal(s.pool_identity_hit_count,3);
assert.deepEqual(s.pool_number_hits,[1,6,21,42]);assert.equal(s.pool_number_hit_count,4);
assert.deepEqual(s.reserve_identity_hits,[]);
assert.deepEqual(s.missed_identities,['羊','虎','豬']);
assert.equal(settle.revision1_superseded_same_day.score.display_identity_hit_count,3);
assert.equal(settle.revision1_superseded_same_day.score.display_number_hit_count,4);
assert.equal(settle.revision1_superseded_same_day.score.pair_identity_hit_count,2);

// ---- 356 audit numbers
assert.equal(audit.era_map_from_data.length,7);
assert.deepEqual(audit.era_map_from_data.map(e=>e.five_code_zodiac),['鼠','牛','虎','兔','龍','蛇','馬']);
const ct=audit.class_table_era_corrected;
assert.ok(Math.abs(ct['4present_streak2p_single'].rate-0.4941)<1e-3);
assert.ok(Math.abs(ct['4absent_gap1'].rate-0.4689)<1e-3);
assert.ok(Math.abs(ct['4present_other'].rate-0.4631)<1e-3);
assert.ok(Math.abs(ct['4absent_gap2-3'].rate-0.4516)<1e-3);
assert.ok(Math.abs(ct['4absent_gap4p'].rate-0.4241)<1e-3);
assert.ok(Math.abs(audit.five_code_pooled.rate-0.5697)<0.002);
assert.ok(ct['4present_streak2p_single'].clustered_t_vs_structural>3);
assert.ok(ct['4absent_gap4p'].clustered_t_vs_structural<-4);
const rk=audit.ranking_at_2026356;
assert.deepEqual(rk.slice(0,6).map(r=>r.zodiac),['馬','虎','羊','狗','猴','豬']);
assert.equal(rk[0].tier,0);assert.deepEqual(rk.slice(1,4).map(r=>r.tier),[1,1,1]);
assert.deepEqual(rk.slice(4,7).map(r=>r.tier),[2,2,2]);
const tr=audit.track_record_published_lists;
assert.equal(tr.n,41);assert.equal(tr.periods[0],2026309);assert.equal(tr.periods[1],2026355);
assert.equal(tr.display_identity_hits_mean,2.707);
assert.equal(tr.uniform_null_mean,2.459);
assert.ok(Math.abs(tr.top_hit_rate-0.61)<1e-3);
assert.ok(tr.paired_diff_vs_null_all.t>1.5 && tr.paired_diff_vs_null_all.t<2.1);
assert.ok(tr.paired_diff_vs_null_last8.diff<0);
assert.equal(tr.blocks.reduce((a,b)=>a+b.n,0),41);
const wf=audit.walk_forward;
assert.ok(Math.abs(wf.rule_mean_ownbase_tiebreak-2.484)<0.01);
assert.ok(Math.abs(wf.uniform_null_mean-2.3638)<0.01);
assert.ok(Math.abs(audit.layout_baselines[0].expected_complete_columns-0.8395)<1e-3);
assert.ok(Math.abs(audit.layout_baselines[0].P_any_column-0.6924)<1e-3);
assert.ok(Math.abs(audit.expected_identities_hit_2026356.display_uniform_7_of_49_by_code_count-2.4408)<1e-3);
assert.equal(audit.expected_identities_hit_2026356.display_uniform_K_over_12_at_K6,2.5);
// correction record untouched
assert.equal(corr.bug.rows_mislabeled,1971);

// ---- pages, indices, links
const report=read('observations/2026356-index.html');
for(const t of ['2026356候选与355复盘','05虎 12羊 21狗 20豬 42牛 01馬 + 06牛','非官方','不保证命中',
  'Top 单点','虎 是 A 位','3/5','4/21','4/25','0.8395','不是官方或监管认证','K=6','牛 出现两次','2/2 全中'])
  assert(report.includes(t),`356 index missing: ${t}`);
for(const t of ['2026356条件候选（当前展示；沿用修订2 规则）','2026355已发布候选结算与失手复盘','2.71','规则未变'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
for(const t of ['2026356条件候选（探索性人工方案','2026355结果与结算'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026356条件候选（当前展示','355结算与失手复盘'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026356条件候选登记','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026355-settlement.md');
for(const t of ['05虎、12羊、21狗、20豬、42牛、01馬 + 06牛','2026356 条件候选','档位','走前向回放','不是官方或监管认证','K=6','虎 ＋ 羊','虎 ＋ 狗 ＋ 猴'])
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
assert.deepEqual(runtime,{latest:2026355,count:260,target:2026356,top:'馬',pair:['虎','羊'],triple:['虎','狗','猴'],
  display:['馬','虎','羊','狗','猴'],reserve:['豬'],pool:['馬','虎','羊','狗','猴','豬']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,s355_settlement:{display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,top_hit:s.top_hit,pool_number_hit_count:s.pool_number_hit_count,
  pair_identity_hit_count:s.pair_identity_hit_count},
  repeated_from_354:settle.actual_repeated_identities_from_354,
  track41:{display_mean:tr.display_identity_hits_mean,null_mean:tr.uniform_null_mean,top_hit_rate:tr.top_hit_rate},
  expected_identities_hit:audit.expected_identities_hit_2026356},null,2));
