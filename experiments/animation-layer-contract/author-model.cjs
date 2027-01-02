/** Self-authored constrained stage DATA experiment; no game logic or third-party formats. */
const fs=require('fs');
const assert=require('assert/strict');
const model={
 durationMs:1000,
 layers:[
  {id:'world',parent:null,z:0,asset:'room',x:0,y:0,scale:1,opacity:1},
  {id:'actor',parent:'world',z:1,asset:'silhouette',x:20,y:10,scale:1,opacity:1},
  {id:'label',parent:'actor',z:2,asset:'textLabel',x:12,y:-15,scale:1,opacity:1}
 ],
 tracks:[
  {node:'world',property:'scale',interpolation:'linear',keys:[[0,1],[1000,2]]},
  {node:'actor',property:'x',interpolation:'linear',keys:[[0,20],[1000,80]]},
  {node:'label',property:'opacity',interpolation:'step',keys:[[0,0],[400,1],[900,0]]}
 ],
 markers:[{id:'arrival',ms:600,kind:'presentationCue',cue:'show-caption'}]
};
const assets=new Set(['room','silhouette','textLabel']), properties=new Set(['x','y','scale','opacity']);
const cueNames=new Set(['show-caption']);
function validate(doc){
 if(!Number.isFinite(doc.durationMs)||doc.durationMs<=0)throw Error('duration');
 const ids=new Map();
 for(const l of doc.layers){if(ids.has(l.id))throw Error('duplicate-id');if(!assets.has(l.asset))throw Error('unknown-asset');if(![l.x,l.y,l.scale,l.opacity,l.z].every(Number.isFinite))throw Error('nonfinite');if(l.scale<=0||l.opacity<0||l.opacity>1)throw Error('range');ids.set(l.id,l);}
 for(const layer of ids.values()){
  let seen=new Set([layer.id]), parent=layer.parent;
  while(parent!==null){if(seen.has(parent))throw Error('cycle');if(!ids.has(parent))throw Error('missing-parent');seen.add(parent);parent=ids.get(parent).parent;}
 }
 const claims=new Set();
 for(const t of doc.tracks){
   if(!ids.has(t.node)||!properties.has(t.property))throw Error('unknown-target');
   const claim=t.node+'/'+t.property;if(claims.has(claim))throw Error('duplicate-target');claims.add(claim);
   if(!['linear','step'].includes(t.interpolation))throw Error('interpolation');
   if(t.keys.length<1)throw Error('empty-track');
   let last=-Infinity;
   for(const [ms,v] of t.keys){if(!Number.isFinite(ms)||!Number.isFinite(v)||ms<0||ms>doc.durationMs||ms<=last)throw Error('key-time-value');if((t.property==='scale'&&v<=0)||(t.property==='opacity'&&(v<0||v>1)))throw Error('key-range');last=ms}
 }
 const markerIds=new Set();
 for(const m of doc.markers){if(markerIds.has(m.id))throw Error('duplicate-marker');if(m.kind!=='presentationCue'||!cueNames.has(m.cue)||!Number.isFinite(m.ms)||m.ms<0||m.ms>doc.durationMs)throw Error('marker-invalid');markerIds.add(m.id);}
 return ids;
}
function sample(t,ms){
 const k=t.keys;
 if(ms<=k[0][0])return k[0][1];
 for(let i=1;i<k.length;i++){if(ms===k[i][0])return k[i][1];if(ms<k[i][0])return t.interpolation==='step'?k[i-1][1]:k[i-1][1]+(k[i][1]-k[i-1][1])*(ms-k[i-1][0])/(k[i][0]-k[i-1][0]);}
 return k.at(-1)[1];
}
function pose(doc,ms){
 ms=Math.min(Math.max(ms,0),doc.durationMs);
 const layers=new Map(doc.layers.map(l=>[l.id,{...l}]));
 for(const t of doc.tracks)layers.get(t.node)[t.property]=sample(t,ms);
 const resolved=new Map();
 function world(id){
  if(resolved.has(id))return resolved.get(id);
  const local=layers.get(id);
  let w={...local};
  if(local.parent!==null){const p=world(local.parent);w.x=p.x+local.x*p.scale;w.y=p.y+local.y*p.scale;w.scale=p.scale*local.scale;/* opacity stays local; group/object composition is renderer policy, never flatten here */}
  resolved.set(id,w);return w;
 }
 return [...layers.keys()].map(world).sort((a,b)=>a.z-b.z||a.id.localeCompare(b.id));
}
validate(model);
const scrubTimes=[900,100,500,0,1000,500,400,899,900];
let direct=scrubTimes.map(ms=>({ms,pose:pose(model,ms)}));
assert.deepEqual(direct[2].pose,direct[5].pose);
assert.equal(direct[6].pose.find(x=>x.id==='label').opacity,1);
assert.equal(direct[8].pose.find(x=>x.id==='label').opacity,0);
let invalid={};
let mutations={
 'duplicate-target':d=>d.tracks.push({...d.tracks[0]}),
 'same-key-time':d=>d.tracks[0].keys[1][0]=0,
 'missing-parent':d=>d.layers[1].parent='missing',
 'cycle':d=>d.layers[0].parent='label',
 'bad-asset':d=>d.layers[1].asset='missing',
 'singular-scale':d=>d.tracks[0].keys[1][1]=0,
 'unknown-target':d=>d.tracks[0].property='gold',
 'unsafe-marker':d=>d.markers[0].kind='creditCurrency',
 'duplicate-id':d=>d.layers.push({...d.layers[0]}),
 'bad-alpha':d=>d.tracks[2].keys[0][1]=2
};
for(const [name,mutate] of Object.entries(mutations)){let d=structuredClone(model);mutate(d);try{validate(d);invalid[name]='FAILED';}catch(e){invalid[name]=e.message;}assert.notEqual(invalid[name],'FAILED')}
const reversed=structuredClone(model);reversed.layers.reverse();reversed.tracks.reverse();validate(reversed);assert.deepEqual(pose(reversed,550),pose(model,550));
// Compare disjoint side effects: PREVIEW is pure; forward playback can emit typed presentation cue once per session.
// Rewind deliberately never emits; explicit new session may replay presentation cues, not business transactions.
function playMarkers(doc,from,to,session,ledger){
 if(to<=from)return [];
 return doc.markers.filter(m=>m.ms>from&&m.ms<=to&&!ledger.has(session+'/'+m.id)).map(m=>{ledger.add(session+'/'+m.id);return m.id});
}
const ledger=new Set();
const sequence=[['preview',0,900,'s1'],['play',0,900,'s1'],['play',900,100,'s1'],['play',100,900,'s1'],['play',0,900,'s2']];
const cueEvents=sequence.map(([mode,f,t,s])=>({mode,from:f,to:t,session:s,emitted:mode==='preview'?(pose(model,t),[]):playMarkers(model,f,t,s,ledger)}));
assert.deepEqual(cueEvents.map(e=>e.emitted),[[],['arrival'],[],[],['arrival']]);
const result={model, scrubTimes, snapshots:direct, invalid, layerOrderIndependent:true,cueEvents};
fs.writeFileSync(__dirname+'/model-results.json',JSON.stringify(result,null,2)+'\n');console.log('validated 10 invalid inputs, scrub exact, STEP boundary, independent storage order, preview vs play cue ledger');
