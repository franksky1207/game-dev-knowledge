const http=require('node:http'),assert=require('node:assert/strict'),fs=require('node:fs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const html=`<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>隔離校正試驗</title>
<style>body{font:16px system-ui;margin:1em;max-width:46rem}label,button{display:block;margin:.3rem 0}button{min-height:44px}fieldset{margin:1rem 0}td,th{padding:.3rem;text-align:left}button:focus{outline:2px solid blue}.notice{padding:.5em;background:#fff3cd}</style>
<h1>編輯資料</h1><table><thead><tr><th>項目</th><th>名稱</th><th>分數</th></tr></thead><tbody id="rows"></tbody></table>
<fieldset><legend>校正</legend><label><input type="checkbox" id="a" checked>項目 A</label><label><input type="checkbox" id="b">項目 B</label><button id="correct">確認校正</button><button id="undo">復原上一筆校正</button><button id="redo">重做</button></fieldset>
<fieldset><legend>隔離實驗控制（模擬其他作者）</legend><button id="unrelated">其他人修改 B 分數</button><button id="conflict">其他人修改 B 名稱</button><button id="reorder">其他人重排項目</button></fieldset>
<div role="status" id="notice" class="notice">尚未校正</div>
<script type="module">import {make,read,write,correction,undo} from './core.mjs';let data=make(),back=null,forward=null;
const by=id=>document.getElementById(id);
function render(){by('rows').replaceChildren(...data.order.map(id=>{const row=document.createElement('tr');row.dataset.id=id;for(const val of [id,read(data,id,'title').value,read(data,id,'score').value]){let cell=document.createElement('td');cell.textContent=val;row.append(cell);}return row}));by('undo').disabled=!back;by('redo').disabled=!forward;}
const say=x=>by('notice').textContent=x;
by('correct').onclick=()=>{const changes=['a','b'].filter(id=>by(id).checked).map(id=>({id,field:'title',value:'corrected '+id.toUpperCase()})).filter(c=>read(data,c.id,c.field).value!==c.value);if(!changes.length)return;back=correction(data,changes);forward=null;say('已校正 '+changes.map(c=>c.id.toUpperCase()).join('、'));render()};
function changed(event){return event.changes.filter(c=>read(data,c.id,c.field)?.rev!==c.after.rev).map(c=>c.id.toUpperCase()+' '+(c.field==='title'?'名稱':'分數'))}
by('undo').onclick=()=>{const conflicts=changed(back),r=undo(data,back);if(r.status==='applied'){forward=r;back=null;say('已復原，其他項目的變更保留');}else say('未復原，其他作者已修改 '+conflicts.join('、')+'；所有資料保持不變');render()};
by('redo').onclick=()=>{const conflicts=changed(forward),r=undo(data,forward);if(r.status==='applied'){back=r;forward=null;say('已重做');}else say('未重做，其他作者已修改 '+conflicts.join('、')+'；目前資料保持不變');render()};
by('unrelated').onclick=()=>{write(data,'b','score',10);say('其他人已修改 B 分數');render()};by('conflict').onclick=()=>{write(data,'b','title','remote B');say('其他人已修改 B 名稱');render()};by('reorder').onclick=()=>{data.order=['c','b','a'];say('已重新排序');render()};render();</script>`;
const server=http.createServer((req,res)=>{if(req.url==='/core.mjs'){res.writeHead(200,{'Content-Type':'text/javascript'});res.end(fs.readFileSync(require('node:path').join(__dirname,'core.mjs')));}else{res.writeHead(200,{'Content-Type':'text/html;charset=utf-8'});res.end(html)}});
(async()=>{let b;try{await new Promise(r=>server.listen(0,'127.0.0.1',r));b=await chromium.launch({headless:true,executablePath:process.env.CHROME_EXECUTABLE});const page=await b.newPage({viewport:{width:390,height:844}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
await page.goto('http://127.0.0.1:'+server.address().port);await page.locator('tr[data-id=a]').waitFor();
const row=id=>page.locator('tr[data-id='+id+']').innerText();const notice=()=>page.locator('#notice').innerText();
await page.locator('#correct').click();await page.locator('#unrelated').click();await page.locator('#reorder').click();await page.locator('#undo').click();
const independent={notice:await notice(),a:await row('a'),b:await row('b'),order:await page.locator('tbody tr').evaluateAll(els=>els.map(e=>e.dataset.id))};
assert.match(independent.a,/old A/);assert.match(independent.b,/10/);assert.deepEqual(independent.order,['c','b','a']);
await page.locator('#redo').click();assert.match(await row('a'),/corrected A/);await page.locator('#undo').click();
await page.locator('#b').check();await page.locator('#correct').click();await page.locator('#conflict').click();
const before=[await row('a'),await row('b')];await page.locator('#undo').click();const after=[await row('a'),await row('b')];
assert.deepEqual(before,after);const conflict={notice:await notice(),before,after};assert.match(conflict.notice,/未復原/);
assert.equal(errors.length,0);fs.writeFileSync(process.argv[2]||'correction-ui.results.json',JSON.stringify({browser:b.version(),viewport:[390,844],independent,conflict,errors},null,2)+'\n');console.log({independent,conflict,errors});
}finally{if(b)await b.close();server.close();}})().catch(e=>{console.error(e);process.exitCode=1});
