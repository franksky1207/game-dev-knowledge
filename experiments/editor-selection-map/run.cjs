const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});let rows=[];
try{for(const mode of ['old-offsets','mapped-owner']){
const page=await browser.newPage();await page.setContent('<main id="editor" contenteditable="true" role="textbox" aria-label="文件"><p id="first">前文</p><p id="second">甲 beta 丙</p></main><button id="inspect">查看</button>');
const result=await page.evaluate(mode=>{
 const p=document.getElementById('second'), sel=getSelection();let revision=1, traces=[];
 function state(){return {text:p.textContent,selection:sel.toString(),anchorId:sel.anchorNode?.parentElement?.id,anchor:sel.anchorOffset,focus:sel.focusOffset,rev:revision}}
 function restore(anchor,focus){sel.setBaseAndExtent(p.firstChild,anchor,p.firstChild,focus)}
 // UTF-16 positions, with backward intent preserved.
 restore(6,2);traces.push({stage:'original',...state()});let bookmark={anchor:6,focus:2,rev:revision};
 function replace(start,oldSize,insert){
  const text=p.textContent;const before=state();let end=start+oldSize;
  const lo=Math.min(bookmark.anchor,bookmark.focus),hi=Math.max(bookmark.anchor,bookmark.focus);
  const selectionDeleted=oldSize>0&&start<=lo&&end>=hi&&lo!==hi;
  function map(offset,attachAfter){
   if(offset<start)return offset;
   if(offset>end)return offset+insert.length-oldSize;
   if(oldSize===0&&offset===start)return offset+(attachAfter?insert.length:0);
   return start+(attachAfter?insert.length:0);
  }
  p.textContent=text.slice(0,start)+insert+text.slice(end);revision++;
  const natural=state();
  if(mode==='mapped-owner'){
   const backward=bookmark.anchor>bookmark.focus;
   if(selectionDeleted)bookmark={anchor:start+insert.length,focus:start+insert.length,rev:revision};
   else bookmark={anchor:map(bookmark.anchor,!backward),focus:map(bookmark.focus,backward),rev:revision};
  }
  restore(Math.min(bookmark.anchor,p.textContent.length),Math.min(bookmark.focus,p.textContent.length));
  return {before,natural,after:state(),selectionDeleted,bookmark:{...bookmark}};
 }
 traces.push({stage:'insert-prefix',...replace(0,0,'新增 ')});
 traces.push({stage:'delete-prefix-one',...replace(0,1,'')});
 // Remove the real beta regardless of comparator's mistaken old offset.
 const index=p.textContent.indexOf('beta');traces.push({stage:'remove-selected-text',...replace(index,4,'')});
 return traces;
},mode);
assert.equal(result[0].selection,'beta');
if(mode==='mapped-owner'){assert.equal(result[1].after.selection,'beta');assert.equal(result[2].after.selection,'beta');assert.ok(result[1].after.anchor>result[1].after.focus);assert.equal(result[3].after.selection,'');assert.equal(result[3].after.anchor,result[3].after.focus)}
else{assert.notEqual(result[1].after.selection,'beta');assert.notEqual(result[2].after.selection,'beta')}
rows.push({mode,result});await page.close();
}}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(rows,null,2)+'\n');console.log(rows.map(row=>({mode:row.mode,stages:row.result.map(x=>({stage:x.stage,selection:x.selection??x.after?.selection,natural:x.natural?.selection}))})));
})().catch(e=>{console.error(e);process.exitCode=1});
