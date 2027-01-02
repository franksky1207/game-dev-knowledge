// Original analytic motion comparison, independent of libraries and render cadence.
import fs from 'node:fs';
const dt=0.001, end=1.5;
const commands=[{t:0,target:100},{t:.12,target:0},{t:.205,target:140},{t:.37,target:60},{t:.55,target:100}];
const strategies=['restart-tween','spring-underdamped','spring-critical','instant-reduced-motion'];
const round=x=>Math.round(x*1e6)/1e6;
function position(strategy,s,t){
 const u=Math.max(0,t-s.t), d=s.x-s.target;
 if(strategy==='instant-reduced-motion')return {x:s.target,v:0};
 if(strategy==='restart-tween'){
   const p=Math.min(1,u/.28);return {x:s.x+(s.target-s.x)*(3*p*p-2*p**3),v:(s.target-s.x)*(6*p-6*p*p)/.28};
 }
 const w=20,z=strategy==='spring-underdamped'?.65:1;
 if(z===1){
   const b=s.v+w*d, e=Math.exp(-w*u);
   return {x:s.target+e*(d+b*u),v:e*(b-w*(d+b*u))};
 }
 const a=z*w, wd=w*Math.sqrt(1-z*z), b=(s.v+a*d)/wd;
 const C=Math.cos(wd*u),S=Math.sin(wd*u),e=Math.exp(-a*u),y=d*C+b*S;
 return {x:s.target+e*y,v:e*(-d*wd*S+b*wd*C-a*y)};
}
const raw={}, results={};
for(const strategy of strategies){
 let state={x:0,v:0,t:0,target:0}, index=0;
 const transitions=[], series=[];
 for(let i=0;i<=Math.round(end/dt);i++){
   const t=round(i*dt);
   if(index<commands.length&&commands[index].t===t){
     const before=position(strategy,state,t),cmd=commands[index++];
     state={x:before.x,v:strategy==='restart-tween'||strategy==='instant-reduced-motion'?0:before.v,t,target:cmd.target};
     const after=position(strategy,state,t);
     transitions.push({t,target:cmd.target,positionBefore:round(before.x),velocityBefore:round(before.v),
       positionAfter:round(after.x),velocityAfter:round(after.v),
       positionJump:round(Math.abs(after.x-before.x)),velocityJump:round(Math.abs(after.v-before.v)),
       waitingForReversal: before.v*(cmd.target-before.x)<0, reversalDelayMs:null});
   }
   const p=position(strategy,state,t);
   series.push({t,x:p.x,v:p.v,target:state.target});
 }
 for(const [j,tr] of transitions.entries()){
   const first=series.findIndex(s=>s.t===tr.t), last=j===transitions.length-1?series.length:series.findIndex(s=>s.t===transitions[j+1].t);
   const segment=series.slice(first,last), lo=Math.min(tr.positionBefore,tr.target), hi=Math.max(tr.positionBefore,tr.target);
   tr.maxOutOfSegmentUnits=round(Math.max(0,...segment.map(s=>Math.max(lo-s.x,s.x-hi))));
   if(tr.waitingForReversal){
     const direction=Math.sign(tr.target-tr.positionBefore);
     const reversal=segment.find(s=>s.v*direction>=0);
     tr.reversalDelayMs=reversal?Math.round((reversal.t-tr.t)*1000):null;
   }
 }
 const lastSegment=series.filter(s=>s.t>=commands.at(-1).t);
 let firstRest=-1;
 for(let i=0;i<lastSegment.length;i++){
   if(lastSegment.slice(i).every(s=>Math.abs(s.x-s.target)<=1&&Math.abs(s.v)<=1)){firstRest=i;break;}
 }
 results[strategy]={transitions,maxPositionJump:Math.max(...transitions.map(t=>t.positionJump)),
  maxVelocityJump:Math.max(...transitions.map(t=>t.velocityJump)),maxOutOfSegmentUnits:Math.max(...transitions.map(t=>t.maxOutOfSegmentUnits)),
  finalSettlementMs:firstRest<0?null:Math.round((lastSegment[firstRest].t-commands.at(-1).t)*1000),
  finalPosition:round(series.at(-1).x)};
 raw[strategy]=series;
}
for(const k of ['spring-critical','spring-underdamped']) if(results[k].maxPositionJump>1e-6||results[k].maxVelocityJump>1e-6)throw Error('Continuity assertion');
const j=JSON.stringify({version:1,commands,settings:{omega:20,underdampedZeta:.65,criticalZeta:1,tweenDurationMs:280,sampleMs:1,endSec:end,restTolerancePosition:1,restToleranceVelocity:1},results},null,2)+'\n';
if(process.argv[2])fs.writeFileSync(process.argv[2],j);else process.stdout.write(j);
if(process.argv[3]){
 const colors={'restart-tween':'#dfaa05','spring-underdamped':'#38bdf8','spring-critical':'#80d09e','instant-reduced-motion':'#ed77a3'};
 const fx=t=>70+t/1.5*850, fy=x=>470-x/160*400;
 const path=arr=>arr.filter((s,i)=>i%5===0||i===arr.length-1).map((s,i)=>(i?'L':'M')+round(fx(s.t))+','+round(fy(s.x))).join(' ');
 let svg='<svg xmlns="http://www.w3.org/2000/svg" width="980" height="550" viewBox="0 0 980 550"><rect width="980" height="550" fill="#121a2b"/><g font-family="sans-serif" font-size="13" fill="#e7e7e7">';
 for(let v=0;v<=160;v+=40) svg+=`<path d="M70 ${fy(v)}H920" stroke="#44536a" stroke-width="1"/><text x="16" y="${fy(v)+4}">${v} px</text>`;
 for(const c of commands)svg+=`<path d="M${fx(c.t)} 60V470" stroke="#65758a" stroke-dasharray="3 5"/><text x="${fx(c.t)+4}" y="50">${c.t}s</text>`;
 for(const [name,series] of Object.entries(raw))svg+=`<path d="${path(series)}" fill="none" stroke="${colors[name]}" stroke-width="2" ${name==='instant-reduced-motion'?'stroke-dasharray="6 5"':''}/>`;
 strategies.forEach((name,i)=>{svg+=`<text x="${70+i*220}" y="515" fill="${colors[name]}">${name}</text>`;});
 svg+='<text x="70" y="28" font-size="18">Retargeted display values (synthetic analytic model, not a UX test)</text></g></svg>\n';
 fs.writeFileSync(process.argv[3],svg);
}
