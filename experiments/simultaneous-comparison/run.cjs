const {chromium}=require('playwright');const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const sizes=[[1280,900],[1440,900],[390,844],[320,720],[844,390],[1024,360]];
(async()=>{const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:['--no-sandbox']});let out={browser:browser.version(),results:[]};try{
 for(const [width,height] of sizes)for(const mode of ['cards','matrix','adaptive']){
  const p=await browser.newPage({viewport:{width,height}});let errors=[];p.on('pageerror',e=>errors.push(String(e)));
  await p.goto('file://'+path.join(__dirname,'index.html')+'?mode='+mode);
  const row=await p.evaluate(()=>{
   let result=[];const all=[...document.querySelectorAll('[data-value]')];const by=(id)=>all.filter(x=>x.dataset.value===id);let box=document.querySelector('.box');const rects=xs=>xs.map(e=>e.getBoundingClientRect());
   const domain=box?box.getBoundingClientRect():{left:0,right:innerWidth,width:innerWidth};
   for(let m of window.data){
    let xs=by(m.id),rs=rects(xs);let spreadX=Math.max(...rs.map(r=>r.right))-Math.min(...rs.map(r=>r.left));let spreadY=Math.max(...rs.map(r=>r.bottom))-Math.min(...rs.map(r=>r.top));
    result.push({id:m.id,spreadX,spreadY,coVisiblePossible:spreadX<=domain.width+.5&&spreadY<=innerHeight+.5,values:xs.map(x=>x.querySelector('.value').textContent),deltas:xs.map(x=>x.querySelector('.delta').textContent),valueOverflow:xs.filter(x=>x.scrollWidth>x.clientWidth+1).length});
   }
   return {rootOverflow:document.documentElement.scrollWidth>innerWidth,internalScroll:!!(box&&box.scrollWidth>box.clientWidth+1),regionWidth:domain.width,metrics:result};
  });
  // actual action: scroll baseline to center and determine all three cell values visible.
  for(const m of row.metrics){
   const els=p.locator('[data-value="'+m.id+'"]');
   await els.first().evaluate(e=>e.scrollIntoView({block:'center',inline:'nearest'}));
   let visible=await els.evaluateAll(xs=>{const box=document.querySelector('.box')?.getBoundingClientRect();const left=Math.max(0,box?.left??0),right=Math.min(innerWidth,box?.right??innerWidth);
    const inside=x=>{const r=x.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&r.left>=left-1&&r.right<=right+1};return {cells:xs.filter(inside).length,headings:[...document.querySelectorAll('[data-heading]')].filter(inside).length};
   });m.actualVisible=visible.cells;m.actualVisibleHeadings=visible.headings;
  }
  await p.locator('#differences').click();
  const filtered=await p.evaluate(()=>({rows:new Set([...document.querySelectorAll('[data-value]')].map(e=>e.dataset.value)).size,cells:document.querySelectorAll('[data-value]').length}));
  assert.equal(filtered.rows,9);assert.equal(filtered.cells,27);
  await p.locator('#differences').click();assert.equal(await p.locator('[data-value]').count(),33);
  if(width===390){await p.evaluate(()=>{window.scrollTo(0,0);if(document.querySelector('.box'))document.querySelector('.box').scrollLeft=0});await p.screenshot({path:path.join(__dirname,mode+'-390.png')});}
  out.results.push({width,height,mode,...row,filtered,errors});await p.close();
 }
}finally{await browser.close()}
fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');console.log(out.results.map(x=>[x.width,x.height,x.mode,x.metrics.filter(m=>m.coVisiblePossible).length,x.metrics.filter(m=>m.actualVisible===3).length,x.metrics.reduce((s,m)=>s+m.valueOverflow,0),x.rootOverflow,x.internalScroll,x.errors.length]));
})().catch(e=>{console.error(e);process.exitCode=1});
