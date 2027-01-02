const { chromium } = require('playwright');
const fs = require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');

// Deliberately small reference model; not a DTCG parser or style-dictionary clone.
// A complete token definition is selected by a context before resolving an alias graph.
const definitions={
  'base.ink':{type:'color',value:'#253238'},
  'base.surface':{type:'color',value:'#f3f5f6'},
  'base.accent':{type:'color',value:'#153a70'},
  'base.target':{type:'dimension',value:'36px'},
  'text.body':{type:'color',value:'{base.ink}'},
  'surface.panel':{type:'color',value:'{base.surface}'},
  'action.foreground':{type:'color',value:'{base.accent}'},
  'control.target':{type:'dimension',value:'{base.target}'},
  'button.color':{type:'color',value:'{action.foreground}'},
  'button.target':{type:'dimension',value:'{control.target}'}
};
const themes={
  light:{},
  dark:{'base.ink':'#f3f5f6','base.surface':'#142128','base.accent':'#c7e0ff'},
  contrast:{'base.ink':'#ffffff','base.surface':'#000000','base.accent':'#ffff00'}
};
const densities={compact:{'base.target':'36px'},touch:{'base.target':'48px'}};
function resolve(tokens){
  const resolving=[], done={};
  const alias=/^\{([^}]+)\}$/;
  function get(key){
    if(Object.hasOwn(done,key))return done[key];
    if(resolving.includes(key))throw new Error('cycle: '+[...resolving,key].join(' -> '));
    const t=tokens[key]; if(!t)throw new Error('missing: '+key);
    resolving.push(key); const m=alias.exec(t.value);
    const v=m?get(m[1]):t.value;
    if(m&&tokens[m[1]].type!==t.type)throw new Error('type mismatch: '+key);
    resolving.pop(); return done[key]=v;
  }
  for(const key of Object.keys(tokens))get(key);
  return done;
}
function context(theme,density){
  const override={...themes[theme],...densities[density]};
  return Object.fromEntries(Object.entries(definitions).map(([k,v])=>[k,{...v,value:override[k]??v.value}]));
}
const cssName = k=>'--'+k.replaceAll('.','-');
function declarations(tokens,resolved=false){
 const values=resolved?resolve(tokens):Object.fromEntries(Object.entries(tokens).map(([k,t])=>[k,t.value]));
 return Object.entries(values).map(([k,v])=>cssName(k)+':'+v.replace(/^\{([^}]+)\}$/,(m,id)=>'var('+cssName(id)+')')).join(';');
}
const base=context('light','compact');
const strategies=['root-alias','scoped-alias','compiled-literal'];
const panels=[];
for(const theme of Object.keys(themes))for(const density of Object.keys(densities)){
 const tokens=context(theme,density);
 for(const strategy of strategies){
  const styles=strategy==='root-alias'?Object.entries(tokens).filter(([k])=>k.startsWith('base.')).map(([k,t])=>cssName(k)+':'+t.value).join(';'):declarations(tokens,strategy==='compiled-literal');
  panels.push('<article data-mode="'+strategy+'" data-theme="'+theme+'" data-density="'+density+'" style="'+styles+'"><p class="body">正文文字</p><button>主要行動</button></article>');
 }
}
const html='<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>主題切換與Token作用域</title><style>:root{'+declarations(base)+'}*{box-sizing:border-box}body{font:16px system-ui;color:#283540;background:#ced7db;padding:12px}.matrix{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px}article{background:var(--base-surface);border:1px solid #777;padding:12px;border-radius:8px}.body{color:var(--text-body);margin:0 0 8px}article button{color:var(--button-color);background:var(--base-surface);border:1px solid currentColor;border-radius:6px;min-height:var(--button-target);padding:4px 8px;font:inherit}article:after{content:attr(data-mode) " / " attr(data-theme) " / " attr(data-density);display:block;font-size:12px;margin-top:4px;color:var(--base-ink)}</style><h1>巢狀主題與作用域</h1><div class="matrix">'+panels.join('')+'</div></html>';
fs.writeFileSync(path.join(__dirname,'preview.html'),html);
function rgb(hex){return hex.slice(1).match(/../g).map(x=>parseInt(x,16));}
function normalize(c){return c.match(/\d+/g).slice(0,3).map(Number);}
function lum(v){let [r,g,b]=v.map(x=>x/255).map(x=>x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4);return .2126*r+.7152*g+.0722*b;}
function contrast(a,b){return Number(((Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05)).toFixed(2));}
(async()=>{
 const invalid={};
 for(const [kind,edit] of Object.entries({
  cycle:t=>t['base.ink'].value='{text.body}',
  missing:t=>t['button.color'].value='{oops}',
  typeMismatch:t=>t['button.color'].value='{base.target}'
 })){
  let t=context('light','compact');edit(t);try{resolve(t);invalid[kind]='NOT DETECTED';}catch(e){invalid[kind]=e.message}
 }
 assert(!Object.values(invalid).includes('NOT DETECTED'));
 const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),args:['--no-sandbox']});
 const out={browser:browser.version(),invalid,panels:[]};
 try{
   for(const width of [320,1280]){
    const page=await browser.newPage({viewport:{width,height:900}});
    await page.setContent(html);
    const rows=await page.locator('article').evaluateAll(els=>els.map(e=>{let b=e.querySelector('button'),p=e.querySelector('p');return {strategy:e.dataset.mode,theme:e.dataset.theme,density:e.dataset.density,foreground:getComputedStyle(p).color,background:getComputedStyle(e).backgroundColor,action:getComputedStyle(b).color,buttonMinHeight:getComputedStyle(b).minHeight}}));
    for(const r of rows){
      const expected=resolve(context(r.theme,r.density));
      const fg=normalize(r.foreground), bg=normalize(r.background);
      r.width=width;
      r.contrast=contrast(fg,bg);
      r.matchesContext=JSON.stringify(fg)===JSON.stringify(rgb(expected['text.body']))&&JSON.stringify(bg)===JSON.stringify(rgb(expected['surface.panel']))&&JSON.stringify(normalize(r.action))===JSON.stringify(rgb(expected['button.color']))&&r.buttonMinHeight===expected['button.target'];
      out.panels.push(r);
    }
    if(width===1280)await page.screenshot({path:path.join(__dirname,'preview.png'),fullPage:true});
    await page.close();
   }
 } finally{await browser.close()}
 const summary=Object.fromEntries(strategies.map(s=>{const rows=out.panels.filter(r=>r.strategy===s);return [s,{contexts:rows.length,matches:rows.filter(r=>r.matchesContext).length,below45:rows.filter(r=>r.contrast<4.5).length}]}));
 out.summary=summary;
 fs.writeFileSync(path.join(__dirname,'results.json'),JSON.stringify(out,null,2)+'\n');
 console.log(JSON.stringify({invalid,summary},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
