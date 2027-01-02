const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs');const http=require('node:http');const assert=require('node:assert/strict');
(async()=>{
const server=http.createServer((req,res)=>{res.end('<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><main id=app></main>')});await new Promise(r=>server.listen(0,'127.0.0.1',r));
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',headless:true,args:['--no-sandbox']});const records=[];
for(const viewport of [{width:390,height:844},{width:844,height:390}])
for(const mode of ['pixel','anchor'])for(const remove of [false,true]){
 const p=await b.newPage({viewport});await p.goto('http://127.0.0.1:'+server.address().port+'/');
 await p.addStyleTag({content:'body{font:16px system-ui;margin:12px}#scroll{height:calc(100vh - 64px);border:1px solid #888;overflow:auto}button.row{display:block;width:100%;height:62px;margin:0;text-align:left;border:0;border-bottom:1px solid #aaa;padding:12px;background:#f9f8f4;font:inherit}button[data-id="item-20"]{background:#cce3cf}button[data-id="item-21"]{background:#e3e2c6}#message{height:24px;color:#8b3100}'});
 await p.evaluate(({mode,remove})=>{
 let rows=Array.from({length:60},(_,i)=>'item-'+(i+1));let saved=null,returnId=null;
 history.scrollRestoration='manual';history.replaceState({page:'list'},'','?page=list');
 function capture(sc,target){return {pixel:sc.scrollTop,id:target.dataset.id,delta:target.getBoundingClientRect().top-sc.getBoundingClientRect().top,after:target.nextElementSibling?.dataset.id??null}}
 function showList(restoring=false){app.innerHTML='<div id="message"></div><div id="scroll"></div>';for(const id of rows){const btn=document.createElement('button');btn.className='row';btn.dataset.id=id;btn.textContent=(id.startsWith('item-')?'原項目 ':'新增項目 ')+id.split('-')[1];btn.onclick=()=>{saved=capture(scrollBox(),btn);history.pushState({page:'details',id},'', '?page=details&item='+id);showDetails(id)};scrollBox().append(btn)}
 if(!restoring)return;const sc=scrollBox();if(mode==='pixel'){sc.scrollTop=saved.pixel;return;}let el=sc.querySelector('[data-id="'+saved.id+'"]');if(!el){el=sc.querySelector('[data-id="'+saved.after+'"]');document.getElementById('message').textContent='原項目已移除，顯示下一項';}if(el){returnId=el.dataset.id;sc.scrollTop=el.offsetTop-sc.offsetTop-saved.delta+1;}}
 function scrollBox(){return document.getElementById('scroll')}
 function showDetails(id){app.innerHTML='<h1>查看 '+id+'</h1><button id=back>返回清單</button>';back.onclick=()=>history.back();}
 window.addEventListener('popstate',e=>{if(e.state?.page==='list'){showList(true)}});
 window.update=()=>{rows=[...Array.from({length:7},(_,i)=>'new-'+(i+1)),...rows];if(remove)rows=rows.filter(x=>x!=='item-20')};
 window.snap=()=>{const sc=scrollBox();const box=sc.getBoundingClientRect();const top=sc.querySelectorAll('.row');const view=[...top].map(e=>({id:e.dataset.id,delta:e.getBoundingClientRect().top-box.top})).filter(e=>e.delta>=0&&e.delta<sc.clientHeight);return {pixel:sc.scrollTop,saved,returnId,first:view[0]?.id??null,visible:view,message:document.getElementById('message').textContent,targetVisible:view.some(x=>x.id==='item-20')};};
 showList();scrollBox().scrollTop=(20-1)*62-40;
 },{mode,remove});
 const before=await p.evaluate(()=>snap());
 await p.locator('[data-id=item-20]').click();
 await p.evaluate(()=>update());
 await p.locator('#back').click();await p.waitForSelector('#scroll');
 const after=await p.evaluate(()=>snap());await p.screenshot({path:`${viewport.width}-${mode}-${remove?'removed':'inserted'}.png`});
 assert.equal(await p.evaluate(()=>location.search),'?page=list');
 if(mode==='anchor'){assert.equal(after.returnId,remove?'item-21':'item-20');const found=after.visible.find(x=>x.id===after.returnId);assert.ok(found);assert.ok(Math.abs(found.delta-after.saved.delta)<=1);assert.equal(Boolean(after.message),remove)}
 else {assert.equal(after.pixel,after.saved.pixel);assert.equal(after.first,'item-13');if(viewport.width===844)assert.equal(after.targetVisible,false)}
 records.push({viewport,mode,remove,before,after});await p.close()
}
fs.writeFileSync('results.json',JSON.stringify({browser:b.version(),records},null,2));console.log(records.map(r=>({w:r.viewport.width,mode:r.mode,remove:r.remove,old:r.before.pixel,new:r.after.pixel,delta:r.after.saved.delta,prior:r.after.visible.find(p=>p.id==='item-20'),nearest:r.after.visible.find(p=>p.id==='item-21'),message:r.after.message,first:r.after.first})));
await b.close();await new Promise(r=>server.close(r))
})().catch(e=>{console.error(e);process.exit(1)})
