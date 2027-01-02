// Original local synthetic browser fixture. No external site, bundler, SW or formal application.
const http = require('node:http');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'playwright');
const {version}=require((process.env.PLAYWRIGHT_PATH||'playwright')+'/package.json');
const js='text/javascript; charset=utf-8', json='application/json; charset=utf-8', css='text/css; charset=utf-8', svg='image/svg+xml';
const shared='export const marker = "SHARED";\n';
const icon=(color)=>`<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><rect width="16" height="16" fill="${color}"/></svg>`;
const entries=new Map(Object.entries({
 '/demo/': ['text/html; charset=utf-8',`<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="style/main.css"><div id="hero">fixture</div><img id="dpr" src="media/small.svg" srcset="media/small.svg 1x, media/large.svg 2x" alt="resolution"><output id="state">loading</output><button id="go">Advanced</button><script type="module" src="main.mjs"></script>`],
 '/demo/main.mjs':[js,`import {join} from './common.mjs';
 const state=document.querySelector('#state'), button=document.querySelector('#go');
 let data = await fetch(new URL('./data/rules.json?variant=lite',import.meta.url));
 let source = await fetch(new URL('./data/source.txt',import.meta.url));
 if (!data.ok || !source.ok) throw new Error('missing startup data');
 const rule=(await data.json()).variant, original=(await source.text()).includes('SHARED');
 state.textContent=join(rule,original?'source':'invalid');
 button.addEventListener('click', async()=>{state.textContent='starting'; try{
 const mode='advanced'; const module=await import(new URL('./modes/'+mode+'.mjs',import.meta.url));
 state.textContent=await module.run();
 }catch(e){state.textContent='failed:'+e.name}});`],
 '/demo/common.mjs':[js,`export const join=(a,b)=>a+':'+b;`],
 '/demo/style/main.css':[css,`@import url('base.css'); #hero{width:32px;height:32px;background-image:url('../media/hero.svg');}`],
 '/demo/style/base.css':[css,`body{color:rgb(11,22,33)}`],
 '/demo/media/hero.svg':[svg,icon('#fcf')],
 '/demo/media/small.svg':[svg,icon('#f00')],
 '/demo/media/large.svg':[svg,icon('#00f')],
 // Put text alias before JS alias so a flawed content-only Response store remembers the wrong MIME.
 '/demo/data/source.txt':['text/plain; charset=utf-8',shared],
 '/demo/data/rules.json?variant=lite':[json,JSON.stringify({variant:'lite'})],
 '/demo/data/rules.json?variant=rich':[json,JSON.stringify({variant:'rich'})],
 '/demo/modes/advanced.mjs':[js,`import {marker} from './shared.mjs';
 export function run(){return new Promise((resolve,reject)=>{const worker=new Worker(new URL('../workers/job.mjs',import.meta.url),{type:'module'});worker.onmessage=(e)=>{worker.terminate(); if (e.data.startsWith('bad')) reject(new Error(e.data)); else resolve(marker+':'+e.data)};worker.onerror=()=>{worker.terminate();reject(new Error('worker'))}})}`],
 '/demo/modes/shared.mjs':[js,shared],
 '/demo/workers/job.mjs':[js,`import {format} from './helper.mjs';
 try{const response=await fetch(new URL('../data/rules.json?variant=rich',import.meta.url)); if(!response.ok) throw new Error('fetch'); const value=(await response.json()).variant;self.postMessage(format(value));}catch(e){self.postMessage('bad:'+e.name)}`],
 '/demo/workers/helper.mjs':[js,`export const format = (x)=>x;`],
 '/demo/source/unused.txt':['text/plain; charset=utf-8','unused raw author notes']
}));
const hash=(s)=>crypto.createHash('sha256').update(s).digest('hex');
const graph=new Map(Object.entries({
 '/demo/':[ './main.mjs','./style/main.css','./media/small.svg','./media/large.svg'],
 '/demo/main.mjs':['./common.mjs','./data/source.txt','./data/rules.json?variant=lite','./modes/advanced.mjs'],
 '/demo/style/main.css':['./base.css','../media/hero.svg'],
 '/demo/modes/advanced.mjs':['./shared.mjs','../workers/job.mjs'],
 '/demo/workers/job.mjs':['./helper.mjs','../data/rules.json?variant=rich']
}));
// This is explicit synthetic declaration; not inference from arbitrary JS source strings.
function resolve(parent,ref){const url=new URL(ref,'https://fixture.invalid'+parent);assert.equal(url.origin,'https://fixture.invalid');assert.ok(url.pathname.startsWith('/demo/'));return url.pathname+url.search;}
function closure(root,edges=graph){const out=new Set(),todo=[root];while(todo.length){const path=todo.pop();if(out.has(path))continue; if(!entries.has(path))throw new Error('unlisted required resource: '+path);out.add(path);for(const ref of edges.get(path)||[])todo.push(resolve(path,ref));}return out;}
function manifest(allowed){return [...allowed].sort().map(path=>{const [mime,body]=entries.get(path);return{path,mime,hash:hash(body),bytes:Buffer.byteLength(body)};});}
let allow=new Set(entries.keys()), mimeMode='alias', queryMode='exact', log=[];
const firstMime=new Map();for(const [_,[m,b]] of entries)if(!firstMime.has(hash(b)))firstMime.set(hash(b),m);
const server=http.createServer((req,res)=>{
 let url=new URL(req.url,'http://localhost'); let key=url.pathname+url.search;
 const requestedKey=key;
 // Deliberately wrong cache-key model: remove variant query, choose first representative.
 if(queryMode==='drop'&&url.pathname==='/demo/data/rules.json')key='/demo/data/rules.json?variant=lite';
 if(!allow.has(key)||!entries.has(key)){log.push({requested:requestedKey,served:null,status:404});res.writeHead(404,{'Cache-Control':'no-store','Content-Type':'text/plain'});res.end('missing declared package entry');return;}
 const [aliasMime,content]=entries.get(key),mime=mimeMode==='hash-first'?firstMime.get(hash(content)):aliasMime;
 log.push({requested:requestedKey,served:key,status:200,mime,hash:hash(content)});
 res.writeHead(200,{'Content-Type':mime,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(content);
});
async function scenario(browser,allowed,{dpr=1,advanced=false,mime='alias',query='exact'}={}){
 allow=new Set(allowed);mimeMode=mime;queryMode=query;log=[];
 const context=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:dpr});
 const p=await context.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.name));
 try{
  await p.goto(`http://127.0.0.1:${server.address().port}/demo/`,{waitUntil:'networkidle'});
  await p.waitForFunction(()=>document.querySelector('#state').textContent!=='loading',{},{timeout:6000});
  const initial=await p.locator('#state').textContent();
  // Browser verifies actual srcset selection and image decodability, not merely request existence.
  const image=await p.locator('#dpr').evaluate(i=>({path:new URL(i.currentSrc).pathname,decoded:i.complete&&i.naturalWidth>0}));
  const color=await p.locator('body').evaluate(el=>getComputedStyle(el).color);
  let final=initial;
  if(advanced){await p.locator('#go').click();await p.waitForFunction(()=>document.querySelector('#state').textContent!=='starting',{},{timeout:6000});final=await p.locator('#state').textContent();await p.waitForLoadState('networkidle');}
  return {initial,final,image,color,pageErrors:errors,requests:log.filter(x=>x.requested!='/favicon.ico').sort((a,b)=>a.requested.localeCompare(b.requested))};
 }finally{await context.close();}
}
(async()=>{await new Promise((resolve,reject)=>{server.listen(0,'127.0.0.1',resolve);server.on('error',reject)});
const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});try{
 const full=closure('/demo/');assert.equal(full.size,15);assert.ok(!full.has('/demo/source/unused.txt'));
 const wrong=new Map(graph);wrong.set('/demo/main.mjs',[...wrong.get('/demo/main.mjs'),'./missing.mjs']);let missingRejected=false;try{closure('/demo/',wrong)}catch(e){missingRejected=e.message.includes('/demo/missing.mjs')}assert.ok(missingRejected);
 const warm=await scenario(browser,entries.keys());assert.equal(warm.initial,'lite:source');assert.ok(warm.image.decoded);assert.equal(warm.color,'rgb(11, 22, 33)');
 const observed=new Set(warm.requests.filter(x=>x.status===200).map(x=>x.requested));
 const naive=await scenario(browser,observed,{dpr:2,advanced:true});assert.equal(naive.initial,'lite:source');assert.match(naive.final,/^failed:/);assert.equal(naive.image.decoded,false);
 const covered=await scenario(browser,full,{dpr:2,advanced:true});assert.equal(covered.final,'SHARED:rich');assert.ok(covered.image.decoded);assert.equal(covered.image.path,'/demo/media/large.svg');assert.ok(covered.requests.every(x=>x.status===200));
 const mimeWrong=await scenario(browser,full,{advanced:true,mime:'hash-first'});assert.match(mimeWrong.final,/^failed:/);assert.equal(mimeWrong.requests.find(x=>x.requested==='/demo/modes/shared.mjs').mime,'text/plain; charset=utf-8');assert.ok(mimeWrong.requests.every(x=>x.status===200));
 const queryWrong=await scenario(browser,full,{advanced:true,query:'drop'});assert.equal(queryWrong.final,'SHARED:lite');assert.ok(queryWrong.requests.every(x=>x.status===200));
 const m=manifest(full);const unique=new Map(m.map(x=>[x.hash,x.bytes]));
 console.log(JSON.stringify({runtime:{node:process.version,playwright:version,chromium:browser.version()},scope:'localhost synthetic explicit closure; package allow-list simulation, not real SW/offline',
 declared:{logical:m.length,uniqueHashes:unique.size,bytes:m.reduce((s,x)=>s+x.bytes,0),uniqueBytes:[...unique.values()].reduce((s,x)=>s+x,0),excluded:['/demo/source/unused.txt'],missingRejected,manifest:m},
 observedWarmup:{seen:observed.size,missing:[...full].filter(x=>!observed.has(x)).sort(),run:warm},observedOnlyReplay:naive,fullClosureRun:covered,mimeDedupWrong:mimeWrong,queryStripWrong:queryWrong},null,2));
}finally{await browser.close();await new Promise(r=>server.close(r))}})().catch(e=>{console.error(e);server.close();process.exitCode=1});
