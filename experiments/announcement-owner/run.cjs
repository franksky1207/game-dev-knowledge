const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});const rows=[];
try{for(const mode of ['current-target','owner-fence']){
const page=await browser.newPage();await page.setContent('<div id="host"></div><input aria-label="備註" id="memo">');await page.focus('#memo');
await page.evaluate(mode=>{let current=null,epoch=0;window.trace=[];function mount(){const el=document.createElement('div');el.setAttribute('role','log');el.setAttribute('aria-live','polite');document.getElementById('host').append(el);current={el,epoch:++epoch};return current}
function request(text){const owner=current||mount();const ticket=owner.epoch;setTimeout(()=>{const target=current;if(!target?.el.isConnected||(mode==='owner-fence'&&(target!==owner||target.epoch!==ticket))){window.trace.push('discard '+text);return}const n=document.createElement('span');n.textContent=text;target.el.append(n);window.trace.push('publish '+text)},30)}
window.start=()=>{request('舊場景已完成');current.el.remove();current=null;mount();request('新場景已完成')};
},mode);
await page.evaluate(()=>window.start());await page.waitForTimeout(80);
const w=await page.evaluate(()=>({text:document.getElementById('host').textContent,trace:window.trace,focus:document.activeElement.id}));assert.equal(w.focus,'memo');assert.equal(w.text,mode==='owner-fence'?'新場景已完成':'舊場景已完成新場景已完成');rows.push({mode,...w});await page.close();
}}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(rows,null,2)+'\n');console.log(rows);
})().catch(e=>{console.error(e);process.exitCode=1});
