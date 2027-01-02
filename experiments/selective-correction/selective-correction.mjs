import assert from 'node:assert/strict';
import fs from 'node:fs';
import {make,clone,read,write,apply,correction,undo,snap} from './core.mjs';
const rows=[];
{
 const s=make(),old=clone(s),event=correction(s,[{id:'a',field:'title',value:'corrected A'}]);
 write(s,'b','score',10);
 let result=undo(s,event);
 assert.equal(result.status,'applied');assert.equal(read(s,'b','score').value,10);
 const naive=old;assert.equal(read(naive,'b','score').value,8);
 rows.push({case:'nonoverlap',snapshotRollbackLostOtherEdit:true,selective:result.status,values:snap(s)});
}
{
 const s=make(),e=correction(s,[{id:'a',field:'title',value:'corrected A'}]);
 s.order=['c','b','a'];
 const r=undo(s,e);assert.equal(r.status,'applied');assert.deepEqual(s.order,['c','b','a']);assert.equal(read(s,'c','title').value,'old C');
 rows.push({case:'reorder',selective:r.status,order:s.order,values:snap(s)});
}
{
 const s=make(),e=correction(s,[{id:'a',field:'title',value:'corrected A'}]);
 write(s,'a','title','remote A');write(s,'a','title','corrected A');
 const r=undo(s,e);assert.equal(r.status,'conflict');assert.equal(read(s,'a','title').value,'corrected A');
 rows.push({case:'ABA-value-same-but-new-revision',oldValueEqualityWouldPass:true,selective:r.status});
}
{
 const s=make(),e=correction(s,[{id:'a',field:'title',value:'corrected A'},{id:'b',field:'title',value:'corrected B'}]);
 write(s,'b','title','remote B');
 const before=clone(s),r=undo(s,e);assert.equal(r.status,'conflict');assert.deepEqual(s,before);
 rows.push({case:'two-field-group-atomic-conflict',selective:r.status,allUnchanged:true,values:snap(s)});
}
{
 const s=make(),e=correction(s,[{id:'a',field:'title',value:'corrected A'}]);
 delete s.rows.a;s.order=s.order.filter(x=>x!=='a');
 const r=undo(s,e);assert.equal(r.status,'conflict');assert.equal(s.rows.a,undefined);
 rows.push({case:'deleted-target-not-resurrected',selective:r.status,exists:!!s.rows.a});
}
{
 const s=make(),e=correction(s,[{id:'a',field:'title',value:'corrected A'}]);
 const u=undo(s,e);assert.equal(u.status,'applied');
 const redo=undo(s,u);assert.equal(redo.status,'applied');assert.equal(read(s,'a','title').value,'corrected A');
 const u2=undo(s,redo);assert.equal(u2.status,'applied');write(s,'a','title','new A');
 const blocked=undo(s,u2);assert.equal(blocked.status,'conflict');assert.equal(read(s,'a','title').value,'new A');
 rows.push({case:'redo-current-receipt-and-stale-guard',redo:redo.status,staleRedo:blocked.status,values:snap(s)});
}
fs.writeFileSync(process.argv[2]??'results.json',JSON.stringify({scope:'synchronous stable identity and per-field revision policy fixture; no sync protocol, not production persists, all events synthetic',cases:rows},null,2)+'\n');
console.log(rows.map(r=>r.case+': '+(r.selective??r.redo)).join('\n'));
