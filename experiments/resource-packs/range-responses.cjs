'use strict';
const http=require('node:http'), assert=require('node:assert/strict'), fs=require('node:fs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
let version=1; const server=http.createServer((req,res)=>{
 if(req.url==='/upgrade'){version=2;res.end('done');return;}
 if(req.url!=='/pack'){res.writeHead(200,{'Content-Type':'text/html'});res.end('fixture');return;}
 const bytes=Buffer.from(version===1?'ABCDEFGH':'abcdefgh'), etag='"v'+version+'"';
 const range=req.headers.range, ifRange=req.headers['if-range'];const headers={'Content-Type':'application/octet-stream','Cache-Control':'no-store','ETag':etag,'Accept-Ranges':'bytes'};
 if(range && (!ifRange||ifRange===etag)) {
   const match=/^bytes=(\d+)-(\d*)$/.exec(range);
   if(match&&Number(match[1])<bytes.length){const start=Number(match[1]),end=match[2]?Math.min(Number(match[2]),bytes.length-1):bytes.length-1;if(end>=start){res.writeHead(206,{...headers,'Content-Range':`bytes ${start}-${end}/${bytes.length}`});res.end(bytes.subarray(start,end+1));return;}}
   res.writeHead(416,{...headers,'Content-Range':'bytes */'+bytes.length});res.end();return;
 }
 res.writeHead(200,headers);res.end(bytes);
});
(async()=>{let browser;try{
await new Promise(r=>server.listen(0,'127.0.0.1',r));browser=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE,headless:true});
const page=await browser.newPage();await page.goto('http://127.0.0.1:'+server.address().port);
const out=await page.evaluate(async()=>{
 const get=async headers=>{const response=await fetch('/pack',{headers});return {status:response.status,etag:response.headers.get('etag'),contentRange:response.headers.get('content-range'),body:await response.text()}};
 const first=await get({Range:'bytes=0-3'});
 const c=await caches.open('fixture:range');let partialCacheError;
 try{await c.put('/partial',await fetch('/pack',{headers:{Range:'bytes=0-3'}}));}catch(e){partialCacheError=e.name}
 const same=await get({Range:'bytes=4-', 'If-Range':first.etag});
 await fetch('/upgrade');
 const changed=await get({Range:'bytes=4-', 'If-Range':first.etag});
 const noValidator=await get({Range:'bytes=4-'});
 const invalid=await get({Range:'bytes=80-'});
 return {first,same,changed,noValidator,invalid,partialCacheError,partialPresent:!!(await c.match('/partial')),unsafeConcatenation:first.body+noValidator.body};
});
assert.equal(out.first.status,206);assert.equal(out.same.body,'EFGH');assert.equal(out.changed.status,200);assert.equal(out.changed.body,'abcdefgh');assert.equal(out.invalid.status,416);assert.equal(out.partialCacheError,'TypeError');assert.equal(out.partialPresent,false);assert.equal(out.unsafeConcatenation,'ABCDefgh');
fs.writeFileSync(process.argv[2]||'range-responses.results.json',JSON.stringify({browser:browser.version(),...out},null,2)+'\n');console.log(out);
}finally{if(browser)await browser.close();server.close();}})().catch(e=>{console.error(e);process.exitCode=1});
