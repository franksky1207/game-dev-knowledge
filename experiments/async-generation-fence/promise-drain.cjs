// Tiny native Promise/AbortController fixture. Explicit barriers; no network or formal application.
const assert=require('node:assert/strict');
const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return{promise,resolve,reject}};
async function firstFailure(){
 let owned=true;const events=[],gate=deferred(),failed=deferred();
 const slow=(async()=>{await gate.promise;events.push(['write',owned]);return 'done'})();
 const result=Promise.all([slow,failed.promise]);failed.reject(new Error('deliberate'));
 try{await result}catch{events.push(['aggregate_error',owned])}
 owned=false;events.push(['release',owned]);gate.resolve();await Promise.allSettled([slow,failed.promise]);
 assert.deepEqual(events,[['aggregate_error',true],['release',false],['write',false]]);return events;
}
async function cooperativeDrain(){
 let owned=true;const events=[],failed=deferred(),startCleanup=deferred(),cleanupGate=deferred(),signal=new AbortController();
 const slow=new Promise((resolve,reject)=>signal.signal.addEventListener('abort',async()=>{events.push(['abort_requested',owned]);startCleanup.resolve();await cleanupGate.promise;events.push(['cleanup_complete',owned]);reject(new Error('cancelled'));},{once:true}));
 const aggregate=Promise.all([slow,failed.promise]);failed.reject(new Error('deliberate'));
 const parent=(async()=>{try{await aggregate}catch{events.push(['aggregate_error',owned]);signal.abort();}const results=await Promise.allSettled([slow,failed.promise]);events.push(['all_settled',owned,...results.map(x=>x.status)]);owned=false;events.push(['release',owned]);})();
 await startCleanup.promise;assert.equal(owned,true);cleanupGate.resolve();await parent;
 assert.deepEqual(events,[['aggregate_error',true],['abort_requested',true],['cleanup_complete',true],['all_settled',true,'rejected','rejected'],['release',false]]);return events;
}
async function detached(){
 let owned=true;const events=[],gate=deferred();let child;
 async function wrapper(){child=(async()=>{await gate.promise;events.push(['detached_write',owned]);})();return 'wrapper-done';}
 const result=await Promise.allSettled([wrapper()]);events.push(['wrapper_settled',owned,result[0].status]);owned=false;events.push(['release',owned]);gate.resolve();await child;
 assert.deepEqual(events,[['wrapper_settled',true,'fulfilled'],['release',false],['detached_write',false]]);return events;
}
(async()=>console.log(JSON.stringify({node:process.version,firstFailure:await firstFailure(),cooperativeDrain:await cooperativeDrain(),detachedChild:await detached()},null,2)))().catch(e=>{console.error(e);process.exit(1)});
