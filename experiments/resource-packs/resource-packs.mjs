import {createHash} from 'node:crypto';
import {writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const H=s=>createHash('sha256').update(s).digest('hex');
const original=Array.from({length:1024},(_,i)=>({id:String(i).padStart(4,'0'),size:1024+(i*1741%8192),hash:H('v1:'+i)}));
const changed=original.map((x,i)=>i%127===0?{...x,hash:H('v2:'+x.id)}:x);
const added=[{id:'-new',size:3500,hash:H('new')},...changed];
function pack(files,mode,size){
 const groups=new Map();
 for(const [i,f] of files.entries()){
  // stable membership groups by region; a previously unallocated ID gets independent group.
  const group=mode==='stable'?(f.id.startsWith('-')?'new':Math.floor(Number(f.id)/size)):Math.floor(i/size);
  if(!groups.has(group))groups.set(group,[]);groups.get(group).push(f);
 }
 return [...groups.values()].map(members=>({members,bytes:members.reduce((a,b)=>a+b.size,0),hash:H(members.map(f=>f.id+':'+f.hash).join('|'))}));
}
function measure(files,mode,size,previous){
 const old=pack(previous,mode,size), now=pack(files,mode,size), oldPackHashes=new Set(old.map(p=>p.hash)), verified=new Set(previous.map(p=>p.hash));
 const missing=files.filter(f=>!verified.has(f.hash));
 const changedPacks=now.filter(p=>!oldPackHashes.has(p.hash));
 const neededPacks=now.filter(p=>p.members.some(m=>!verified.has(m.hash)));
 const totalBytes=files.reduce((a,f)=>a+f.size,0),missingBytes=missing.reduce((a,f)=>a+f.size,0);
 return {count:files.length,totalBytes,individual:{coldReq:files.length,changedReq:missing.length,changedBytes:missingBytes},packs:{coldReq:now.length,changedReqByPackHash:changedPacks.length,changedBytesByPackHash:changedPacks.reduce((a,p)=>a+p.bytes,0),neededReq:neededPacks.length,neededBytes:neededPacks.reduce((a,p)=>a+p.bytes,0),peakPackBodyBytes:Math.max(...now.map(p=>p.bytes))}};
}
const rows=[];
for(const [caseName,files] of [['changed',changed],['changed+insert',added]])for(const mode of ['ordinal','stable'])for(const size of [4,16,64])rows.push({caseName,mode,groupSize:size,...measure(files,mode,size,original)});
assert(rows.every(r=>r.packs.neededBytes>=r.individual.changedBytes&&r.packs.changedBytesByPackHash>=r.packs.neededBytes));
writeFileSync(process.argv[2]??'resource-packs.results.json',JSON.stringify({assumptions:'metadata estimates only; no compression, index overhead, HTTP or full pack bytes; deterministic file identities/size and stable grouping; same member hashes are assumed verified',rows},null,2)+'\n');
console.table(rows.map(r=>({case:r.caseName,mode:r.mode,group:r.groupSize,cold:r.packs.coldReq,changes:r.individual.changedReq,bytes:r.individual.changedBytes,packHashBytes:r.packs.changedBytesByPackHash,neededPackBytes:r.packs.neededBytes})));
