'use strict';
// Release QA for the published 2026353 candidate, 2026352 screenshot row and 2026352 settlement.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html');
const cand=json('observations/2026353-candidate.json'),audit=json('observations/2026353-analysis-audit.json');
const freeze=json('observations/2026353-freeze-record.json'),source=json('observations/2026353-source-352.json');
const cross=json('observations/2026353-source-crosscheck.json');
const settle=json('observations/2026352-settlement.json'),prior=json('observations/2026352-candidate.json');
const priorChron=JSON.parse(read('observations/2026352-freeze-record.json')),priorAudit=json('observations/2026352-analysis-audit.json');

// ---- chart data: 257 rows, latest 2026352 with the screenshot result
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);
assert.equal(data.rows.length,257);
assert.equal(data.rows[0][0],2026096);
assert.deepEqual(data.rows.at(-2),[2026351,'--/--',[13,5,7,22,6,18],[6,2,0,9,1,1],42,1]);
assert.deepEqual(data.rows.at(-1),[2026352,'12/18',[31,2,23,12,44,17],[0,5,8,7,11,2],16,3]);
// the 352 row's zodiac indices must match the 2026 number->zodiac map shipped in the page
for(const n of [...data.rows.at(-1)[2],data.rows.at(-1)[4]]){ assert.equal(typeof data.n2z[String(n)],'number'); }
assert.match(html,/新澳门 2026096–2026352 · 257期数据/);
// header review/forecast link row removed on user request (2026-12-19): page stays clean
assert.ok(!html.includes('review-link'),'header review-link row should be removed');
assert.ok(!html.includes('href="observations/'),'chart page must not link to observations review pages');
assert.match(html,/r\[0\]===2026351/);
assert.match(html,/手工未核验/);
assert.match(html,/353条件候选 v2（依据352）/);
assert.ok(!html.includes('352条件候选（依据351）'),'stale 352 candidate label still present in chart');

// ---- manual decision map: 2026352 key drives the 353 target
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);
assert.deepEqual(decisions['2026351'],{U:[10,1,0,9,4,6],top:10,A:1,B:0,C:4,D:6,top_overlap_mode:'coverage'});
// 2026352 key now carries the 2026-12-19 v2 revision (v1 map kept in 2026353-candidate.json)
assert.deepEqual(decisions['2026352'],{U:[6,0,2,5,9,1],top:6,A:0,B:2,C:5,D:9,top_overlap_mode:'coverage'});
const v1cand=json('observations/2026353-candidate.json'),v2cand=json('observations/2026353-candidate-v2.json');
const v2audit=json('observations/2026353-reforecast-v2.json'),v2freeze=json('observations/2026353-freeze-record-v2.json');
assert.equal(v1cand.selection.top_zodiac,'狗');assert.deepEqual(v1cand.selection.display_zodiacs,['狗','牛','鼠','羊','猴']);
assert.equal(v2cand.selection.top_zodiac,'馬');assert.deepEqual(v2cand.selection.display_zodiacs,['馬','鼠','虎','蛇','鷄']);
assert.deepEqual(v2cand.selection.pair_zodiacs,['鼠','虎']);assert.deepEqual(v2cand.selection.triple_zodiacs,['鼠','蛇','鷄']);
assert.deepEqual(v2cand.selection.reserve_zodiacs,['牛']);assert.deepEqual(v2cand.selection.universe_zodiacs,['馬','鼠','虎','蛇','鷄','牛']);
assert.equal(v2cand.selection.display_code_count,21);assert.equal(v2cand.selection.universe_code_count,25);
assert.deepEqual(v2cand.selection.display_codes_sorted,[1,2,5,7,10,13,14,17,19,22,25,26,29,31,34,37,38,41,43,46,49]);
assert.deepEqual(v2cand.selection.universe_codes_sorted,[1,2,5,6,7,10,13,14,17,18,19,22,25,26,29,30,31,34,37,38,41,42,43,46,49]);
assert.equal(v2cand.is_original_preregistration,false);
assert.equal(v2audit.input_sha256,v2cand.input_commitment.derived_sha256);
assert.equal(v2audit.candidate.top_zodiac,'馬');assert.equal(v2audit.statistics.dataset.rows,1083);
assert.equal(v2audit.statistics.after_previous_K7.n,137);
assert.equal(v2freeze.is_original_preregistration,false);assert.equal(v2freeze.candidate_path,'observations/2026353-candidate-v2.json');
assert.equal(v1cand.input_commitment.derived_sha256,v2cand.input_commitment.derived_sha256);

// ---- new artifacts consistency
assert.equal(cand.target_period,2026353);assert.equal(cand.analysis_cutoff_period,2026352);
assert.equal(cand.is_original_preregistration,false);
assert.equal(cand.input_commitment.base_rows,1082);assert.equal(cand.input_commitment.derived_rows,1083);
assert.equal(audit.input.base_csv_rows,1082);assert.equal(audit.input.derived_csv_rows,1083);
assert.deepEqual(audit.input.integrity,{invalid_rows:[],duplicate_number_rows:[],distinct_mismatch_rows:[]});
assert.deepEqual(source.numbers_ordered,[31,2,23,12,44,17,16]);
assert.deepEqual(source.zodiacs_ordered,['鼠','蛇','猴','羊','豬','虎','兔']);
assert.equal(source.screenshot_sha256,cand.input_commitment.source_screenshot_sha256);
assert.equal(cross.endpoints.length,2);assert.ok(cross.endpoints.every(e=>e.matches_screenshot===true));
assert.equal(freeze.is_original_preregistration,false);
assert.equal(freeze.input_sha256,cand.input_commitment.derived_sha256);

// ---- candidate structure
assert.deepEqual(cand.selection.universe_zodiacs,['狗','牛','鼠','鷄','羊','猴']);
assert.deepEqual(cand.selection.display_zodiacs,['狗','牛','鼠','羊','猴']);
assert.deepEqual(cand.selection.reserve_zodiacs,['鷄']);
assert.equal(cand.selection.top_zodiac,'狗');
assert.deepEqual(cand.selection.pair_zodiacs,['牛','鼠']);
assert.deepEqual(cand.selection.triple_zodiacs,['牛','羊','猴']);
assert.deepEqual(cand.selection.display_previous_identity_overlap,['猴','羊','鼠']);
assert.equal(cand.selection.display_previous_identity_count,3);
assert.equal(cand.selection.display_code_count,20);assert.equal(cand.selection.universe_code_count,24);
assert.deepEqual(cand.selection.display_codes_sorted,[6,7,9,11,12,18,19,21,23,24,30,31,33,35,36,42,43,45,47,48]);
assert.deepEqual(cand.selection.universe_codes_sorted,[6,7,9,10,11,12,18,19,21,22,23,24,30,31,33,34,35,36,42,43,45,46,47,48]);
assert.equal(audit.latest_12_zodiac_primary_ranking.length,12);
assert.deepEqual(audit.latest_12_zodiac_primary_ranking.map(r=>r.zodiac),
  ['狗','牛','鼠','鷄','羊','龍','猴','馬','虎','豬','蛇','兔']);

// ---- 352 settlement
const s=settle.v352_settlement;
assert.equal(s.top_hit,false);assert.equal(s.top_ball_hits,0);
assert.deepEqual(s.pair_identity_hits,['鼠']);assert.equal(s.pair_identity_hit_count,1);
assert.equal(s.triple_identity_hit_count,0);
assert.deepEqual(s.display_identity_hits,['鼠']);assert.equal(s.display_identity_hit_count,1);
assert.deepEqual(s.display_number_hits,[31]);assert.equal(s.display_number_hit_count,1);
assert.equal(s.pool_identity_hit_count,1);assert.equal(s.pool_number_hit_count,1);
assert.equal(s.reserve_identity_hit,false);
assert.deepEqual(s.actual_repeated_identities_from351,['虎','鼠']);
assert.equal(s.actual_repeated_identity_count_from351,2);
assert.equal(settle.candidate_version_scored,'observations/2026352-candidate.json');

// ---- historical files must be untouched by this release
assert.equal(prior.target_period,2026352);
assert.equal(priorChron.is_original_preregistration,false);
assert.equal(priorAudit.input.derived_csv_rows,1082);
assert.equal(priorAudit.retrospective_2026351.v2.top_hit,true);
assert.equal(priorAudit.input.derived_csv_sha256,cand.input_commitment.base_sha256);

// ---- report page and index links
const reportV1=read('observations/2026353-index.html');
for(const t of ['2026353候选与352开奖复盘','展示五肖中鼠、羊、猴正好3个','人工探索候选','不保证命中',
  '结构代价','2026-12-18 21:32:32','不是官方或监管认证','只重复2个身份','展示20码','六肖池24码'])
  assert(reportV1.includes(t),`353 v1 report missing: ${t}`);
const report=read('observations/2026353-reforecast-v2-index.html');
for(const t of ['2026353候选修订 v2','五码肖','3 个 352 身份（鼠、虎、蛇）','不保证命中','非官方认证',
  '2.44','2.89','样本内回放','没有样本外地位','展示21码','六肖池25码','牛</strong>'])
  assert(report.includes(t),`353 v2 report missing: ${t}`);
for(const t of ['2026353候选修订 v2（当前展示）','v2说明页','v1候选（保留）'])assert(read('README.md').includes(t),`README.md missing ${t}`);
for(const t of ['2026353-reforecast-v2-index.html','2026353-reforecast-v2.sha256'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const t of ['2026353','2026353-index.html','352结算'])
  assert(read('README.md').includes(t),`README.md missing ${t}`);
for(const t of ['2026353-index.html','2026352-settlement.md'])
  assert(read('observations/index.html').includes(t),`observations/index.html missing ${t}`);
for(const p of ['observations/2026352-settlement.md','observations/2026353-analysis.md']){
  const txt=read(p);
  assert(txt.includes('31鼠')&&txt.includes('16兔'),`${p} missing 352 result`);
}
const md=read('observations/2026352-settlement.md');
for(const t of ['不覆盖','只重','2 个身份','共享位','均匀'])assert(md.includes(t),`352 settlement md missing ${t}`);
for(const m of report.matchAll(/href="([^"]+)"/g)){
  const href=m[1];if(/^(https?:|#|mailto:)/.test(href))continue;
  assert(fs.existsSync(path.resolve(obs,href)),`broken local report link ${href}`);
}

// ---- execute app definitions without DOM startup, then independently score runtime roles
const scripts=[...html.matchAll(/<script\b(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)];assert.equal(scripts.length,1);
const boot='bindPred(); bindCtrl(); render(); scrollEnd(); tick(); bindEnt(); renderEnt(); bindDraw(); updRanges();';
const cut=scripts[0][1].lastIndexOf(boot);assert(cut>0,'dashboard startup sentinel missing');
const ctx=vm.createContext({console,document:{},window:{},localStorage:{getItem(){return null;},setItem(){},removeItem(){}}});
vm.runInContext(scripts[0][1].slice(0,cut),ctx,{filename:'zodiac_trend.html:definitions',timeout:15000});
const runtime=JSON.parse(vm.runInContext(`JSON.stringify((()=>{const p=entPicks_v50(),d=_manualDecisionV50(),q=_manualPoolsV50(d);
  return {latest:ALL.at(-1)[0],count:ALL.length,target:ALL.at(-1)[0]+1,top:ZN[p.top],pair:p.t2.map(i=>ZN[i]),
    triple:p.t3.map(i=>ZN[i]),display:p.cands.map(i=>ZN[i]),reserve:q.reserves.map(i=>ZN[i]),pool:d.U.map(i=>ZN[i])};})())`,ctx));
assert.deepEqual(runtime,{latest:2026352,count:257,target:2026353,top:'馬',pair:['鼠','虎'],triple:['鼠','蛇','鷄'],
  display:['馬','鼠','虎','蛇','鷄'],reserve:['牛'],pool:['馬','鼠','虎','蛇','鷄','牛']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,
  candidate:runtime,v352_settlement:{top:s.top_hit,display_identity_hit_count:s.display_identity_hit_count,
  display_number_hit_count:s.display_number_hit_count,triple_identity_hit_count:s.triple_identity_hit_count},
  repeated_from_351:s.actual_repeated_identities_from351,display_previous_overlap:v2cand.selection.display_previous_identity_overlap,
  v2_expected_identities_hit:v2audit.expected_identities_hit},null,2));
