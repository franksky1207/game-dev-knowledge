// Uses existing Playwright installation and explicit Chromium executable. Isolated file:// context.
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
(async()=>{
 const exe=process.env.CHROME_EXECUTABLE;
 if(!exe)throw Error('Set CHROME_EXECUTABLE to existing Chromium/headless shell');
 const browser=await chromium.launch({executablePath:exe,headless:true,args:['--disable-gpu']});
 try{
  const cases=[];
  const methods=['full-redraw','viewport-cull','world-cache','tile-cache'];
  const html=pathToFileURL(path.join(__dirname,'chunk-cache.html')).href;
  const errors=[];
  for(const [w,h] of [[640,360],[390,844]])for(const scenario of ['camera-sweep','jump+edits']){
    const context=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1});
    const page=await context.newPage();page.on('pageerror',e=>errors.push(String(e)));
    try {
      await page.goto(html);
      const validation=await page.evaluate(({w,h,scenario})=>testAPI.assertPixelEquality(w,h,scenario),{w,h,scenario});
      // Fresh page isolates measurement canvas from validation readback.
      await page.reload();
      const measurements={};
      for(let rep=0;rep<2;rep++){
       // Reverse order on second pass to reduce fixed-order bias.
       for(const method of rep===0?methods:[...methods].reverse()){
         (measurements[method]??=[]).push(await page.evaluate(({method,w,h,scenario})=>testAPI.benchmark(method,w,h,scenario),{method,w,h,scenario}));
       }
      }
      cases.push({viewport:[w,h],scenario,validation,measurements});
      console.error('completed',w,h,scenario);
      if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({version:1,browser:browser.version(),flags:['--disable-gpu'],headless:true,settings:{world:[2048,2048],rects:4800,tile:256,maxTiles:24,frames:96,warmup:12,repeats:2,DPR:1},errors,cases},null,2)+'\n');
    }finally{await context.close();}
  }
  if(errors.length)throw Error(errors.join('\n'));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
