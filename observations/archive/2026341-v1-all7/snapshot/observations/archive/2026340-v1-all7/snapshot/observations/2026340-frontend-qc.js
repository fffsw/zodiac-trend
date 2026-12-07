#!/usr/bin/env node
// Runtime-only QC of the production inline dashboard under a minimal DOM shim.
// This is not screenshot, accessibility, device, or cross-browser testing.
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
if(last.sum!==150||last.odd!==2||last.even!==5||last.r0!==3||last.r1!==2||last.r2!==2||
   last.zodCount!==6||last.repeatExtras!==1||last.sp!==14||last.sz!==5)
  throw new Error('339 seven-ball indicators mismatch: '+JSON.stringify(last));
const picks=q('entPicks()');
if(picks.top!==9||JSON.stringify(picks.t2)!=='[6,5]'||JSON.stringify(picks.t3)!=='[6,7,8]')
  throw new Error('340 manual map mismatch: '+JSON.stringify(picks));
q("setView('num')");
const numberGrid=element('grid').innerHTML;
const row337=(numberGrid.match(/<tr><td class="per"[^>]*>2026337[\s\S]*?<\/tr>/)||[])[0]||'';
const row338=(numberGrid.match(/<tr><td class="per"[^>]*>2026338[\s\S]*?<\/tr>/)||[])[0]||'';
const row339=(numberGrid.match(/<tr><td class="per"[^>]*>2026339[\s\S]*?<\/tr>/)||[])[0]||'';
if(!row337.includes('<div class="dn sp">02</div>')) throw new Error('337 special number lost its green marker');
if(!row338.includes('<div class="dn sp">42</div>')||!row338.includes('<span class="spc">42</span>'))
  throw new Error('338 special number or special-number indicator not rendered');
if(!row339.includes('<div class="dn sp">14</div>')||!row339.includes('<span class="spc">14</span>'))
  throw new Error('339 special number or indicator missing/marker changed');
q("setView('zod')");
const grid=element('grid').innerHTML;
const z337=(grid.match(/<tr><td class="per"[^>]*>2026337[\s\S]*?<\/tr>/)||[])[0]||'';
const z338=(grid.match(/<tr><td class="per"[^>]*>2026338[\s\S]*?<\/tr>/)||[])[0]||'';
const z339=(grid.match(/<tr><td class="per"[^>]*>2026339[\s\S]*?<\/tr>/)||[])[0]||'';
if(!z337.includes('title="平码:26">蛇</div>')||!z337.includes('class="zch sp" title="特码生肖">蛇</div>'))
  throw new Error('337 normal/special zodiac display or green marker missing');
if(!z338.includes('×2')||!z338.includes('title="平码:22 46">鷄</div>'))
  throw new Error('338 repeated chicken balls not rendered together');
if(!z338.includes('class="zch sp" title="特码生肖">牛</div>'))
  throw new Error('338 special zodiac display or green marker missing');
if(!z339.includes('title="平码:38">蛇</div>')||!z339.includes('class="zch sp" title="特码生肖">蛇</div>'))
  throw new Error('339 normal/special snake or green marker missing');
if(!q('ALL.length===250&&ALL[0][0]===2026090&&ALL[ALL.length-1][0]===2026339'))
  throw new Error('chart visible data range mismatch');
if(!q('OMN[14][ALL.length-1]===0&&OMZ[6][ALL.length-1]===0'))
  throw new Error('339 seventh-ball omission counters did not reset');
const bar=q('statBarRow()');
if(!bar.includes('近30期次数')) throw new Error('30-draw all-seven-ball frequency label missing');
const ids=['grid','drawIn','drawSp','btnDraw','btnUndoDraw','btnMaxZod','btnT33','btnE22','h1sub'];
for(const id of ids) if(!html.includes(`id="${id}"`)) throw new Error('existing control/layout id missing: '+id);
const report={
  status:'PASS_STATIC_RUNTIME_DOM_SHIM',
  note:'Executes production inline JS under a minimal DOM shim; not a visual or cross-browser test.',
  chart_periods:q('ALL.length'),range:[q('ALL[0][0]'),q('ALL[ALL.length-1][0]')],target:q('ALL[ALL.length-1][0]+1'),
  ball_339_indicators:last,
  manual_340_slots:{top:picks.top,A:6,B:5,C:7,D:8,pair:picks.t2,triple:picks.t3},
  repeated_identity_display:{period_2026337:'normal 26 + special 02',period_2026338:'22 46 ×2',period_2026339:'normal 38 + special 14, both Snake'},
  restored_special_display:{number_markers:'green',zodiac_markers:'green',period_2026337:'02 / 蛇',period_2026338:'42 / 牛',period_2026339:'14 / 蛇'},
  position7_omission_clears:true,
  chart_discloses_seven_ball_counting:html.includes('七球均计入'),
  bottom_extra_note_removed:!html.includes('class="entnote"'),
  existing_controls_preserved:ids,
};
process.stdout.write(JSON.stringify(report,null,2)+'\n');
