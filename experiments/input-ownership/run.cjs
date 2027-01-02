const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});const cases=[];
try{for(const mode of ['global-key','scoped-owner']){
const page=await browser.newPage();await page.setContent('<button id="game">遊戲區</button><input id="text" aria-label="搜尋"><div id="rich" contenteditable="true" role="textbox" aria-label="編輯內容"></div><textarea id="area"></textarea><button id="other">選單</button>');
await page.evaluate(mode=>{
 window.events=[];window.commands=[];window.composing=false;const owner=document.querySelector('#game');let down=new Set();
 for(const type of ['keydown','keyup','compositionstart','compositionupdate','compositionend','beforeinput','input']) document.addEventListener(type,e=>{window.events.push({type,target:e.target.id,key:e.key,code:e.code,isComposing:e.isComposing,data:e.data,inputType:e.inputType,trusted:e.isTrusted});if(type==='compositionstart')window.composing=true;if(type==='compositionend')window.composing=false});
 document.addEventListener('keydown',e=>{if(!['KeyW','Enter'].includes(e.code))return;
 if(mode==='global-key'){window.commands.push(e.code);return}
 if(e.defaultPrevented||e.repeat||e.isComposing||window.composing||document.activeElement!==owner||e.composedPath().some(el=>el instanceof Element&& (el.matches('input,textarea,select,[role=textbox]')||el.isContentEditable)))return;
 down.add(e.code);window.commands.push(e.code);});
 document.addEventListener('keyup',e=>down.delete(e.code));owner.addEventListener('blur',()=>down.clear());window.addEventListener('blur',()=>down.clear());window.held=()=>[...down];
 },mode);
 await page.focus('#text');const cdp=await page.context().newCDPSession(page);await cdp.send('Input.imeSetComposition',{text:'ㄓㄨㄥ',selectionStart:3,selectionEnd:3});await page.keyboard.press('Enter');await cdp.send('Input.insertText',{text:'中文'});await page.keyboard.type('w');
 await page.focus('#rich');await page.keyboard.type('w');await page.focus('#area');await page.keyboard.type('w');
 await page.focus('#other');await page.keyboard.press('w');
 const text=await page.locator('#text').inputValue();
 const before=await page.evaluate(()=>({commands:[...window.commands],events:[...window.events],held:window.held()}));
 await page.focus('#game');await page.keyboard.down('w');await page.keyboard.down('w');await page.focus('#text');const during=await page.evaluate(()=>window.held());await page.keyboard.up('w');
 const after=await page.evaluate(()=>({commands:[...window.commands],held:window.held()}));
 assert.ok(text.includes('中文'));assert.ok(before.events.some(e=>e.type==='compositionstart'&&e.trusted));assert.ok(before.events.some(e=>e.type==='compositionend'));assert.ok(before.events.some(e=>e.type==='keydown'&&e.key==='Enter'&&e.isComposing));assert.equal(after.held.length,0);
 if(mode==='scoped-owner'){assert.equal(before.commands.length,0);assert.deepEqual(after.commands,['KeyW']);assert.deepEqual(during,[])}
 cases.push({mode,text,before,during,after});await page.close();
}}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(cases,null,2)+'\n');console.log(cases.map(x=>({mode:x.mode,text:x.text,before:x.before.commands,after:x.after.commands})));
})().catch(e=>{console.error(e);process.exitCode=1});
