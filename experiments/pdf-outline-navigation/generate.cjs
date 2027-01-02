const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'),path=require('node:path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});try{
let page=await browser.newPage();await page.setContent('<!doctype html><html lang="zh-Hant"><head><title>知識導航</title><style>body{font:18px system-ui}section+section{break-before:page} a{display:block}</style></head><body><section><h1 id="first">第一章 基礎</h1><a href="#second-example">跳至第二章案例</a><h2 id="first-example">案例</h2><p>第一章例子 A1</p></section><section><h1 id="second">第二章 實證</h1><h2 id="second-example">案例</h2><p>第二章例子 B1</p><a href="#first-example">返回第一章案例</a></section></body></html>');
for(const outline of [false,true])await page.pdf({path:path.resolve(__dirname,outline?'outline.pdf':'tags-only.pdf'),format:'A4',tagged:true,outline,printBackground:true});
await page.close()
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
