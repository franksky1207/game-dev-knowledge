import fs from 'node:fs';import assert from 'node:assert/strict';
import {clone,initial,tokens,limited,stage,commit,mergePatchForFixture} from './core.mjs';
const rows=[];
{
 const d=initial();d.rows.reverse();const valueOnly=[{op:'test',path:'/rows/0/score',value:50},{op:'replace',path:'/rows/0/score',value:60}];const unsafe=limited(clone(d),valueOnly);
 assert.equal(unsafe.rows[0].id,'b');assert.equal(unsafe.rows[0].score,60);
 const guarded=[{op:'test',path:'/rows/0/id',value:'a'},...valueOnly];const refusal=stage(d,guarded,3);assert.equal(refusal.status,'invalid-test');assert.equal(d.rows[0].score,50);
 rows.push({case:'array-reorder-identical-value',unsafeTarget:unsafe.rows[0].id,valueTestPassed:true,identityGuard:refusal.status});
}
{
 const d=initial(),patch=[{op:'replace',path:'/rows/0/score',value:60},{op:'test',path:'/rows/1/id',value:'missing'}];
 const unsafe=clone(d);try{limited(unsafe,patch)}catch{}assert.equal(unsafe.rows[0].score,60);
 const safe=stage(d,patch,3);assert.equal(safe.status,'invalid-test');assert.equal(d.rows[0].score,50);
 rows.push({case:'later-test-failure',inPlacePartialMutation:unsafe.rows[0].score,staged: safe.status,authorityValue:d.rows[0].score});
}
{
 const d=initial(),patch=[{op:'test',path:'/range/min',value:1},{op:'replace',path:'/range/min',value:15}];
 assert.equal(stage(d,patch,3).status,'invalid-business-invariant');assert.equal(d.range.min,1);
 const ok=stage(d,[{op:'test',path:'/rows/0/id',value:'a'},{op:'replace',path:'/rows/0/score',value:60}],3);d.rows[1].score=70;d.revision++;
 assert.equal(commit(d,ok),'not-committed');assert.equal(d.rows[1].score,70);
 rows.push({case:'schema-business-and-stale-commit',business:'rejected',stale:'blocked',preserved:d.rows});
}
{
 const d=initial(),r=mergePatchForFixture(d,{note:null,rows:[{id:'a',score:60}]});
 assert.equal(Object.hasOwn(r,'note'),false);assert.equal(r.rows.length,1);
 rows.push({case:'merge-patch-null-and-array',explicitNullLost:!Object.hasOwn(r,'note'),rowCount:r.rows.length,originalRows:d.rows.length});
}
{
 const d=initial(),patch=[{op:'test',path:'/class~1~0ID/~01',value:'literal-token'},{op:'replace',path:'/class~1~0ID/score',value:2}];const x=stage(d,patch,3);assert.equal(commit(d,x),'committed');assert.equal(d['class/~ID'].score,2);assert.equal(tokens('/~01')[0],'~1');
 rows.push({case:'escaped-fields-correct-order',literalDecoded:tokens('/~01')[0],value:d['class/~ID'].score});
}
fs.writeFileSync(process.argv[2]??'results.json',JSON.stringify({scope:'Original bounded model for predefined test/replace fixture paths and Merge Patch behavior; not full RFC parser, validator, concurrency system or database',rows},null,2)+'\n');console.log(rows);
