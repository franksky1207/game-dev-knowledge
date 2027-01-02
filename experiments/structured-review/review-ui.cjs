const http=require('node:http'),assert=require('node:assert/strict'),fs=require('node:fs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const html=`<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>修訂比較</title>
<style>body{font:16px system-ui;margin:1em;max-width:56rem}label,button{min-height:44px}label{display:flex;align-items:center;gap:.45rem}button{padding:.6rem .9rem;margin:.35rem}button:focus,input:focus{outline:2px solid blue}.comp{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}.comp article{background:#f0f3f5;padding:.6rem;min-width:0;overflow-wrap:anywhere}h2,h3{margin:.45em 0}#notice{padding:.5rem;background:#fff6df;margin:1rem 0}.data{white-space:pre-wrap;border:1px solid #ddd;padding:1em}@media(max-width:600px){.comp{grid-template-columns:1fr;gap:.3rem}}</style>
<h1>校正比較</h1><div id="current" class="data"></div><button id="preview">查看校正建議</button><section id="review" hidden><h2>同一欄位有不同修訂</h2><p id="other"></p><div class="comp"><article><h3>原始內容</h3><div id="base"></div></article><article><h3>目前內容</h3><div id="local"></div></article><article><h3>建議內容</h3><div id="incoming"></div></article></div>
<fieldset><legend>保留哪份文字？</legend><label><input type="radio" name="choice" value="keep-current">保留目前文字</label><label><input type="radio" name="choice" value="accept-incoming">採用建議文字</label></fieldset>
<button id="commit" disabled>套用已確認修訂</button><button id="cancel">取消比較</button></section><div role="status" id="notice">尚未套用</div><button id="remote">其他作者新增內容（隔離測試控制）</button>
<script type="module">import {initial,clone,edit,stageMerge,commitMerge} from './core.mjs';
let base=initial(),current=clone(base),incoming=clone(base),plan=null,choice=null;
edit(current,'p1',{text:'我的編輯：例題已更新'});edit(incoming,'p1',{text:'建議校正：用詞已更新'});edit(incoming,'p2',{max:12});
const by=id=>document.getElementById(id),say=s=>by('notice').textContent=s;
function render(){by('current').textContent=current.blocks.p1.text+'\\n'+current.blocks.p2.text+'；範圍 '+current.blocks.p2.min+'–'+current.blocks.p2.max}
function preview(){plan=stageMerge(base,current,incoming);choice=null;for(const r of document.querySelectorAll('[name=choice]'))r.checked=false;by('commit').disabled=true;const c=plan.conflicts[0];by('base').textContent=c.base;by('local').textContent=c.current;by('incoming').textContent=c.incoming;by('other').textContent='另有 '+plan.edits.length+' 項不衝突的修訂：'+plan.edits.map(e=>(e.id==='p2'?'備註':'例題')+(e.field==='max'?'上限':e.field==='min'?'下限':'文字')+' '+current.blocks[e.id][e.field]+' → '+e.value).join('、')+'。確認整組後一併套用。';by('review').hidden=false;}
by('preview').onclick=()=>{preview();say('請比較內容並選擇。')};document.querySelectorAll('[name=choice]').forEach(r=>r.onchange=()=>{choice=r.value;by('commit').disabled=false});
by('remote').onclick=()=>{edit(current,'p1',{text:current.blocks.p1.text+'；另一位作者補註'});render();say('目前內容已更新，既有選擇尚未套用。')};
by('cancel').onclick=()=>{plan=null;choice=null;by('review').hidden=true;by('preview').focus();say('已取消，資料沒有變更。')};
by('commit').onclick=()=>{const result=commitMerge(current,plan,{'p1:text':choice});if(result.state==='committed'){render();by('review').hidden=true;by('preview').focus();say('已套用 '+result.audit.changed.length+' 項修訂，保留你選擇的目前文字。');}else if(result.state==='stale-preview'){render();preview();say('內容已更新，沒有覆蓋資料；請重新比較。')}else say('尚未套用：'+result.state);};render();</script>`;
const server=http.createServer((req,res)=>{if(req.url==='/core.mjs'){res.writeHead(200,{'Content-Type':'text/javascript'});res.end(fs.readFileSync(require('node:path').join(__dirname,'core.mjs')))}else{res.writeHead(200,{'Content-Type':'text/html;charset=utf-8'});res.end(html)}});
(async()=>{let b;try{await new Promise(r=>server.listen(0,'127.0.0.1',r));b=await chromium.launch({headless:true,executablePath:process.env.CHROME_EXECUTABLE});const results=[];
for(const viewport of [{width:390,height:844},{width:1280,height:900}]){
 const ctx=await b.newContext({viewport}),p=await ctx.newPage(),errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('http://127.0.0.1:'+server.address().port);
 await p.locator('#preview').click();
 const comparison=await p.locator('.comp').innerText(),other=await p.locator('#other').innerText();assert.match(other,/10 → 12/);assert.match(comparison,/原始內容/);assert.equal(await p.locator('#commit').isEnabled(),false);
 await p.locator('[value=accept-incoming]').check();await p.locator('#remote').click();const before=await p.locator('#current').innerText();
 await p.locator('#commit').click();const after=await p.locator('#current').innerText(),stale=await p.locator('#notice').innerText();assert.equal(before,after);assert.match(stale,/沒有覆蓋/);assert.equal(await p.locator('#commit').isEnabled(),false);assert.equal(await p.locator('[name=choice]:checked').count(),0);
 const fresh=await p.locator('#local').innerText();assert.match(fresh,/另一位作者補註/);
 await p.locator('[value=keep-current]').check();await p.locator('#commit').click();const resolved=await p.locator('#current').innerText(),notice=await p.locator('#notice').innerText();assert.match(resolved,/另一位作者補註/);assert.match(resolved,/1–12/);assert.match(notice,/已套用 1/);assert.equal(errors.length,0);
 const overflow=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth);assert.equal(overflow,false);
 results.push({viewport,comparison,other,stale,before,after,fresh,resolved,notice,overflow,errors});await ctx.close();
}
fs.writeFileSync(process.argv[2]||'review-ui.results.json',JSON.stringify({browser:b.version(),results},null,2)+'\n');console.log(results);
}finally{if(b)await b.close();server.close()}})().catch(e=>{console.error(e);process.exitCode=1});
