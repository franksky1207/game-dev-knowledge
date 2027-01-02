const { chromium }=require("playwright");
const fs=require("node:fs");
const path=require("node:path");
const byX=(a,b)=>a.x-b.x;
const sep=6;
const datasets={
 linear:Array.from({length:21},(_,i)=>({pos:i/20,label:String(i*50),weight:[0,10,20].includes(i)?100:1,must:[0,10,20].includes(i)})),
 logarithmic:[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100].map(v=>({pos:Math.log10(v)/2,label:String(v),weight:[1,10,100].includes(v)?100:1,must:[1,10,100].includes(v)})),
 timeline:[
   [0,'開始',100],[.04,'取得初始道具',6],[.13,'第一次探索',3],[.21,'重要轉折',100],[.27,'任務完成',3],[.48,'進階階段',100],[.53,'進度獎勵',4],[.68,'新區域解鎖',9],[.75,'挑戰開始',3],[.97,'進度回顧',9],[1,'結束',100]
 ].map(([pos,label,weight])=>({pos,label,weight,must:weight===100})),
 infeasible:[
  [0,'商品加入購物車',100],[.03,'提交交易',100],[.24,'檢查狀態',1],[.6,'更新資料',1],[1,'完成',100]
 ].map(([pos,label,weight])=>({pos,label,weight,must:weight===100}))
};
function overlappingPair(a,b){return a.l<b.r+sep&&b.l<a.r+sep}
function overlapCount(arr){let n=0;for(let i=0;i<arr.length;i++)for(let j=i+1;j<arr.length;j++)if(overlappingPair(arr[i],arr[j]))n++;return n}
function metrics(chosen,all){
 return {number:chosen.length,overlaps:overlapCount(chosen),mandatoryTotal:all.filter(a=>a.must).length,mandatoryPreserved:chosen.filter(a=>a.must).length,weight:chosen.reduce((s,a)=>s+a.weight,0),chosen:chosen.map(a=>a.label)};
}
function parity(items){
 let c=[...items];while(c.length>=3&&overlapCount(c))c=c.filter((_,i)=>i%2===0);
 return c;
}
function greedy(items){let chosen=[];for(const a of items)if(!chosen.some(b=>overlappingPair(a,b)))chosen.push(a);return chosen;}
function optimized(items){
 // exact weighted interval scheduling on one horizontal row with hard mandatory IDs.
 // detect infeasible mandatory placements; no silent prioritization.
 const required=items.filter(a=>a.must);if(overlapCount(required))return null;
 const optional=items.filter(a=>!a.must&&!required.some(b=>overlappingPair(a,b))).sort((a,b)=>a.r-b.r);
 const dp=[{score:0,items:[]}];
 for(let i=0;i<optional.length;i++){
   let j=i-1;while(j>=0&&optional[i].l<optional[j].r+sep)j--;
   const prior=dp[j+1], include={score:prior.score+optional[i].weight,items:[...prior.items,optional[i]]};
   dp.push(include.score>dp[i].score?include:dp[i]);
 }
 return [...required,...dp.at(-1).items].sort(byX);
}
(async()=>{
const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:["--no-sandbox"]});
 const out={browser:browser.version(),sep,datasets,results:[]};
 const screenshots=[];
 try{
  for(const width of [320,390,844,1280]){
   const plot=width-42;const page=await browser.newPage({viewport:{width,height:1000}});
   const charts=[];
   for(const [name,data] of Object.entries(datasets)){
    let measured=await page.evaluate(({data,plot})=>{
      const ns="http://www.w3.org/2000/svg";let svg=document.createElementNS(ns,"svg");svg.style.position='absolute';svg.style.opacity='0';svg.style.font='14px system-ui';document.body.append(svg);
      let a=data.map(d=>{const t=document.createElementNS(ns,'text');t.textContent=d.label;svg.append(t);let w=t.getBBox().width;let x=21+d.pos*plot;return {...d,x,l:x-w/2,r:x+w/2,w};});
      svg.remove();return a;
    },{data,plot});
    // Align edge labels inward rather than overflow the viewport.
    measured=measured.map(d=>{let x=Math.max(d.w/2+4,Math.min(width-d.w/2-4,d.x));return {...d,anchorX:d.x,x,l:x-d.w/2,r:x+d.w/2}});
    for(const [strategy,fn] of Object.entries({all:x=>x,parity,greedy,optimized})){
      let chosen=fn(measured);let feasible=chosen!==null;
      out.results.push({width,name,strategy,feasible,...(feasible?metrics(chosen,measured):{reason:'mandatory labels collide; another presentation is needed'})});
      if(width===390){
        const labels=(chosen??[]).map(d=>'<text x="'+d.x+'" y="50" text-anchor="middle" fill="'+(d.must?'#9b4317':'#20353d')+'">'+d.label+'</text>').join('');
        charts.push('<section><b>'+name+' / '+strategy+'</b><svg width="'+width+'" height="58"><line x1="21" y1="24" x2="'+(width-21)+'" y2="24" stroke="#698187"/>'+measured.map(m=>'<line x1="'+m.anchorX+'" y1="20" x2="'+m.anchorX+'" y2="30" stroke="#8a9da5"/>').join('')+labels+'</svg>'+(!feasible?'<small>必要標籤相撞：改用解讀清單/分列，而非默默刪除</small>':'')+'</section>');
      }
    }
   }
   if(width===390){
     await page.setContent('<!doctype html><html lang="zh-Hant"><style>body{margin:0;font:14px system-ui;color:#20353d}section{padding-block:6px;border-bottom:1px solid #cbd5d8}b,small{display:block;padding-inline:8px}svg{display:block;font:14px system-ui}</style>'+charts.join(''));
     await page.screenshot({fullPage:true,path:path.join(__dirname,'preview.png')});
   }
   await page.close();
  }
 }finally{await browser.close()}
 fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');
 const sums={};
 for(const r of out.results){const s=sums[r.strategy]??={feasible:0,infeasible:0,overlaps:0,missingMandatory:0};if(!r.feasible){s.infeasible++;continue}s.feasible++;s.overlaps+=r.overlaps;s.missingMandatory+=r.mandatoryTotal-r.mandatoryPreserved;}
 console.log(JSON.stringify(sums,null,2));console.log(out.results.filter(r=>r.width===390).map(x=>[x.name,x.strategy,x.number,x.overlaps,x.mandatoryPreserved,x.mandatoryTotal,x.feasible]));
})().catch(e=>{console.error(e);process.exitCode=1});
