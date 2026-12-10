#!/usr/bin/env node
// Runtime-only QC of the published inline dashboard under a minimal DOM shim.
// This does not replace visual, accessibility, device, or cross-browser testing.
const fs=require('fs');
const vm=require('vm');
const path=require('path');
const html=fs.readFileSync(path.join(__dirname,'..','zodiac_trend.html'),'utf8');
const m=html.match(/<script>([\s\S]*?)<\/script>/i);
if(!m) throw new Error('inline chart script not found');
const elements=new Map();
function element(id){
  if(!elements.has(id)) elements.set(id,{
    id,innerHTML:'',textContent:'',value:'',scrollTop:0,scrollLeft:0,scrollHeight:0,dataset:{},
    classList:{add(){},remove(){},toggle(){},contains(){return false;}},
    addEventListener(){},insertAdjacentHTML(){},remove(){},closest(){return null;}
  });
  return elements.get(id);
}
const document={getElementById:element,querySelectorAll(){return [];}};
const localStorage={getItem(){return null;},setItem(){},removeItem(){}};
const window={localStorage:null,matchMedia(){return {matches:false};},setInterval(){return 0;}};
const context=vm.createContext({document,window,localStorage,matchMedia(){return {matches:false};},console,
  setTimeout(){return 0;},clearTimeout(){}});
vm.runInContext(m[1],context,{timeout:15000,filename:'zodiac_trend.inline.js'});
const q=expr=>vm.runInContext(expr,context,{timeout:15000});
const last=q('comm[comm.length-1]');
if(last.sum!==204||last.odd!==2||last.even!==5||last.zodCount!==7||last.repeatExtras!==0||last.sp!==13||last.sz!==6)
  throw new Error('344 seven-ball indicators mismatch: '+JSON.stringify(last));
const picks=q('entPicks()');
if(picks.top!==10||JSON.stringify(picks.t2)!=='[1,0]'||JSON.stringify(picks.t3)!=='[1,9,4]'||
   JSON.stringify(picks.cands)!=='[10,1,0,9,4]'||JSON.stringify(picks.pool)!=='[1,0,9,4,6]')
  throw new Error('345 manual map mismatch: '+JSON.stringify(picks));
const dec=q('_manualDecisionV50()');
if(dec.target!==2026345||JSON.stringify(dec.U)!=='[0,1,4,6,9,10]'||dec.top_overlap_mode!=='coverage')
  throw new Error('345 decision specification mismatch: '+JSON.stringify(dec));
q("setView('num')");
const numberGrid=element('grid').innerHTML;
const row344=(numberGrid.match(/<tr><td class="per"[^>]*>2026344[\s\S]*?<\/tr>/)||[])[0]||'';
if(!row344.includes('<div class="dn sp">13</div>')||!row344.includes('<span class="spc">13</span>'))
  throw new Error('344 special number or green marker missing');
for(const n of ['34','36','38','20','23','40'])
  if(!row344.includes(`<div class="dn ">${n}</div>`)) throw new Error('344 main-ball number missing: '+n);
if(!row344.includes('手工未核验')) throw new Error('344 source/date label missing');
for(const p of [2026341,2026342,2026343]){
  const r=(numberGrid.match(new RegExp(`<tr><td class="per"[^>]*>${p}[\\s\\S]*?<\\/tr>`))||[])[0]||'';
  if(!r.includes('手工未核验')) throw new Error(`${p} source/date label missing`);
}
q("setView('zod')");
const zodiacGrid=element('grid').innerHTML;
const z344=(zodiacGrid.match(/<tr><td class="per"[^>]*>2026344[\s\S]*?<\/tr>/)||[])[0]||'';
for(const text of [
  'title="平码:34">鷄</div>','title="平码:36">羊</div>','title="平码:38">蛇</div>',
  'title="平码:20">豬</div>','title="平码:23">猴</div>','title="平码:40">兔</div>',
  'class="zch sp" title="特码生肖">馬</div>'
]) if(!z344.includes(text)) throw new Error('344 zodiac/special display missing: '+text);
if(!q('ALL.length===251&&ALL[0][0]===2026094&&ALL[ALL.length-1][0]===2026344'))
  throw new Error('chart visible data range mismatch');
if(!q('OMN[13][ALL.length-1]===0&&OMZ[7][ALL.length-1]===0'))
  throw new Error('344 seventh-ball omission counters did not reset');
const subtitle=element('h1sub').textContent;
if(!subtitle.includes('2026094–2026344')||!subtitle.includes('251期数据')||!html.includes('含用户截图未核验记录'))
  throw new Error('range/source subtitle did not update: '+subtitle);
const bar=q('statBarRow()');
if(!bar.includes('近30期次数')) throw new Error('30-draw all-seven-ball frequency label missing');
const ids=['grid','drawIn','drawSp','btnDraw','btnUndoDraw','btnMaxZod','btnT33','btnE22','h1sub'];
for(const id of ids) if(!html.includes(`id="${id}"`)) throw new Error('existing control/layout id missing: '+id);
if(html.includes('class="entnote"')) throw new Error('removed bottom extra note has returned');
if(!html.includes('.dn.sp')||!html.includes('.zch.sp')) throw new Error('green special marker styles missing');
if(!html.includes('id="sourceWarning345"')||!html.includes('日期在未来且未独立核验'))
  throw new Error('visible date/source warning missing from main chart');
if(!html.includes('人工方案展示 · 345覆盖型·六肖含替补·无摇号'))
  throw new Error('main chart still has stale 341 coverage label');
const report={
  status:'PASS_STATIC_RUNTIME_DOM_SHIM',
  note:'Executes production inline JS under a minimal DOM shim; not a visual or cross-browser test.',
  chart_periods:q('ALL.length'),range:[q('ALL[0][0]'),q('ALL[ALL.length-1][0]')],target:q('ALL[ALL.length-1][0]+1'),
  ball_344_indicators:last,
  manual_345_slots:{target:dec.target,top:picks.top,pair:picks.t2,triple:picks.t3,display:picks.cands,combination_pool:picks.pool,universe:dec.U},
  source_label:'2026341–2026344 手工未核验',
  restored_special_display:{number_marker:'green',zodiac_marker:'green',period_2026344:'13 / 馬'},
  position7_omission_clears:true,
  chart_discloses_seven_ball_counting:html.includes('七球均计入'),
  bottom_extra_note_removed:true,
  existing_controls_preserved:ids,
};
process.stdout.write(JSON.stringify(report,null,2)+'\n');
