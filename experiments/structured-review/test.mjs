import {initial,clone,propose,acceptAnchor,edit,stageMerge,commitMerge} from './core.mjs';
import assert from 'node:assert/strict';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {spawnSync} from 'node:child_process';
const rows=[],base=initial(),source={docId:base.docId,blockId:'p1',revision:1,originalText:base.blocks.p1.text,quote:'正確資料',replacement:'修訂資料'};
{
 const d=clone(base);d.title='新標題';d.path='new/path';d.order=['p2','p1'];
 const p=propose(d,source);assert.equal(p.state,'verified-source');assert.equal(acceptAnchor(d,p,'accept'),'applied');assert.equal(d.blocks.p2.text,base.blocks.p2.text);
 rows.push({case:'rename-move-reorder-stable-identity',preview:p.state,applied:d.blocks.p1.text,preservedPath:d.path,preservedOrder:d.order});
}
{
 const d=clone(base);edit(d,'p1',{text:'這是新版。'+d.blocks.p1.text});
 const p=propose(d,source);assert.equal(p.state,'review-candidate');assert.equal(acceptAnchor(d,p,'keep'),'not-authorized');
 edit(d,'p1',{text:d.blocks.p1.text+'再補一段'});const before=clone(d);
 assert.equal(acceptAnchor(d,p,'accept'),'stale-preview');assert.deepEqual(d,before);
 const fresh=propose(d,source);assert.equal(acceptAnchor(d,fresh,'accept'),'applied');assert.match(d.blocks.p1.text,/再補一段/);
 rows.push({case:'candidate-review-stale-then-fresh',first:p.state,stale:'blocked',fresh:fresh.state,preservedNewText:d.blocks.p1.text});
}
{
 const d=clone(base);edit(d,'p1',{text:'正確資料與正確資料'});const before=clone(d);
 const p=propose(d,source);assert.equal(p.state,'ambiguous');assert.equal(acceptAnchor(d,p,'accept'),'not-authorized');assert.deepEqual(d,before);
 const other=clone(base);other.docId='different-document';assert.equal(propose(other,source).state,'wrong-document');
 rows.push({case:'ambiguous-or-copied-document',p,wrongDoc:'blocked',untouched:true});
}
{
 const local=clone(base),incoming=clone(base);edit(local,'p1',{text:'我的編輯'});edit(incoming,'p1',{max:11});const p=stageMerge(base,local,incoming);
 const r=commitMerge(local,p);assert.equal(r.state,'committed');assert.equal(local.blocks.p1.text,'我的編輯');assert.equal(local.blocks.p1.max,11);
 rows.push({case:'fieldwise-disjoint-merge',audit:r.audit,values:r.values});
}
{
 const local=clone(base),incoming=clone(base);edit(local,'p1',{text:'我的編輯'});edit(incoming,'p1',{text:'建議校正'});edit(incoming,'p2',{max:12});
 const p=stageMerge(base,local,incoming),before=clone(local);const refusal=commitMerge(local,p);assert.equal(refusal.state,'unresolved');assert.deepEqual(local,before);
 const staleChoice={'p1:text':'keep-current'};edit(local,'p2',{min:2});const edited=clone(local);assert.equal(commitMerge(local,p,staleChoice).state,'stale-preview');assert.deepEqual(local,edited);
 const fresh=stageMerge(base,local,incoming),r=commitMerge(local,fresh,staleChoice);assert.equal(r.state,'committed');assert.equal(local.blocks.p1.text,'我的編輯');assert.equal(local.blocks.p2.min,2);assert.equal(local.blocks.p2.max,12);
 const finalOnly=JSON.stringify({docId:local.docId,title:local.title,blocks:r.values});const auditExport=JSON.stringify(r.audit);assert(!finalOnly.includes('selected'));assert(auditExport.includes('keep-current'));assert(auditExport.includes('expectedRevision'));rows.push({case:'unresolved-group-stale-choice-repreview',unresolved:refusal.state,stale:'blocked',audit:r.audit,values:r.values,exportSeparation:{finalOnlyHasDecisions:finalOnly.includes('selected'),auditHasDecisions:auditExport.includes('keep-current')}});
}
{
 const local=clone(base),incoming=clone(base);edit(local,'p1',{min:8});edit(incoming,'p1',{max:5});const p=stageMerge(base,local,incoming),before=clone(local),r=commitMerge(local,p);assert.equal(r.state,'invariant-conflict');assert.deepEqual(local,before);
 rows.push({case:'disjoint-fields-broken-invariant',r,unchanged:true});
}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'merge-comparison-'));
try{
 const g=(b,l,r)=>{for(const [n,v]of [['base',b],['local',l],['incoming',r]])fs.writeFileSync(path.join(tmp,n),v);const q=spawnSync('git',['merge-file','-p',path.join(tmp,'local'),path.join(tmp,'base'),path.join(tmp,'incoming')],{encoding:'utf8'});const normalized=q.stdout.replace(/<<<<<<< .*\/local/g,'<<<<<<< LOCAL').replace(/>>>>>>> .*\/incoming/g,'>>>>>>> INCOMING');return {status:q.status,out:normalized}};
 const compactConflict=g('{"title":"old","score":7}\n','{"title":"new","score":7}\n','{"title":"old","score":8}\n');assert.equal(compactConflict.status,1);
 const invariantMerge=g('min=1\nlabel=x\nmax=10\n','min=8\nlabel=x\nmax=10\n','min=1\nlabel=x\nmax=5\n');assert.equal(invariantMerge.status,0);assert.match(invariantMerge.out,/min=8[\s\S]*max=5/);
 rows.push({case:'real-git-text-merge-comparison',compactConflict,invariantMerge});
}finally{fs.rmSync(tmp,{recursive:true,force:true})}
fs.writeFileSync(process.argv[2]??'results.json',JSON.stringify({gitVersion:spawnSync('git',['--version'],{encoding:'utf8'}).stdout.trim(),scope:'synthetic structured-document model with manual ancestor and stable IDs; actual local git merge-file on temporary files; not a CRDT or authoritative database',rows},null,2)+'\n');
console.log(rows);
