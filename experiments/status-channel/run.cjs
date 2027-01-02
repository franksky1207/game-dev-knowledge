const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});const evidence=[];
try{for(const mode of ['every-update','milestone']){
 const page=await browser.newPage();await page.setContent('<label for="progress">資源驗證</label><progress id="progress" max="100" value="0"></progress><p id="visible">待驗證</p><p role="status" id="status"></p><p role="alert" id="alert"></p><button id="check">查看詳細狀態</button><input id="edit" aria-label="備註">');
 await page.focus('#edit');const cdp=await page.context().newCDPSession(page);await cdp.send('Accessibility.enable');
 const result=await page.evaluate(mode=>{
  const get=id=>document.getElementById(id); let writes=0, transitions=[], lastMilestone=-1, last=null;
  function publish(text){if(last===text)return;get('status').textContent=text;last=text;writes++;transitions.push(text)}
  function tick(run,active,step,percent,error){
   if(run!==active)return; // stale generation isolation
   get('progress').value=percent;get('visible').textContent=step+' '+percent+'%';
   if(error){get('alert').textContent=error;publish('已中止，等待處理');return;}
   if(mode==='every-update')publish(step+' '+percent+'%');
   else if(step==='完成')publish('驗證完成 100%');
   else if(Math.floor(percent/25)!==lastMilestone){lastMilestone=Math.floor(percent/25);publish(step+' '+percent+'%')}
  }
  for(let i=0;i<=100;i++)tick(1,1,i===100?'完成':'驗證中',i);
  const beforeStale=writes;tick(1,2,'舊錯誤',30,'不能接受的舊回呼');const afterStale=writes;
  lastMilestone=-1;tick(2,2,'驗證中',0);tick(2,2,'驗證中',31);tick(2,2,'失敗',31,'檔案損壞，請重試');
  return {writes,transitions,beforeStale,afterStale,focus:document.activeElement.id,value:get('progress').value,current:get('visible').textContent,status:get('status').textContent,alert:get('alert').textContent}
 },mode);
 const ax=(await cdp.send('Accessibility.getFullAXTree')).nodes.filter(n=>['status','alert','progressbar','textbox'].includes(n.role?.value)).map(n=>({role:n.role.value,name:n.name?.value,value:n.value?.value,properties:n.properties?.filter(p=>['live','atomic','valuemin','valuemax','valuetext','focused'].includes(p.name))}));
 assert.equal(result.focus,'edit');assert.equal(result.beforeStale,result.afterStale);assert.equal(result.value,31);assert.ok(ax.some(n=>n.role==='status'&&n.properties?.some(p=>p.name==='live'&&p.value.value==='polite')));assert.ok(ax.some(n=>n.role==='alert'&&n.properties?.some(p=>p.name==='live'&&p.value.value==='assertive')));assert.ok(ax.some(n=>n.role==='progressbar'&&n.value===31));
 evidence.push({mode,browser:await browser.version(),...result,ax});await page.close();
}}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(evidence,null,2)+'\n');console.log(evidence.map(({mode,writes,beforeStale})=>({mode,writes,beforeStale})));
})().catch(e=>{console.error(e);process.exitCode=1});
