const { chromium }=require("playwright");
const fs=require("node:fs");const path=require("node:path");
const cases=[
 {id:'status',parts:[['text','已完成第 '],['atom','24／120 項'],['text','，剩餘時間 '],['atom','1:08:09'],['text','。']]},
 {id:'effects',parts:[['text','效果：攻擊力 '],['atom','+12.75%'],['text','，冷卻 '],['atom','2.50 秒'],['text','（僅於探索時生效）。']]},
 {id:'reading',parts:[['text','主角說：「這是新的選擇，卻不是唯一答案。」（請先閱讀條件。）']]},
 {id:'mixed',parts:[['text','設定 '],['atom','Game Feel'],['text',' 與輸出比例 '],['atom','16:9'],['text','，避免過度動畫。']]},
 {id:'identifier',parts:[['text','資料識別：'],['technical','A7C291E0FF10349BDE12C23A91EF178F0985B2'],['text','，摘要已更新。']]}
];
const strategies=['strict','aggressive','keep','semantic','semantic-tail'];
const css='*{box-sizing:border-box}body{font:16px "Noto Sans CJK TC",sans-serif;color:#16323a;background:#f2f6f7;padding:16px}.test{border:1px solid #82969a;padding:4px;line-height:1.55;margin:4px 0 12px}.strict{line-break:strict;word-break:normal;overflow-wrap:normal}.aggressive{line-break:anywhere;word-break:break-all}.keep{line-break:strict;word-break:keep-all;overflow-wrap:normal}.semantic,.semantic-tail{line-break:strict;word-break:normal;overflow-wrap:normal}.semantic .atom,.semantic-tail .atom{white-space:nowrap}.semantic .technical,.semantic-tail .technical{overflow-wrap:anywhere}.atom{background:#dcebe1}.technical{background:#e6e9f3}h1{font-size:20px}h2{font-size:16px}.gallery{display:grid;gap:12px;grid-template-columns:repeat(5,1fr)}';
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;');
const render=(c,strategy,width,size)=>{const parts=strategy==='semantic-tail'&&c.id==='identifier'?[c.parts[0],['technical',c.parts[1][1].slice(0,-4)],['atom',c.parts[1][1].slice(-4)+c.parts[2][1].slice(0,1)],['text',c.parts[2][1].slice(1)]]:c.parts;return '<div class="test '+strategy+'" data-case="'+c.id+'" data-strategy="'+strategy+'" data-width="'+width+'" data-size="'+size+'" style="width:'+(width+10)+'px;font-size:'+size+'px">'+parts.map(([type,t])=>'<span class="'+type+'">'+esc(t)+'</span>').join('')+'</div>';};
const header='<!doctype html><html lang="zh-Hant-TW"><meta charset="utf-8"><style>'+css+'</style>';
(async()=>{const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:['--no-sandbox']});const out={browser:browser.version(),font:'Noto Sans CJK TC',parameter:{contentWidths:[120,180,240],fontSizes:[16,20],cases,strategies},results:[]};
try{
 let p=await browser.newPage({viewport:{width:1440,height:1000}});
 const dom=[];for(const w of [120,180,240])for(const sz of [16,20])for(const t of strategies)for(const c of cases)dom.push(render(c,t,w,sz));
 await p.setContent(header+dom.join(''));await p.evaluate(()=>document.fonts.ready);
 out.results=await p.locator('.test').evaluateAll(els=>els.map(el=>{
  const lines=new Map(),groups=[];
  for(const span of el.children){
    const t=span.firstChild,seg=new Intl.Segmenter('zh-Hant',{granularity:'grapheme'});
    const groupLines=new Set();
    for(const {segment,index} of seg.segment(t.textContent)){
      let r=document.createRange();r.setStart(t,index);r.setEnd(t,index+segment.length);
      const box=r.getBoundingClientRect(),top=Number(box.top.toFixed(1));if(!lines.has(top))lines.set(top,'');lines.set(top,lines.get(top)+segment);groupLines.add(top);
    }
    if(span.className==='atom')groups.push({text:span.textContent,lines:groupLines.size});
  }
  const lineContent=[...lines.entries()].sort((a,b)=>a[0]-b[0]).map(([_,s])=>s.trim()).filter(Boolean);
  return {case:el.dataset.case,strategy:el.dataset.strategy,width:Number(el.dataset.width),fontSize:Number(el.dataset.size),overflow:el.scrollWidth>el.clientWidth+1,lines:lineContent,atoms:groups,splitAtoms:groups.filter(x=>x.lines>1).length,lineStartForbidden:lineContent.filter(x=>/^[、，。！？；：」』）】》％]/u.test(x)).length,lineEndForbidden:lineContent.filter(x=>/[「『（【《]$/u.test(x)).length};
 }));
 const groups=strategies.map(t=>'<section><h2>'+t+'</h2>'+cases.map(c=>render(c,t,180,20)).join('')+'</section>');
 await p.setContent(header+'<h1>同一繁體中文內容：180px・20px 字級</h1><div class="gallery">'+groups.join('')+'</div>');await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:path.join(__dirname,'comparison.png'),fullPage:true});
 await p.close();
}finally{await browser.close()}
out.summary=Object.fromEntries(strategies.map(t=>{const a=out.results.filter(r=>r.strategy===t);return [t,{samples:a.length,overflow:a.filter(r=>r.overflow).length,splitAtoms:a.reduce((s,r)=>s+r.splitAtoms,0),forbiddenStart:a.reduce((s,r)=>s+r.lineStartForbidden,0),forbiddenEnd:a.reduce((s,r)=>s+r.lineEndForbidden,0)}]}));
fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out.summary,null,2));
console.log(out.results.filter(r=>r.fontSize===20&&r.width===120&&r.case!=='identifier').map(r=>[r.case,r.strategy,r.lines,r.overflow,r.splitAtoms]));
})().catch(e=>{console.error(e);process.exitCode=1});
