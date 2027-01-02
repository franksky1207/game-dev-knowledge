const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/tmp/p5chrome/chrome-headless-shell-linux64/chrome-headless-shell',headless:true,args:['--no-sandbox']});
 const samples=[];
 for(const mode of ['auto','hidden','until-found','detached']){
  const page=await browser.newPage({viewport:{width:390,height:844}});
  const cdp=await page.context().newCDPSession(page);
  await page.setContent(`<!doctype html><meta name=viewport content="width=device-width, initial-scale=1"><style>body{font:16px system-ui;padding:12px}#spacer{height:1900px;background:linear-gradient(#fff,#eee)}section{border:1px solid #333;padding:14px}section.auto{content-visibility:auto;contain-intrinsic-block-size:auto 140px}section.hidden{content-visibility:hidden}button:focus{outline:3px solid #072}</style><a id=jump href="#target">跳至目標章節</a><div id=spacer>長文前段</div><div id=slot></div><button id=end>文末操作</button><script>window.events=[]; const target=document.createElement("section");target.id="target";target.className="${mode}";target.innerHTML="<h2>稀有章節識別碼 QKX7632</h2><p>完整說明文字</p><button id=action>執行該章合法操作</button>"; if("${mode}"==="until-found")target.setAttribute("hidden","until-found");target.addEventListener("beforematch",()=>events.push("beforematch"));if("${mode}"!=="detached")slot.append(target);</script>`);
  let before=await page.evaluate(()=>({target:!!document.getElementById('target'),scroll:scrollY,hidden:document.getElementById('target')?.getAttribute('hidden')??null}));
  const axBefore=(await cdp.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.name?.value?.includes('QKX7632')).map(n=>({role:n.role.value,name:n.name.value}));
  const find=await page.evaluate(()=>window.find('QKX7632'));
  let afterFind=await page.evaluate(()=>({scroll:scrollY,selected:getSelection()?.toString(),events:window.events.slice(),hidden:document.getElementById('target')?.getAttribute('hidden')??null}));
  await page.evaluate(()=>{scrollTo(0,0);getSelection()?.removeAllRanges()});
  // Rehide only for independent anchor test; set scroll top again.
  await page.evaluate(()=>{if(document.querySelector('.until-found'))document.querySelector('.until-found').setAttribute('hidden','until-found');window.events=[];scrollTo(0,0)});
  await page.locator('#jump').click();
  await page.waitForTimeout(150);
  let anchor=await page.evaluate(()=>({scroll:scrollY,events:events.slice(),hidden:document.getElementById('target')?.getAttribute('hidden')??null,actionVisible:document.getElementById('action')?.getBoundingClientRect().top??null,active:document.activeElement.id}));
  const axAfter=(await cdp.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored&&n.name?.value?.includes('QKX7632')).map(n=>({role:n.role.value,name:n.name.value}));
  await page.screenshot({path:mode+'.png'});
  samples.push({mode,before,axBefore,find,afterFind,anchor,axAfter});await page.close()
 }
 console.log(JSON.stringify(samples,null,2));fs.writeFileSync('results.json',JSON.stringify({browser:browser.version(),samples},null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)})
