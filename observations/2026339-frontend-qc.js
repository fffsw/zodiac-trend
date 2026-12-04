#!/usr/bin/env node
// Browser-free runtime QC for the inline dashboard code. This checks the real page
// script under a minimal DOM shim; it is not a screenshot or cross-browser test.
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
const document={
  getElementById:element,
  querySelectorAll(){return [];},
};
const localStorage={getItem(){return null;},setItem(){},removeItem(){}};
const window={localStorage:null,matchMedia(){return {matches:false};},setInterval(){return 0;}};
const context=vm.createContext({
  document,window,localStorage,matchMedia(){return {matches:false};},console,
  setTimeout(){return 0;},clearTimeout(){},
});
vm.runInContext(m[1],context,{timeout:15000,filename:'zodiac_trend.inline.js'});
const q=expr=>vm.runInContext(expr,context,{timeout:15000});
const last=q('comm[comm.length-1]');
if(last.sum!==180||last.odd!==2||last.even!==5||last.r0!==2||last.r1!==4||last.r2!==1||last.zodCount!==6||last.repeatExtras!==1)
  throw new Error('338 seven-ball indicators mismatch: '+JSON.stringify(last));
const picks=q('entPicks()');
if(picks.top!==10||JSON.stringify(picks.t2)!=='[5,0]'||JSON.stringify(picks.t3)!=='[5,9,6]')
  throw new Error('339 manual map mismatch: '+JSON.stringify(picks));
q("setView('zod')");
const grid=element('grid').innerHTML;
const row337=(grid.match(/<tr><td class="per"[^>]*>2026337[\s\S]*?<\/tr>/)||[])[0]||'';
const row338=(grid.match(/<tr><td class="per"[^>]*>2026338[\s\S]*?<\/tr>/)||[])[0]||'';
if(!row337.includes('×2')||!row337.includes('26 02')) throw new Error('337 repeated zodiac balls not rendered together');
if(!row338.includes('×2')||!row338.includes('22 46')) throw new Error('338 repeated chicken balls not rendered together');
const bar=q('statBarRow()');
if(!bar.includes('近30期球数')) throw new Error('all-seven-ball frequency label missing');
const report={
  status:'PASS_STATIC_RUNTIME_DOM_SHIM',
  note:'Runs the inline page JavaScript with a minimal DOM shim; no visual browser/device coverage.',
  chart_periods:q('ALL.length'),
  target:q('ALL[ALL.length-1][0]+1'),
  ball_338_indicators:last,
  manual_339_slots:{top:picks.top,A:5,B:0,C:9,D:6,pair:picks.t2,triple:picks.t3},
  repeated_identity_display:{period_2026337:'02 26 ×2',period_2026338:'22 46 ×2'},
  omission_seventh_ball_clears:q('OMN[42][ALL.length-1]===0&&OMZ[2][ALL.length-1]===0'),
  site_header_mentions_all7:html.includes('339七球同权·六肖覆盖型·无摇号'),
};
process.stdout.write(JSON.stringify(report,null,2)+'\n');
