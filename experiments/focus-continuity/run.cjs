const { chromium } = require('playwright');
const path=require('node:path');
const fs=require('node:fs');
const chrome = process.env.CHROME_PATH || undefined;
const sizes=[[1280,900],[1440,900],[390,844],[320,720],[844,390],[1024,360]];
(async()=>{const browser=await chromium.launch({headless:true,...(chrome?{executablePath:chrome}:{}),args:['--no-sandbox']}); const out={browser:browser.version(),environment:'Chromium headless; keyboard automation (not human/screen-reader/mobile hardware)',results:[]};
try {for(const [width,height] of sizes)for(const mode of ['native','index','identity']){
 const page=await browser.newPage({viewport:{width,height}});
 const errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.goto('file://'+path.join(__dirname,'index.html')+'?mode='+mode);
 const focus=()=>page.evaluate(()=>document.activeElement.dataset.id||document.activeElement.id||document.activeElement.tagName);
 const getFirst=()=>page.locator('#collection button').first();
 const row={width,height,mode,errors};
 await page.locator('#filter').focus();
 let count=0;for(let i=0;i<60;i++){await page.keyboard.press('Tab');count++;if(await focus()==='after')break;}
 row.tabsFromHeaderToNextFunction=count;
 await page.locator('[data-id="24"]').focus();
 await page.keyboard.press('Enter');
 row.modalFocus=await focus();
 // Native showModal Escape must only close current modal; restore still-existing opener.
 await page.keyboard.press('Escape');await page.waitForFunction(()=>!document.querySelector('dialog').open);
 await page.waitForTimeout(30);row.escapeReturns=await focus();
 await page.locator('[data-id="24"]').focus();
 await page.keyboard.press('Enter');
 await page.locator('#reorder').click();
 await page.waitForTimeout(30);row.reorderReturns=await focus();
 await page.locator('[data-id="24"]').focus();await page.keyboard.press('Enter');
 await page.locator('#remove').click();await page.waitForTimeout(30);row.removeReturns=await focus();
 // current order descending, so 24's next displayed neighbor is 23
 await page.locator('#filter').focus();
 await page.keyboard.press('Enter');
 await page.keyboard.press('Tab');
 row.filterReentry=await focus();
 if(mode!=='native'){await page.keyboard.press('End');row.endFocus=await focus();}
 const flags=await page.evaluate(()=>{let e=document.activeElement,r=e.getBoundingClientRect(),c=document.querySelector('#collection').getBoundingClientRect();return {focusWithinCollection:document.querySelector('#collection').contains(e),focusVisibleWithinViewport:r.top>=0&&r.bottom<=innerHeight&&r.top>=c.top&&r.bottom<=c.bottom,rootOverflow:document.documentElement.scrollWidth>innerWidth}});
 row.finalGeometry=flags;
 if(mode==='identity'&&width===390&&height===844)await page.screenshot({path:path.join(__dirname,'preview.png')});
 await page.close();out.results.push(row);
}
}finally{await browser.close()}
fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');
console.log(JSON.stringify(out,null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
