const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs');
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',headless:true,args:['--no-sandbox']});
const results=[];
for(const mode of ['visible-first','explicit-intent']){
 const p=await b.newPage({viewport:{width:390,height:844}});
 await p.setContent(`<!doctype html><meta name=viewport content="width=device-width, initial-scale=1"><style>body{font:16px system-ui;margin:16px;background:#faf9f5}button{font:inherit;padding:8px}#list button{display:block;width:100%;text-align:left;margin:8px 0}textarea{display:block;width:95%;height:100px}#reason{color:#8b3100;display:block}[hidden]{display:none!important}</style><h1>教材編製</h1><div id=nav><button id=all>全部工作</button><button id=review>待複核</button><button id=recent>寫作工作</button></div><p id=view></p><button id=resume>接續上次工作</button><div id=list></div><section id=panel hidden><button id=back>回總覽</button><h2 id=title></h2><p id=reason></p><label for=draft>工作草稿</label><textarea id=draft></textarea><button id=finish>確認完成</button></section><button id=block hidden>研究：新增前置</button><script>
 const mode="${mode}",data={A:{name:"整理參考材料",draft:"",done:false,groups:["全部工作","待複核"]},B:{name:"撰寫範例",draft:"",done:false,groups:["全部工作","寫作工作"]},C:{name:"校對並發行",draft:"",done:false,groups:["全部工作","待複核"],deps:["A","B"]},D:{name:"確認授權",draft:"",done:false,groups:["全部工作","待複核"]}};
 let group="全部工作",active=null,lastIntent=null;
 function blockers(id){return (data[id].deps||[]).filter(d=>!data[d].done)}
 function status(id){return data[id].done?"已完成":blockers(id).length?"尚未可執行":data[id].draft?"草稿已保留":"可開始"}
 function visible(){return Object.keys(data).filter(id=>data[id].groups.includes(group))}
 function draw(){view.textContent=group;list.replaceChildren();for(const id of visible()){const el=document.createElement("button");el.id="task-"+id;el.textContent=data[id].name+"｜"+status(id);el.onclick=()=>open(id);list.append(el)}}
 function open(id){if(!id)return;active=id;lastIntent=id;panel.hidden=false;list.hidden=true;title.textContent=data[id].name;draft.value=data[id].draft;const waiting=blockers(id);reason.textContent=waiting.length?"先完成："+waiting.map(x=>data[x].name).join("、"):"";finish.disabled=waiting.length>0||data[id].done;draft.disabled=waiting.length>0||data[id].done;}
 function close(){active=null;panel.hidden=true;list.hidden=false;draw()}
 all.onclick=()=>{group="全部工作";close()};review.onclick=()=>{group="待複核";close()};recent.onclick=()=>{group="寫作工作";close()};
 back.onclick=close;draft.oninput=()=>{if(active)data[active].draft=draft.value};
 finish.onclick=()=>{if(active && !blockers(active).length){data[active].done=true;open(active)}};resume.onclick=()=>open(mode==="visible-first"?visible().find(id=>!data[id].done&&!blockers(id).length):lastIntent);
 window.addBlock=()=>{data.B.deps=["D"]};window.clearBlock=()=>{data.D.done=true};
 window.snapshot=()=>({group,active,lastIntent,display:panel.hidden?null:title.textContent,reason:panel.hidden?null:reason.textContent,draft:panel.hidden?null:draft.value,disabled:panel.hidden?null:finish.disabled,authoritativeB:data.B.draft,statusB:status("B"),visible:[...list.children].map(e=>({id:e.id,label:e.textContent}))});
 draw()
 </script>`);
 const steps=[];const snap=async label=>steps.push({label,...await p.evaluate(()=>snapshot())});
 await p.locator('#task-B').click();await p.locator('#draft').fill('已完成半份範例，保留細節');await p.locator('#back').click();await p.locator('#review').click();await snap('review-filter-hides-B');await p.locator('#resume').click();await snap('resume-after-filter');
 await p.screenshot({path:mode+'-resume.png'});
 if(mode==='visible-first'){await p.locator('#all').click();await p.locator('#task-B').click();await snap('manual-recover-B');}
 await p.locator('#back').click();await p.locator('#review').click();await p.evaluate(()=>addBlock());await p.locator('#resume').click();await snap('resume-after-new-dependency');
 await p.screenshot({path:mode+'-blocked.png'});
 if(mode==='visible-first'){await p.locator('#all').click();await p.locator('#task-B').click();await snap('manual-recover-blocked-B');}
 await p.evaluate(()=>clearBlock());await p.locator('#back').click();await p.locator('#all').click();await p.locator('#task-B').click();await p.locator('#finish').click();await snap('completed-on-single-authority');await p.locator('#back').click();await p.locator('#recent').click();await snap('same-item-done-other-view');
 results.push({mode,steps});await p.close()
}
fs.writeFileSync('results.json',JSON.stringify({browser:b.version(),results},null,2));console.log(JSON.stringify(results,null,2));await b.close()
})().catch(e=>{console.error(e);process.exit(1)})
