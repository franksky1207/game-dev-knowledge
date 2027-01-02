// Original diagnostics fixture. Deterministic synthetic timings and IDs;
// real Node async context behavior. No external packages, network, or user data.
import { AsyncLocalStorage } from 'node:async_hooks';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import assert from 'node:assert/strict';

const percentile=(items,p)=>items.slice().sort((a,b)=>a-b)[Math.max(0,Math.ceil(p*items.length)-1)];
const stats=items=>({count:items.length,p50:percentile(items,.5),p95:percentile(items,.95),p99:percentile(items,.99),max:Math.max(...items)});
function aggregation(){
  const a=Array(940).fill(10),b=Array(60).fill(1000);
  const av=stats(a),bv=stats(b),global=stats([...a,...b]);
  return {a:av,b:bv,arithmeticMeanOfP95:(av.p95+bv.p95)/2,
    countWeightedMeanOfP95:(av.p95*a.length+bv.p95*b.length)/(a.length+b.length),
    correctMergedDistribution:global};
}
function workload(mode){
  const operations=[], stop=2000;
  let available=0, arrival=0;
  while(arrival<stop){
    let serviceStart=Math.max(available,arrival);
    // Simulated service unavailable between 600 and 1000ms.
    if(serviceStart>=600&&serviceStart<1000)serviceStart=1000;
    const finish=serviceStart+10;
    operations.push({arrival,serviceStart,finish});
    available=finish;
    arrival=mode==='fixed-arrival'?arrival+20:finish+10;
  }
  return {serviceTime:stats(operations.map(x=>x.finish-x.serviceStart)),
    waitTime:stats(operations.map(x=>x.serviceStart-x.arrival)),
    endToEnd:stats(operations.map(x=>x.finish-x.arrival)),
    arrivalCount:operations.length,lastFinish:operations.at(-1).finish};
}
function sample(){
  let counts={population:{total:0,errors:0},head:{total:0,errors:0},tail:{total:0,errors:0}};
  // Fixed artificial trace ID population, error fixture once per 100 traces.
  // Use hash threshold for reproducible toy head sampling, no statistical
  // model/SDK performance claims. Tail policy retains all errors plus head-sampled others.
  for(let i=0;i<1000;i++){
    let err=i%100===0;
    let u=createHash('sha256').update('fixture-'+i).digest().readUInt32BE(0)/2**32;
    for(let [key,keep] of [['population',true],['head',u<.01],['tail',err||u<.01]]){
      if(keep){counts[key].total++;counts[key].errors+=err?1:0;}
    }
  }
  return {counts,headIfIndependentProbabilityNoErrorSampled:Number((.99**10).toFixed(8)),
    trueErrorFraction:counts.population.errors/counts.population.total,
    selectedTailErrorFraction:counts.tail.errors/counts.tail.total};
}
function deferred(){let finish;let promise=new Promise(resolve=>{finish=resolve;});return {finish,promise};}
async function contextExperiment(order){
  let globalTrace=null, events=[], als=new AsyncLocalStorage(), gates={A:deferred(),B:deferred()};
  const run=id=>{globalTrace=id;return als.run({traceId:id},async()=>{
    await gates[id].promise;
    events.push({intended:id,globalTrace,contextTrace:als.getStore()?.traceId});
  });};
  const a=run('A'),b=run('B');
  for(let id of order){gates[id].finish();await (id==='A'?a:b);}
  als.disable();
  return {order,events,globalMisattributions:events.filter(e=>e.intended!==e.globalTrace).length,
    contextMisattributions:events.filter(e=>e.intended!==e.contextTrace).length};
}
let result={runtime:process.version,conditions:'synthetic deterministic latency/trace population, actual Node promise contexts; not product or network benchmark',
  contexts:await Promise.all([contextExperiment(['A','B']),contextExperiment(['B','A'])]),
  percentiles:aggregation(),load:{fixedArrival:workload('fixed-arrival'),closedLoop:workload('closed-loop')},sampling:sample()};
assert(result.contexts.every(r=>r.contextMisattributions===0 && r.globalMisattributions===1));
assert.equal(result.percentiles.correctMergedDistribution.p95,1000);
assert(result.percentiles.countWeightedMeanOfP95!==result.percentiles.correctMergedDistribution.p95);
assert(result.load.fixedArrival.endToEnd.p95 > result.load.closedLoop.endToEnd.p95);
assert(result.load.fixedArrival.serviceTime.p95===result.load.closedLoop.serviceTime.p95);
assert.equal(result.sampling.counts.tail.errors,result.sampling.counts.population.errors);
const json=JSON.stringify(result,null,2)+'\n';
if(process.argv[2])fs.writeFileSync(process.argv[2],json);else console.log(json);
