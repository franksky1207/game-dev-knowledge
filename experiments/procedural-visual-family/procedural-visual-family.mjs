// Original vector grammar; no external assets, packages or procedural library code.
import fs from 'node:fs';
import crypto from 'node:crypto';
const VERSION='ornament-grammar:v1';
const PALETTES=[
 {ground:'#172a33',ink:'#f0dbaa',secondary:'#9ebcaa',accent:'#c97c58'},
 {ground:'#241f31',ink:'#ecd6ad',secondary:'#b6b8e0',accent:'#c98d9d'},
 {ground:'#182f31',ink:'#e8e5b6',secondary:'#91cdbd',accent:'#cb9571'},
];
const round=x=>Math.round(x*1000)/1000;
const key64=(...parts)=>crypto.createHash('sha256').update(JSON.stringify(parts)).digest().readUInt32BE(0);
function seq(seed){
 let state=(seed>>>0)||1;
 return ()=>{state^=state<<13;state^=state>>>17;state^=state<<5;return (state>>>0)/4294967296;};
}
function sample(seed,policy){
 if(policy==='global-stream'){const r=seq(seed);return ()=>r();}
 // Stable role/instance-specific key. Role IDs are versioned interface, not drawn order.
 return role=>key64(VERSION,seed,role)/4294967296;
}
function pick(r,role,values){return values[Math.min(values.length-1,Math.floor(r(role)*values.length))];}
function variant(seed,policy,extra,override={}){
 const r=sample(seed,policy);
 // New accessory inserted before base generation: intended to affect accessory only.
 const added=[];
 if(extra)for(let i=0;i<7;i++)added.push(round(r('accessory/extra/'+i)));
 const base={
   motif:pick(r,'motif',['petal','orbit','fan']),
   petalCount:pick(r,'count',[5,6,7,8]),
   coreRadius:round(17+6*r('core-radius')),
   motifReach:round(51+11*r('reach')),
   phase:round(r('phase')*2*Math.PI),
   curvature:round(.27+.18*r('curve')),
   palette:pick(r,'palette',[0,1,2]),
   indexStyle:pick(r,'index-style',['short','long']),
 };
 // Semantic spacing rule: separate motifs keep their Bezier controls within a reserved angular sector;
// the orbit motif intentionally permits overlapping/weaving curves rather than falsely promising disjointness.
 if(base.motif!=='orbit')base.curvature=round(Math.min(base.curvature,.85*Math.PI/base.petalCount));
 const ornament={ticks:pick(r,'rim/ticks',[12,16,20,24]),jewelCount:pick(r,'jewel-count',[3,4,5]),jewelSize:round(2.5+r('jewel-size')*1.5)};
 return{version:VERSION,seed,base:{...base,...override},ornament,added};
}
const deg=a=>a*180/Math.PI;
const p=(r,t)=>[round(100+r*Math.cos(t)),round(100+r*Math.sin(t))];
const xy=([x,y])=>x+' '+y;
const line=(r1,r2,t,color,w,opacity=1)=>`<path d="M${xy(p(r1,t))}L${xy(p(r2,t))}" fill="none" stroke="${color}" stroke-width="${w}" stroke-opacity="${opacity}" stroke-linecap="round"/>`;
const circle=(r,stroke,fill='none',width=1)=>`<circle cx="100" cy="100" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${width}"/>`;
function badge(v){
 const b=v.base,{ground,ink,secondary,accent}=PALETTES[b.palette];
 let svg=`<rect width="200" height="200" rx="15" fill="${ground}"/>`;
 svg+=circle(78,ink,'none',2)+circle(72,secondary,'none',.8)+circle(64,secondary,'none',.6);
 // Optional decorative ring of tiny glyphs only; base unchanged under keyed channel.
 for(let i=0;i<v.added.length;i++){
   const A=i*2*Math.PI/v.added.length+.17;
   const [x,y]=p(83,A),r=2.1+v.added[i]*1.7;svg+=`<circle cx="${x}" cy="${y}" r="${round(r)}" fill="${accent}"/>`;
 }
 for(let i=0;i<v.ornament.ticks;i++){
   const t=2*Math.PI*i/v.ornament.ticks;
   svg+=line(b.indexStyle==='short'?68:66,71,t,ink,i%4===0?1.6:.7,.83);
 }
 for(let i=0;i<b.petalCount;i++){
   const a=b.phase+2*Math.PI*i/b.petalCount;
   const reach=b.motifReach,inner=b.coreRadius+7;
   if(b.motif==='petal'){
     const d=b.curvature; const A=p(inner,a),B=p(reach,a),C=p(reach*.68,a-d),D=p(reach*.88,a-d*.85),
       E=p(reach*.88,a+d*.85),F=p(reach*.68,a+d);
     svg+=`<path d="M${xy(A)} C${xy(C)} ${xy(D)} ${xy(B)} C${xy(E)} ${xy(F)} ${xy(A)}Z" fill="${secondary}" fill-opacity=".16" stroke="${ink}" stroke-width="1.6"/>`;
     svg+=line(inner+4,reach-7,a,secondary,.8,.9);
   }else if(b.motif==='orbit'){
     const d=b.curvature;const A=p(inner,a-d),B=p(reach,a),C=p(reach*.6,a-d*1.8),D=p(reach,a-d);
     const E=p(reach,a+d),F=p(reach*.76,a+d*1.8),G=p(inner,a+d);
     svg+=`<path d="M${xy(A)} Q${xy(C)} ${xy(D)} C${xy(B)} ${xy(E)} ${xy(G)} Q${xy(F)} ${xy(A)}Z" fill="${secondary}" fill-opacity=".11" stroke="${ink}" stroke-width="1.5"/>`;
   }else{
     const d=b.curvature;const A=p(inner,a),B=p(reach*.83,a-d),C=p(reach,a),D=p(reach*.83,a+d);
     svg+=`<path d="M${xy(A)} L${xy(B)} Q${xy(C)} ${xy(D)} Z" stroke="${ink}" stroke-width="1.6" fill="${secondary}" fill-opacity=".15"/>`;
     svg+=`<path d="M${xy(B)} Q${xy(p(reach*.78,a))} ${xy(D)}" fill="none" stroke="${secondary}" stroke-width=".8"/>`;
   }
   const [x,y]=p(reach+3,a);svg+=`<circle cx="${x}" cy="${y}" r="1.8" fill="${accent}"/>`;
 }
 svg+=circle(b.coreRadius+2,ink,ground,1.8)+circle(b.coreRadius-3,secondary,'none',.8);
 const poly=Array.from({length:v.ornament.jewelCount*2},(_,i)=>xy(p(i%2?4:b.coreRadius-6,b.phase+i*Math.PI/v.ornament.jewelCount))).join(' ');
 svg+=`<polygon points="${poly}" fill="${accent}" stroke="${ink}" stroke-width="1.2"/>`;
 svg+=circle(v.ornament.jewelSize,ink,ground,1.2);
 return svg;
}
function luminance(hex){
 const rgb=hex.slice(1).match(/../g).map(v=>parseInt(v,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
 return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];
}
const contrast=(a,b)=>{let x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);};
const fields={
  globalChanges:{},keyedChanges:{},keyedOrnamentChanges:{}
};
const signatures=new Set(),motifs={},all=[];
for(let seed=100;seed<164;seed++){
 const a=variant(seed,'global-stream',false),b=variant(seed,'global-stream',true),c=variant(seed,'keyed-roles',false),d=variant(seed,'keyed-roles',true);
 const sig=JSON.stringify(c.base);
 signatures.add(sig);motifs[c.base.motif]=(motifs[c.base.motif]||0)+1;
 for(const k of Object.keys(a.base)){
   fields.globalChanges[k]=(fields.globalChanges[k]||0)+Number(a.base[k]!==b.base[k]);
   fields.keyedChanges[k]=(fields.keyedChanges[k]||0)+Number(c.base[k]!==d.base[k]);
 }
 for(const k of Object.keys(c.ornament))fields.keyedOrnamentChanges[k]=(fields.keyedOrnamentChanges[k]||0)+Number(c.ornament[k]!==d.ornament[k]);
 // Whole artwork envelope derived conservatively from explicit grammar.
 const maxR=Math.max(79,83+(d.added.length?Math.max(...d.added)*1.7+2.1:0),d.base.motifReach+4.8);
 if(maxR>90||d.base.coreRadius+7>=d.base.motifReach||(d.base.motif!=='orbit'&&d.base.curvature>Math.PI/d.base.petalCount))throw Error('Geometry constraints fail');
 const roleContrast=contrast(PALETTES[c.base.palette].ink, PALETTES[c.base.palette].ground);
 if(roleContrast<4.5)throw Error('Primary ink contrast insufficient');
 all.push({seed,variant:c,optionalEnvelopeRadius:round(maxR),primaryInkBackgroundContrast:round(roleContrast)});
}
if(Object.values(fields.keyedChanges).some(Boolean)||Object.values(fields.keyedOrnamentChanges).some(Boolean))throw Error('Unrelated keyed layer changed');
function coordinateNoise(seed,channel,x){
 const k=Math.floor(x), t=x-k, e=t*t*(3-2*t);
 const a=key64(VERSION,seed,channel,k)/4294967296,b=key64(VERSION,seed,channel,k+1)/4294967296;
 return (1-e)*a+e*b;
}
const signals={independent:Array.from({length:64},(_,i)=>key64(VERSION,111,'white',i)/4294967296),
  smooth:Array.from({length:64},(_,i)=>coordinateNoise(111,'smooth',i*.11)),
  multiscale:Array.from({length:64},(_,i)=>.62*coordinateNoise(111,'s-1',i*.11)+.28*coordinateNoise(111,'s-2',i*.22)+.1*coordinateNoise(111,'s-3',i*.44))};
const signalStats={};
for(const [name,values] of Object.entries(signals)){
  const diffs=values.slice(1).map((v,i)=>Math.abs(v-values[i]));
  const second=values.slice(2).map((v,i)=>Math.abs(v-2*values[i+1]+values[i]));
  signalStats[name]={meanAdjacentDelta:round(diffs.reduce((a,b)=>a+b,0)/diffs.length),
    meanSecondDifference:round(second.reduce((a,b)=>a+b,0)/second.length),values:values.map(round)};
}
const out={version:VERSION,seeds:[100,163],paletteTokens:PALETTES,pairedSamples:64,
  fields,distinctKeyedBaseParameterSets:signatures.size,motifVariety:motifs,all,
  noiseSignals:signalStats,constraints:{maxEnvelopeRadius:90,viewBox:200,primaryInkBackgroundContrastMinProxy:4.5,motifReachMin:51,motifReachMax:62}};
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(out,null,2)+'\n');
const entries=[];
const seed=104;
entries.push(['Global / original',variant(seed,'global-stream',false)],['Global / added ring',variant(seed,'global-stream',true)],['Keyed / original',variant(seed,'keyed-roles',false)],['Keyed / added ring',variant(seed,'keyed-roles',true)]);
const familySeeds=[101,112,123,134,145,156];familySeeds.forEach(s=>entries.push(['Family / seed '+s,variant(s,'keyed-roles',false)]));
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="790" viewBox="0 0 1100 790"><rect width="1100" height="790" fill="#0e1822"/><g fill="#e7d7b1" font-family="sans-serif"><text x="28" y="32" font-size="20">Original procedural family: scoped variation and edit isolation</text>';
entries.forEach(([label,v],i)=>{
 const row=i<4?0:1+Math.floor((i-4)/3), col=i<4?i:(i-4)%3;
 const xx=i<4?28+268*col:161+268*col, yy=48+242*row;
 svg+=`<g transform="translate(${xx} ${yy})">${badge(v)}<text x="0" y="220" font-size="14">${label}</text><text x="0" y="237" font-size="12" opacity=".7">${v.base.motif} · ${v.base.petalCount} · palette ${v.base.palette+1}</text></g>`;
});
svg+='</g></svg>\n';
if(process.argv[3])fs.writeFileSync(process.argv[3],svg);

if(process.argv[4]){
 let chart='<svg xmlns="http://www.w3.org/2000/svg" width="780" height="465" viewBox="0 0 780 465"><rect width="780" height="465" fill="#12232c"/><g font-family="sans-serif" fill="#eedbb3"><text x="22" y="29" font-size="19">Independent samples vs coordinate noise (original signals)</text>';
 const css=['#db9a75','#a0d6c5','#e7ce8d'];
 Object.entries(signals).forEach(([name,values],j)=>{
    const y=47+135*j;
    chart+=`<rect x="22" y="${y}" width="736" height="104" rx="7" fill="#1b3440"/><path d="M22 ${y+52}H758" stroke="#355864" stroke-dasharray="3 4"/>`;
    const pts=values.map((v,i)=>round(24+i*732/63)+','+round(y+8+(1-v)*88)).join(' ');
    chart+=`<polyline points="${pts}" stroke="${css[j]}" stroke-width="2.6" stroke-linejoin="round" fill="none"/><text x="24" y="${y+122}" font-size="13">${name}, mean adjacent delta ${signalStats[name].meanAdjacentDelta}</text>`;
 });
 chart+='</g></svg>\n';fs.writeFileSync(process.argv[4],chart);
}
