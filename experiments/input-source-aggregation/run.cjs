const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs');
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',headless:true,args:['--no-sandbox']});
const outcomes=[];
for(const mode of ['boolean','sources']){
 const p=await b.newPage({viewport:{width:390,height:844},hasTouch:true});
 await p.setContent(`<!doctype html><meta name=viewport content="width=device-width, initial-scale=1"><style>body{font:16px system-ui;padding:12px}button{padding:16px;touch-action:none}</style><button id=hold>按住移動</button><button id=remap>切換快捷鍵</button><p id=hint></p><p id=state></p><script>
 const mode="${mode}", current=new Set,events=[];
 let bindings=new Set(["KeyA","ArrowLeft"]),active=false,starts=0,stops=0;
 function display(){const next=mode==="sources"?current.size>0:active;state.textContent=next?"移動中":"已停止";hint.textContent="移動："+[...bindings].join(" / ");}
 function set(source,on){let before=mode==="sources"?current.size>0:active;if(on)current.add(source);else current.delete(source);active=on;let after=mode==="sources"?current.size>0:active;if(!before&&after)starts++;if(before&&!after)stops++;events.push({source,on,after});display()}
 function reset(){let before=mode==="sources"?current.size>0:active;current.clear();active=false;if(before)stops++;display()}
 window.addEventListener("keydown",e=>{if(bindings.has(e.code)&&!e.repeat){e.preventDefault();set("key:"+e.code,true)}});
 window.addEventListener("keyup",e=>{if(bindings.has(e.code)){e.preventDefault();set("key:"+e.code,false)}});
 hold.addEventListener("pointerdown",e=>{hold.setPointerCapture(e.pointerId);set("pointer:"+e.pointerId,true)});
 for(const ev of ["pointerup","pointercancel","lostpointercapture"])hold.addEventListener(ev,e=>{if(current.has("pointer:"+e.pointerId))set("pointer:"+e.pointerId,false)});
 remap.addEventListener("click",()=>{bindings=new Set(["KeyJ","ArrowLeft"]);if(mode==="sources")reset();display()});
 window.addEventListener("blur",reset);
 window.snapshot=()=>({state:state.textContent,starts,stops,sources:[...current],hint:hint.textContent});
 display();
 </script>`);
 const steps=[];const snap=async label=>steps.push({label,...await p.evaluate(()=>snapshot())});
 await p.keyboard.down('a');await snap('key-A-on');
 await p.keyboard.down('ArrowLeft');await snap('arrow-on');
 await p.keyboard.up('a');await snap('A-released-arrow-still-held');
 await p.keyboard.up('ArrowLeft');await snap('all-released');
 await p.keyboard.down('a');
 const rect=await p.locator('#hold').boundingBox();await p.mouse.move(rect.x+20,rect.y+20);await p.mouse.down();await snap('key-pointer-held');
 await p.keyboard.up('a');await snap('key-released-pointer-held');
 await p.mouse.up();await snap('all-released-2');
 await p.keyboard.down('a');await p.locator('#remap').click();await snap('remap-while-old-key-held');
 await p.keyboard.up('a');await snap('old-key-release-after-remap');
 await p.keyboard.down('j');await snap('new-key-on');
 await p.keyboard.up('j');await snap('new-key-released');
 outcomes.push({mode,steps});await p.close()
}
fs.writeFileSync('results.json',JSON.stringify({browser:b.version(),outcomes},null,2));console.log(JSON.stringify(outcomes,null,2));await b.close()
})().catch(e=>{console.error(e);process.exit(1)})
