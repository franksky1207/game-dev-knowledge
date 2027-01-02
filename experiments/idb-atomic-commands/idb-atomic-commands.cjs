// Original isolated experiment. No application code, no external pages or network calls.
'use strict';
const { chromium } = require('playwright');
const http = require('node:http');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');

function install() {
  const ready = name => new Promise((resolve,reject) => {
    const req = indexedDB.open(name,1);
    req.onupgradeneeded=()=> {
      req.result.createObjectStore('state');
      req.result.createObjectStore('receipt',{keyPath:'id'});
    };
    req.onsuccess=()=>resolve(req.result);
    req.onerror=()=>reject(req.error);
  });
  const complete = tx => new Promise((resolve,reject)=>{
    tx.oncomplete=()=>resolve();
    tx.onabort=()=>reject(tx.error || new Error('aborted'));
    tx.onerror=()=>{}; // default abort is intentional; never preventDefault
  });
  const req = r => new Promise((resolve,reject)=>{
    r.onsuccess=()=>resolve(r.result); r.onerror=()=>reject(r.error);
  });
  async function withDb(name, operation) {
    const db=await ready(name);
    try {return await operation(db);} finally {db.close();}
  }
  const initial = {credits:100,epoch:1,rev:0};
  const txOpts={durability:'strict'};
  window.init = name => withDb(name,async db=>{
    const tx=db.transaction(['state','receipt'],'readwrite',txOpts);
    const done=complete(tx);
    tx.objectStore('receipt').clear();
    tx.objectStore('state').put(initial,'account');
    await done;
  });
  window.snapshot = name => withDb(name,async db=>{
    const tx=db.transaction(['state','receipt'],'readonly');
    const done=complete(tx);
    const [state,receipts]=await Promise.all([
      req(tx.objectStore('state').get('account')),
      req(tx.objectStore('receipt').getAll())]);
    await done;
    return {state,receipts};
  });
  // Read current domain state, test request identity and fencing epoch, update domain
  // and insert canonical receipt in ONE transaction. No external/network await inside.
  window.spend = ({name,id,cost,epoch,breakAt})=>withDb(name,db=>new Promise((resolve,reject)=>{
    if(!Number.isSafeInteger(cost)||cost<=0||typeof id!=='string'||!id)
      return reject(new Error('bad input'));
    const tx=db.transaction(['state','receipt'],'readwrite',txOpts);
    const a=tx.objectStore('state'), r=tx.objectStore('receipt');
    let result;
    tx.oncomplete=()=>resolve(result);
    tx.onabort=()=>resolve({status:'aborted'});
    tx.onerror=()=>{};
    let find=r.get(id);
    find.onsuccess=()=>{
      if(find.result){
        result=find.result.cost===cost ?
          {status:'replay',receipt:find.result} :
          {status:'identity-conflict'};
        return;
      }
      const state=a.get('account');
      state.onsuccess=()=>{
        const current=state.result;
        if(current.epoch!==epoch){result={status:'stale-writer'};return;}
        if(current.credits<cost){result={status:'insufficient'};return;}
        const receipt={id,cost,after:current.credits-cost,rev:current.rev+1};
        const put=a.put({...current,credits:receipt.after,rev:receipt.rev},'account');
        put.onsuccess=()=>{
          if(breakAt==='after-state'){tx.abort();return;}
          const insert=r.add(receipt);
          insert.onsuccess=()=>{
            if(breakAt==='after-receipt'){tx.abort();return;}
            result={status:'committed',receipt};
          };
        };
      };
    };
  }));
  window.takeover = name=>withDb(name,async db=>{
    const tx=db.transaction('state','readwrite',txOpts);
    const done=complete(tx);
    const a=tx.objectStore('state');
    const old=await req(a.get('account'));
    a.put({...old,epoch:old.epoch+1},'account');
    await done;
    return old.epoch+1;
  });
  // Two distinct negative-control defects.
  window.unsafeStale = ({name,id,cost,old})=>withDb(name,async db=>{
    // Atomic writes alone cannot repair a state read in an earlier transaction.
    const tx=db.transaction(['state','receipt'],'readwrite',txOpts);
    const done=complete(tx);
    tx.objectStore('state').put({...old,credits:old.credits-cost,rev:old.rev+1},'account');
    tx.objectStore('receipt').add({id,cost,after:old.credits-cost,rev:old.rev+1});
    await done;
  });
  window.unsafeSplit = ({name,cost})=>withDb(name,async db=>{
    // Simulate crash after state commit but before independently written receipt.
    const tx=db.transaction('state','readwrite',txOpts);
    const done=complete(tx), store=tx.objectStore('state'), old=await req(store.get('account'));
    store.put({...old,credits:old.credits-cost,rev:old.rev+1},'account');
    await done;
    return 'simulated process loss before receipt';
  });
}

async function run() {
  const server=http.createServer((_req,res)=>{res.writeHead(200,{'Content-Type':'text/html'});res.end('<html><title>Atomic transaction fixture</title></html>');});
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const url='http://127.0.0.1:'+server.address().port;
  let browser;
  try{
    browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_EXECUTABLE||undefined});
    const version=browser.version();
    const ctx=await browser.newContext();
    const errors=[];
    async function page(){
      const p=await ctx.newPage();p.on('pageerror',e=>errors.push(String(e)));
      await p.goto(url);await p.evaluate(install);return p;
    }
    const a=await page(), b=await page();
    const call=(p,fn,x)=>p.evaluate(([f,v])=>window[f](v),[fn,x]);
    const spent=(p,name,id,cost,epoch=1,breakAt)=>call(p,'spend',{name,id,cost,epoch,breakAt});
    const init=name=>call(a,'init',name);
    const snap=(name,p=b)=>call(p,'snapshot',name);
    const summary=s=>({credits:s.state.credits,epoch:s.state.epoch,rev:s.state.rev,receiptCount:s.receipts.length,totalSpent:s.receipts.reduce((sum,r)=>sum+r.cost,0)});
    let result={runtime:{browser:version,playwright:require('playwright/package.json').version,node:process.version},conditions:'Chromium two pages, same origin & context; strict durability hint; synthetic credits; no power/crash claims',runs:{}};
    await init('naive-stale');
    let old=(await snap('naive-stale',a)).state;
    await Promise.all([call(a,'unsafeStale',{name:'naive-stale',id:'a',cost:80,old}),call(b,'unsafeStale',{name:'naive-stale',id:'b',cost:80,old})]);
    let s=summary(await snap('naive-stale'));
    assert.equal(s.credits,20);assert.equal(s.totalSpent,160);result.runs.negative_stale_snapshot=s;
    await init('naive-split');
    await call(a,'unsafeSplit',{name:'naive-split',cost:20});
    assert.equal((await spent(b,'naive-split','operation',20)).status,'committed');
    s=summary(await snap('naive-split'));assert.equal(s.credits,60);assert.equal(s.totalSpent,20);result.runs.negative_split_receipt=s;
    await init('concurrent');
    let both=await Promise.all([spent(a,'concurrent','a',80),spent(b,'concurrent','b',80)]);
    assert.deepEqual(both.map(x=>x.status).sort(),['committed','insufficient']);
    s=summary(await snap('concurrent'));assert.equal(s.credits,20);assert.equal(s.totalSpent,80);result.runs.concurrent={statuses:both.map(x=>x.status).sort(),...s};
    await init('duplicates');
    both=await Promise.all([spent(a,'duplicates','same',25),spent(b,'duplicates','same',25)]);
    assert.deepEqual(both.map(x=>x.status).sort(),['committed','replay']);
    assert.deepEqual(both[0].receipt,both[1].receipt);
    assert.equal((await spent(a,'duplicates','same',30)).status,'identity-conflict');
    s=summary(await snap('duplicates'));assert.equal(s.credits,75);assert.equal(s.receiptCount,1);result.runs.duplicates={statuses:both.map(x=>x.status).sort(),identityMismatch:'identity-conflict',...s};
    let rollback={};
    for(let stage of ['after-state','after-receipt']){
      let name='rollback-'+stage;
      await init(name);
      assert.equal((await spent(a,name,'a',35,1,stage)).status,'aborted');
      let before=summary(await snap(name));assert.equal(before.credits,100);assert.equal(before.receiptCount,0);
      assert.equal((await spent(b,name,'a',35)).status,'committed');
      let after=summary(await snap(name));assert.equal(after.credits,65);assert.equal(after.receiptCount,1);
      rollback[stage]={before,after};
    }result.runs.rollback=rollback;
    await init('lost-response');
    const ignored=await spent(a,'lost-response','a',40); // caller intentionally discards response
    await a.close(); const c=await page();
    const replay=await spent(c,'lost-response','a',40);
    assert.equal(replay.status,'replay');assert.deepEqual(replay.receipt,ignored.receipt);
    s=summary(await snap('lost-response',c));assert.equal(s.credits,60);assert.equal(s.receiptCount,1);result.runs.lost_response_reload={status:replay.status,...s};
    await call(c,'init','takeover');
    assert.equal(await call(b,'takeover','takeover'),2);
    assert.equal((await spent(c,'takeover','a',10,1)).status,'stale-writer');
    assert.equal((await spent(b,'takeover','b',10,2)).status,'committed');
    s=summary(await snap('takeover',c));assert.equal(s.credits,90);assert.equal(s.epoch,2);result.runs.takeover=s;
    // Web Locks held by c, another page queued. Explicitly closing owner releases.
    await c.evaluate(()=>{window.held=false;navigator.locks.request('fixture',()=>{window.held=true;return new Promise(()=>{});});});
    await c.waitForFunction(()=>window.held);
    await b.evaluate(()=>{window.next=false; navigator.locks.request('fixture',()=>{window.next=true;});});
    assert.equal(await b.evaluate(()=>window.next),false);
    await c.close();await b.waitForFunction(()=>window.next);
    result.runs.web_lock_owner_closed={acquiredAfterClose:true};
    assert.deepEqual(errors,[]);result.pageErrors=errors;
    await ctx.close();
    console.log(JSON.stringify(result,null,2));
    if(process.argv[2])await fs.writeFile(process.argv[2],JSON.stringify(result,null,2)+'\n');
  }finally{if(browser)await browser.close();server.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
