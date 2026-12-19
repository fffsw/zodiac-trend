'use strict';
// Release QA for the 2026354 candidate, the 2026353 settlement (v2 scored, v1 kept separate)
// and the 2026353 result row appended to the chart. Fails loudly on any mismatch.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026354-candidate.json'),audit=json('observations/2026354-analysis-audit.json');
const freeze=json('observations/2026354-freeze-record.json'),source=json('observations/2026354-source-353.json');
const cross=json('observations/2026354-source-crosscheck.json'),settle=json('observations/2026353-settlement-v2.json');
const v2cand=json('observations/2026353-candidate-v2.json'),v1cand=json('observations/2026353-candidate.json');
const priorAudit=json('observations/2026353-analysis-audit.json'),priorSettle=json('observations/2026352-settlement.json');

// ---- chart data: 258 rows, latest 2026353 (user text message)
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,258);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-3),[2026351,'--/--',[13,5,7,22,6,18],[6,2,0,9,1,1],42,1]);
assert.deepEqual(data.rows.at(-2),[2026352,'12/18',[31,2,23,12,44,17],[0,5,8,7,11,2],16,3]);
assert.deepEqual(data.rows.at(-1),[2026353,'12/19',[34,46,43,16,42,31],[9,9,0,3,1,0],21,10]);
for(const n of [...data.rows.at(-1)[2],data.rows.at(-1)[4]]) assert.equal(typeof data.n2z[String(n)],'number');
assert.match(html,/新澳门 2026096–2026353 · 258期数据/);
assert.match(html,/354条件候选（依据353）/);
assert.ok(!html.includes('353条件候选 v2（依据352）'),'stale 353 label still present');
assert.ok(!html.includes('review-link'),'header review-link row should stay removed');
assert.ok(!/href="observations\//.test(html),'chart page must not link to observations pages');
assert.match(html,/手工未核验/);
assert.match(html,/r\[0\]===2026353/);
assert.match(html,/r\[0\]===\d+&&r\[0\]<=\d+|userProvidedManual/);

// ---- manual decision map: 2026353 key drives the 2026354 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026352'],{U:[6,0,2,5,9,1],top:6,A:0,B:2,C:5,D:9,top_overlap_mode:'coverage'});
assert.deepEqual(decisions['2026353'],{U:[6,9,0,7,3,5],top:6,A:9,B:0,C:7,D:3,top_overlap_mode:'coverage'});
assert.equal(Object.keys(decisions).length,Object.keys(decisions).filter(k=>k!=='2026354').length);

// ---- 354 candidate records
assert.equal(cand.target_period,2026354);assert.equal(cand.analysis_cutoff_period,2026353);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1083);assert.equal(cand.input_commitment.derived_rows,1084);
assert.equal(cand.input_commitment.long_history_rows,2404);
assert.deepEqual(cand.selection.universe_zodiacs,['馬','鷄','鼠','羊','兔','蛇']);
assert.deepEqual(cand.selection.display_zodiacs,['馬','鷄','鼠','羊','兔']);
assert.deepEqual(cand.selection.reserve_zodiacs,['蛇']);
assert.equal(cand.selection.top_zodiac,'馬');
assert.deepEqual([cand.selection.A_zodiac,cand.selection.B_zodiac,cand.selection.C_zodiac,cand.selection.D_zodiac],['鷄','鼠','羊','兔']);
assert.deepEqual(cand.selection.pair_zodiacs,['鷄','鼠']);
assert.deepEqual(cand.selection.triple_zodiacs,['鷄','羊','兔']);
assert.deepEqual(cand.selection.display_previous_identity_overlap,['兔','鷄','鼠']);
assert.equal(cand.selection.display_previous_identity_count,3);
assert.equal(cand.selection.display_code_count,21);assert.equal(cand.selection.universe_code_count,25);
assert.deepEqual(cand.selection.display_codes_sorted,[1,4,7,10,12,13,16,19,22,24,25,28,31,34,36,37,40,43,46,48,49]);
assert.deepEqual(cand.selection.universe_codes_sorted,[1,2,4,7,10,12,13,14,16,19,22,24,25,26,28,31,34,36,37,38,40,43,46,48,49]);
assert.equal(freeze.is_original_preregistration,false);assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);
assert.equal(audit.input.base_csv_rows,1083);assert.equal(audit.input.derived_csv_rows,1084);
assert.deepEqual(audit.input.integrity,{invalid_rows:[],duplicate_number_rows:[],distinct_mismatch_rows:[]});
assert.equal(audit.statistics.dataset_long.rows,2404);
assert.ok(Math.abs(audit.exact_uniform_structural_baseline.for_2026354_layout.expected_complete_columns-0.8395)<1e-3);

// ---- 353 source + cross-check
assert.deepEqual(source.numbers_ordered,[34,46,43,16,42,31,21]);
assert.deepEqual(source.zodiacs_ordered,['鷄','鷄','鼠','兔','牛','鼠','狗']);
assert.deepEqual(source.distinct_zodiacs,['兔','牛','狗','鷄','鼠']);
assert.equal(source.distinct_zodiac_count,5);
assert.equal(cross.endpoints.length,1);assert.equal(cross.endpoints[0].matches_user_message,true);
assert.equal(cross.endpoints[0].observed_issue,2026353);

// ---- 353 settlement: v2 scored, v1 kept separate, nothing rewritten
const s=settle.v2_settlement,w=settle.v1_settlement_kept_separate;
assert.deepEqual(settle.numbers_ordered,[34,46,43,16,42,31,21]);
assert.deepEqual(settle.actual_repeated_identities_from_352,['兔','鼠']);
assert.equal(settle.actual_repeated_identity_count_from_352,2);
assert.equal(s.top_hit,false);assert.equal(s.top_ball_hits,0);
assert.deepEqual(s.pair_identity_hits,['鼠']);assert.equal(s.pair_identity_hit_count,1);assert.equal(s.pair_ball_hits,2);
assert.deepEqual(s.triple_identity_hits,['鼠','鷄']);assert.equal(s.triple_ball_hits,4);
assert.deepEqual(s.display_identity_hits,['鼠','鷄']);assert.equal(s.display_identity_hit_count,2);
assert.deepEqual(s.display_number_hits,[31,34,43,46]);assert.equal(s.display_number_hit_count,4);
assert.deepEqual(s.pool_identity_hits,['鼠','鷄','牛']);assert.equal(s.pool_number_hit_count,5);
assert.deepEqual(s.reserve_identity_hits,['牛']);
assert.equal(w.top_hit,true);assert.deepEqual(w.pair_identity_hits,['牛','鼠']);
assert.deepEqual(w.display_number_hits,[21,31,42,43]);assert.equal(w.pool_number_hit_count,6);
assert.equal(settle.candidate_version_scored,'observations/2026353-candidate-v2.json');

// ---- earlier releases untouched
assert.equal(v2cand.selection.top_zodiac,'馬');assert.equal(v1cand.selection.top_zodiac,'狗');
assert.equal(v1cand.is_original_preregistration,false);
assert.equal(priorAudit.input.derived_csv_rows,1083);
assert.equal(priorSettle.target_period,2026352);assert.equal(priorSettle.v352_settlement.display_identity_hit_count,1);

// ---- pages, indices, links
const report=read('observations/2026354-index.html');
for(const t of ['2026354候选与353开奖复盘','34鷄、46鷄、43鼠','非官方','不保证命中','Top 单点风险','3 旧 2 新是名单结构约定',
  'v1 留档','降低了命中','2.44','2.89','不是官方或监管认证','0.8395'])
  assert(report.includes(t),`354 index missing: ${t}`);
for(const t of ['2026354条件候选（当前展示）','2026353已发布候选结算','Top馬0/1','降低了命中'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
for(const t of ['2026354条件候选','2026353结果复盘'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026354条件候选','353结算'])
  assert(read('observations/README.md').includes(t),`observations/README.md missing ${t}`);
for(const t of ['2026354条件候选登记','非预注册'])
  assert(read('pre-registration/README.md').includes(t),`pre-registration/README.md missing ${t}`);
const md=read('observations/2026353-settlement-v2.md');
for(const t of ['34鷄、46鷄、43鼠','v1（赛前已被取代，仅留档）','不可与 v2 混算','降低了命中','不构成官方或监管认证']) assert(md.includes(t),`353 settlement md missing ${t}`);
const md2=read('observations/2026354-analysis.md');
for(const t of ['354 名单','最大的单点风险','3 旧 2 新是名单结构约定','没有样本外地位']) assert(md2.includes(t),`354 analysis md missing ${t}`);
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
assert.deepEqual(runtime,{latest:2026353,count:258,target:2026354,top:'馬',pair:['鷄','鼠'],triple:['鷄','羊','兔'],
  display:['馬','鷄','鼠','羊','兔'],reserve:['蛇'],pool:['馬','鷄','鼠','羊','兔','蛇']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,v353_settlement:{v2_display_identity_hit_count:s.display_identity_hit_count,
  v2_display_number_hit_count:s.display_number_hit_count,v2_top_hit:s.top_hit,v1_display_number_hit_count:w.display_number_hit_count},
  repeated_from_352:settle.actual_repeated_identities_from_352,
  expected_identities_hit:audit.expected_identities_hit_2026354},null,2));
