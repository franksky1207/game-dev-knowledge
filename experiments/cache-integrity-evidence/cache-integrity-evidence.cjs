'use strict';
const http=require('node:http'), assert=require('node:assert/strict'), fs=require('node:fs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const server=http.createServer((req,res)=>{
  if(req.url==='/missing'){res.writeHead(404);return res.end('missing');}
  res.writeHead(200,{'Content-Type':'text/html','Cache-Control':'no-store'});res.end('fixture');
});
(async()=>{
let browser;
try {
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const origin='http://127.0.0.1:'+server.address().port;
browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_EXECUTABLE});
const ctx=await browser.newContext(), page=await ctx.newPage();
await page.goto(origin+'/app-a/');
const init=await page.evaluate(async()=>{
  const cache=await caches.open('fixture:shared'), sibling=await caches.open('fixture:other');
  const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
  const manifest=[];
  for(let i=0;i<48;i++){
    const b=new Uint8Array(256*1024); b.fill(i+1);
    const hash=await sha(b), key='/content/'+hash;
    await cache.put(key,new Response(b,{headers:{'Content-Length':String(b.length)}}));
    manifest.push({key,hash,bytes:b.length});
  }
  await sibling.put('/save',new Response('important'));
  const db=await new Promise((resolve,reject)=>{const rq=indexedDB.open('fixture:ledger',1);rq.onupgradeneeded=()=>rq.result.createObjectStore('meta');rq.onsuccess=()=>resolve(rq.result);rq.onerror=()=>reject(rq.error);});
  await new Promise((resolve,reject)=>{const tx=db.transaction('meta','readwrite',{durability:'strict'});tx.oncomplete=resolve;tx.onabort=()=>reject(tx.error);tx.objectStore('meta').put({release:'v1',manifest,verified:true},'active');});
  db.close();return {manifest,persisted:await navigator.storage.persisted(),estimate:await navigator.storage.estimate()};
});
const independent=await browser.newContext(), other=await independent.newPage();await other.goto(origin+'/app-b/');
assert.equal(await other.evaluate(async()=>await caches.has('fixture:shared')),false);
await independent.close();
const page2=await ctx.newPage();await page2.goto(origin+'/app-b/');
const verify=async()=>page2.evaluate(async manifest=>{
 const t0=performance.now(); const db=await new Promise((resolve,reject)=>{const rq=indexedDB.open('fixture:ledger');rq.onsuccess=()=>resolve(rq.result);rq.onerror=()=>reject(rq.error);});
 const ledger=await new Promise((resolve,reject)=>{const rq=db.transaction('meta').objectStore('meta').get('active');rq.onsuccess=()=>resolve(rq.result);rq.onerror=()=>reject(rq.error);});db.close();
 const cache=await caches.open('fixture:shared'), now=performance.now.bind(performance);
 const ledgerOnly=ledger.verified && ledger.manifest.length===manifest.length, ledgerMs=now()-t0;
 const t1=now(), keys=new Set((await cache.keys()).map(r=>new URL(r.url).pathname)), missing=manifest.filter(m=>!keys.has(m.key)).length, keyMs=now()-t1;
 const t2=now(); let bad=0, bytes=0;
 for(const m of manifest){const r=await cache.match(m.key);if(!r){bad++;continue;}const b=await r.arrayBuffer();bytes+=b.byteLength;
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');if(hash!==m.hash||b.byteLength!==m.bytes)bad++;
 }
 return {ledgerOnly,ledgerMs,keyMs,keyCount:keys.size,missing,fullMs:now()-t2,bad,bytes,estimate:await navigator.storage.estimate()};
},init.manifest);
const intact=await verify();assert.equal(intact.bad,0);
await page.evaluate(async m=>{const cache=await caches.open('fixture:shared');await cache.put(m.key,new Response(new Uint8Array(m.bytes),{headers:{'Content-Length':String(m.bytes)}}));},init.manifest[0]);
const corrupted=await verify();assert.equal(corrupted.bad,1);assert.equal(corrupted.missing,0);assert.equal(corrupted.ledgerOnly,true);
await page.evaluate(async k=>(await caches.open('fixture:shared')).delete(k),init.manifest[1].key);
const absent=await verify();assert.equal(absent.bad,2);assert.equal(absent.missing,1);assert.equal(absent.ledgerOnly,true);
const batch=await page.evaluate(async()=>{
 const c=await caches.open('fixture:stage');await c.put('/old',new Response('old'));
 let error;try{await c.addAll(['/good','/missing'])}catch(e){error=e.name;}
 return {error,keys:(await c.keys()).map(k=>new URL(k.url).pathname),sibling:await (await (await caches.open('fixture:other')).match('/save')).text()};
});
assert.deepEqual(batch.keys,['/old']);assert.equal(batch.sibling,'important');
await page.evaluate(async()=>{await caches.delete('fixture:shared');});
const deleted=await verify();assert.equal(deleted.bad,48);assert.equal(deleted.ledgerOnly,true);
const out={environment:{browser:browser.version(),node:process.version,playwright:require((process.env.PLAYWRIGHT_MODULE || 'playwright')+'/package.json').version},scope:{count:init.manifest.length,payloadBytes:init.manifest.reduce((s,m)=>s+m.bytes,0),persisted:init.persisted,initialEstimate:init.estimate},intact,corrupted,absent,batch,deleted};
fs.writeFileSync(process.argv[2]||'cache-integrity-evidence.results.json',JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out,null,2));
await ctx.close();
}finally{if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
