const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});let cases=[];
try{for(const scenario of ['ordinary','reduced-from-start','reduced-during-motion','remove-during-motion']){
const page=await browser.newPage({reducedMotion:scenario==='reduced-from-start'?'reduce':'no-preference'});
await page.setContent('<style>#panel{opacity:1;transition:opacity .2s linear} #panel.closed{opacity:0} @media (prefers-reduced-motion:reduce){#panel{transition-property:none}}</style><button id="return">返回</button><div id="panel"><button id="inside">內容</button></div>');
await page.evaluate(()=>{const p=document.querySelector('#panel'),r=document.querySelector('#return');window.ev=[];window.naive=0;window.safe=0;window.pref=[]; const q=matchMedia('(prefers-reduced-motion:reduce)');q.addEventListener('change',e=>window.pref.push(e.matches));p.addEventListener('transitionend',e=>{window.ev.push(e.type);window.naive++});p.addEventListener('transitioncancel',e=>window.ev.push(e.type));p.addEventListener('transitionrun',e=>window.ev.push(e.type));window.closePanel=()=>{getComputedStyle(p).opacity;window.safe++;p.inert=true;r.focus();p.classList.add('closed')};});
await page.focus('#inside');await page.evaluate(()=>window.closePanel());
if(scenario.includes('during')){await page.waitForFunction(()=>window.ev.includes('transitionrun'));if(scenario==='reduced-during-motion')await page.emulateMedia({reducedMotion:'reduce'});else await page.locator('#panel').evaluate(el=>el.remove())}
await page.waitForTimeout(350);
const w=await page.evaluate(()=>({events:window.ev,naive:window.naive,safe:window.safe,changes:window.pref,focus:document.activeElement.id,active:document.getElementById('panel')?.inert??true,reduced:matchMedia('(prefers-reduced-motion:reduce)').matches}));
assert.equal(w.safe,1);assert.equal(w.focus,'return');assert.equal(w.active,true);
assert.equal(w.naive,scenario==='ordinary'?1:0);cases.push({scenario,...w});await page.close();
}
const page=await browser.newPage();await page.setContent('<div id="x">文字</div>');const wa=await page.evaluate(async()=>{const el=document.getElementById('x');const a=el.animate([{opacity:0},{opacity:1}],{duration:200});const p=a.finished.then(()=>({result:'fulfilled'}),e=>({result:'rejected',name:e.name}));a.cancel();return p});assert.equal(wa.result,'rejected');assert.equal(wa.name,'AbortError');cases.push({scenario:'WAAPI cancel',...wa});await page.close();
}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(cases,null,2)+'\n');console.log(JSON.stringify(cases));
})().catch(e=>{console.error(e);process.exitCode=1});
