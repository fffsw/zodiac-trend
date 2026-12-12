'use strict';
// 2026347 dashboard runtime smoke using only Node built-ins and an isolated DOM shim.
// No network, browser local storage, or real page is changed by this test.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'zodiac_trend.html'), 'utf8');
const expectedIds = ['h1sub','t-num','t-zod','omBtn','sc','grid','btnClear','btnAdd','btnDel','count','drawIn','drawSp','btnDraw','btnUndoDraw','drawMsg','btnMaxZod','btnT33','btnE22','entOut'];
const actualIds = new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]));
for (const id of expectedIds) assert(actualIds.has(id), `missing expected DOM id: ${id}`);
assert.doesNotMatch(html,/来源\/日期提示/);
assert.doesNotMatch(html,/2026-12-12项目时点更正/);
assert.doesNotMatch(html,/id="sourceWarning(?:346|347)"/);
assert.match(html,/class="review-link">347修订<\/a>/);
const reviewHtml=fs.readFileSync(path.join(root,'observations/2026347-amendment-01-index.html'),'utf8');
const originalReviewHtml=fs.readFileSync(path.join(root,'observations/2026347-index.html'),'utf8');
assert.match(reviewHtml,/修订01/);
assert.match(originalReviewHtml,/来源与日期边界/);
assert.match(reviewHtml,/不等于官方\/监管认证/);
const inlineScripts = [...html.matchAll(/<script\b(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)];
assert.equal(inlineScripts.length, 1, 'expected exactly one inline self-contained dashboard script');
const script = inlineScripts[0][1];
assert(script.length > 40000, 'dashboard application script unexpectedly small');

class FakeClassList {
  constructor(owner) { this.owner = owner; this.values = new Set(); }
  add(name) { this.values.add(name); }
  remove(name) { this.values.delete(name); }
  contains(name) { return this.values.has(name); }
  toggle(name, force) {
    if (force === undefined) force = !this.values.has(name);
    if (force) this.values.add(name); else this.values.delete(name);
    return force;
  }
}
class FakeElement {
  constructor(id='') {
    this.id=id; this.dataset={}; this.classList=new FakeClassList(this);
    this.textContent=''; this.value=''; this.scrollTop=0; this.scrollLeft=0; this.scrollHeight=100;
    this.onclick=null; this.listeners={}; this._innerHTML=''; this._predIndex=-1;
  }
  get innerHTML() { return this._innerHTML; }
  set innerHTML(value) {
    this._innerHTML=String(value);
    if (this.id==='grid') activeCells.length=0;
  }
  addEventListener(name, callback) { this.listeners[name]=callback; }
  insertAdjacentHTML(where, fragment) {
    assert.equal(where,'afterend');
    this.grid._innerHTML += String(fragment);
  }
  remove() { if (this.grid) this.grid.removeLastPred(); }
}
class FakeGrid extends FakeElement {
  constructor() { super('grid'); this.grid=this; }
  get predCount() { return [...this._innerHTML.matchAll(/<tr\b[^>]*class="pred"/g)].length; }
  addEventListener(name, callback) { this.listeners[name]=callback; }
  removeLastPred() {
    const re=/<tr\b[^>]*class="pred"[^>]*>[\s\S]*?<\/tr>/g;
    const matches=[...this._innerHTML.matchAll(re)];
    assert(matches.length>1,'refusing to remove the last prediction row');
    const m=matches[matches.length-1];
    this._innerHTML=this._innerHTML.slice(0,m.index)+this._innerHTML.slice(m.index+m[0].length);
    activeCells.length=0;
  }
}
class FakeCell extends FakeElement {
  constructor(col) { super('cell'); this.dataset.col=String(col); this.grid=grid; }
  set innerHTML(value) { this._innerHTML=String(value); }
  get innerHTML() { return this._innerHTML; }
  set className(value) { this.classList.values=new Set(String(value).split(/\s+/).filter(Boolean)); }
  get className() { return [...this.classList.values].join(' '); }
}

const activeCells=[];
const elements=new Map();
const grid=new FakeGrid(); elements.set('grid',grid);
for (const id of expectedIds) if (!elements.has(id)) elements.set(id,new FakeElement(id));
const rangeButtons=[50,100,250].map(n=>{const b=new FakeElement('range-'+n);b.dataset.n=String(n);return b;});
const localValues=new Map();
const localStorage={
  getItem(k){return localValues.has(k)?localValues.get(k):null;},
  setItem(k,v){localValues.set(k,String(v));},
  removeItem(k){localValues.delete(k);}
};
const document={
  getElementById(id){if(!elements.has(id))elements.set(id,new FakeElement(id));return elements.get(id);},
  querySelectorAll(selector){
    if(selector==='[data-n]')return rangeButtons;
    if(selector==='tr.pred')return Array.from({length:grid.predCount},(_,i)=>{const r=new FakeElement('pred-'+i);r.grid=grid;r._predIndex=i;return r;});
    if(selector==='td.pcell.on')return activeCells.filter(x=>x.classList.contains('on'));
    throw new Error(`DOM shim does not support selector ${selector}`);
  }
};
const media=()=>({matches:false,media:'(max-width:760px)',addListener(){},removeListener(){}});
const window={localStorage,matchMedia:media,setInterval(){return 1;},clearInterval(){},innerWidth:1024};
const context=vm.createContext({document,window,localStorage,matchMedia:media,console,Date,Math,JSON,Set,Map,Array,Object,String,Number,RegExp,Error,parseInt,parseFloat,isNaN});
vm.runInContext(script,context,{filename:'zodiac_trend.html:inline-script',timeout:15000});
const latest=vm.runInContext('ALL[ALL.length-1][0]',context);
const dataRows=vm.runInContext('DATA.rows.length',context);
assert.equal(dataRows,251,'inline dashboard DATA must retain the intended 251-period slice');
assert.equal(latest,2026346,'dashboard must end at actual latest period 2026346');
assert.match(grid.innerHTML,/2026346/,'first render omits the latest period');
assert.equal(elements.get('count').textContent,'第 2026347 期','next-period banner should be 347');
assert.equal(grid.predCount,2,'dashboard starts with two prediction rows');
assert.match(grid.innerHTML,/人工|<tfoot>/);
const candidateMarkup=elements.get('entOut').innerHTML;
for(const z of ['狗','牛','鷄','龍','馬']) assert(candidateMarkup.includes(`>${z}</span>`),`manual 347 candidate missing visible zodiac ${z}`);
assert(!candidateMarkup.includes('>羊</span>'),'undisplayed reserve 羊 must not appear in display chips');
const runtimePlan=JSON.parse(vm.runInContext(`JSON.stringify((()=>{const p=entPicks_v50(),d=_manualDecisionV50(),q=_manualPoolsV50(d);return {top:ZN[p.top],pair:p.t2.map(x=>ZN[x]),triple:p.t3.map(x=>ZN[x]),display:p.cands.map(x=>ZN[x]),reserve:q.reserves.map(x=>ZN[x])};})())`,context));
assert.deepEqual(runtimePlan,{top:'狗',pair:['牛','鷄'],triple:['牛','龍','馬'],display:['狗','牛','鷄','龍','馬'],reserve:['羊']},'runtime slot mapping must match amendment-01');

// Exercise both table views and all three range controls.
elements.get('t-zod').onclick();
assert.match(grid.innerHTML,/平码生肖走势 · 12肖全/,'zodiac view did not render');
assert.match(grid.innerHTML,/2026346/);
elements.get('t-num').onclick();
assert.match(grid.innerHTML,/平码开奖号码/,'number view did not return');
for (const [n,first] of [[50,2026297],[100,2026247],[250,2026097]]) {
  const b=rangeButtons.find(x=>x.dataset.n===String(n));
  b.onclick();
  assert.match(grid.innerHTML,new RegExp(`<td class="per"[^>]*>${first}<span>`),`${n}-period range did not begin with ${first}`);
  assert.match(grid.innerHTML,/2026346/);
}
// Omission toggle and prediction-row controls.
const om=elements.get('omBtn');
om.onclick.call(om);
assert.match(om.textContent,/遗漏值:关/);
om.onclick.call(om);
assert.match(om.textContent,/遗漏值:开/);
elements.get('btnAdd').onclick();assert.equal(grid.predCount,3,'add-row control did not add a prediction row');
elements.get('btnDel').onclick();assert.equal(grid.predCount,2,'delete-row control did not remove one prediction row');
const cell=new FakeCell(1);
activeCells.push(cell);
const click=grid.listeners.click;
click({target:{closest(selector){assert.equal(selector,'td.pcell');return cell;}}});
assert(cell.classList.contains('on'),'prediction cell click did not set the selected state');
assert.match(cell.innerHTML,/01/,'number-view prediction cell did not render its number');
elements.get('btnClear').onclick();
assert(!cell.classList.contains('on')&&!cell.innerHTML,'clear control did not clear prediction marks');

// Exercise non-persistent draw-entry validation, append, and undo in an isolated storage stub.
const drawIn=elements.get('drawIn'),drawSp=elements.get('drawSp'),drawMsg=elements.get('drawMsg');
drawIn.value='1 2 3 4 5';drawSp.value='7';elements.get('btnDraw').onclick();
assert.match(drawMsg.textContent,/恰好6个/,'invalid input should be rejected with a clear message');
drawIn.value='01 02 03 04 05 06';drawSp.value='07';elements.get('btnDraw').onclick();
assert.match(drawMsg.textContent,/已录入 2026347/,'valid draw input did not append the next local period');
assert.equal(vm.runInContext('ALL[ALL.length-1][0]',context),2026347);
assert.equal(elements.get('count').textContent,'第 2026348 期');
elements.get('btnUndoDraw').onclick();
assert.match(drawMsg.textContent,/已撤销 2026347/,'undo control did not remove the temporary local draw');
assert.equal(vm.runInContext('ALL[ALL.length-1][0]',context),2026346);
assert.equal(elements.get('count').textContent,'第 2026347 期');
assert.equal(localValues.size,0,'temporary interaction test must leave no browser-storage records');

// Verify the dashboard banner is gone while detailed provenance remains in the review page.
assert.doesNotMatch(html,/sourceWarning|来源\/日期提示|旧346版有关2026-10-13/);
assert.match(reviewHtml,/修订01/);
assert.match(originalReviewHtml,/来源与日期边界/);
assert.match(html,/狗为top，牛\/鷄为二，牛\/龍\/馬为三，羊为未展示替补/);
const report={status:'FRONTEND_RUNTIME_SMOKE_PASS',mode:'Node vm with isolated DOM/localStorage shims',
  periods:251,latest_period:latest,next_period:latest+1,views:['number','zodiac'],ranges:[50,100,250],
  candidate_ui:runtimePlan,
  prediction_rows:'add/delete/mark/clear passed',draw_entry:'invalid rejected; valid append and undo passed; no persistent storage',
  source_date_prompt_removed:true,review_provenance_retained:true,external_network:'not used'};
console.log(JSON.stringify(report,null,2));
