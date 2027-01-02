const {chromium}=require("playwright");
const fs=require("node:fs");
const path=require("node:path");
const sizes=[[1280,900],[1440,900],[390,844],[320,720],[844,390],[1024,360]];
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:['--no-sandbox']});const out={browser:browser.version(),results:[],continuity:[]};
 try{
  for(const mode of ['fixed','packed','adaptive']){
   for(const [width,height] of sizes){
    const page=await browser.newPage({viewport:{width,height}});let errors=[];page.on('pageerror',e=>errors.push(String(e)));
    await page.goto('file://'+path.join(__dirname,'index.html')+'?mode='+mode);
    await page.locator('#search').fill('設計');await page.locator('[data-id="40"]').click();await page.locator('#draft').fill('保留尚未儲存的備註');
    const metrics=await page.evaluate(()=>{
      const list=document.querySelector('#listPane'),detail=document.querySelector('#detailPane'),text=document.querySelector('#body'),draft=document.querySelector('#draft');
      const bounds=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
      const r=bounds(detail);const lineHeight=parseFloat(getComputedStyle(text).lineHeight);
      return {overflow:document.documentElement.scrollWidth>innerWidth,listVisible:!list.hidden,detailVisible:!detail.hidden,detailWidth:r.w,detailViewportWidth:Math.max(0,Math.min(innerWidth,r.right)-Math.max(0,r.x)),bodyWidth:bounds(text).w,bodyLines:Math.round(bounds(text).h/lineHeight),textareaVisibleWidth:Math.max(0, Math.min(innerWidth,bounds(draft).right)-Math.max(0,bounds(draft).x)),selection:window.getState().selected,query:window.getState().query,draft:window.getState().drafts['40']};
    });
    out.results.push({mode,width,height,...metrics,errors});
    if(width===390){await page.screenshot({path:path.join(__dirname,mode+'-390.png')});if(mode==='fixed')await page.screenshot({path:path.join(__dirname,'fixed-overflow-full.png'),fullPage:true});}
    await page.close();
   }
  }
  const p=await browser.newPage({viewport:{width:1280,height:900}});
  await p.goto('file://'+path.join(__dirname,'index.html')+'?mode=adaptive');
  await p.locator('#search').fill('設計');await p.locator('[data-id="40"]').click();await p.locator('#draft').fill('40草稿');
  const snap=async(name)=>out.continuity.push({name,...await p.evaluate(()=>({state:window.getState(),visible:{list:!document.querySelector('#listPane').hidden,detail:!document.querySelector('#detailPane').hidden},scrollTop:document.querySelector('#list').scrollTop,activeId:document.activeElement.id||document.activeElement.dataset.id||document.activeElement.tagName,actionValue:document.querySelector('#draft').value}))});
  await snap('desktop');
  await p.setViewportSize({width:390,height:844});await p.waitForTimeout(60);await snap('narrow detail');
  await p.locator('#back').click();await snap('narrow list restored');
  await p.locator('[data-id="42"]').click();await p.locator('#draft').fill('42草稿');await snap('narrow different item');
  await p.locator('#back').click();await p.locator('[data-id="40"]').click();await snap('narrow original draft');
  await p.setViewportSize({width:844,height:390});await p.waitForTimeout(60);await snap('landscape both');
  await p.setViewportSize({width:320,height:720});await p.waitForTimeout(60);await snap('small narrow detail');
  await p.locator('#save').click();await snap('explicit save');
  await p.setViewportSize({width:1440,height:900});await p.waitForTimeout(60);await snap('desktop after save');
  await p.locator('#search').focus();await p.setViewportSize({width:390,height:844});await p.waitForTimeout(60);await snap('desktop search intent narrowed');
  await p.close();
 }finally{await browser.close()}
 fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');
 console.log(out.results.map(r=>[r.mode,r.width,r.height,r.detailWidth,r.detailViewportWidth,r.bodyLines,r.textareaVisibleWidth,r.overflow]));
 console.log(out.continuity.map(x=>[x.name,x.state.selected,x.state.query,x.state.scroll,x.scrollTop,x.visible,x.actionValue,x.state.writeCount]));
})().catch(e=>{console.error(e);process.exitCode=1});
