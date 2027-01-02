const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_EXECUTABLE||'/usr/bin/chromium',args:['--no-sandbox']});
 try{
  const context=await browser.newContext({locale:'en-US',viewport:{width:390,height:844}});
  try{
   const page=await context.newPage();
   await page.setContent('<label>Quantity <input type="number" id="q" step="0.01"></label><label>Exact text <input type="text" id="t" inputmode="decimal"></label>');
   const q=page.locator('#q');
   const get=()=>q.evaluate(e=>({value:e.value,valueAsNumber:Number.isNaN(e.valueAsNumber)?null:e.valueAsNumber,badInput:e.validity.badInput,stepMismatch:e.validity.stepMismatch,valid:e.validity.valid,naiveNumber:Number(e.value)}));
   await q.focus();
   await q.pressSequentially('1e');
   const partial=await get();
   await q.pressSequentially('2');
   const complete=await get();
   await q.fill('');
   const empty=await get();
   const sanitized=await q.evaluate(e=>{e.value='1,234';return {value:e.value,badInput:e.validity.badInput}});
   await q.fill('9007199254740993');
   const large=await get();
   await q.fill('0.003');
   const step=await get();
   await page.locator('#t').fill('00123');
   const exactText=await page.locator('#t').inputValue();
   assert.equal(partial.value,'');assert.equal(partial.badInput,true);assert.equal(partial.naiveNumber,0);
   assert.equal(complete.valueAsNumber,100);assert.equal(empty.badInput,false);
   assert.equal(sanitized.value,'');assert.equal(large.value,'9007199254740993');assert.equal(large.valueAsNumber,9007199254740992);
   assert.equal(step.stepMismatch,true);assert.equal(exactText,'00123');
   const results={browser:browser.version(),locale:'en-US',partial,complete,empty,sanitized,large,step,exactText};
   fs.writeFileSync(process.argv[2]??__dirname+'/browser-results.json',JSON.stringify(results,null,2)+'\n');
   console.log(JSON.stringify(results,null,2));
  }finally{await context.close()}
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
