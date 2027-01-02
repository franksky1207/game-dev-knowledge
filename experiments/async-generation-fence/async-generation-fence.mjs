// Original deterministic asynchronous UI fixture. No network, external packages, product code.
import assert from 'node:assert/strict';
import fs from 'node:fs';
function defer(){let resolve;const promise=new Promise(r=>{resolve=r;});return {promise,resolve};}
class Pane{
  constructor(policy){this.policy=policy;this.epoch=0;this.active=null;this.visible=null;this.log=[];}
  begin(key){
    this.close();
    let request={key,epoch:this.epoch,abort:new AbortController(),completion:defer()};
    this.active=request;
    // This toy producer intentionally ignores AbortSignal; aborting a signal
    // cannot guarantee that an arbitrary asynchronous producer has stopped.
    request.done=request.completion.promise.then(payload=>{
      const matchesKey=this.active?.key===request.key;
      const matchesGeneration=this.active?.epoch===request.epoch;
      const isCurrent=Boolean(matchesKey&&matchesGeneration);
      let accepts;
      switch(this.policy){
        case 'abort-only': accepts=Boolean(this.active); break;
        case 'key': accepts=Boolean(matchesKey); break;
        case 'generation': accepts=isCurrent;break;
        default:throw Error('unknown policy');
      }
      if(accepts)this.visible=payload;
      this.log.push({response:payload,epoch:request.epoch,activeEpoch:this.active?.epoch??null,
        aborted:request.abort.signal.aborted,accepted:accepts,current:isCurrent});
    });
    return request;
  }
  close(){
    if(this.active)this.active.abort.abort();
    this.active=null;this.visible=null;this.epoch++;
  }
}
async function test(policy,scenario,order){
  const pane=new Pane(policy);
  const a=pane.begin('A');
  if(scenario==='reopen-same')pane.close();
  const b=pane.begin(scenario==='different'?'B':'A');
  for(let label of order){
    const request=label==='old'?a:b;
    request.completion.resolve(label);
    await request.done;
  }
  return {scenario,order,policy,final:pane.visible,staleVisibleWrites:pane.log.filter(x=>x.accepted&&!x.current).length,events:pane.log};
}
const tests=[];
for(let policy of ['abort-only','key','generation'])
  for(let scenario of ['different','reopen-same'])
    for(let order of [['old','new'],['new','old']])
      tests.push(await test(policy,scenario,order));
for(let t of tests.filter(t=>t.policy==='generation')){
  assert.equal(t.final,'new');assert.equal(t.staleVisibleWrites,0);
  assert(t.events.some(x=>x.aborted&&!x.accepted));
}
assert(tests.some(t=>t.policy==='key'&&t.scenario==='reopen-same'&&t.final==='old'));
assert(tests.some(t=>t.policy==='abort-only'&&t.scenario==='different'&&t.final==='old'));

// Separately, model a server which committed durable business state *before*
// its response reaches a cancelled consumer. The authoritative receipt must not
// be discarded or repeated simply because view generation changed.
const pane=new Pane('generation'), view=pane.begin('confirmation');
let fakeAuthority={ledger:new Map(),credits:100};
function commit(id,cost){
  if(fakeAuthority.ledger.has(id))return fakeAuthority.ledger.get(id);
  fakeAuthority.credits-=cost;let receipt={id,after:fakeAuthority.credits,cost};
  fakeAuthority.ledger.set(id,receipt);return receipt;
}
const original=commit('op1',20);pane.close();view.completion.resolve(original);await view.done;
assert.equal(pane.visible,null);assert.equal(fakeAuthority.credits,80);
const retry=commit('op1',20);assert.deepEqual(retry,original);assert.equal(fakeAuthority.credits,80);
const afterClose={abortedSignal:view.abort.signal.aborted,uiIgnoredStaleResponse:pane.visible===null,
  committedReceipt:original,creditsAfterRetry:fakeAuthority.credits,receiptCount:fakeAuthority.ledger.size};
const json=JSON.stringify({runtime:process.version,conditions:'explicitly scheduled promise completions, ignored abort signal; in-memory fake authority',tests,afterClose},null,2)+'\n';
if(process.argv[2])fs.writeFileSync(process.argv[2],json);else console.log(json);
