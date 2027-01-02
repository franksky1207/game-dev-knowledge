const fs=require('fs');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell'});
try{
const page=await browser.newPage();
const r=await page.evaluate(()=>{
const canvas=document.createElement('canvas');canvas.width=192;canvas.height=16;
const ctx=canvas.getContext('2d',{willReadFrequently:true});
function render(x){
ctx.clearRect(0,0,192,16);ctx.fillStyle='white';ctx.fillRect(x,2,8,8);
const data=ctx.getImageData(0,0,192,16).data;
let a=0,m=0;
for(let y=0;y<16;y++)for(let x=0;x<192;x++){const w=data[(y*192+x)*4+3]/255;a+=w;m+=w*(x+.5)}
return {center:m/a,area:a};
}
function calc(f,actor,anchor,cam){
switch(f){
case 'fractional':return [actor-cam,anchor-cam];
case 'individual_round':return [Math.round(actor-cam),Math.round(anchor-cam)];
case 'world_then_camera_round':return [Math.round(actor)-Math.round(cam),Math.round(anchor)-Math.round(cam)];
case 'shared_parent_round':return [Math.round(actor-cam),Math.round(actor-cam)+anchor-actor];
}}
const sum={};
for(const dpr of [1,2,3])for(const mode of ['fractional','individual_round','world_then_camera_round','shared_parent_round']){
const events=[];
for(let i=0;i<120;i++){
const actor=(18.21+i*.14)*dpr, anchor=actor+3.37*dpr,cam=(.29+i*.08)*dpr;
const [a,b]=calc(mode,actor,anchor,cam);
events.push({i,a:render(a),b:render(b),idealA:actor-cam,idealDistance:anchor-actor});
}
let steps=events.slice(1).map((v,i)=>v.a.center-events[i].a.center);
const relative=events.map(v=>(v.b.center-v.a.center)/dpr);
const positionErr=events.map(v=>Math.abs((v.a.center-4-v.idealA)/dpr));
sum[dpr+'/'+mode]={frames:events.length,holds:steps.filter(x=>Math.abs(x)<.001).length,maxDeviceStep:Math.max(...steps),minDeviceStep:Math.min(...steps),backwardFrames:steps.filter(x=>x<-.001).length,maxCssPositionError:Math.max(...positionErr),relativeSpanCss:Math.max(...relative)-Math.min(...relative),maxCssRelativeError:Math.max(...events.map((e,i)=>Math.abs(relative[i]-3.37))),areaSpan:Math.max(...events.map(e=>e.a.area))-Math.min(...events.map(e=>e.a.area))};
}
return {render:'Canvas2D fillRect with alpha centroid',results:sum};
});
fs.writeFileSync(__dirname+'/results.json',JSON.stringify(r,null,2)+'\n');console.log(JSON.stringify(r,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
