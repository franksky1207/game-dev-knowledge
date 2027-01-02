// Called by probe.py with temporary original synthetic test waveform and its derivatives.
const fs=require('fs');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell'});
try{
const page=await browser.newPage();
const bytes=process.argv.slice(2).map(p=>fs.readFileSync(p).toString('base64'));
const result=await page.evaluate(async(bytes)=>{
function decode64(str){return Uint8Array.from(atob(str),x=>x.charCodeAt(0)).buffer}
const out={};
for(const sr of [48000,44100]){
const ctx=new OfflineAudioContext(1,1,sr),r={};
let ref;
for(let i=0;i<bytes.length;i++){
const name=['wav','m4a','aac'][i];
try{
const b=await ctx.decodeAudioData(decode64(bytes[i]));
const signal=b.getChannelData(0);
r[name]={samples:b.length,sampleRate:b.sampleRate,channels:b.numberOfChannels};
if(i===0){ref=signal;continue}
let best=-Infinity,lag=null,look=10000;
for(let d=0;d<=2048&&d+look<signal.length;d++){
let rr=0,ss=0,rs=0;
for(let k=1;k<look;k++){
let a=ref[k]-ref[k-1],z=signal[k+d]-signal[k+d-1];
rr+=a*a;ss+=z*z;rs+=a*z;
}
let corr=rs/Math.sqrt(rr*ss);
if(corr>best){best=corr;lag=d}
}
r[name].bestDelay=lag;r[name].differentialCorrelation=best;r[name].extraAfterExpected=b.length-lag-ref.length;
}catch(e){r[name]={error:e.name,message:e.message}}
}
out[sr]=r;
}
return out;
},bytes);
console.log(JSON.stringify(result,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
