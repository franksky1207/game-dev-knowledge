'use strict';
const {EventEmitter}=require('node:events');
const {spawnSync}=require('node:child_process');
const assert=require('node:assert/strict');
const modes=['clean','bounded-cache','leak'];
async function worker(mode,measureInFrame=false){
 if(typeof global.gc!=='function')throw Error('diagnostic GC requires --expose-gc');
 const hub=new EventEmitter(),cache=[];
 hub.setMaxListeners(0); // fixture only: intentionally produce a leak comparison without warning spam.
 let hits=0;
 const snapshot=async(round)=>{
  // Allow the execution frame that retained temporaries to finish, only diagnostic force-GC.
  await new Promise(setImmediate);global.gc();await new Promise(setImmediate);global.gc();
  const prior=hits;hub.emit('ping');
  return {round,listenerCount:hub.listenerCount('ping'),staleCallbacks:hits-prior,cacheEntries:cache.length,...process.memoryUsage()};
 };
 const values=[await snapshot(0)];
 function runBlock(){
  for(let n=0;n<20;n++){
   const buf=Buffer.alloc(64*1024,1);
   const callback=()=>{hits+=buf[0]};
   hub.on('ping',callback);
   if(mode!=='leak') hub.removeListener('ping',callback);
   if(mode==='bounded-cache'){cache.push(buf);if(cache.length>4)cache.shift();}
  }
 }
 for(let round=1;round<=8;round++){
  if(measureInFrame){
   // Original layout: await diagnostic snapshot while the loop's function frame is live.
   for(let n=0;n<20;n++){
    const buf=Buffer.alloc(64*1024,1);
    const callback=()=>{hits+=buf[0]};
    hub.on('ping',callback);
    if(mode!=='leak') hub.removeListener('ping',callback);
    if(mode==='bounded-cache'){cache.push(buf);if(cache.length>4)cache.shift();}
   }
  }else runBlock(); // measurement after synchronous frame exit, no last-session local retained
  values.push(await snapshot(round));
 }
 const final=values.at(-1);
 assert.equal(final.listenerCount,mode==='leak'?160:0);
 assert.equal(final.staleCallbacks,mode==='leak'?160:0);
 assert.equal(final.cacheEntries,mode==='bounded-cache'?4:0);
 console.log(JSON.stringify({mode,values}));
}
if(process.argv[2]==='worker'){
 worker(process.argv[3],process.argv[4]==='frame').catch(e=>{console.error(e);process.exit(1)});
}else{
 const outcomes={};
 const frame=process.argv[2]==='--measure-in-frame';
 for(const m of modes){
  const r=spawnSync(process.execPath,['--expose-gc',__filename,'worker',m,frame?'frame':'after'],{encoding:'utf8'});
  if(r.status!==0)throw Error(r.stderr);
  const d=JSON.parse(r.stdout),start=d.values[0],end=d.values.at(-1);
  const deltas={};
  for(const k of ['rss','heapTotal','heapUsed','external','arrayBuffers'])deltas[k]=end[k]-start[k];
  outcomes[m]={values:d.values,endMinusStart:deltas};
 }
 console.log(JSON.stringify({node:process.version,bufferBytes:64*1024,rounds:8,sessionsPerRound:20,measureInFrame:frame,outcomes},null,2));
}
