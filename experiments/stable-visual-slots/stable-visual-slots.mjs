// Original isolated experiment, no third-party code or game dependencies.
// Node: node experiments/stable-visual-slots/stable-visual-slots.mjs
// Synthetic normalized screen bounds; visible bodies are conservative
// bottom-center AABBs (not game collision radii). No real game measurements.
const GAP=.012, DX=.152, DY=.192, FRAMES=96;
const scenarios=[
 {name:"center-8",n:8,b:[0,0,1,1],owner:t=>[.5,.64]},
 {name:"center-18",n:18,b:[0,0,1,1],owner:t=>[.5,.64]},
 {name:"left-edge-12",n:12,b:[0,0,1,1],owner:t=>[.09,.56]},
 {name:"moving-12",n:12,b:[0,0,1,1],owner:t=>[.09+.82*t/(FRAMES-1),.67]},
 {name:"short-region-12",n:12,b:[.05,.12,.95,.70],owner:t=>[.50,.49]},
 {name:"overload-40",n:40,b:[0,0,1,1],owner:t=>[.5,.64]},
];
const slots=[];
for(let y=-6;y<=6;y++)for(let x=-7;x<=7;x++)if(x||y)
 slots.push({key:x+":"+y,x,y,score:3*Math.abs(y)+Math.abs(x)});
slots.sort((a,b)=>a.score-b.score||Math.abs(a.y)-Math.abs(b.y)||Math.abs(a.x)-Math.abs(b.x)||a.y-b.y||a.x-b.x);
const body=(x,y,w,h)=>({l:x-w/2,r:x+w/2,t:y-h,b:y});
const intersects=(a,b,g=GAP)=>a.l<b.r+g-1e-10&&b.l<a.r+g-1e-10&&a.t<b.b+g-1e-10&&b.t<a.b+g-1e-10;
const inside=(r,b)=>r.l>=b[0]-1e-10&&r.t>=b[1]-1e-10&&r.r<=b[2]+1e-10&&r.b<=b[3]+1e-10;
function place(sc,owner,list,previous,retain){
 const boxes=[body(...owner,.13,.18)],assigned=new Map(),used=new Set();
 let checks=0;
 function fit(actor,slot){
  checks++;
  if(used.has(slot.key))return false;
  const r=body(owner[0]+slot.x*DX,owner[1]+slot.y*DY,actor.w,actor.h);
  if(!inside(r,sc.b)||boxes.some(b=>intersects(r,b)))return false;
  boxes.push(r);used.add(slot.key);assigned.set(actor.id,slot);return true;
 }
 if(retain)for(const actor of list){const prior=previous.get(actor.id);if(prior)fit(actor,prior);}
 for(const actor of list)if(!assigned.has(actor.id))for(const slot of slots)if(fit(actor,slot))break;
 return {assigned,boxes,checks};
}
function pairs(boxes){let n=0;for(let i=0;i<boxes.length;i++)for(let j=0;j<i;j++)if(intersects(boxes[i],boxes[j]))n++;return n;}
function rng(seed){let x=seed>>>0;return ()=>{x=(Math.imul(1664525,x)+1013904223)>>>0;return x/4294967296;}}
function run(){
 const result=[];
 for(const [i,sc] of scenarios.entries()){
  const random=rng(20270102+i);let next=0;
  const make=()=>({id:next++,w:.065+.07*random(),h:.09+.07*random()});
  let list=Array.from({length:sc.n},make),prevNever=new Map(),prevRetain=new Map();
  const stat=()=>({totalUnplaced:0,unplacedFrames:0,maxUnplaced:0,violatingPairs:0,outOfBounds:0,reassignedSurvivors:0,enterExitSlot:0,candidateTests:0});
  const naive=stat(),retained=stat();let baselinePairs=0,baselineOut=0;
  for(let t=0;t<FRAMES;t++){
   if(t>0&&t%3===0){list.splice(Math.floor(random()*list.length),1);list.push(make());}
   const o=sc.owner(t);const original=[body(...o,.13,.18),...list.map(a=>body(...o,a.w,a.h))];
   baselinePairs+=pairs(original);baselineOut+=original.filter(b=>!inside(b,sc.b)).length;
   for(const [retain,m,prev] of [[false,naive,prevNever],[true,retained,prevRetain]]){
    const authority=JSON.stringify([o,list]);
    const v=place(sc,o,list,prev,retain),n=list.length-v.assigned.size;
    if(JSON.stringify([o,list])!==authority)throw Error('layout mutates authority input');
    m.totalUnplaced+=n;m.unplacedFrames+=Number(n>0);m.maxUnplaced=Math.max(m.maxUnplaced,n);m.violatingPairs+=pairs(v.boxes);
    m.outOfBounds+=v.boxes.filter(b=>!inside(b,sc.b)).length;m.candidateTests+=v.checks;
    if(t)for(const actor of list){const before=prev.get(actor.id),after=v.assigned.get(actor.id);if(before&&after&&before.key!==after.key)m.reassignedSurvivors++;else if(Boolean(before)!==Boolean(after))m.enterExitSlot++;}
    if(retain)prevRetain=v.assigned;else prevNever=v.assigned;
   }
  }
  result.push({scenario:sc.name,actors:sc.n,frames:FRAMES,baselinePairs,baselineOut,stateless:naive,retained});
 }
 return result;
}
function assertResults(rows){
 for(const r of rows)for(const k of ["stateless","retained"]){
  if(r[k].violatingPairs||r[k].outOfBounds)throw Error("accepted slot collision/out of bounds: "+r.scenario+" "+k);
 }
 if(rows.find(r=>r.scenario==="overload-40").retained.totalUnplaced<=0)throw Error("capacity failure must be explicit");
 if(rows.find(r=>r.scenario==="center-8").retained.totalUnplaced)throw Error("small case should place all");
 return rows;
}
const result=assertResults(run());
if(JSON.stringify(result)!==JSON.stringify(assertResults(run())))throw Error("repeat not deterministic");
console.log(JSON.stringify({seedBase:20270102,framesPerScenario:FRAMES,gap:GAP,slotStep:[DX,DY],result},null,2));
