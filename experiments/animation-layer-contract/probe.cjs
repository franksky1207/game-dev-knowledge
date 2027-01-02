const fs=require('fs');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell'});
try{
const page=await browser.newPage({viewport:{width:800,height:500}});
const result=await page.evaluate(()=>{
function box(transform='none'){const n=document.createElement('div');n.style.cssText='position:absolute;left:100px;top:100px;width:80px;height:48px;transform-origin:0 0;background:royalblue;';n.style.transform=transform;document.body.append(n);return n}
function anim(n,values,comp){const a=n.animate(values,{duration:1000,fill:'both',easing:'linear',composite:comp});a.pause();return a}
function probe(n){const s=getComputedStyle(n),r=n.getBoundingClientRect();const m=new DOMMatrixReadOnly(s.transform);return {transform:s.transform,m:[m.a,m.b,m.c,m.d,m.e,m.f],rect:[r.x,r.y,r.width,r.height],animations:n.getAnimations().length}}
const specs={};
for(const order of ['translate_then_scale','scale_then_translate']){
const n=box();let a,b;
const move=[{transform:'translateX(0px)'},{transform:'translateX(100px)'}],scale=[{transform:'scale(1)'},{transform:'scale(2)'}];
if(order==='translate_then_scale'){a=anim(n,move,'add');b=anim(n,scale,'add')}
else{a=anim(n,scale,'add');b=anim(n,move,'add')}
a.currentTime=b.currentTime=500;
specs[order]=probe(n);
const visit=[900,100,500,0,1000,500].map(t=>{a.currentTime=b.currentTime=t;return {t,...probe(n)}});
specs[order+'_scrub']=visit;
a.cancel();b.cancel();n.remove();
}
for (let mode of ['replace','add','accumulate']){
let n=box('translateX(10px)');let a=anim(n,[{transform:'translateX(0px)'},{transform:'translateX(100px)'}],mode);a.currentTime=500;
specs['base_'+mode]=probe(n);a.cancel();n.remove();
}
for(const mode of ['cancel_both','commit_one_then_cancel','commit_stacked_then_cancel']){
let n=box('translateX(10px)');let a=anim(n,[{transform:'translateX(0px)'},{transform:'translateX(100px)'}],'add');let b=anim(n,[{transform:'scale(1)'},{transform:'scale(2)'}],'add');a.currentTime=b.currentTime=1000;let before=probe(n),afterCommit=null,afterFirstCancel=null;
if(mode==='commit_one_then_cancel'){a.commitStyles();afterCommit=probe(n);a.cancel();afterFirstCancel=probe(n);b.cancel()}
else if(mode==='commit_stacked_then_cancel'){b.commitStyles();afterCommit=probe(n);b.cancel();afterFirstCancel=probe(n);a.cancel()}
else {a.cancel();b.cancel()}
specs[mode]={before,afterCommit,afterFirstCancel,after:probe(n),inline:n.style.transform};n.remove();
}
// Split ownership: world/author parent remains active; clip owns only child node.
const parent=box(); parent.style.background='transparent';const child=document.createElement('div');child.style.cssText='width:80px;height:48px;transform-origin:0 0; background:royalblue;';parent.append(child);
const outside=anim(parent,[{transform:'translateX(0px)'},{transform:'translateX(100px)'}],'replace');outside.currentTime=500;
const inside=anim(child,[{transform:'scale(1)'},{transform:'scale(2)'}],'replace');inside.currentTime=500;
const beforeOwned=probe(child),outsideBefore=probe(parent);
// Explicit known author endpoint/continuation state only on the owned child.
child.style.transform='scale(1.5)';inside.cancel();
const afterOwned=probe(child),outsideAfter=probe(parent);
outside.currentTime=800;
specs.ownershipIsolation={beforeOwned,afterOwned,outsideBefore,outsideAfter,afterExternalAdvance:probe(child)};
outside.cancel();parent.remove();
return specs;
});
await page.setViewportSize({width:160,height:80});
await page.setContent('<style>body{margin:0;background:white}</style><svg width="160" height="80" xmlns="http://www.w3.org/2000/svg"><g opacity=".5"><rect x="5" y="5" width="45" height="30" fill="red"/><rect x="25" y="5" width="45" height="30" fill="blue"/></g><g><rect opacity=".5" x="85" y="5" width="45" height="30" fill="red"/><rect opacity=".5" x="105" y="5" width="45" height="30" fill="blue"/></g></svg>');
await page.screenshot({path:__dirname+'/group-opacity.png'});
const pixels=require('child_process').execFileSync('python',['-c','from PIL import Image; import sys,json; a=Image.open(sys.argv[1]); print(json.dumps([[list(a.getpixel((x,15))) for x in (10,30,60)],[list(a.getpixel((x,15))) for x in (90,110,140)]]))',__dirname+'/group-opacity.png'],{encoding:'utf8'});
result.opacity={order:['red_only','overlap','blue_only'],pixels:JSON.parse(pixels)};
fs.writeFileSync(__dirname+'/results.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
