const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',headless:true,args:['--no-sandbox']});
 const results=[];
 for(const viewport of [{width:390,height:844},{width:844,height:390},{width:1280,height:900}])
 for(const mode of ['anchor','context']){
 const p=await b.newPage({viewport});
 await p.setContent(`<!doctype html><meta name=viewport content="width=device-width, initial-scale=1"><style>body{font:16px system-ui;margin:0 16px}header{position:sticky;top:0;background:#25364b;color:white;padding:14px;height:24px;z-index:2}label{font-size:19px;font-weight:bold;display:block;scroll-margin-top:64px}input{display:block;width:min(100%,380px);height:32px}#hint,#error{margin:5px 0}#error{color:#a40000}input:focus{outline:3px solid #136a5e}.space{height:1200px}</style><header>作者工具</header><main><div role=alert>請檢查一項資料：<a id=summary href="#answer">題目名稱需要至少兩個字</a></div><div class=space></div><label id=label for=answer>要顯示給學生的題目名稱</label><p id=hint>請使用學生熟悉的名稱</p><p id=error>至少輸入兩個字</p><input id=answer value="數" aria-invalid=true aria-describedby="hint error"><div class=space></div></main><script>if("${mode}"==="context")summary.addEventListener("click",e=>{e.preventDefault();label.scrollIntoView({block:"start"});answer.focus({preventScroll:true});});</script>`);
 await p.locator('#summary').click();await p.waitForTimeout(100);
 const state=await p.evaluate(()=>{
 const rect=e=>{const r=e.getBoundingClientRect();return {top:r.top,bottom:r.bottom}};
 const label=document.querySelector('#label'),error=document.querySelector('#error'),input=document.querySelector('#answer'),header=document.querySelector('header');
 const edges={label:rect(label),error:rect(error),input:rect(input),header:rect(header)};
 return {edges,active:document.activeElement.id,value:input.value,visible:Object.fromEntries(['label','error','input'].map(k=>[k,edges[k].top>=edges.header.bottom && edges[k].bottom<=innerHeight])),scroll:scrollY}
 });
 await p.screenshot({path:`${viewport.width}-${mode}.png`});
 results.push({viewport,mode,state});await p.close()
 }
 fs.writeFileSync('results.json',JSON.stringify({browser:b.version(),results},null,2));console.log(JSON.stringify(results,null,2));await b.close()
})().catch(e=>{console.error(e);process.exit(1)})
