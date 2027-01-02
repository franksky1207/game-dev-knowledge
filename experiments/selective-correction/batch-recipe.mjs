import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const base={schema:{score:{unit:'points',range:[0,100]},id:{type:'stable-id'}},rows:[{id:'a',score:' 42 '},{id:'b',score:''},{id:'c',score:'0'},{id:'d',score:'absent'},{id:'e',score:'79x'}]};
const clone=structuredClone;
const normalize=x=>{
 if(x===null||x==='')return {kind:'missing',value:null};
 if(x==='absent')return {kind:'explicitAbsent',value:'absent'};
 if(typeof x==='number'&&Number.isInteger(x)&&0<=x&&x<=100)return {kind:'already',value:x};
 if(typeof x==='string'&&/^\s*\d+\s*$/.test(x)&&Number(x)<=100)return {kind:'converted',value:Number(x)};
 return {kind:'invalid',value:x};
};
function preview(ds){
 const col=ds.schema.score;
 if(col?.unit!=='points'||JSON.stringify(col.range)!=='[0,100]')return {status:'incompatible-unit'};
 if(new Set(ds.rows.map(x=>x.id)).size!==ds.rows.length)return {status:'duplicate-identity'};
 const effects=ds.rows.map(r=>({id:r.id,old:r.score,...normalize(r.score)}));
 return {status:'preview',fingerprint:hash(ds),effects,counts:Object.fromEntries(['missing','explicitAbsent','already','converted','invalid'].map(k=>[k,effects.filter(r=>r.kind===k).length]))};
}
function commit(ds,p,selectedIds){
 if(p.status!=='preview'||hash(ds)!==p.fingerprint)return {status:'stale-or-invalid-preview',data:ds};
 const chosen=new Set(selectedIds);
 if(selectedIds.length!==chosen.size || [...chosen].some(id=>!p.effects.some(e=>e.id===id&&e.kind!=='invalid')))return {status:'invalid-selection',data:ds};
 const byId=new Map(p.effects.filter(e=>chosen.has(e.id)).map(e=>[e.id,e]));
 return {status:'applied',data:{...clone(ds),rows:ds.rows.map(r=>byId.has(r.id)?{...r,score:byId.get(r.id).value}:{...r})}};
}
const p=preview(base);assert.deepEqual(p.counts,{missing:1,explicitAbsent:1,already:0,converted:2,invalid:1});
const accepted=commit(base,p,['a','b','c','d']);assert.equal(accepted.status,'applied');assert.equal(accepted.data.rows.find(x=>x.id==='b').score,null);assert.equal(accepted.data.rows.find(x=>x.id==='c').score,0);
assert.equal(accepted.data.rows.find(x=>x.id==='e').score,'79x');
const again=preview(accepted.data);assert.equal(again.counts.converted,0);
const reordered={...clone(base),rows:[base.rows[4],...base.rows.slice(0,4)]};assert.equal(commit(reordered,p,['a']).status,'stale-or-invalid-preview');const fresh=preview(reordered);assert.equal(commit(reordered,fresh,['a']).data.rows[1].score,42);
const sameNameDifferentUnit=clone(base);sameNameDifferentUnit.schema.score.unit='fraction';assert.equal(preview(sameNameDifferentUnit).status,'incompatible-unit');
const duplicate=clone(base);duplicate.rows.push({id:'a',score:'55'});assert.equal(preview(duplicate).status,'duplicate-identity');
const extended=clone(base);extended.rows.push({id:'f',score:'56'});assert.equal(commit(extended,p,['a']).status,'stale-or-invalid-preview');
assert.equal(commit(base,p,['a','e']).status,'invalid-selection');
const dangerous={emptyNumber:Number(''),partialInteger:parseInt('79x',10),rowIndexTargetBefore:base.rows[0].id,rowIndexTargetAfter:reordered.rows[0].id};
const out={scope:'Original deterministic recipe fixture; no users, network or external program',preview:p.counts,after:accepted.data.rows,rerun:again.counts,dangerous,refused:{staleReorder:commit(reordered,p,['a']).status,incompatible:preview(sameNameDifferentUnit).status,duplicate:preview(duplicate).status,lateAddition:commit(extended,p,['a']).status,invalidSelection:commit(base,p,['a','e']).status}};
fs.writeFileSync(process.argv[2]??'batch-results.json',JSON.stringify(out,null,2)+'\n');console.log(out);
