const assert=require('node:assert/strict'), fs=require('node:fs'),crypto=require('node:crypto');
const hash=o=>crypto.createHash('sha256').update(JSON.stringify(o)).digest('hex');
// synthetic data, no third-party story or game API. Labels are not semantics.
const opt=(id,label,effect,available=true)=>({id,label,effect,available});
const a=opt('A','看圖','show-map'), b=opt('B','進入','enter-room');
const versions={
 baseline:[a,b],
 reorder:[b,a],
 relabel:[a,opt('B','前往房間','enter-room')],
 sameLabels:[opt('A','進入','show-map'),b],
 newEffect:[a,opt('B','進入','spend-ticket')],
 unavailable:[a,opt('B','進入','enter-room',false)],
 removed:[a,opt('C','進入','enter-garden')]
};
const previous={position:1,id:b.id,actionHash:hash(b.effect)};
const results={};
for(const [name,choices] of Object.entries(versions)){
 const available=choices.filter(c=>c.available);
 const positional=available[previous.position]??null;
 const candidate=choices.find(c=>c.id===previous.id);
 const status=!candidate?'missing':!candidate.available?'blocked':hash(candidate.effect)!==previous.actionHash?'changed':'matched';
 results[name]={positional:positional?{id:positional.id,effect:positional.effect}:null,semantic:{status,target:status==='matched'?candidate.id:null,effect:status==='matched'?candidate.effect:null}};
}
assert.equal(results.reorder.positional.id,'A');assert.equal(results.reorder.semantic.target,'B');
assert.equal(results.relabel.semantic.status,'matched');assert.equal(results.sameLabels.semantic.target,'B');
assert.equal(results.newEffect.semantic.status,'changed');assert.equal(results.unavailable.semantic.status,'blocked');assert.equal(results.removed.semantic.status,'missing');
fs.writeFileSync('results.json',JSON.stringify({ticket:previous,versions,results},null,2));
console.log(results)
