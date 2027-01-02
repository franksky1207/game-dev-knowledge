const fs=require('fs');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell'});
try{
const page=await browser.newPage();
const result=await page.evaluate(async()=>{
const SR=48000,N=4800;
const base=Float32Array.from({length:N},(_,i)=>Math.sin(2*Math.PI*500*i/SR)*.2);
const zero=new Float32Array(N);
const inverted=Float32Array.from(base,x=>-x);
const tests={identical:[base,base],left_only:[base,zero],right_only:[zero,base],antiphase:[base,inverted],one_sample_delay:[base,Float32Array.from(base,(_,i)=>i?base[i-1]:0)],half_period_delay:[base,Float32Array.from(base,(_,i)=>i>=48?base[i-48]:0)],decor_with_center_event:[Float32Array.from(base,(v,i)=>v+.08*Math.sin(2*Math.PI*1100*i/SR)),Float32Array.from(inverted,(v,i)=>v+.08*Math.sin(2*Math.PI*1100*i/SR))]};
function stats(a){
const start=480,stop=N-480;
let sq=0,pk=0;for(let i=start;i<stop;i++){sq+=a[i]**2;pk=Math.max(pk,Math.abs(a[i]))}
return {rms:Math.sqrt(sq/(stop-start)),peak:pk}
}
const out={};
for(const [name,[l,r]] of Object.entries(tests)){
out[name]={L:stats(l),R:stats(r)};
for(const interpretation of ['speakers','discrete']){
const context=new OfflineAudioContext(1,N,SR);
const buffer=context.createBuffer(2,N,SR);buffer.copyToChannel(l,0);buffer.copyToChannel(r,1);
const source=context.createBufferSource();source.buffer=buffer;
const mix=context.createGain();mix.channelCountMode='explicit';mix.channelCount=1;mix.channelInterpretation=interpretation;
source.connect(mix);mix.connect(context.destination);source.start();
const rendered=await context.startRendering();out[name][interpretation]=stats(rendered.getChannelData(0));
}
}
// StereoPanner equal-power routing applied to a mono source, deliberate mono re-mix.
let panning={};
for (let pan of [-1,-.5,0,.5,1]){
const ctx=new OfflineAudioContext(2,N,SR);
const src=ctx.createBufferSource(),buf=ctx.createBuffer(1,N,SR);buf.copyToChannel(base,0);src.buffer=buf;
const p=ctx.createStereoPanner();p.pan.value=pan;src.connect(p);p.connect(ctx.destination);src.start();
const stereo=await ctx.startRendering();
const L=stereo.getChannelData(0),R=stereo.getChannelData(1);
const m=new OfflineAudioContext(1,N,SR);const ss=m.createBufferSource();ss.buffer=stereo;const g=m.createGain();g.channelCount=1;g.channelCountMode='explicit';g.channelInterpretation='speakers';ss.connect(g);g.connect(m.destination);ss.start();
const mono=(await m.startRendering()).getChannelData(0);
panning[pan]={L:stats(L),R:stats(R),mono:stats(mono)};
}
return {sampleRate:SR,frames:N,analysisWindow:[480,4320],result:out,panning};
});
fs.writeFileSync(__dirname+'/results.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
