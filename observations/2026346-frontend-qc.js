#!/usr/bin/env node
// Runtime-only QC of the 2026346 inline dashboard under a minimal DOM shim.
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
if(last.sum!==197||last.odd!==5||last.even!==2||last.zodCount!==6||last.repeatExtras!==1||last.sp!==46||last.sz!==9)
  throw new Error('345 seven-ball indicators mismatch: '+JSON.stringify(last));
const picks=q('entPicks()');
if(picks.top!==10||JSON.stringify(picks.t2)!=='[9,1]'||JSON.stringify(picks.t3)!=='[9,4,0]'||
   JSON.stringify(picks.cands)!=='[10,9,1,4,0]'||JSON.stringify(picks.pool)!=='[9,1,4,0,6]')
  throw new Error('346 manual slot map mismatch: '+JSON.stringify(picks));
const dec=q('_manualDecisionV50()');
if(dec.target!==2026346||JSON.stringify(dec.U)!=='[0,1,4,6,9,10]'||
   dec.roles.top!==10||dec.roles.A!==9||dec.roles.B!==1||dec.roles.C!==4||dec.roles.D!==0||
   dec.top_overlap_mode!=='coverage')
  throw new Error('346 decision specification mismatch: '+JSON.stringify(dec));
q("setView('num')");
const numberGrid=element('grid').innerHTML;
const row345=(numberGrid.match(/<tr><td class="per"[^>]*>2026345[\s\S]*?<\/tr>/)||[])[0]||'';
if(!row345.includes('<div class="dn sp">46</div>')||!row345.includes('<span class="spc">46</span>'))
  throw new Error('345 special number or green marker missing');
for(const n of ['01','37','23','39','21','30'])
  if(!row345.includes(`<div class="dn ">${n}</div>`)) throw new Error('345 main-ball number missing: '+n);
if(!row345.includes('手工未核验')) throw new Error('345 source/date label missing');
for(const p of [2026341,2026342,2026343,2026344]){
  const r=(numberGrid.match(new RegExp(`<tr><td class="per"[^>]*>${p}[\\s\\S]*?<\\/tr>`))||[])[0]||'';
  if(!r.includes('手工未核验')) throw new Error(`${p} source/date label missing`);
}
q("setView('zod')");
const zodiacGrid=element('grid').innerHTML;
const z345=(zodiacGrid.match(/<tr><td class="per"[^>]*>2026345[\s\S]*?<\/tr>/)||[])[0]||'';
for(const text of [
  'title="平码:01 37">馬</div>','title="平码:23">猴</div>',
  'title="平码:39">龍</div>','title="平码:21">狗</div>','title="平码:30">牛</div>',
  'class="zch sp" title="特码生肖">鷄</div>'
]) if(!z345.includes(text)) throw new Error('345 zodiac/special display missing: '+text);
if(!q('ALL.length===251&&ALL[0][0]===2026095&&ALL[ALL.length-1][0]===2026345'))
  throw new Error('chart visible data range mismatch');
if(!q('OMN[46][ALL.length-1]===0&&OMZ[9][ALL.length-1]===0'))
  throw new Error('345 seventh-ball omission counters did not reset');
const subtitle=element('h1sub').textContent;
if(!subtitle.includes('2026095–2026345')||!subtitle.includes('251期数据')||!html.includes('用户截图记录未核验'))
  throw new Error('range/source subtitle did not update: '+subtitle);
const bar=q('statBarRow()');
if(!bar.includes('近30期次数')) throw new Error('30-draw all-seven-ball frequency label missing');
const ids=['grid','drawIn','drawSp','btnDraw','btnUndoDraw','btnMaxZod','btnT33','btnE22','h1sub'];
for(const id of ids) if(!html.includes(`id="${id}"`)) throw new Error('existing control/layout id missing: '+id);
if(html.includes('class="entnote"')) throw new Error('removed bottom extra note has returned');
if(!html.includes('.dn.sp')||!html.includes('.zch.sp')) throw new Error('green special marker styles missing');
if(!html.includes('id="sourceWarning346"')||!html.includes('2026-12-07至12-10')||
   !html.includes('345截图只显示期号、不显示日期')||!html.includes('条件性人工方案'))
  throw new Error('visible date/source warning missing from main chart');
if(!html.includes('人工方案展示 · 346覆盖型·六肖含替补·无摇号'))
  throw new Error('main chart still has stale target label');
const report={
  status:'PASS_STATIC_RUNTIME_DOM_SHIM',
  note:'Executes production inline JS under a minimal DOM shim; not a visual or cross-browser test.',
  chart_periods:q('ALL.length'),range:[q('ALL[0][0]'),q('ALL[ALL.length-1][0]'),],target:q('ALL[ALL.length-1][0]+1'),
  ball_345_indicators:last,
  manual_346_slots:{target:dec.target,top:picks.top,pair:picks.t2,triple:picks.t3,display:picks.cands,combination_pool:picks.pool,universe:dec.U},
  source_label:'2026341–2026345 手工未核验',
  restored_special_display:{number_marker:'green',zodiac_marker:'green',period_2026345:'46 / 鷄'},
  position7_omission_clears:true,
  chart_discloses_seven_ball_counting:html.includes('七球均计入'),
  bottom_extra_note_removed:true,
  existing_controls_preserved:ids,
};
process.stdout.write(JSON.stringify(report,null,2)+'\n');
