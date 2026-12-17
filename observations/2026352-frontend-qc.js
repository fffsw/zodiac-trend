'use strict';
// Release QA for the published 2026352 candidate and 2026351 screenshot row.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),obs=path.join(root,'observations');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8'),json=(p)=>JSON.parse(read(p));
const html=read('zodiac_trend.html'),cand=json('observations/2026352-candidate.json'),audit=json('observations/2026352-analysis-audit.json');
const settlement=json('observations/2026351-settlement.json'),v5=json('observations/2026351-candidate.json'),v2=json('observations/2026351-candidate-v2.json');
const dm=html.match(/const DATA=(\{.*?\}), ZN=DATA\.order, ALL=DATA\.rows;/s);assert(dm,'chart DATA declaration missing');
const data=JSON.parse(dm[1]);assert.equal(data.rows.length,256);assert.deepEqual(data.rows.at(-1),[2026351,'--/--',[13,5,7,22,6,18],[6,2,0,9,1,1],42,1]);
assert.match(html,/新澳门 2026096–2026351 · 256期数据/);assert.match(html,/observations\/2026352-index\.html/);assert.match(html,/observations\/2026351-settlement\.md/);
assert.match(html,/r\[0\]===2026351/);assert.match(html,/手工未核验/);assert.match(html,/352条件候选（依据351）/);
const mapm=html.match(/const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS/s);assert(mapm,'manual candidate map missing');
const decisions=JSON.parse(mapm[1]);assert.deepEqual(decisions['2026351'],{U:[10,1,0,9,4,6],top:10,A:1,B:0,C:4,D:6,top_overlap_mode:'coverage'});
assert.equal(cand.target_period,2026352);assert.equal(audit.input.derived_csv_rows,1082);assert.deepEqual(audit.input.integrity,{invalid_rows:[],duplicate_number_rows:[],distinct_mismatch_rows:[]});
assert.deepEqual(cand.selection.display_zodiacs,['狗','牛','鼠','龍','馬']);assert.deepEqual(cand.selection.display_previous_identity_overlap,['牛','馬','鼠']);assert.equal(cand.selection.display_previous_identity_count,3);
assert.deepEqual(v5.selection.triple_zodiacs,['龍','鷄','牛']);assert.deepEqual(v2.selection.triple_zodiacs,['狗','鷄','牛']);assert.equal(settlement.candidate_version_scored,'observations/2026351-candidate-v2.json');
assert.equal(audit.latest_12_zodiac_primary_ranking.length,12);
const report=read('observations/2026352-index.html');
for(const s of ['2026352候选与351开奖复盘','展示五肖中牛、鼠、馬正好3个','人工探索候选','不保证命中','尚未独立核验352是否已开奖','v5三肖是龍＋鷄＋牛'])assert(report.includes(s),`report missing ${s}`);
for(const p of ['README.md','observations/index.html'])assert(read(p).includes('2026352'),`${p} missing 352 entry`);
for(const m of report.matchAll(/href="([^"]+)"/g)){
 const href=m[1];if(/^(https?:|#|mailto:)/.test(href))continue;
 assert(fs.existsSync(path.resolve(obs,href)),`broken local report link ${href}`);
}
// Execute app definitions without DOM startup, then independently score runtime roles.
const scripts=[...html.matchAll(/<script\b(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)];assert.equal(scripts.length,1);
const boot='bindPred(); bindCtrl(); render(); scrollEnd(); tick(); bindEnt(); renderEnt(); bindDraw(); updRanges();';
const cut=scripts[0][1].lastIndexOf(boot);assert(cut>0,'dashboard startup sentinel missing');
const ctx=vm.createContext({console,document:{},window:{},localStorage:{getItem(){return null;},setItem(){},removeItem(){}}});
vm.runInContext(scripts[0][1].slice(0,cut),ctx,{filename:'zodiac_trend.html:definitions',timeout:15000});
const runtime=JSON.parse(vm.runInContext(`JSON.stringify((()=>{const p=entPicks_v50(),d=_manualDecisionV50(),q=_manualPoolsV50(d);return {latest:ALL.at(-1)[0],count:ALL.length,target:ALL.at(-1)[0]+1,top:ZN[p.top],pair:p.t2.map(i=>ZN[i]),triple:p.t3.map(i=>ZN[i]),display:p.cands.map(i=>ZN[i]),reserve:q.reserves.map(i=>ZN[i]),pool:d.U.map(i=>ZN[i])};})())`,ctx));
assert.deepEqual(runtime,{latest:2026351,count:256,target:2026352,top:'狗',pair:['牛','鼠'],triple:['牛','龍','馬'],display:['狗','牛','鼠','龍','馬'],reserve:['鷄'],pool:['狗','牛','鼠','鷄','龍','馬']});
console.log(JSON.stringify({status:'PASS_RELEASE_QA',draw_rows:runtime.count,latest:runtime.latest,target:runtime.target,candidate:runtime,display_previous_overlap:cand.selection.display_previous_identity_overlap,version_boundary:{v5:v5.selection.triple_zodiacs,v2:v2.selection.triple_zodiacs}},null,2));
