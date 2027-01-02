// Original synthetic numerical experiment, no external dependencies.
// node presentation-time.mjs [output.json] (Node 20+)
import fs from 'node:fs';
const US = 1_000_000, T = 10 * US, step = 10_000;
const ticks = (hz) => Array.from({length: hz*10+1}, (_,i) => Math.round(i*US/hz));
let seed=1729;
const rng = () => ((seed=Math.imul(1664525,seed)+1013904223|0)>>>0)/2**32;
const jittered=[0];
while(jittered.at(-1)<T){
  let delta=5000+Math.round(rng()*28000);
  if(jittered.length%53===0) delta+=95000;
  jittered.push(Math.min(T,jittered.at(-1)+delta));
}
const schedules={'30Hz':ticks(30),'60Hz':ticks(60),'120Hz':ticks(120),'jitter+dropped':jittered};
const round=(x)=>Math.round(x*1e6)/1e6;
const stats=(a)=>{let b=[...a].sort((x,y)=>x-y);return {mean:round(a.reduce((n,x)=>n+x,0)/a.length),p95:round(b[Math.ceil(.95*b.length)-1]),max:round(b.at(-1))};};
function oscillator(times,fixed){
  let x=1,v=0,sim=0,acc=0; const crossing=[];
  const advance=(dtUS)=>{
    const old=x, dt=dtUS/US;
    // Symplectic Euler, illustrative integration only.
    v-=16*x*dt; x+=v*dt;
    if(old>0&&x<=0) crossing.push(round((sim+dtUS*old/(old-x))/US));
    sim+=dtUS;
  };
  for(let i=1;i<times.length;i++){
    const delta=times[i]-times[i-1];
    if(fixed){acc+=delta;while(acc>=step){advance(step);acc-=step;}}
    else advance(delta);
  }
  return {x:round(x), v:round(v), ticksUS:sim,
    absolutePositionError:round(Math.abs(x-Math.cos(4*T/US))),
    energyDrift:round((.5*v*v+8*x*x)/8-1),
    downwardZeroCrossingsSec:crossing};
}
function presentation(times){
  const velocity=120; // pixels/sec
  let previous=0,current=0,acc=0,sim=0;
  let oldDisplay={hold:0,interpolated:0}, oldExpected={hold:0,interpolated:0};
  let position={hold:[],interpolated:[]}, speed={hold:[],interpolated:[]};
  for(let i=1;i<times.length;i++){
    const delta=times[i]-times[i-1];
    acc+=delta;
    while(acc>=step){previous=current;sim+=step;current=velocity*sim/US;acc-=step;}
    const displayed={hold:current, interpolated: previous+(current-previous)*acc/step};
    const expected={hold:velocity*times[i]/US,interpolated:velocity*Math.max(0,times[i]-step)/US};
    for(const key of Object.keys(displayed)){
      position[key].push(Math.abs(displayed[key]-expected[key]));
      // Velocity deviation compared at corresponding hold (real) or interpolation (one tick late) timestamp.
      speed[key].push(Math.abs(((displayed[key]-oldDisplay[key])-(expected[key]-oldExpected[key]))/(delta/US)));
    }
    oldDisplay=displayed;oldExpected=expected;
  }
  return {frames:times.length-1,hold:{positionErrorPixels:stats(position.hold),speedErrorPixelsPerSec:stats(speed.hold)},
    interpolated:{positionErrorPixelsAtDelayedTime:stats(position.interpolated),speedErrorPixelsPerSec:stats(speed.interpolated),presentationLagMs:step/1000}};
}
const out={
  version:1,seed:1729,durationSec:10,tickMs:step/1000,springAngularFrequencyRadSec:4,
  analytic:{x:round(Math.cos(4*T/US)),v:round(-4*Math.sin(4*T/US)), downwardCrossingSec:Array.from({length:7},(_,i)=>(Math.PI/2+2*Math.PI*i)/4).filter(t=>t<=10).map(round)},
  schedules:{},policyCases:{}
};
for(const [name,times] of Object.entries(schedules))out.schedules[name]={
  variableIntegration:oscillator(times,false),
  fixedIntegration:oscillator(times,true),
  presentation:presentation(times)
};
const fix=Object.values(out.schedules).map(o=>JSON.stringify(o.fixedIntegration));
out.fixedExactlySame=fix.every(v=>v===fix[0]);
const teleportFrom=10,teleportTo=1000,alpha=.8;
out.discontinuousTeleport={from:teleportFrom,to:teleportTo,alpha,withoutReset:round(teleportFrom+(teleportTo-teleportFrom)*alpha),withReset:teleportTo,ghostPathErrorPixels:round(Math.abs(teleportTo-(teleportFrom+(teleportTo-teleportFrom)*alpha)))};
for(const name of ['fully-catch-up','bounded-8-discard','bounded-8-retain','deliberate-pause']){
  const hitch=2*US;
  let acc=name==='deliberate-pause'?0:hitch, advanced=0;
  const max=name==='fully-catch-up'?Infinity:8;
  while(acc>=step&&advanced<max){advanced++;acc-=step;}
  const discarded=name==='bounded-8-discard'?acc:0;
  acc-=discarded;
  out.policyCases[name]={elapsedWallMs:2000,ticksProcessed:advanced,simulationAdvanceMs:advanced*step/1000,debtMs:acc/1000,discardedMs:discarded/1000,pausedWallMs:name==='deliberate-pause'?2000:0};
}
if(!out.fixedExactlySame)throw new Error('Fixed-step authority differs by schedule');
for(const row of Object.values(out.schedules)){
  if(row.presentation.interpolated.positionErrorPixelsAtDelayedTime.max>0.000001)throw new Error('Interpolation mismatch');
}
const text=JSON.stringify(out,null,2)+'\n';
if(process.argv[2])fs.writeFileSync(process.argv[2],text);else process.stdout.write(text);
