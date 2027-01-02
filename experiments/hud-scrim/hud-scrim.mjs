// Original isolated comparison. No game or third-party code/assets.
// node experiments/hud-scrim/hud-scrim.mjs > experiments/hud-scrim/hud-scrim.results.json
// node experiments/hud-scrim/hud-scrim.mjs --svg > experiments/hud-scrim/hud-scrim.preview.svg
const VIEWS=[[320,720],[390,844],[844,390],[1024,360],[1280,900],[1440,900]];
const SCENES=['night','snow','moving-light'],FRAMES=24;
const FG=[246,235,212],TINT=[12,19,28],TARGET=4.5;
const STEPS=[0,.15,.30,.45,.60,.75,.90,1];
const clamp=n=>Math.max(0,Math.min(255,Math.round(n)));
const linear=n=>{n/=255;return n<=.04045?n/12.92:((n+.055)/1.055)**2.4};
const luminance=c=>.2126*linear(c[0])+.7152*linear(c[1])+.0722*linear(c[2]);
const contrast=(a,b)=>{const l=[luminance(a),luminance(b)].sort((a,b)=>b-a);return (l[0]+.05)/(l[1]+.05)};
const mix=(a,b,t)=>a.map((n,i)=>clamp(n*(1-t)+b[i]*t));
function pixel(scene,x,y,t){
 const stripe=(Math.sin(x*36+y*17)+1)/2;
 const clouds=.5+.5*Math.cos(y*12+x*4);
 const hot=Math.exp(-((x-(t/(FRAMES-1))*.9-.05)**2+(y-.30-.38*Math.sin(t/9))**2)/.013);
 const c=scene==='night'?[12+38*clouds,27+39*stripe,55+56*clouds]
   :scene==='snow'?[174+77*clouds,185+66*stripe,191+60*clouds]
   :[20+92*stripe+148*hot,38+86*clouds+135*hot,55+102*stripe+110*hot];
 return c.map(clamp);
}
function rects(w,h){
 // Positions and font size are held fixed across candidates; no invisible clipping.
 // Two separate text regions: compact top HUD and bottom dialogue.
 const top={x:12,y:12,w:Math.min(190,w-24),h:42};
 const bottom={x:12,y:h-(w<h?124:80)-12,w:w-24,h:w<h?124:80};
 return [top,bottom].map(r=>({...r,textX:r.x+10,textY:r.y+10,textW:r.w-20,textH:r.h-20}));
}
function samples(scene,w,h,box,t){
 const a=[];
 for(let j=0;j<8;j++)for(let i=0;i<20;i++)
  a.push(pixel(scene,(box.textX+box.textW*(i+.5)/20)/w,(box.textY+box.textH*(j+.5)/8)/h,t));
 return a;
}
function minAlpha(colors){return STEPS.find(a=>colors.every(c=>contrast(FG,mix(c,TINT,a))+1e-9>=TARGET));}
const STRATS=['bare','full-75','local-75','adaptive-frame','stable-scene'];
function measurement(scene,w,h){
 const boxes=rects(w,h),all=boxes.map(b=>Array.from({length:FRAMES},(_,t)=>samples(scene,w,h,b,t)));
 const stable=all.map(fs=>minAlpha(fs.flat()));
 const dynamic=all.map(fs=>fs.map(minAlpha));
 if([...stable,...dynamic.flat()].some(a=>a===undefined))throw new Error('no contrast solution');
 const out={};
 for(const s of STRATS){
  let failed=0,total=0,min=Infinity,areaLoss=0,changed=0,prev;
  for(let t=0;t<FRAMES;t++){
   const op=boxes.map((b,i)=>s==='bare'?0:s==='full-75'||s==='local-75'?.75:s==='adaptive-frame'?dynamic[i][t]:stable[i]);
   if(prev)changed+=op.filter((v,i)=>v!==prev[i]).length;
   prev=op;
   for(let i=0;i<boxes.length;i++)for(const c of all[i][t]){
    const v=contrast(FG,mix(c,TINT,op[i]));min=Math.min(min,v);total++;if(v+1e-9<TARGET)failed++;
   }
   // Proxy for art occlusion: screen area × opacity, NOT GPU usage or image quality.
   areaLoss+=s==='full-75'?.75:boxes.reduce((sum,b,i)=>sum+b.w*b.h*op[i]/(w*h),0);
  }
  out[s]={tested:total,failed,minContrast:+min.toFixed(3),weightedArtTintPct:+(100*areaLoss/FRAMES).toFixed(3),panelOpacityChanges:changed};
 }
 return {scene,viewport:[w,h],stableAlpha:stable,result:out};
}
const rows=VIEWS.flatMap(([w,h])=>SCENES.map(s=>measurement(s,w,h)));
if(rows.some(r=>r.result['stable-scene'].failed||r.result['adaptive-frame'].failed))throw Error('target failed');
if(rows.every(r=>r.result.bare.failed===0))throw Error('no stress case');
const summary=Object.fromEntries(STRATS.map(s=>[s,{
 tested:rows.reduce((a,r)=>a+r.result[s].tested,0),failed:rows.reduce((a,r)=>a+r.result[s].failed,0),
 minContrast:Math.min(...rows.map(r=>r.result[s].minContrast)),
 avgWeightedArtTintPct:+(rows.reduce((a,r)=>a+r.result[s].weightedArtTintPct,0)/rows.length).toFixed(3),
 panelOpacityChanges:rows.reduce((a,r)=>a+r.result[s].panelOpacityChanges,0)
}]));
if(process.argv.includes('--svg')){
 const html=['<svg xmlns="http://www.w3.org/2000/svg" width="1250" height="680" viewBox="0 0 1250 680">','<rect width="1250" height="680" fill="#10151f"/><g font-family="sans-serif" fill="#f6ebd4"><text x="25" y="28" font-size="17">SYNTHETIC HUD / contrast and art-preservation comparison (not a game design)</text>'];
 const [w,h]=[844,390],cw=235,ch=108.6;
 SCENES.forEach((scene,j)=>STRATS.forEach((s,i)=>{
  const x=15+i*246,y=52+j*204,t=18,boxes=rects(w,h);
  const row=rows.find(r=>r.scene===scene&&r.viewport[0]===w&&r.viewport[1]===h);
  const scale=cw/w;
  const cs=boxes.map(b=>samples(scene,w,h,b,t));
  const op=boxes.map((b,k)=>s==='bare'?0:s==='full-75'||s==='local-75'?.75:s==='adaptive-frame'?minAlpha(cs[k]):row.stableAlpha[k]);
  html.push('<text x="'+x+'" y="'+y+'" font-size="12">'+scene+' / '+s+'</text>', '<g transform="translate('+x+' '+(y+8)+') scale('+scale+')">');
  for(let gy=0;gy<24;gy++)for(let gx=0;gx<52;gx++){
   const c=pixel(scene,(gx+.5)/52,(gy+.5)/24,t);
   html.push('<rect x="'+(gx*w/52).toFixed(2)+'" y="'+(gy*h/24).toFixed(2)+'" width="'+(w/52+.1).toFixed(2)+'" height="'+(h/24+.1).toFixed(2)+'" fill="rgb('+c.join(',')+')"/>');
  }
  const tint='rgb('+TINT.join(',')+')';
  if(s==='full-75')html.push('<rect width="'+w+'" height="'+h+'" fill="'+tint+'" opacity=".75"/>');
  else boxes.forEach((b,k)=>html.push('<rect x="'+b.x+'" y="'+b.y+'" width="'+b.w+'" height="'+b.h+'" rx="6" fill="'+tint+'" opacity="'+op[k]+'"/>'));
  html.push('<text x="22" y="38" font-size="18" fill="rgb('+FG.join(',')+')">ENERGY  24 / 100</text>',
   '<text x="24" y="'+(boxes[1].y+30)+'" font-size="19" fill="rgb('+FG.join(',')+')">A traveler appears at the gate.</text>',
   '<text x="'+(w-120)+'" y="'+(boxes[1].y+54)+'" font-size="16" fill="rgb('+FG.join(',')+')">Continue</text></g>');
  const r=row.result[s];html.push('<text x="'+x+'" y="'+(y+136)+'" font-size="11">all 24 frames: '+r.failed+'/'+r.tested+' failed</text><text x="'+x+'" y="'+(y+152)+'" font-size="11">min '+r.minContrast+'; tint area '+r.weightedArtTintPct+'%</text><text x="'+x+'" y="'+(y+168)+'" font-size="11">opacity changes '+r.panelOpacityChanges+'</text>');
 }));
 html.push('</g></svg>');console.log(html.join('\n'));
}else console.log(JSON.stringify({version:1,framesPerScene:FRAMES,backgrounds:SCENES,foreground:FG,tint:TINT,target:TARGET,steps:STEPS,viewportCount:VIEWS.length,textSamplesPerRectangle:160,summary,rows},null,2));
