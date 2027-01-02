const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'), assert=require('node:assert/strict'), path=require('node:path'), fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});
 const results=[];
 try{for(const viewport of [{width:320,height:720},{width:844,height:390},{width:1280,height:900}]){
 const page=await browser.newPage({viewport,hasTouch:true}); await page.goto('file://'+path.resolve(__dirname,'probe.html'));
 const witness=()=>page.evaluate(()=>window.witness());
 const reset=()=>page.evaluate(()=>window.reset());
 const center=async selector=>{const b=await page.locator(selector).boundingBox();return {x:b.x+b.width/2,y:b.y+b.height/2}};
 let h=await center('#handle'), b=await center('#b'); 
 await page.mouse.move(h.x,h.y);await page.mouse.down();assert.equal((await witness()).authority.commits,0);await page.mouse.move(b.x,b.y,{steps:8});await page.mouse.up();
 let w=await witness();assert.equal(w.authority.lane,'b');assert.equal(w.authority.commits,1);assert.ok(w.events.some(e=>e.type==='pointerup'&&e.target==='handle'));results.push({viewport,case:'capture with physical destination hit test',...w});
 await reset();h=await center('#handle');await page.mouse.move(h.x,h.y);await page.mouse.down();await page.mouse.move(5,5,{steps:6});await page.mouse.up();w=await witness();assert.equal(w.authority.commits,0);assert.equal(w.active,null);results.push({viewport,case:'outside drop abort',...w});
 await reset();h=await center('#handle');b=await center('#b');await page.mouse.move(h.x,h.y);await page.mouse.down();await page.mouse.move(b.x,b.y,{steps:6});await page.evaluate(()=>window.conflict());await page.mouse.up();w=await witness();assert.equal(w.authority.commits,0);results.push({viewport,case:'stale drag ticket rejected',...w});
 await reset();h=await center('#handle');await page.mouse.move(h.x,h.y);await page.mouse.down();await page.keyboard.press('Escape');await page.mouse.up();w=await witness();assert.equal(w.authority.commits,0);assert.equal(w.active,null);results.push({viewport,case:'escape cancellation',...w});
 await reset();await page.locator('#select').tap();await page.locator('#move').tap();w=await witness();assert.equal(w.authority.lane,'b');assert.equal(w.authority.commits,1);assert.equal(w.focus,'select');results.push({viewport,case:'single touch selection and move',...w});
 await reset();await page.locator('#select').focus();await page.keyboard.press('Enter');await page.keyboard.press('Tab');await page.keyboard.press('Enter');w=await witness();assert.equal(w.authority.lane,'b');assert.equal(w.authority.commits,1);assert.equal(w.focus,'select');results.push({viewport,case:'keyboard selection and move',...w});
 await reset();h=await center('#handle');b=await center('#b');const cdp=await page.context().newCDPSession(page);await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[h]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[b]});await cdp.send('Input.dispatchTouchEvent',{type:'touchCancel',touchPoints:[]});w=await witness();assert.equal(w.authority.commits,0);assert.equal(w.active,null);assert.ok(w.events.some(e=>e.type==='pointercancel'));results.push({viewport,case:'engine touch cancellation via CDP',...w});
 await page.close();
 }}finally{await browser.close()}
 fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify({browser:'Chromium',evidence:'automated headless browser; CDP touch is not real device',cases:results},null,2)+'\n');console.log(results.length,'passed');
})().catch(e=>{console.error(e);process.exitCode=1});
