const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright'),path=require('node:path');
(async()=>{let browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-sandbox']});try{
for(const mode of ['semantic','css-reordered','visual-only']){
const page=await browser.newPage();
let h=mode==='visual-only'?'div':'h2', heading=mode==='visual-only'?'div':'h1';
await page.setContent(`<!doctype html><html lang="zh-Hant"><head><title>文件閱讀順序測試</title><style>body{font:18px system-ui}.title{font-size:24px;font-weight:bold;margin:16px 0}.step{font-size:20px;font-weight:bold;margin:12px 0} #rows{display:flex;flex-direction:column}.second{order:${mode==='css-reordered'?-1:1}} .first,.second{border:1px solid #aaa;padding:10px;margin:6px}table{border-collapse:collapse}td,th{border:1px solid #aaa;padding:4px}tr:first-child>*{font-weight:bold;text-align:center}</style></head><body><${heading} class="title">研究記錄</${heading}><section id="rows"><section class="first"><${h} class="step">FIRST 第一步：準備</${h}><p>先確認資料</p></section><section class="second"><${h} class="step">SECOND 第二步：執行</${h}><p>再確認結果</p></section></section><table><tr><${mode==='visual-only'?'td':'th scope="col"'}>項目</${mode==='visual-only'?'td':'th'}><${mode==='visual-only'?'td':'th scope="col"'}>數量</${mode==='visual-only'?'td':'th'}></tr><tr><td>資源</td><td>3</td></tr></table></body></html>`);
await page.pdf({path:path.resolve(__dirname,mode+'.pdf'),format:'A4',tagged:true,printBackground:true});await page.close()
}
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
