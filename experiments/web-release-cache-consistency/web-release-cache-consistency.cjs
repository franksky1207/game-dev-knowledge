'use strict';
const {chromium}=require('playwright');
const http=require('node:http');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const modes=['mutable','purge','retain','wait','installfail'];
const release=Object.fromEntries(modes.map(m=>[m,1]));
const chunk=(m,v)=>m==='mutable'?'chunk.json':'chunk-v'+v+'.json';
function script(m,v) {
  // Each release installs into a distinct cache; fixtures intentionally vary activation/retention policy.
  const cache=m+'-v'+v;
  const files=['./index.html','./'+chunk(m,v)];
  return `
const version=${v}, name=${JSON.stringify(cache)}, prefix=${JSON.stringify(m+'-v')};
self.addEventListener('install',event=>event.waitUntil((async()=>{
  const cache=await caches.open(name);
  await cache.addAll(${JSON.stringify(files)});
  ${m==='wait'?'':'await self.skipWaiting();'}
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  ${m==='retain'?'':"for (const key of await caches.keys()) if(key.startsWith(prefix) && key!==name) await caches.delete(key);"}
  await clients.claim();
})()));
self.addEventListener('message',event=>event.ports[0]?.postMessage(version));
self.addEventListener('fetch',event=>{
  if(event.request.method!=='GET')return;
  event.respondWith((async()=>{
    const current=await caches.open(name);
    const hit=await current.match(event.request);
    if(hit)return hit;
    ${m==='retain'?"if(/chunk-v[0-9]+\\.json$/.test(new URL(event.request.url).pathname)){for(const key of await caches.keys())if(key.startsWith(prefix)){const previous=await (await caches.open(key)).match(event.request);if(previous)return previous;}}":''}
    try{return await fetch(event.request);}catch{return new Response('offline unavailable',{status:503});}
  })());
});`;
}
function serve(req,res){
  const [m,file]=req.url.split('?')[0].split('/').slice(1);
  if(!modes.includes(m)){res.writeHead(404);return res.end();}
  const v=release[m];
  res.setHeader('Cache-Control','no-store');
  if(file==='index.html'){
    res.setHeader('Content-Type','text/html; charset=utf-8');
    return res.end('<!doctype html><html><body data-version="'+v+'" data-chunk="'+chunk(m,v)+'">version '+v+'</body></html>');
  }
  if(file==='sw.js'){res.setHeader('Content-Type','text/javascript');return res.end(script(m,v));}
  if(file===chunk(m,v) && !(m==='installfail'&&v===2)){
    res.setHeader('Content-Type','application/json');return res.end(JSON.stringify({version:v}));
  }
  res.writeHead(404);res.end();
}
async function pageVersion(page){return page.locator('body').getAttribute('data-version').then(Number);}
async function readChunk(page){return page.evaluate(async()=>{const r=await fetch('./'+document.body.dataset.chunk);return {status:r.status,version:r.ok?(await r.json()).version:null};});}
async function controllerVersion(page){
  return page.evaluate(async()=>{
    if(!navigator.serviceWorker.controller)return null;
    return new Promise(resolve=>{
      const channel=new MessageChannel();
      const timer=setTimeout(()=>{channel.port1.close();resolve(null);},1000);
      channel.port1.onmessage=event=>{clearTimeout(timer);channel.port1.close();resolve(event.data);};
      navigator.serviceWorker.controller.postMessage('version',[channel.port2]);
    });
  });
}
async function until(fn,expected,tag){
  const end=Date.now()+10000;
  let actual;
  while(Date.now()<end){
    actual=await fn();if(actual===expected)return actual;
    await new Promise(r=>setTimeout(r,50));
  }
  throw Error(tag+' wanted '+expected+' got '+actual);
}
async function main(){
  const server=http.createServer(serve);
  let browser;
  try{
    await new Promise(r=>server.listen(0,'127.0.0.1',r));
    const origin='http://127.0.0.1:'+server.address().port;
    browser=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE||undefined,args:['--no-sandbox']});
    const result={browser:browser.version(),modes:{}};
    for(const m of modes){
      const ctx=await browser.newContext();
      try{
        const page=await ctx.newPage(),url=origin+'/'+m+'/index.html';
        await page.goto(url);
        await page.evaluate(async()=>{await navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'});await navigator.serviceWorker.ready;});
        await until(()=>controllerVersion(page),1,m+' initial control');
        const initial={shell:await pageVersion(page),controller:await controllerVersion(page),chunk:await readChunk(page)};
        assert.deepEqual(initial,{shell:1,controller:1,chunk:{status:200,version:1}});
        await page.evaluate(()=>{window.updatedController=false; navigator.serviceWorker.addEventListener("controllerchange",()=>{window.updatedController=true;},{once:true});});
        release[m]=2;
        const updateState=await page.evaluate(async()=>{
          const reg=await navigator.serviceWorker.getRegistration();
          return new Promise((resolve,reject)=>{
            const timer=setTimeout(()=>reject(Error('update timeout')),10000);
            function observe(){
              const w=reg.installing||reg.waiting;
              if(!w)return;
              const check=()=>{
                if(['installed','activated','redundant'].includes(w.state)){
                  clearTimeout(timer);resolve(w.state);
                }
              };
              w.addEventListener('statechange',check);check();
            }
            reg.addEventListener('updatefound',observe,{once:true});
            reg.update().then(observe,reject);
          });
        });
        const entry={initial};

        if(m==='wait'){
          assert.equal(updateState,'installed');
          entry.waiting=await page.evaluate(async()=>Boolean((await navigator.serviceWorker.getRegistration()).waiting));
          entry.oldWhileWaiting={shell:await pageVersion(page),controller:await controllerVersion(page),chunk:await readChunk(page)};
          assert.equal(entry.waiting,true);
          assert.deepEqual(entry.oldWhileWaiting,initial);
          await page.close();
          await new Promise(r=>setTimeout(r,500));
          // An already waiting worker receives activation once the old controlled page closes.
          const newPage=await ctx.newPage();
          // Poll with bounded fresh navigations; a navigation started while worker is still active might delay switch.
          await newPage.goto(origin+'/');
          await newPage.goto(url);
          await until(()=>controllerVersion(newPage),2,m+' new control');
          await newPage.reload();
          entry.fresh={shell:await pageVersion(newPage),controller:await controllerVersion(newPage),chunk:await readChunk(newPage)};
          assert.deepEqual(entry.fresh,{shell:2,controller:2,chunk:{status:200,version:2}});
        }else if(m==='installfail'){
          assert.equal(updateState,'redundant');
          entry.failedInstallState=updateState;
          entry.oldAfterFailure={shell:await pageVersion(page),controller:await controllerVersion(page),chunk:await readChunk(page)};
          assert.deepEqual(entry.oldAfterFailure,initial);
        }else{
          // Avoid repeatedly sending messages to the retiring worker while it drains events.
          await page.waitForFunction(()=>window.updatedController,{},{timeout:15000});
          await new Promise(r=>setTimeout(r,100));
          await until(()=>controllerVersion(page),2,m+' updated control');
          entry.oldAfterUpdate={shell:await pageVersion(page),controller:await controllerVersion(page),chunk:await readChunk(page)};
          const fresh=await ctx.newPage();await fresh.goto(url);
          entry.fresh={shell:await pageVersion(fresh),controller:await controllerVersion(fresh),chunk:await readChunk(fresh)};
          assert.deepEqual(entry.fresh,{shell:2,controller:2,chunk:{status:200,version:2}});
          await ctx.setOffline(true);
          entry.oldOffline=await readChunk(page);entry.freshOffline=await readChunk(fresh);
          await ctx.setOffline(false);
          assert.deepEqual(entry.freshOffline,{status:200,version:2});
          assert.deepEqual(entry.oldAfterUpdate,{shell:1,controller:2,chunk:m==='mutable'?{status:200,version:2}:m==='purge'?{status:404,version:null}:{status:200,version:1}});
          assert.deepEqual(entry.oldOffline,m==='mutable'?{status:200,version:2}:m==='purge'?{status:503,version:null}:{status:200,version:1});
        }
        result.modes[m]=entry;
      }finally{await ctx.close();}
    }
    await fs.writeFile(process.argv[2]||'web-release-cache-consistency.results.json',JSON.stringify(result,null,2)+'\n');
    console.log(JSON.stringify(result,null,2));
  }finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
