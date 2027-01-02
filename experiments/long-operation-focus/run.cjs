const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});const cases=[];
try{for(const mode of ['replace-controls','contextual-focus']){
 const page=await browser.newPage();await page.setContent('<input id="memo" aria-label="備註"><section aria-label="作業控制"><button id="primary">開始</button><button id="pause" hidden>暫停</button><button id="cancel" hidden>停止</button><button id="clear">清除本地副本</button><button id="details">詳細</button><p role="status" id="status">等待</p><div id="confirm" hidden><p>清除本地副本不會刪除其他資料</p><button id="keep">保留</button><button id="delete">確認清除</button></div></section>');
 await page.evaluate(mode=>{const $=id=>document.getElementById(id);let phase='required',progress=0,storedSnapshot=0,preserved=true,gen=0;
 function render(next){const focus=document.activeElement;phase=next;const running=next==='downloading',ready=next==='ready';$('primary').hidden=running;$('primary').textContent=ready?'開啟':next==='paused'?'繼續':next==='error'?'重試':'開始';$('pause').hidden=!running;$('cancel').hidden=!(running||next==='paused');$('clear').hidden=running;$('status').textContent=next;
 if(mode==='contextual-focus'&&focus.hidden){const replacement=running?'pause':'primary';$(replacement).focus()}
 }
 $('primary').onclick=()=>{gen++;render('downloading')};$('pause').onclick=()=>render('paused');$('cancel').onclick=()=>render('paused');
 $('clear').onclick=()=>{$('confirm').hidden=false;$('keep').focus()};$('keep').onclick=()=>{$('confirm').hidden=true;$('clear').focus()};$('delete').onclick=()=>{progress=0;storedSnapshot=0;$('confirm').hidden=true;gen++;render('required');if(mode==='contextual-focus')$('primary').focus()};
 window.complete=()=>{progress=100;render('ready')};window.bump=(ticket,n)=>{if(ticket===gen)progress=n};window.witness=()=>({phase,progress,storedSnapshot,preserved,gen,focus:document.activeElement.id});
 },mode);
 const witness=()=>page.evaluate(()=>window.witness());
 await page.focus('#primary');await page.keyboard.press('Enter');await page.waitForTimeout(30);let start=await witness();
 await page.locator('#pause').click();await page.waitForTimeout(30);let paused=await witness();
 await page.locator('#primary').click();await page.focus('#memo');await page.evaluate(()=>{window.bump(1,99);window.bump(2,25)});let resumed=await witness();await page.evaluate(()=>window.complete());let background=await witness();
 await page.locator('#clear').click();let confirmation=await witness();await page.keyboard.press('Enter');let keep=await witness();
 await page.locator('#clear').click();await page.locator('#delete').click();await page.waitForTimeout(30);let cleared=await witness();
 assert.equal(start.phase,'downloading');assert.equal(paused.phase,'paused');assert.equal(resumed.progress,25);assert.equal(background.progress,100);assert.equal(background.focus,'memo');assert.equal(confirmation.focus,'keep');assert.equal(keep.focus,'clear');assert.equal(cleared.progress,0);assert.equal(cleared.preserved,true);
 if(mode==='contextual-focus'){assert.equal(start.focus,'pause');assert.equal(paused.focus,'primary');assert.equal(cleared.focus,'primary')}
 else{assert.equal(start.focus,'');assert.equal(paused.focus,'');assert.equal(cleared.focus,'')}
 cases.push({mode,start,paused,resumed,background,confirmation,keep,cleared});await page.close();
}}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(cases,null,2)+'\n');console.log(cases);
})().catch(e=>{console.error(e);process.exitCode=1});
