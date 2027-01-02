// Original isolated browser fixture plus analytic probability. No external site request.
const {chromium} = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const {version} = require((process.env.PLAYWRIGHT_PATH || 'playwright')+'/package.json');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true, ...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{} )});
 try{
  const html='<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><body><button id="send" disabled>送出</button><p id="state">載入中</p><output id="save"></output><script>window.release=()=>{document.querySelector("#send").disabled=false;document.querySelector("#state").textContent="完成"};document.querySelector("#save").textContent=localStorage.getItem("own-fixture-key")||"空白";window.write=()=>{localStorage.setItem("own-fixture-key","保存");document.querySelector("#save").textContent="保存"}</script></body></html>';
  const start=async()=>{const context=await browser.newContext(); await context.route('https://isolated.invalid/**',r=>r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:html}));const p=await context.newPage();await p.goto('https://isolated.invalid/');return {context,p}};
  const one=await start();
  const early={visible:await one.p.getByRole('button',{name:'送出'}).isVisible(),enabled:await one.p.getByRole('button',{name:'送出'}).isEnabled(),state:await one.p.locator('#state').textContent()};
  // This artificial barrier releases only when test harness explicitly triggers it.
  await one.p.evaluate(()=>window.release());
  await one.p.getByText('完成',{exact:true}).waitFor({state:'visible'});
  const late={visible:await one.p.getByRole('button',{name:'送出'}).isVisible(),enabled:await one.p.getByRole('button',{name:'送出'}).isEnabled(),state:await one.p.locator('#state').textContent()};
  const startInitial=await one.p.locator('#save').textContent();
  await one.p.evaluate(()=>window.write());
  await one.p.reload();
  const sameContextReload=await one.p.locator('#save').textContent();
  const two=await start();
  const independentContext=await two.p.locator('#save').textContent();
  const controlled={browser:browser.version(),playwright:version,early,late,storage:{startInitial,sameContextReload,independentContext}};
  assert.deepEqual(early,{visible:true,enabled:false,state:'載入中'});
  assert.deepEqual(late,{visible:true,enabled:true,state:'完成'});
  assert.deepEqual(controlled.storage,{startInitial:'空白',sameContextReload:'保存',independentContext:'空白'});
  const analytic={};
  // Suppose actual per-attempt defect probability q, independent identical attempts.
  for(const q of [.01,.1,.2,.5]) analytic[q]=[1,2,3,5,10].map(n=>({n,acceptIfAnyPass:1-q**n,observedAllPassIfAllNRun:(1-q)**n}));
  const zeroObservedUpper95=[10,30,100,300].map(n=>({n,pUpper:1-Math.pow(.05,1/n)}));
  console.log(JSON.stringify({controlled,analytic,zeroObservedUpper95},null,2));
  await one.context.close();await two.context.close();
 } finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
