// Synthetic serial combined transport/decode scheduler. Not a browser/network benchmark.
import fs from 'node:fs';
const assets={
 A:{wireKiB:650,decodeMs:42,residentMiB:16},B:{wireKiB:550,decodeMs:32,residentMiB:12},
 C:{wireKiB:900,decodeMs:57,residentMiB:20},D:{wireKiB:420,decodeMs:24,residentMiB:10},
 E:{wireKiB:1050,decodeMs:64,residentMiB:24},F:{wireKiB:360,decodeMs:20,residentMiB:8},
 G:{wireKiB:1200,decodeMs:73,residentMiB:28},H:{wireKiB:530,decodeMs:36,residentMiB:12}
};
const predictions={A:'B',B:'C',C:'B',D:'E',E:'D',F:'H',G:'H',H:'A'};
// Fixed campaign generated independently of cache policy. Predictions use only current screen.
const traces={
 predictable:[[0,'A'],[2000,'B'],[4000,'C'],[6000,'B'],[8000,'C'],[10_000,'D'],[12_000,'E'],[14_000,'D'],[16_000,'E'],[18_000,'H']],
 divergent:[[0,'A'],[1700,'G'],[3500,'D'],[5300,'H'],[7000,'C'],[8500,'F'],[10100,'B'],[11900,'E'],[13600,'A'],[15400,'G']],
 interrupted:[[0,'A'],[800,'B'],[870,'D'],[1100,'E'],[2400,'G'],[2470,'C'],[4200,'D'],[4300,'B'],[4410,'A'],[6000,'E'],[6700,'H']]
};
const budget=56, networkKiBperMs=1.8, requestOverheadMs=55;
const policies=['on-demand','catalog-while-idle','predict-one-bounded'];
const quant=(xs,p)=>{let a=[...xs].sort((a,b)=>a-b); return a.length?a[Math.ceil(a.length*p)-1]:null;};
function simulate(trace,policy){
 let time=0, reqIndex=0, nextId=1, pending=null, visible=null, running=null, maxResident=0;
 const decodeCache=new Map, wireCache=new Map, requestedEver=new Set, unusedSpeculative=new Set, stats={wireKiB:0,speculativeWireKiB:0,cacheEvictions:0,hits:0,staleCompletions:0,blockedBySpeculativeMs:0,discardedSpeculativeResults:0,foregroundDecodes:0,speculativeDecodes:0}, requests=[], events=[];
 const resident=()=>[...decodeCache.keys()].reduce((n,id)=>n+assets[id].residentMiB,0);
 const floorBudget=(id,kind)=>{
   const protectedIds=new Set([visible,pending?.asset,id]);
   while(resident()+(!decodeCache.has(id)?assets[id].residentMiB:0)>budget){
      const candidate=[...decodeCache.entries()].filter(([k])=>!protectedIds.has(k)).sort((a,b)=>a[1]-b[1]||a[0].localeCompare(b[0]))[0];
      if(!candidate)break;
      decodeCache.delete(candidate[0]); stats.cacheEvictions++;
   }
   if(resident()+(!decodeCache.has(id)?assets[id].residentMiB:0)>budget){
      if(kind==='foreground')throw Error('Synthetic budget insufficient for simultaneously pinned screen');
      return false;
   }
   return true;
 };
 const accept=()=>{
   if(!pending||!decodeCache.has(pending.asset))return;
   pending.shownAt=time; pending.latencyMs=time-pending.requestAt; visible=pending.asset;
   decodeCache.set(visible,time); unusedSpeculative.delete(visible);
   events.push({time,kind:'show',id:pending.id,asset:visible}); pending=null;
 };
 function request(id){
   if(pending){pending.cancelledAt=time;pending=null;}
   requestedEver.add(id); unusedSpeculative.delete(id);
   pending={id:nextId++,asset:id,requestAt:time};requests.push(pending);
   if(running?.speculative&&running.asset!==id){
     stats.blockedBySpeculativeMs+=running.end-time; // exposure at request, overlapping requests double count; not total wall time
     events.push({time,kind:'blocked',asset:id,by:running.asset,until:running.end});
   }
   if(decodeCache.has(id)){stats.hits++;accept();}
 }
 function start(asset,speculative){
   if(decodeCache.has(asset))throw Error('Duplicate decode');
   const cached=wireCache.has(asset);
   const wire=cached?0:assets[asset].wireKiB;
   const duration=Math.ceil((cached?0:requestOverheadMs+wire/networkKiBperMs)+assets[asset].decodeMs);
   running={asset,speculative,wire,start:time,end:time+duration,requestId:!speculative?pending?.id:null};
   if(speculative)stats.speculativeDecodes++;else stats.foregroundDecodes++;
   events.push({time,kind:'job',asset,speculative,wire,end:running.end});
 }
 function complete(){
   const job=running;running=null;
   if(job.wire){
     stats.wireKiB+=job.wire; wireCache.set(job.asset,job.wire);
     if(job.speculative){stats.speculativeWireKiB+=job.wire;if(!requestedEver.has(job.asset))unusedSpeculative.add(job.asset);}
   }
   // No stale running request can be adopted through completion alone; adopt() requires current pending id.
   if(!job.speculative&&pending?.id!==job.requestId)stats.staleCompletions++;
   const required=pending?.asset===job.asset;
   if(floorBudget(job.asset,required?'foreground':'speculative')){
     decodeCache.set(job.asset,time);
     maxResident=Math.max(maxResident,resident());
   }else stats.discardedSpeculativeResults++;
   if(required)accept();
 }
 function idleStart(){
   if(running)return;
   if(pending){if(decodeCache.has(pending.asset)){accept();} else {start(pending.asset,false);return;}}
   if(reqIndex>=trace.length)return; // no speculation beyond session end
   if(policy==='catalog-while-idle'){
     // naive broad one-pass preload; never redownload an already visited asset speculatively
     let next=Object.keys(assets).find(k=>!wireCache.has(k));
     if(next)start(next,true);
   }else if(policy==='predict-one-bounded'&&visible){
     let next=predictions[visible];
     // bounded prediction: no resource that would cause new memory evictions, and only first transfer
     if(next&&!decodeCache.has(next)&&!wireCache.has(next)&&resident()+assets[next].residentMiB<=budget)start(next,true);
   }
 }
 // Two event types, requests first on ties. Active job finishes even when foreground arrives.
 while(reqIndex<trace.length||running||pending){
   const nextRequest=reqIndex<trace.length?trace[reqIndex][0]:Infinity;
   const nextCompletion=running?running.end:Infinity;
   if(nextRequest===Infinity&&nextCompletion===Infinity)throw Error('Queue stalled');
   time=Math.min(nextRequest,nextCompletion);
   // completion first on exact tie, but never schedule new work until all input at time handled
   if(nextCompletion===time)complete();
   while(reqIndex<trace.length&&trace[reqIndex][0]===time){request(trace[reqIndex][1]);reqIndex++;}
   idleStart();
 }
 const finished=requests.filter(r=>r.shownAt!==undefined);
 if(finished.length+requests.filter(r=>r.cancelledAt!==undefined).length!==requests.length)throw Error('Unclassified request');
 let lastSeen=-1;
 for(const e of events.filter(e=>e.kind==='show')){if(e.id<=lastSeen)throw Error('Stale adoption');lastSeen=e.id;}
 if(maxResident>budget)throw Error('Resident cache budget breached');
 const latencies=finished.map(r=>r.latencyMs);
 const unusedWireKiB=[...unusedSpeculative].reduce((n,id)=>n+wireCache.get(id),0);
 return {requests:requests.length,shown:finished.length,cancelled:requests.length-finished.length,startupLatencyMs:requests[0].latencyMs??null,
    p50Ms:quant(latencies,.5),p95Ms:quant(latencies,.95),maxMs:quant(latencies,1),residentPeakMiB:maxResident,unusedSpeculativeWireKiB:unusedWireKiB,...stats,requestTrace:requests};
}
const result={version:1,assumptions:{assets,budgetMiB:budget,networkKiBperMs,requestOverheadMs,predictions,traces,
  serialNonpreemptiveTransportDecode:true,inFlightWorkMemoryExcluded:true,wireCacheUnlimited:true},results:{}};
for(const [name,trace] of Object.entries(traces)){
 result.results[name]={};
 for(const p of policies)result.results[name][p]=simulate(trace,p);
}
const output=JSON.stringify(result,null,2)+'\n';
if(process.argv[2])fs.writeFileSync(process.argv[2],output);else process.stdout.write(output);
