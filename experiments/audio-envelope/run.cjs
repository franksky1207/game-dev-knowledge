const {chromium}=require("playwright");
const fs=require("node:fs"),{pathToFileURL}=require("node:url"),path=require("node:path");
(async()=>{
 const exe=process.env.CHROMIUM_PATH;
 const b=await chromium.launch({executablePath:exe||undefined,headless:true,args:["--disable-dev-shm-usage"]});
 try{
  const page=await b.newPage();
  const errors=[];page.on("pageerror",e=>errors.push(String(e)));
  await page.goto(pathToFileURL(path.join(__dirname,"audio-envelope.html")).href);
  await page.waitForFunction(()=>document.getElementById("results").textContent!=="running",{},{timeout:15000});
  const result=JSON.parse(await page.locator("#results").innerText());
  result.browserErrors=errors;
  console.log(JSON.stringify(result,null,2));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
