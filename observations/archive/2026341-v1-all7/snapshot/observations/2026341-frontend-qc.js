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
if(last.sum!==156||last.odd!==4||last.even!==3||last.r0!==5||last.r1!==1||last.r2!==1||
   last.zodCount!==6||last.repeatExtras!==1||last.sp!==27||last.sz!==4)
  throw new Error('340 seven-ball indicators mismatch: '+JSON.stringify(last));
const picks=q('entPicks()');
if(picks.top!==10||JSON.stringify(picks.t2)!=='[6,7]'||JSON.stringify(picks.t3)!=='[6,5,4]'||
   JSON.stringify(picks.cands)!=='[10,6,7,5,4]')
  throw new Error('341 manual map mismatch: '+JSON.stringify(picks));
q("setView('num')");
const numberGrid=element('grid').innerHTML;
const row340=(numberGrid.match(/<tr><td class="per"[^>]*>2026340[\s\S]*?<\/tr>/)||[])[0]||'';
if(!row340.includes('<div class="dn sp">27</div>')||!row340.includes('<span class="spc">27</span>'))
  throw new Error('340 special number or green marker missing');
for(const n of ['24','45','01','26','03','30'])
  if(!row340.includes(`<div class="dn ">${n}</div>`)) throw new Error('340 main-ball number missing: '+n);
if(!row340.includes('手工未核验')) throw new Error('340 source/date label missing');
q("setView('zod')");
const zodiacGrid=element('grid').innerHTML;
const z340=(zodiacGrid.match(/<tr><td class="per"[^>]*>2026340[\s\S]*?<\/tr>/)||[])[0]||'';
for(const text of [
  'title="平码:24">羊</div>','title="平码:45">狗</div>','title="平码:01">馬</div>',
  'title="平码:26">蛇</div>','title="平码:03">龍</div>','title="平码:30">牛</div>',
  'class="zch sp" title="特码生肖">龍</div>'
]) if(!z340.includes(text)) throw new Error('340 zodiac/special display missing: '+text);
if(!q('ALL.length===251&&ALL[0][0]===2026090&&ALL[ALL.length-1][0]===2026340'))
  throw new Error('chart visible data range mismatch');
if(!q('OMN[27][ALL.length-1]===0&&OMZ[5][ALL.length-1]===0'))
  throw new Error('340 seventh-ball omission counters did not reset');
const subtitle=element('h1sub').textContent;
if(!subtitle.includes('2026090–2026340')||!subtitle.includes('251期数据'))
  throw new Error('range subtitle did not update: '+subtitle);
const bar=q('statBarRow()');
if(!bar.includes('近30期次数')) throw new Error('30-draw all-seven-ball frequency label missing');
const ids=['grid','drawIn','drawSp','btnDraw','btnUndoDraw','btnMaxZod','btnT33','btnE22','h1sub'];
for(const id of ids) if(!html.includes(`id="${id}"`)) throw new Error('existing control/layout id missing: '+id);
if(html.includes('class="entnote"')) throw new Error('removed bottom extra note has returned');
if(!html.includes('.dn.sp')||!html.includes('.zch.sp')) throw new Error('green special marker styles missing');
const report={
  status:'PASS_STATIC_RUNTIME_DOM_SHIM',
  note:'Executes production inline JS under a minimal DOM shim; not a visual or cross-browser test.',
  chart_periods:q('ALL.length'),range:[q('ALL[0][0]'),q('ALL[ALL.length-1][0]')],target:q('ALL[ALL.length-1][0]+1'),
  ball_340_indicators:last,
  manual_341_slots:{top:picks.top,A:6,B:7,C:5,D:4,pair:picks.t2,triple:picks.t3,display:picks.cands},
  source_label:'2026340手工未核验',
  restored_special_display:{number_marker:'green',zodiac_marker:'green',period_2026340:'27 / 龍'},
  position7_omission_clears:true,
  chart_discloses_seven_ball_counting:html.includes('七球均计入'),
  bottom_extra_note_removed:true,
  existing_controls_preserved:ids,
};
process.stdout.write(JSON.stringify(report,null,2)+'\n');
