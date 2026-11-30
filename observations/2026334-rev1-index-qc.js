#!/usr/bin/env node
'use strict';
// Desktop and touch-device emulation only; no real WeChat or official-source certification.
const {chromium,devices}=require('playwright'),{pathToFileURL}=require('url'),path=require('path'),fs=require('fs');
const input=process.argv[2],out=process.argv[3];if(!input||!out)throw Error('index and fresh result required');const url=/^https?:/.test(input)?input:pathToFileURL(path.resolve(input)).href;
(async()=>{const b=await chromium.launch({headless:true,args:['--no-sandbox']}),checks=[],errors=[];const check=(v,m)=>{if(!v)throw Error('FAIL '+m);checks.push(m)};
for(const [label,config] of [['desktop',{viewport:{width:1440,height:900}}],['mobile',devices['iPhone 13']]]){
 const ctx=await b.newContext({...config,locale:'zh-CN',timezoneId:'Asia/Shanghai'}),p=await ctx.newPage(),requests=[];p.on('pageerror',e=>errors.push(String(e)));p.on('request',r=>requests.push(r.resourceType()));await p.goto(url,{waitUntil:'load',timeout:60000});const body=(await p.locator('body').innerText()).replace(/\s+/g,'');
 check((await p.locator('h1').innerText()).includes('333漏选复盘')&&(await p.locator('h1').innerText()).includes('334修订版'),label+' title');
 check(await p.locator('main section').count()===6,label+' semantic sections');
 check(body.includes('狗、蛇')&&body.includes('兔、鼠、牛')&&body.includes('替补')&&body.includes('无'),label+' revised identities and no reserve');
 check(body.includes('三个按钮和原页面布局不变')&&body.includes('不是用户另行投票'),label+' existing controls and prior authorization');
 check(body.includes('只重馬')&&body.includes('馬龍蛇3肖')&&body.includes('馬狗蛇兔4肖')&&body.includes('同栏也是4肖'),label+' formal repeat distinctions');
 check(body.includes('鼠牛狗3肖')&&body.includes('鼠牛馬狗4肖')&&body.includes('不能将它们误写成334实际开奖重肖'),label+' draw repeat and actual last-six distinctions');
 check(body.includes('JJ13曾含鼠')&&body.includes('JJ15曾含牛')&&body.includes('没有可证实鼠牛更不可能'),label+' original missed candidate audit');
 check(body.includes('二狗蛇缺蛇')&&body.includes('三龍兔豬缺兔')&&body.includes('共1栏'),label+' actual 333 distinct misses');
 check(body.includes('没有0路时二、三同时必断')&&body.includes('零重')&&body.includes('三栏都必不完整'),label+' joint and zero-repeat risk');
 check(body.includes('LL02')&&body.includes('二栏仍有理论完成可能')&&body.includes('LL11复制已知333结果'),label+' meaningful counterexamples');
 check(body.includes('9／10／13')&&body.includes('12／13／16')&&body.includes('7／8／10')&&body.includes('不是盲测'),label+' adverse fixed-window contrast');
 check(body.includes('37.7588%')&&body.includes('0.0366%')&&body.includes('不是实际胜率'),label+' ideal model disclaimer');
 check(body.includes('52次未选')&&body.includes('33期至少漏一肖')&&body.includes('不是独立试验'),label+' historical counts and limits');
 check(body.includes('第七43鼠')&&body.includes('第七不补正码')&&body.includes('未查询334结果不证明赛前'),label+' seventh and timing');
 check(await p.locator('a[href="2026334-index.html"]').count()>=1&&await p.locator('a[href="2026334-rev1-verify.py"]').count()===1,label+' initial version and verifier linked');
 check(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),label+' no page-wide overflow');
 await p.locator('summary').first().click();let last=(await p.locator('#history tbody tr').last().innerText()).replace(/\s+/g,'');check(await p.locator('#history tbody tr').count()===40&&last.includes('333')&&last.includes('鼠、牛、狗')&&last.includes('鼠、牛'),label+' 40-row history and 333 misses');
 await p.locator('summary').nth(1).click();check(await p.locator('#candidates tbody tr').count()===14&&(await p.locator('#candidates tbody tr[data-candidate="LL01"]').innerText()).includes('选案'),label+' 14 candidates and selected revision');
 check(await p.locator('#history').isVisible()&&await p.locator('#candidates').isVisible(),label+' details expand');check(requests.every(v=>v==='document'),label+' no auto external assets');await ctx.close();
}
check(errors.length===0,'no browser errors');const result={status:'PASS',scope:'Standalone index in desktop and iPhone-style Chromium emulation, not official, timing, real iOS or WeChat certification',url,browser:b.version(),checks,errors};fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({status:'PASS',checks:checks.length,browser:b.version()}));await b.close();})().catch(e=>{console.error(e);process.exit(1)});
