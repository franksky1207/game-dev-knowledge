import assert from 'node:assert/strict';import fs from 'node:fs';import {createHash} from 'node:crypto';
// Illustrative single-authority event protocol. A generation is a snapshot fence, not a generic CRDT.
const initial=()=>({generation:1,items:{a:'one'},consumed:{},receipts:{},tombstones:{}});
const key=e=>e.actor+':'+e.sequence;const intent=e=>createHash('sha256').update(JSON.stringify([e.actor,e.sequence,e.op,e.id,e.value??null,e.generation])).digest('hex');
function apply(s,e){
 if(e.generation!==s.generation)return {state:'needs-rebase',retainedIntent:{...e}};
 const k=key(e);if(Object.hasOwn(s.receipts,k)){const r=s.receipts[k];return r.intent===intent(e)?{state:'known',result:r.result}:{state:'different-intent'};}
 const high=s.consumed[e.actor]??0;
 if(e.sequence<=high)return {state:'already-consumed-result-compacted'};
 if(e.sequence!==high+1)return {state:'gap-pending'};
 let result='accepted';
 if(e.op==='delete'){if(!s.items[e.id])result='not-found';else{delete s.items[e.id];s.tombstones[e.id]=true}}
 if(e.op==='set'){if(!Object.hasOwn(s.items,e.id)||s.tombstones[e.id])result='target-removed';else s.items[e.id]=e.value}
 if(e.op==='create'){if(s.generation>1&&!e.id.startsWith('g'+s.generation+'-'))result='id-namespace-invalid';else if(Object.hasOwn(s.items,e.id)||s.tombstones[e.id])result='id-used';else s.items[e.id]=e.value}
 // In this contract refused business commands also consume this ordered intent sequence.
 s.consumed[e.actor]=e.sequence;s.receipts[k]={intent:intent(e),result};return {state:'settled',result};
}
const op=(actor,sequence,op,id,value,generation=1)=>({actor,sequence,op,id,value,generation});
const rows=[];
{
 const s=initial(),remove=op('server',1,'delete','a'),old=op('offline',1,'set','a','offline edit');assert.equal(apply(s,remove).result,'accepted');
 // Wrong optimization drops tombstones then upserts a stale edit.
 const unsafe=structuredClone(s);unsafe.tombstones={};unsafe.items[old.id]=old.value;assert.equal(unsafe.items.a,'offline edit');
 const guarded=apply(s,old);assert.equal(guarded.result,'target-removed');
 rows.push({case:'deleted-object-old-offline-edit',unsafeResurrected:true,guarded,targetExists:Object.hasOwn(s.items,'a')});
}
{
 const s=initial(),e1=op('A',1,'set','a','first'),e2=op('A',2,'set','a','second');
 const pending=apply(s,e2);assert.equal(pending.state,'gap-pending');
 const one=apply(s,e1);assert.equal(one.result,'accepted');const two=apply(s,e2);assert.equal(two.result,'accepted');
 assert.equal(s.items.a,'second');rows.push({case:'out-of-order-highwater-gap',pending:pending.state,replayedAfterGap:s.items.a});
}
{
 const s=initial(),e=op('A',1,'set','a','paid edit');apply(s,e);
 // Summary watermark survives payload compaction; exact returned outcome is no longer available.
 s.receipts={};
 const duplicate=apply(s,e);assert.equal(duplicate.state,'already-consumed-result-compacted');assert.equal(s.items.a,'paid edit');
 rows.push({case:'receipt-body-compaction',state:duplicate.state,duplicateMutation:false,exactOldReceiptAvailable:false});
}
{
 const s=initial();apply(s,op('A',1,'delete','a'));
 const old=op('offline',1,'create','x','draft');
 // Snapshot generation advanced by authority; old clients rebase. New namespace uses distinct IDs.
 s.generation=2;s.tombstones={};s.receipts={};s.consumed={};
 const blocked=apply(s,old);assert.equal(blocked.state,'needs-rebase');assert.equal(s.items.x,undefined);
 // Hold old draft explicitly as candidate, then resolve to a new identity only by explicit choice.
 const explicit=op('offline',1,'create','g2-x',blocked.retainedIntent.value,2);const accepted=apply(s,explicit);assert.equal(accepted.result,'accepted');assert.equal(s.items['g2-x'],'draft');const reuse=apply(s,op('offline',2,'create','a','stale old ID',2));assert.equal(reuse.result,'id-namespace-invalid');
 rows.push({case:'snapshot-fence-unsynced-draft-preserved',blocked:blocked.state,oldIntent:blocked.retainedIntent,explicitNewIntent:accepted.result,reuseOldId:reuse.result,items:s.items});
}
{
 const s=initial();const e=op('A',1,'set','a','first');apply(s,e);const bad={...e,value:'different'};
 // Naive watermark/receipt result keyed by sequence alone cannot prove same intent payload.
 const r=apply(s,bad);assert.equal(r.state,'different-intent');assert.equal(s.items.a,'first');s.receipts={};const after=apply(s,bad);assert.equal(after.state,'already-consumed-result-compacted');
 rows.push({case:'same-sequence-different-payload',withReceipt:r.state,afterCompaction:after.state,authorityUnchanged:true,limitation:'with only watermark cannot establish exact old payload or result; no successful-result claim'});
}
fs.writeFileSync(process.argv[2]??'results.json',JSON.stringify({scope:'original single-authority ordered actor sequences with manual compaction, not CRDT/full synchronization',rows},null,2)+'\n');console.log(rows);
