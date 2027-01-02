const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});let data=[];
try{const page=await browser.newPage({viewport:{width:640,height:520}});await page.setContent('<html lang="zh-Hant"><style>body{font:20px system-ui;margin:18px}mark{background:#fcdb68}p{margin:12px}</style><div id="out"></div>');
data=await page.evaluate(()=>{
 const sourceCases=[{source:'甲 ﬁ 乙 ＡＢ',query:'AB'},{source:'甲 é 乙 AB',query:'AB'},{source:'甲 ﬁ 乙',query:'i'},{source:'👩🏽‍🚀 Ａ',query:'A'},{source:'平方 x² 與 x2',query:'x2'},{source:'甲 𠮷 乙',query:'𠮷'}];const seg=new Intl.Segmenter('zh-TW',{granularity:'grapheme'}), rows=[];
 function norm(s){return s.normalize('NFKC').toLowerCase()}
 for(const {source,query} of sourceCases){let normalized='',offsets=[];
  for(const part of seg.segment(source)){const text=norm(part.segment);normalized+=text;for(let i=0;i<text.length;i++)offsets.push([part.index,part.index+part.segment.length])}
  if(normalized!==norm(source))throw new Error('non-composable sample');
  const q=norm(query);let at=normalized.indexOf(q),hits=[];
  while(at>=0){const start=offsets[at][0],end=offsets[at+q.length-1][1];hits.push({at,queryLength:q.length,rawDirect:source.slice(at,at+q.length),mapped:[start,end],original:source.slice(start,end)});
   const p=document.createElement('p');p.append(document.createTextNode(source.slice(0,start)));let mark=document.createElement('mark');mark.textContent=source.slice(start,end);p.append(mark,document.createTextNode(source.slice(end)));document.querySelector('#out').append(p);
   const r=mark.getBoundingClientRect();hits.at(-1).layout={w:r.width,h:r.height,visible:mark.offsetWidth>0,sourcePreserved:p.textContent===source};at=normalized.indexOf(q,at+q.length)
  }
  rows.push({source,query,normalized,hits})}
 return rows});
assert.deepEqual(data.map(r=>r.hits.map(h=>h.original)),[['ＡＢ'],['AB'],['ﬁ'],['Ａ'],['x²','x2'],['𠮷']]);assert.notEqual(data[0].hits[0].rawDirect,data[0].hits[0].original);assert.notEqual(data[1].hits[0].rawDirect,data[1].hits[0].original);assert.ok(data.every(r=>r.hits.every(h=>h.layout.sourcePreserved&&h.layout.visible)));
await page.screenshot({path:path.resolve(__dirname,'marks.png')});await page.close();
}finally{await browser.close()}fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(data,null,2)+'\n');console.log(data.map(r=>r.hits.map(h=>({direct:h.rawDirect,mapped:h.original}))));
})().catch(e=>{console.error(e);process.exitCode=1});
