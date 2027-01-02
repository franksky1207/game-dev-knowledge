const http=require('node:http'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fixture=`<!doctype html><meta charset="utf-8"><button id="export">Export</button><input type="file" id="file"><p id="status"></p><script>
const dbPromise=new Promise((resolve,reject)=>{const r=indexedDB.open('app-doc',1);r.onupgradeneeded=()=>{for(const n of ['documents','receipts'])r.result.createObjectStore(n)};r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)});
const stores=['documents','receipts'];
function req(r){return new Promise((resolve,reject)=>{r.onsuccess=()=>resolve(r.result??null);r.onerror=()=>reject(r.error)})}
function done(t){return new Promise((resolve,reject)=>{t.oncomplete=resolve;t.onabort=()=>reject(t.error||Error('abort'))})}
async function snapshot(){const db=await dbPromise,t=db.transaction(stores),complete=done(t);const [document,receipt]=await Promise.all([req(t.objectStore('documents').get('main')),req(t.objectStore('receipts').get('last'))]);await complete;return {document,receipt};}
async function replace(s,expected,abort=false){
 const db=await dbPromise;return new Promise((resolve,reject)=>{
 const tx=db.transaction(stores,'readwrite',{durability:'strict'}), d=tx.objectStore('documents'),r=tx.objectStore('receipts');let refusal='abort';
 tx.oncomplete=()=>resolve('committed');tx.onabort=()=>resolve(refusal);tx.onerror=()=>{};
 const old=d.get('main');old.onsuccess=()=>{if((old.result?.revision??0)!==expected){refusal='changed-since-preview';tx.abort();return}
 const put=d.put(s.document,'main');put.onsuccess=()=>{if(abort){refusal='injected-transaction-abort';tx.abort();return}r.put(s.receipt,'last');};
 };
 });
}
async function hash(text){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text))),v=>v.toString(16).padStart(2,'0')).join('')}
async function makePackage(s){const payload=JSON.stringify(s);return JSON.stringify({format:'test-doc-v1',hash:await hash(payload),payload})}
async function inspect(text){
 const pkg=JSON.parse(text);if(pkg.format!=='test-doc-v1'||typeof pkg.payload!=='string'||await hash(pkg.payload)!==pkg.hash)throw Error('bad-package');
 const s=JSON.parse(pkg.payload);if(!s.document||!s.receipt||s.document.revision!==s.receipt.revision||!Number.isSafeInteger(s.document.revision))throw Error('inconsistent-snapshot');return s;
}
let incoming;
document.querySelector('#file').onchange=async event=>{try{incoming=await inspect(await event.target.files[0].text());document.querySelector('#status').textContent='verified';}catch(e){incoming=null;document.querySelector('#status').textContent=e.message;}};
async function restore(expected,abort=false){if(!incoming)return 'no-valid-package';return replace(incoming,expected,abort);}
document.querySelector('#export').onclick=async()=>{const text=await makePackage(await snapshot());const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([text],{type:'application/json'}));link.download='test-backup.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000)};
</script>`;
const server=http.createServer((req,res)=>{res.writeHead(200,{'Content-Type':'text/html','Cache-Control':'no-store'});res.end(fixture)});
(async()=>{let b;const temp=fs.mkdtempSync(path.join(os.tmpdir(),'backup-test-'));try{
await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
b=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE,headless:true});const ctx=await b.newContext({acceptDownloads:true}),p=await ctx.newPage(),peer=await ctx.newPage();
await p.goto(origin);await peer.goto(origin);
const original={document:{revision:1,text:'original'},receipt:{revision:1,id:'r1'}},updated={document:{revision:2,text:'new edit'},receipt:{revision:2,id:'r2'}};
assert.equal(await p.evaluate(s=>replace(s,0),original),'committed');
// Demonstrate separate reads' invalid mixed snapshot after a legal concurrent update.
let before=await p.evaluate(snapshot=>window.snapshot().then(s=>s.document));
assert.equal(await peer.evaluate(s=>replace(s,1),updated),'committed');
let after=await p.evaluate(()=>window.snapshot().then(s=>s.receipt));
assert.notEqual(before.revision,after.revision);
let oldAttempt=await p.evaluate(async ({before,after})=>{try{await inspect(await makePackage({document:before,receipt:after}));return 'accepted'}catch(e){return e.message}},{before,after});
assert.equal(oldAttempt,'inconsistent-snapshot');
const task=p.waitForEvent('download');await p.locator('#export').click();const download=await task;
const file=path.join(temp,'backup.json');await download.saveAs(file);const actual=fs.readFileSync(file,'utf8');
assert.equal(JSON.parse(JSON.parse(actual).payload).document.revision,2);
const corrupt=path.join(temp,'corrupt.json');fs.writeFileSync(corrupt,actual.replace('new edit','bad edit'));
await ctx.close(); // entire prior browser storage context gone; external backup file remains.
const dest=await b.newContext(),q=await dest.newPage(),writer=await dest.newPage();
await q.goto(origin);await writer.goto(origin);
const empty=await q.evaluate(()=>snapshot());assert.equal(empty.document,null);assert.equal(empty.receipt,null);
await q.locator('#file').setInputFiles(corrupt);await q.waitForFunction(()=>document.querySelector('#status').textContent==='bad-package');
const rejectCorrupt=await q.evaluate(()=>restore(0));assert.equal(rejectCorrupt,'no-valid-package');assert.deepEqual(await q.evaluate(()=>snapshot()),empty);
await q.locator('#file').setInputFiles(file);await q.waitForFunction(()=>document.querySelector('#status').textContent==='verified');
const fail=await q.evaluate(()=>restore(0,true));assert.equal(fail,'injected-transaction-abort');assert.deepEqual(await q.evaluate(()=>snapshot()),empty);
const success=await q.evaluate(()=>restore(0));assert.equal(success,'committed');await q.reload();assert.deepEqual(await q.evaluate(()=>snapshot()),updated);
await q.locator('#file').setInputFiles(file);await q.waitForFunction(()=>document.querySelector('#status').textContent==='verified');
const current={document:{revision:3,text:'later edit'},receipt:{revision:3,id:'r3'}};
assert.equal(await writer.evaluate(s=>replace(s,2),current),'committed');
const conflict=await q.evaluate(()=>restore(2));assert.equal(conflict,'changed-since-preview');assert.deepEqual(await q.evaluate(()=>snapshot()),current);
const out={browser:b.version(),downloadName:download.suggestedFilename(),bytes:Buffer.byteLength(actual),mixedSnapshot:[before.revision,after.revision],mixedRejected:oldAttempt,freshContext:empty,corrupt:rejectCorrupt,abort:fail,restoredOnReload:updated,staleRestore:conflict,preservedCurrent:current};
fs.writeFileSync(process.argv[2]||'web-origin-recovery.results.json',JSON.stringify(out,null,2)+'\n');console.log(out);await dest.close();
}finally{if(b)await b.close();server.close();fs.rmSync(temp,{recursive:true,force:true});}})().catch(e=>{console.error(e);process.exitCode=1});
