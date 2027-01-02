const fs=require('node:fs');const path=require('node:path');
const {chromium}=require('playwright');
// Independent implementation of published color transforms (Ottosson's Oklab equations),
// simplified fixed-L/h chroma reduction. NOT the official CSS/Color.js gamut mapper.
const clamp=x=>Math.min(1,Math.max(0,x));
const lin=x=>x<=0.04045?x/12.92:((x+.055)/1.055)**2.4;
const srgb=x=>x<=.0031308?12.92*x:1.055*x**(1/2.4)-.055;
const rad=h=>h*Math.PI/180;
const lab=(L,C,h)=>[L,C*Math.cos(rad(h)),C*Math.sin(rad(h))];
function rgbFromLab([L,a,b]){
 const l=(L+0.3963377774*a+0.2158037573*b)**3;
 const m=(L-0.1055613458*a-0.0638541728*b)**3;
 const s=(L-0.0894841775*a-1.2914855480*b)**3;
 return [
  4.0767416621*l-3.3077115913*m+0.2309699292*s,
 -1.2684380046*l+2.6097574011*m-0.3413193965*s,
 -0.0041960863*l-0.7034186147*m+1.7076147010*s
 ].map(srgb);
}
function labFromRgb(rgb){
 const [r,g,b]=rgb.map(lin);
 const l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b);
 const m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b);
 const s=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b);
 return [.2104542553*l+.7936177850*m-.0040720468*s,1.9779984951*l-2.4285922050*m+.4505937099*s,.0259040371*l+.7827717662*m-.8086757660*s];
}
const inGamut=a=>a.every(x=>x>=-1e-8&&x<=1+1e-8);
const quantize=a=>a.map(x=>Math.round(clamp(x)*255)/255);
const hex=a=>'#'+a.map(x=>Math.round(clamp(x)*255).toString(16).padStart(2,'0')).join('');
const hslRgb=(H,S,L)=>{const a=S*Math.min(L,1-L);let f=n=>{const k=(n+H/30)%12;return L-a*Math.max(-1,Math.min(k-3,9-k,1))};return [f(0),f(8),f(4)]};
function mapChroma(L,C,h){
 if(inGamut(rgbFromLab(lab(L,C,h))))return {rgb:quantize(rgbFromLab(lab(L,C,h))),mappedC:C};
 let lo=0,hi=C;for(let i=0;i<28;i++){let mid=(lo+hi)/2;if(inGamut(rgbFromLab(lab(L,mid,h))))lo=mid;else hi=mid;}
 return {rgb:quantize(rgbFromLab(lab(L,lo,h))),mappedC:lo};
}
function hue(a,b){let h=Math.atan2(b,a)*180/Math.PI;return (h+360)%360;}
const hdist=(a,b)=>Math.abs((a-b+540)%360-180);
const lumi=a=>a.map(lin).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
const contrastWhite=a=>1.05/(lumi(a)+.05);
const contrastBlack=a=>(lumi(a)+.05)/.05;
const minmax=a=>[Math.min(...a),Math.max(...a)];
function stats(rgb,desiredHue){
 const [L,a,b]=labFromRgb(rgb);return {hex:hex(rgb),actualL:L,actualC:Math.hypot(a,b),actualH:hue(a,b),hueError:desiredHue==null?null:hdist(hue(a,b),desiredHue),whiteRatio:contrastWhite(rgb),blackRatio:contrastBlack(rgb)};
}
const hues=Array.from({length:24},(_,i)=>i*15);
const data=[];
for(const h of hues){
 const HSL=quantize(hslRgb(h,.90,.45));
 const intended={L:.65,C:.20,h};const raw=rgbFromLab(lab(intended.L,intended.C,h));
 const reduce=mapChroma(intended.L,intended.C,h);
 let paired=null,pairL=null;
 for(let i=650;i>=0;i--){let L=i/1000;const mapped=mapChroma(L,intended.C,h);if(contrastWhite(mapped.rgb)>=4.5){paired=mapped;pairL=L;break;}}
 data.push({h,intended,outOfGamut:!inGamut(raw),hsl:stats(HSL,null),clip:stats(quantize(raw),h),reduce:{...stats(reduce.rgb,h),mappedC:reduce.mappedC},paired:{...stats(paired.rgb,h),intendedL:pairL,mappedC:paired.mappedC}});
}
const summary={outOfGamut:data.filter(d=>d.outOfGamut).length,strategies:Object.fromEntries(['hsl','clip','reduce','paired'].map(k=>{let a=data.map(d=>d[k]);return [k,{actualL:minmax(a.map(x=>x.actualL)),whiteContrast:minmax(a.map(x=>x.whiteRatio)),whiteUnder45:a.filter(x=>x.whiteRatio<4.5).length,hueError:k==='hsl'?null:minmax(a.map(x=>x.hueError)),actualChroma:minmax(a.map(x=>x.actualC))}]}))};
(async()=>{const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:['--no-sandbox']});try{
 const page=await browser.newPage({viewport:{width:1240,height:1000}});
 const html='<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><style>body{margin:0;padding:16px;background:#f4f6f7;color:#21343e;font:14px system-ui}h1{font-size:22px}.row{display:grid;grid-template-columns:40px repeat(4,1fr);gap:5px;margin:4px 0}.tile{padding:8px;border-radius:4px;color:white;font:14px system-ui;display:flex;justify-content:space-between}.label{align-self:center}</style><h1>色相與白字對比：同一組設計參數，不同策略</h1><div class="row"><b>Hue</b><b>HSL S=.90 L=.45</b><b>OKLCH .65/.20 直接裁切</b><b>OKLCH 保L/h降C</b><b>依白字對比條件再調L</b></div>'+data.map(d=>'<div class="row"><div class="label">'+d.h+'°</div>'+['hsl','clip','reduce','paired'].map(k=>'<div class="tile" style="background:'+d[k].hex+'"><span>標題／行動</span><span>'+d[k].whiteRatio.toFixed(2)+':1</span></div>').join('')+'</div>').join('');
 fs.writeFileSync(path.join(__dirname,'preview.html'),html);
 await page.setContent(html);await page.screenshot({path:path.join(__dirname,'preview.png'),fullPage:true});
 const pixelAgreement=await page.locator('.tile').evaluateAll(els=>{
   const ctx=document.createElement('canvas').getContext('2d',{willReadFrequently:true});let count=0;for(const e of els){const b=getComputedStyle(e).backgroundColor;ctx.fillStyle=b;ctx.fillRect(0,0,1,1);const pix=[...ctx.getImageData(0,0,1,1).data].slice(0,3);if(JSON.stringify(pix)===JSON.stringify(b.match(/\d+/g).slice(0,3).map(Number)))count++;}return {matched:count,total:els.length};
 });
 fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify({browser:browser.version(),summary,pixelAgreement,data},null,2)+'\n');
 console.log(JSON.stringify({summary,pixelAgreement},null,2));
 await page.close();
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
