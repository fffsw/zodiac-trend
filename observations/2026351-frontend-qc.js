'use strict';
// 2026351 dashboard runtime smoke using Node built-ins and an isolated DOM shim.
// No network, real browser storage, or live page is modified by this test.
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'zodiac_trend.html'),'utf8');
const expectedIds=['h1sub','t-num','t-zod','omBtn','sc','grid','btnClear','btnAdd','btnDel','count','drawIn','drawSp','btnDraw','btnUndoDraw','drawMsg','btnMaxZod','btnT33','btnE22','entOut'];
const actualIds=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]));
for(const id of expectedIds)assert(actualIds.has(id),`missing expected DOM id: ${id}`);
assert.doesNotMatch(html,/id="sourceWarning|来源\/日期提示|system_calendar_reference|later-dated/);
assert.match(html,/class="review-link">351人工候选<\/a>/);
assert.match(html,/class="review-link">350结算<\/a>/);
assert.match(html,/class="review-link">349结算<\/a>/);
const reviewHtml=fs.readFileSync(path.join(root,'observations/2026351-index.html'),'utf8');
const oldReviewHtml=fs.readFileSync(path.join(root,'observations/2026350-index.html'),'utf8');
const oldSettlement=fs.readFileSync(path.join(root,'observations/2026350-settlement.md'),'utf8');
const originalReviewHtml=fs.readFileSync(path.join(root,'observations/2026347-index.html'),'utf8');
const sourceNote=JSON.parse(fs.readFileSync(path.join(root,'observations/2026351-source-note.json'),'utf8'));
const inputAudit=fs.readFileSync(path.join(root,'observations/2026351-user-input-audit.csv'),'utf8');
assert.match(reviewHtml,/2026351候选（本地复核修订 v2）/);
assert.match(reviewHtml,/馬 · 狗 · 龍 · 鷄 · 牛/);
assert.match(reviewHtml,/狗 ＋ 龍/);
assert.match(reviewHtml,/狗 ＋ 鷄 ＋ 牛/);
assert.match(reviewHtml,/共享A=狗/);
assert.match(reviewHtml,/首次公开来源复核（历史记录）/);
assert.match(reviewHtml,/本地12肖复核与候选修订 v2/);
assert.match(reviewHtml,/初版v5分析（含350失败复盘）/);
assert.match(reviewHtml,/当前v2全12肖复核/);
assert.match(reviewHtml,/初版v5十二肖\/PREV审计/);
assert.match(reviewHtml,/初始预注册（未覆盖）/);
assert.match(reviewHtml,/开奖状态未能独立确认/);
assert.match(reviewHtml,/用户明确授权发布/);

assert.match(reviewHtml,/2026-10-13/);
assert.match(reviewHtml,/2026-12-16/);
assert.match(reviewHtml,/二次复核全文/);
const sourceReviewText=fs.readFileSync(path.join(root,'observations/2026351-reforecast.md'),'utf8');
const sourceReviewJson=JSON.parse(fs.readFileSync(path.join(root,'observations/2026351-reforecast-evidence.json'),'utf8'));
const revisionText=fs.readFileSync(path.join(root,'observations/2026351-reforecast-v2.md'),'utf8');
const revisionJson=JSON.parse(fs.readFileSync(path.join(root,'observations/2026351-reforecast-v2.json'),'utf8'));
const revisionCandidate=JSON.parse(fs.readFileSync(path.join(root,'observations/2026351-candidate-v2.json'),'utf8'));
assert.deepEqual(revisionCandidate.selection,revisionJson.candidate);
assert.equal(revisionCandidate.is_original_preregistration,false);
assert.equal(revisionJson.selection_change.changed,true);
assert.equal(revisionJson.candidate.A_zodiac,'狗');
assert.equal(revisionJson.candidate.B_zodiac,'龍');
assert.deepEqual(revisionJson.candidate.triple_zodiacs,['狗','鷄','牛']);
assert.equal(revisionJson.all_12_zodiac_review.length,12);
assert.equal(revisionJson.external_forum_overlap.overlap_count,3);
assert.equal(revisionJson.exact_structural_baseline.same_complete_column_distribution,true);
assert.match(revisionText,/Top马为何保留/);
assert.match(revisionText,/论坛独有兔、蛇、猴/);
assert.match(revisionText,/不宣称本地351待开奖或已结算/);
assert.equal(sourceReviewJson.release_gate.publication_allowed,true);
assert.match(sourceReviewText,/APPROVED_FOR_DEPLOYMENT_WITH_TEMPORAL_CAVEAT/);
assert.match(sourceReviewText,/2026-12-16 21:32:32/);
assert.match(sourceReviewText,/用户已明确授权/);
assert.match(sourceReviewText,/保留原v5\.0候选/);
assert.match(sourceReviewText,/不宣称2026351仍待开奖/);
assert.match(sourceReviewText,/26\/133/);
assert.match(sourceReviewText,/909922\.com/);
assert.match(oldSettlement,/六肖Universe[^\n]*3\/6/);
assert.match(oldSettlement,/未展示替补\|鼠\|鼠\|1\/1/);
assert.match(oldReviewHtml,/350条件候选/);
assert.match(originalReviewHtml,/来源与日期边界/);
const analysisText=fs.readFileSync(path.join(root,'observations/2026351-analysis.md'),'utf8');
assert.match(analysisText,/2026350失败复盘/);
assert.match(analysisText,/共享A“牛”缺席/);
assert.match(analysisText,/号码覆盖与肖栏是不同指标/);
assert.match(analysisText,/替补鼠\|鼠\|鼠\|1\/1/);
assert.equal(sourceNote.period_350_result.issue_visible,true);
assert.equal(sourceNote.period_350_result.displayed_issue,'2026350');
assert.deepEqual(sourceNote.period_350_result.numbers_in_display_order,[15,39,37,7,23,20,17]);
assert.match(inputAudit,/2026350,[^\r\n]*,yes,yes,/);
const inlineScripts=[...html.matchAll(/<script\b(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)];
assert.equal(inlineScripts.length,1,'expected exactly one inline self-contained dashboard script');
const script=inlineScripts[0][1];
assert(script.length>40000,'dashboard application script unexpectedly small');
class FakeClassList{
 constructor(owner){this.owner=owner;this.values=new Set();}
 add(name){this.values.add(name);} remove(name){this.values.delete(name);} contains(name){return this.values.has(name);}
 toggle(name,force){if(force===undefined)force=!this.values.has(name);if(force)this.values.add(name);else this.values.delete(name);return force;}
}
class FakeElement{
 constructor(id=''){this.id=id;this.dataset={};this.classList=new FakeClassList(this);this.textContent='';this.value='';this.scrollTop=0;this.scrollLeft=0;this.scrollHeight=100;this.onclick=null;this.listeners={};this._innerHTML='';this._predIndex=-1;}
 get innerHTML(){return this._innerHTML;} set innerHTML(value){this._innerHTML=String(value);if(this.id==='grid')activeCells.length=0;}
 addEventListener(name,callback){this.listeners[name]=callback;}
 insertAdjacentHTML(where,fragment){assert.equal(where,'afterend');this.grid._innerHTML+=String(fragment);}
 remove(){if(this.grid)this.grid.removeLastPred();}
}
class FakeGrid extends FakeElement{
 constructor(){super('grid');this.grid=this;}
 get predCount(){return [...this._innerHTML.matchAll(/<tr\b[^>]*class="pred"/g)].length;}
 addEventListener(name,callback){this.listeners[name]=callback;}
 removeLastPred(){const re=/<tr\b[^>]*class="pred"[^>]*>[\s\S]*?<\/tr>/g;const matches=[...this._innerHTML.matchAll(re)];assert(matches.length>1,'refusing to remove the last prediction row');const m=matches[matches.length-1];this._innerHTML=this._innerHTML.slice(0,m.index)+this._innerHTML.slice(m.index+m[0].length);activeCells.length=0;}
}
class FakeCell extends FakeElement{
 constructor(col){super('cell');this.dataset.col=String(col);this.grid=grid;}
 set innerHTML(value){this._innerHTML=String(value);} get innerHTML(){return this._innerHTML;}
 set className(value){this.classList.values=new Set(String(value).split(/\s+/).filter(Boolean));} get className(){return [...this.classList.values].join(' ');}
}
const activeCells=[];const elements=new Map();const grid=new FakeGrid();elements.set('grid',grid);
for(const id of expectedIds)if(!elements.has(id))elements.set(id,new FakeElement(id));
const rangeButtons=[50,100,250].map(n=>{const b=new FakeElement(`range-${n}`);b.dataset.n=String(n);return b;});
const localValues=new Map();
const localStorage={getItem(k){return localValues.has(k)?localValues.get(k):null;},setItem(k,v){localValues.set(k,String(v));},removeItem(k){localValues.delete(k);}};
const document={getElementById(id){if(!elements.has(id))elements.set(id,new FakeElement(id));return elements.get(id);},querySelectorAll(selector){if(selector==='[data-n]')return rangeButtons;if(selector==='tr.pred')return Array.from({length:grid.predCount},(_,i)=>{const r=new FakeElement(`pred-${i}`);r.grid=grid;r._predIndex=i;return r;});if(selector==='td.pcell.on')return activeCells.filter(x=>x.classList.contains('on'));throw new Error(`DOM shim does not support selector ${selector}`);}};
const media=()=>({matches:false,media:'(max-width:760px)',addListener(){},removeListener(){}});
const window={localStorage,matchMedia:media,setInterval(){return 1;},clearInterval(){},innerWidth:1024};
const context=vm.createContext({document,window,localStorage,matchMedia:media,console,Date,Math,JSON,Set,Map,Array,Object,String,Number,RegExp,Error,parseInt,parseFloat,isNaN});
vm.runInContext(script,context,{filename:'zodiac_trend.html:inline-script',timeout:15000});
const latest=vm.runInContext('ALL[ALL.length-1][0]',context);
const dataRows=vm.runInContext('DATA.rows.length',context);
assert.equal(dataRows,255,'inline dashboard DATA must retain the intended 255-period slice');
assert.equal(latest,2026350,'dashboard must end at actual latest period 2026350');
const tailRows=JSON.parse(vm.runInContext('JSON.stringify(DATA.rows.slice(-2))',context));
assert.deepEqual(tailRows[0],[2026349,'12/15',[47,49,33,18,21,31],[8,6,10,1,10,0],48,7]);
assert.deepEqual(tailRows[1],[2026350,'12/16',[15,39,37,7,23,20],[4,4,6,0,8,11],17,2]);
assert.match(grid.innerHTML,/2026350/,'first render omits latest period');
assert.equal(elements.get('count').textContent,'第 2026351 期','next-period banner should be 351');
assert.equal(grid.predCount,2,'dashboard starts with two prediction rows');
assert.match(grid.innerHTML,/人工|<tfoot>/);
const candidateMarkup=elements.get('entOut').innerHTML;
for(const z of ['馬','龍','狗','鷄','牛'])assert(candidateMarkup.includes(`>${z}</span>`),`351 display is missing ${z}`);
assert(!candidateMarkup.includes('>鼠</span>'),'undisplayed reserve 鼠 must not appear in display chips');
const runtimePlan=JSON.parse(vm.runInContext(`JSON.stringify((()=>{const p=entPicks_v50(),d=_manualDecisionV50(),q=_manualPoolsV50(d);return {top:ZN[p.top],pair:p.t2.map(x=>ZN[x]),triple:p.t3.map(x=>ZN[x]),display:p.cands.map(x=>ZN[x]),reserve:q.reserves.map(x=>ZN[x])};})())`,context));
assert.deepEqual(runtimePlan,{top:'馬',pair:['狗','龍'],triple:['狗','鷄','牛'],display:['馬','狗','龍','鷄','牛'],reserve:['鼠']},'runtime mapping must match 351 local reforecast v2');
// Exercise both table views and all three range controls.
elements.get('t-zod').onclick();assert.match(grid.innerHTML,/平码生肖走势 · 12肖全/);assert.match(grid.innerHTML,/2026349/);
elements.get('t-num').onclick();assert.match(grid.innerHTML,/平码开奖号码/);
for(const [n,first] of [[50,2026301],[100,2026251],[250,2026101]]){const b=rangeButtons.find(x=>x.dataset.n===String(n));b.onclick();assert.match(grid.innerHTML,new RegExp(`<td class="per"[^>]*>${first}<span>`),`${n}-period range did not begin with ${first}`);assert.match(grid.innerHTML,/2026349/);}
// Omission toggle and prediction-row controls.
const om=elements.get('omBtn');om.onclick.call(om);assert.match(om.textContent,/遗漏值:关/);om.onclick.call(om);assert.match(om.textContent,/遗漏值:开/);
elements.get('btnAdd').onclick();assert.equal(grid.predCount,3);elements.get('btnDel').onclick();assert.equal(grid.predCount,2);
const cell=new FakeCell(1);activeCells.push(cell);const click=grid.listeners.click;click({target:{closest(selector){assert.equal(selector,'td.pcell');return cell;}}});
assert(cell.classList.contains('on'));assert.match(cell.innerHTML,/01/);elements.get('btnClear').onclick();assert(!cell.classList.contains('on')&&!cell.innerHTML);
// Isolated draw entry: invalid rejected, valid temporary append, then undo.
const drawIn=elements.get('drawIn'),drawSp=elements.get('drawSp'),drawMsg=elements.get('drawMsg');
drawIn.value='1 2 3 4 5';drawSp.value='7';elements.get('btnDraw').onclick();assert.match(drawMsg.textContent,/恰好6个/);
drawIn.value='01 02 03 04 05 06';drawSp.value='07';elements.get('btnDraw').onclick();assert.match(drawMsg.textContent,/已录入 2026351/);assert.equal(vm.runInContext('ALL[ALL.length-1][0]',context),2026351);assert.equal(elements.get('count').textContent,'第 2026352 期');
elements.get('btnUndoDraw').onclick();assert.match(drawMsg.textContent,/已撤销 2026351/);assert.equal(vm.runInContext('ALL[ALL.length-1][0]',context),2026350);assert.equal(elements.get('count').textContent,'第 2026351 期');assert.equal(localValues.size,0);
assert.doesNotMatch(html,/sourceWarning|来源\/日期提示|system_calendar_reference|later-dated/);
assert.match(html,/2026350键：351本地重审修订v2；Top馬，A=狗，B=龍，C=鷄，D=牛，鼠替补/);
const report={status:'FRONTEND_RUNTIME_SMOKE_PASS',mode:'Node vm with isolated DOM/localStorage shims',periods:255,latest_period:latest,next_period:latest+1,views:['number','zodiac'],ranges:[50,100,250],candidate_ui:runtimePlan,reforecast_review:'all-12 local re-review, Dog shared-anchor revision, 3/6 forum overlap, and status caveats passed',publication_gate:'user authorized release with explicit date/source caveat; local draw status remains unverified',prediction_rows:'add/delete/mark/clear passed',draw_entry:'invalid rejected; temporary append and undo passed; no persistent storage',source_date_banner_removed_from_chart:true,external_network:'not used'};
console.log(JSON.stringify(report,null,2));
