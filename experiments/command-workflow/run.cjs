const {chromium}=require('playwright');const fs=require('node:fs');const path=require('node:path');const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:['--no-sandbox']});
 const out={browser:browser.version(),results:[]};
 try{
 for(const [width,height] of [[1280,900],[390,844],[844,390]]){
   const p=await browser.newPage({viewport:{width,height}});let errors=[];p.on('pageerror',e=>errors.push(String(e)));
   await p.goto('file://'+path.join(__dirname,'index.html'));
   const get=()=>p.evaluate(()=>window.getState());const states=[];
   const observe=async(name)=>{let x=await get();states.push({name,objects:x.model.objects,rev:x.model.rev,past:x.past.map(a=>a.id),future:x.future.map(a=>a.id),writeCount:x.writeCount,status:x.status,picks:x.picks.map(t=>t.id)});return x};
   const initial=await observe('initial');
   await p.locator('#move').click();const toolbar=await observe('toolbar move');assert.equal(toolbar.model.objects[0].x,initial.model.objects[0].x+10);
   await p.keyboard.press('Control+k');await p.waitForFunction(()=>document.querySelector('#picks [data-command=move]'));
   await p.locator('#query').fill('移動');await p.waitForFunction(()=>document.querySelector('#picks [data-command=move]'));
   await p.keyboard.press('ArrowDown');let preview=await observe('highlight only');assert.equal(preview.writeCount,toolbar.writeCount);
   await p.keyboard.press('Escape');await p.waitForFunction(()=>!document.querySelector('dialog').open);
   let cancel=await observe('cancel');assert.equal(cancel.writeCount,toolbar.writeCount);
   await p.locator('#palette').click();await p.locator('#query').fill('移動');await p.waitForFunction(()=>document.querySelector('#picks [data-command=move]'));await p.keyboard.press('Enter');
   let pal=await observe('palette move');assert.equal(pal.model.objects[0].x,toolbar.model.objects[0].x+10);
   await p.locator('#align').click();let a=await observe('grouped align');assert.equal(a.model.objects[0].y,a.model.objects[1].y);assert.equal(a.past.length,pal.past.length+1);
   await p.locator('#undo').click();let u=await observe('undo group');assert.deepEqual(u.model.objects,pal.model.objects);
   await p.locator('#redo').click();let r=await observe('redo group');assert.deepEqual(r.model.objects,a.model.objects);
   await p.locator('#undo').click();await p.locator('#move').click();let n=await observe('new edit clears future');assert.equal(n.future.length,0);
   await p.locator('#palette').click();await p.locator('#query').fill('刪除');await p.locator('#query').fill('移動');await p.waitForTimeout(160);
   let q=await observe('late stale query blocked');assert.deepEqual(q.picks.map(t=>t.id),['move']);
   if(width===390)await p.screenshot({path:path.join(__dirname,'preview.png')});
   await p.keyboard.press('Escape');
   assert.equal(await p.evaluate(()=>window.testStaleTicket()),false);
   let stale=await observe('stale revision rejected');assert.equal(stale.writeCount,n.writeCount+1);assert.equal(stale.model.objects[0].y,n.model.objects[0].y+1);
   await p.locator('#undo').click();let reject=await observe('undo conflict refused');assert.deepEqual(reject.model.objects,stale.model.objects);assert.equal(reject.writeCount,stale.writeCount);
   await p.close();out.results.push({width,height,states,errors});
 }
 }finally{await browser.close()}
 fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');
 console.log(out.results.map(x=>[x.width,x.states.length,x.states.at(-1).status,x.errors]));
})().catch(e=>{console.error(e);process.exitCode=1});
