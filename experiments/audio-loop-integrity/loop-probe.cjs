const fs=require('fs');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell'});
try{
const page=await browser.newPage();
const result=await page.evaluate(async()=>{
const SR=48000;
const out={};
for(const end of [4800,4824,4848]){
const context=new OfflineAudioContext(1,15000,SR);
const buffer=context.createBuffer(1,7200,SR);
const sig=Float32Array.from({length:7200},(_,i)=>Math.sin(2*Math.PI*500*i/SR)*.2);
buffer.copyToChannel(sig,0);
const source=context.createBufferSource();source.buffer=buffer;source.loop=true;source.loopStart=0;source.loopEnd=end/SR;source.connect(context.destination);source.start();
const samples=(await context.startRendering()).getChannelData(0);
const edges=[];
for(let boundary=end;boundary<samples.length-2;boundary+=end){
const before=samples[boundary-1]-samples[boundary-2],across=samples[boundary]-samples[boundary-1],after=samples[boundary+1]-samples[boundary];
edges.push({boundary,last:samples[boundary-1],first:samples[boundary],jump:Math.abs(across),secondDifferenceMax:Math.max(Math.abs(across-before),Math.abs(after-across))});
}
let regularJump=0,regularSecondDiff=0;
for(let i=2;i<end;i++){
regularJump=Math.max(regularJump,Math.abs(samples[i]-samples[i-1]));
regularSecondDiff=Math.max(regularSecondDiff,Math.abs(samples[i]-2*samples[i-1]+samples[i-2]));
}
out[end]={regularJump,regularSecondDiff,edges};
}
return {sampleRate:SR,calibrationHz:500,result:out};
});
fs.writeFileSync(__dirname+'/loop-results.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
