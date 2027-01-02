const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'), assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});const data=[];
try{for(const viewport of [{width:320,height:720},{width:1280,height:900}])for(const mode of ['pure','fallback','sibling','fallback-inert','fallback-detach']){
 const page=await browser.newPage({viewport,deviceScaleFactor:2});await page.goto('file://'+path.resolve(__dirname,'prototype.html')+'?mode='+mode);
 const w=()=>page.evaluate(()=>window.witness());const session=await page.context().newCDPSession(page);await session.send('Accessibility.enable');
 const ax=async()=> (await session.send('Accessibility.getFullAXTree')).nodes.filter(n=>n.role?.value==='button'&&!n.ignored).map(n=>n.name?.value);
 const initialAX=await ax();assert.ok(!initialAX.includes('隱藏目標'));assert.equal(initialAX.includes('東門'),mode!=='pure');
 const r=await page.locator('#map').boundingBox();await page.mouse.click(r.x+100*r.width/600,r.y+100*r.height/320);assert.equal((await w()).calls[0],'a');
 await page.locator('#before').focus();await page.keyboard.press('Tab');let afterTab=await w();
 if(mode!=='pure'){assert.equal(afterTab.focus,'target-a');await page.keyboard.press('Enter');assert.equal((await w()).calls[1],'a');await page.evaluate(()=>window.removeFirst());let afterRemove=await w();assert.equal(afterRemove.focus,'target-b');assert.ok(!afterRemove.controls.includes('target-a'));await page.keyboard.press('Enter');assert.equal((await w()).calls[2],'b')}
 else{assert.equal(afterTab.focus,'after');await page.evaluate(()=>window.removeFirst())}
 const afterRemoveAX=await ax();assert.ok(!afterRemoveAX.includes('東門'));
 await page.locator('#before').click();await page.waitForTimeout(100);const modalAX=await ax();assert.equal(modalAX.includes('西側書房'),mode==='fallback'||mode==='fallback-inert');assert.equal((await w()).focus,'close');await page.keyboard.press('Tab');const modalTab=await w();assert.ok(!modalTab.focus.startsWith('target-'));await page.keyboard.press('Escape');assert.equal((await w()).focus,'before');let restoredAX=null,restoredTab=null,restoredClick=null;if(mode!=='pure'){await page.waitForFunction(()=>!window.witness().modal&&window.witness().controls.includes('target-b'));restoredAX=await ax();assert.ok(restoredAX.includes('西側書房'));await page.keyboard.press('Tab');restoredTab=await w();assert.equal(restoredTab.focus,'target-b');await page.keyboard.press('Enter');restoredClick=await w();assert.equal(restoredClick.calls.at(-1),'b');await page.locator('#before').focus();}
 data.push({viewport,mode,initialAX,afterTab,afterRemoveAX,modalAX,modalTab,restoredAX,restoredTab,restoredClick,final:await w()});await page.close();
}}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(data,null,2)+'\n');console.log(data.length,'cases');
})().catch(e=>{console.error(e);process.exitCode=1});
