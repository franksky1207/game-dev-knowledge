const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {execFileSync}=require('node:child_process');
if(!process.env.ICC_SOURCE_PROFILE)throw new Error('Set ICC_SOURCE_PROFILE to an authorized local RGB profile');
const py=[
"from PIL import Image, ImageCms",
"import io,base64,json,hashlib,os",
"from pathlib import Path",
"p=Path(os.environ['ICC_SOURCE_PROFILE']).read_bytes()",
"profile=ImageCms.ImageCmsProfile(io.BytesIO(p))",
"srgb=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB'))",
"colors=[(80,180,100),(220,90,50),(50,150,200),(128,128,128),(10,200,60),(200,120,220)]",
"im=Image.new('RGB',(48,8))",
"for y in range(8):",
" for x in range(48):im.putpixel((x,y),colors[x//8])",
"converted=ImageCms.profileToProfile(im,profile,srgb,renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)",
"def sample(im):return [im.getpixel((x*8+4,4)) for x in range(6)]",
"out=dict(pillow=Image.__version__,lcms=ImageCms.core.littlecms_version,profile=ImageCms.getProfileDescription(profile).strip(),profileSha=hashlib.sha256(p).hexdigest(),raw=colors,converted=sample(converted),outputs={})",
"for tag,src,icc in [('sourceTagged',im,p),('sourceStripped',im,None),('convertedTagged',converted,srgb.tobytes()),('convertedStripped',converted,None)]:",
" for fmt in ['PNG','WEBP']:",
"  b=io.BytesIO();src.save(b,fmt,icc_profile=icc,**({'lossless':True} if fmt=='WEBP' else {}))",
"  reopened=Image.open(io.BytesIO(b.getvalue()))",
"  out['outputs'][tag+fmt]=dict(b64=base64.b64encode(b.getvalue()).decode(),iccPresent=bool(reopened.info.get('icc_profile')),raw=sample(reopened))",
"print(json.dumps(out))"
].join('\n');
const data=JSON.parse(execFileSync('python',['-c',py],{encoding:'utf8'}));
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,args:['--no-sandbox']});
  try{
    const page=await browser.newPage();
    const actual=await page.evaluate(async(d)=>{
      const out={};
      for(const [k,obj] of Object.entries(d.outputs)){
        const i=new Image();i.src='data:image/'+(k.endsWith('PNG')?'png':'webp')+';base64,'+obj.b64;await i.decode();
        const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;
        const x=c.getContext('2d',{colorSpace:'srgb'});x.drawImage(i,0,0);
        out[k]=Array.from({length:6},(_,n)=>Array.from(x.getImageData(n*8+4,4,1,1).data).slice(0,3));
      }
      return out;
    },data);
    const maxDiff=(a,b)=>Math.max(...a.flatMap((row,i)=>row.map((v,j)=>Math.abs(v-b[i][j]))));
    for(const [k,row] of Object.entries(data.outputs)){delete row.b64;row.browser=actual[k];row.maxDiffFromRaw=maxDiff(row.browser,data.raw);row.maxDiffFromConverted=maxDiff(row.browser,data.converted)}
    data.browser=browser.version();
    console.log(JSON.stringify(data,null,2));
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
