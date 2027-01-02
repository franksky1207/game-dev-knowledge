const {chromium}=require('playwright');const fs=require('node:fs'),path=require('node:path');
const modes=['automatic','after-click','transform','resize','stable','transform-pure','resize-pure'];
function cls(entries){
 let max=0, sum=0,start=null,last=null;
 for(const e of entries.filter(x=>!x.hadRecentInput)){if(start===null||e.t-last>=1000||e.t-start>=5000){start=e.t;sum=0}sum+=e.value;last=e.t;max=Math.max(max,sum)}return max;
}
(async()=>{
const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:['--no-sandbox']});const out={browser:browser.version(),results:[]};
try{
for(const [width,height] of [[320,720],[390,844],[844,390],[1280,900]])for(const mode of modes){
 const p=await browser.newPage({viewport:{width,height}});let errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('file://'+path.join(__dirname,'index.html')+'?mode='+mode);
 await p.waitForTimeout(110);
 await p.evaluate(()=>window.reset());
 const before=await p.evaluate(()=>window.read());
 if(mode==='after-click')await p.locator('#change').click();else await p.evaluate(()=>window.change());
 await p.waitForTimeout(110);
 const after=await p.evaluate(()=>window.read());
 const result={width,height,mode,before:before.rect,after:after.rect,visualDy:after.rect.y-before.rect.y,flowDy:after.flowTop-before.flowTop,flowHeightDelta:after.flowHeight-before.flowHeight,areaDelta:after.rect.w*after.rect.h-before.rect.w*before.rect.h,entries:after.entries,cls:cls(after.entries),errors};
 out.results.push(result);
 if(width===390&&['after-click','resize-pure','stable'].includes(mode))await p.screenshot({path:path.join(__dirname,mode+'.png')});
 await p.close();
}
}finally{await browser.close()}
fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');console.log(out.results.map(x=>[x.width,x.mode,x.visualDy,x.flowDy,x.flowHeightDelta,x.entries.length,x.entries.map(e=>e.hadRecentInput),x.cls,x.errors.length]));
})().catch(e=>{console.error(e);process.exitCode=1});
