// Original educational fixture, no external dependencies or product implementation.
import assert from 'node:assert/strict';
import fs from 'node:fs';
const initial = 100;
const modes=['normal','abort','lost'];
const mutants=['no-dedup','ignore-identity','ignore-epoch','partial-abort','allow-negative','replay-current-balance'];
const buy=(id,cost,writer='current',mode='normal')=>({op:'buy',id,cost,writer,mode});
const advance=()=>({op:'advance'});

// Reference model is a chronological, append-only ideal ledger. Credits are derived
// from committed operations, not stored mutable state or calls into the candidate.
class Oracle {
  epoch=1; ledger=[];
  get balance(){return initial-this.ledger.reduce((n,r)=>n+r.cost,0);}
  act(command){
    if(command.op==='advance'){this.epoch++;return {status:'takeover'};}
    if(command.writer==='previous' && this.epoch===1)return {status:'skip'};
    const seen=this.ledger.find(x=>x.id===command.id);
    if(seen)return seen.cost===command.cost?{status:'replay',receipt:seen}:{status:'identity-conflict'};
    if(command.writer==='previous')return {status:'stale'};
    if(this.balance<command.cost)return {status:'insufficient'};
    if(command.mode==='abort')return {status:'aborted'};
    const receipt={id:command.id,cost:command.cost,after:this.balance-command.cost};
    this.ledger.push(receipt);
    return command.mode==='lost'?{status:'unknown'}:{status:'committed',receipt};
  }
  observe(){return {epoch:this.epoch,credits:this.balance,receipts:this.ledger};}
}
// Subject is a mutable credit service fixture, with one deliberately introduced
// mutation per negative control. No real storage or external effects.
class Candidate {
  constructor(mutation='none'){this.mutation=mutation;}
  credits=initial; epoch=1; receipts=new Map();
  act(command){
    if(command.op==='advance'){this.epoch++;return {status:'takeover'};}
    if(command.writer==='previous'&&this.epoch===1)return {status:'skip'};
    let old=this.receipts.get(command.id);
    if(old&&this.mutation!=='no-dedup'){
      if(old.cost!==command.cost&&this.mutation!=='ignore-identity')return {status:'identity-conflict'};
      return {status:'replay',receipt:this.mutation==='replay-current-balance'?{...old,after:this.credits}:old};
    }
    if(command.writer==='previous'&&this.mutation!=='ignore-epoch')return {status:'stale'};
    if(command.cost>this.credits&&this.mutation!=='allow-negative')return {status:'insufficient'};
    if(command.mode==='abort'){
      if(this.mutation==='partial-abort')this.credits-=command.cost;
      return {status:'aborted'};
    }
    this.credits-=command.cost;
    const receipt={id:command.id,cost:command.cost,after:this.credits};
    this.receipts.set(command.id,receipt);
    return command.mode==='lost'?{status:'unknown'}:{status:'committed',receipt};
  }
  observe(){return {epoch:this.epoch,credits:this.credits,receipts:[...this.receipts.values()]};}
}
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function run(trace,mutation='none'){
  const model=new Oracle(),sut=new Candidate(mutation),coverage={};
  for(let i=0;i<trace.length;i++){
    const command=trace[i],want=model.act(command),got=sut.act(command);
    coverage[want.status]=(coverage[want.status]||0)+1;
    const state=sut.observe(),expected=model.observe();
    let failure=null;
    if(state.credits<0)failure='negative-credits';
    else if(state.credits+state.receipts.reduce((n,r)=>n+r.cost,0)!==initial)failure='conservation';
    else if(!equal(want,got))failure='reply';
    else if(!equal(state,expected))failure='state';
    if(failure)return {failure,step:i+1,command,want,got,state,expected,coverage};
  }
  return {failure:null,coverage};
}
function rng(seed){let state=seed|0;return n=>{state^=state<<13;state^=state>>>17;state^=state<<5;return(state>>>0)%n;};}
// Ordinary generator: amount variety but no repeated identity, no old writer, no
// fault injection. Same run count/length as the interaction generator.
function simple(seed,length){
  const r=rng(seed),a=[];
  for(let i=0;i<length;i++)a.push(buy('id'+i,r(20)+1));
  return a;
}
// Interaction generator deliberately exercises operation identity, recovery,
// stale generations and boundaries, not merely larger samples.
function interaction(seed,length){
  const r=rng(seed),a=[],history=[];
  for(let i=0;i<length;i++){
    let choice=r(100);
    if(choice<12){a.push(advance());continue;}
    if(choice<40&&history.length){
      const p=history[r(history.length)];
      a.push(buy(p.id,choice<31?p.cost:p.cost===1?2:1,r(4)===0?'previous':'current','normal'));
      continue;
    }
    const amounts=[1,5,10,20,50,99,100,101];
    const cmd=buy('id'+i,amounts[r(amounts.length)],r(4)===0?'previous':'current',modes[r(modes.length)]);
    history.push(cmd);a.push(cmd);
  }
  return a;
}
// Deletion shrinker preserves same failure category; no claim of shortest global
// trace or minimal numeric values. Commands with no previous epoch are skipped,
// so shrinking does not forge a prior owner.
function minimize(trace,mutation,category){
  let best=trace.slice(),progress=true,rechecks=0;
  function fails(trace){rechecks++;return run(trace,mutation).failure===category;}
  while(progress){
    progress=false;
    for(let size=Math.floor(best.length/2);size>=1&&!progress;size--){
      for(let i=0;i+size<=best.length;i++){
        const shorter=[...best.slice(0,i),...best.slice(i+size)];
        if(fails(shorter)){best=shorter;progress=true;break;}
      }
    }
  }
  assert(best.every((_,i)=>!fails([...best.slice(0,i),...best.slice(i+1)])));
  return {trace:best,rechecks};
}
const ordinaryExamples=[
  [buy('a',20),buy('b',40)],
  [buy('a',40),buy('b',60)]
];
const targetedExamples=[
  [buy('a',20),buy('a',20)],
  [buy('a',20),buy('a',21)],
  [advance(),buy('a',5,'previous')],
  [buy('a',20,'current','abort')],
  [buy('a',101)],
  [buy('a',20),buy('b',5),buy('a',20)]
];
function metrics(name,gen){
  const traces=Array.from({length:100},(_,i)=>gen(i+1,32));
  let coverage={},kills={};
  for(let t of traces){
    const positive=run(t);
    assert.equal(positive.failure,null);
    for(let [k,v] of Object.entries(positive.coverage))coverage[k]=(coverage[k]||0)+v;
  }
  for(let m of mutants){
    let killed=0,first=null;
    for(let i=0;i<traces.length;i++){
      let f=run(traces[i],m);
      if(!f.failure)continue;
      killed++;
      if(!first){
        const prefix=traces[i].slice(0,f.step);
        const minimized=minimize(prefix,m,f.failure);
        first={seed:i+1,originalFailurePrefix:prefix,originalSteps:prefix.length,
          minimized:minimized.trace,minimizedSteps:minimized.trace.length,rechecks:minimized.rechecks,
          proof:run(minimized.trace,m)};
      }
    }
    kills[m]={failedTraces:killed,first};
  }
  return {name,traces:traces.length,commandsPerTrace:32,coverage,kills};
}
const runExamples=examples=>Object.fromEntries(mutants.map(m=>[m,examples.filter(t=>run(t,m).failure).length]));
for(let e of [...ordinaryExamples,...targetedExamples])assert.equal(run(e).failure,null);
const result={runtime:process.version,oracle:'append-only ideal ledger, no real storage; negative controls deliberately mutated',
  ordinaryExamples:runExamples(ordinaryExamples),targetedExamples:runExamples(targetedExamples),
  simple:metrics('ordinary unique normal commands',simple),interaction:metrics('identity/recovery/takeover/boundary',interaction)};
assert(Object.values(result.targetedExamples).every(x=>x>0));
assert(Object.values(result.interaction.kills).every(x=>x.failedTraces>0));
const json=JSON.stringify(result,null,2)+'\n';
if(process.argv[2])fs.writeFileSync(process.argv[2],json);else console.log(json);
