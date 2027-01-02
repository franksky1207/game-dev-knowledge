const {execFileSync}=require('node:child_process');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const python=[
"from PIL import Image,ImageOps",
"import io,base64,json,struct",
"palette=[(255,0,0),(0,255,0),(0,0,255),(255,255,0)]",
"def label(rgb): return 'RGBY'[min(range(4),key=lambda k:sum((a-b)**2 for a,b in zip(palette[k],rgb)))]",
"def sample(im):",
" w,h=im.size; return [w,h]+[label(im.getpixel(q)) for q in [(2,2),(w-3,2),(2,h-3),(w-3,h-3)]]",
"def chunks(raw):",
" i=12; out=[]",
" while i+8<=len(raw):",
"  tag=raw[i:i+4].decode(); n=struct.unpack_from('<I',raw,i+4)[0]",
"  out.append([tag,n]); i+=8+n+(n%2)",
" return out",
"def early_exif(raw):",
" i=12; parts=[]",
" while i+8<=len(raw):",
"  tag=raw[i:i+4].decode(); n=struct.unpack_from('<I',raw,i+4)[0]; end=i+8+n+(n%2)",
"  parts.append((tag,raw[i:end]));i=end",
" return raw[:12]+b''.join(x[1] for x in sorted(parts,key=lambda x:{'VP8X':0,'EXIF':1,'VP8L':2}[x[0]]))",
"src=Image.new('RGB',(32,24))",
"for y in range(24):",
" for x in range(32): src.putpixel((x,y),palette[(y>=12)*2+(x>=16)])",
"out=[]",
"for fmt in ['JPEG','WEBP']:",
" for orient in range(1,9):",
"  e=Image.Exif();e[274]=orient",
"  opts={'quality':100,'subsampling':0} if fmt=='JPEG' else {'lossless':True}",
"  b=io.BytesIO();src.save(b,fmt,exif=e.tobytes(),**opts)",
"  image=Image.open(io.BytesIO(b.getvalue())); normal=ImageOps.exif_transpose(image)",
"  n=io.BytesIO();normal.save(n,'WEBP',lossless=True)",
"  out.append(dict(fmt=fmt,orient=orient,raw=sample(image),expected=sample(normal),normalizedExif=Image.open(io.BytesIO(n.getvalue())).getexif().get(274),chunks=chunks(b.getvalue()) if fmt=='WEBP' else None,original=base64.b64encode(b.getvalue()).decode(),normalized=base64.b64encode(n.getvalue()).decode(),early=base64.b64encode(early_exif(b.getvalue())).decode() if fmt=='WEBP' else None))",
"print(json.dumps(dict(pillow=Image.__version__,rows=out)))"
].join('\n');
const data=JSON.parse(execFileSync('python',['-c',python],{encoding:'utf8'}));
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || undefined,args:['--no-sandbox']});
  try{
    const page=await browser.newPage();
    const rows=await page.evaluate(async(rows)=>{
      function label(rgb){
        const palette=[[255,0,0],[0,255,0],[0,0,255],[255,255,0]];
        const distance=palette.map(q=>q.reduce((a,v,i)=>a+(v-rgb[i])**2,0));
        return 'RGBY'[distance.reduce((j,v,i,a)=>v<a[j]?i:j,0)];
      }
      function sample(image,w,h){
        const c=document.createElement('canvas');c.width=w;c.height=h;
        const x=c.getContext('2d');x.drawImage(image,0,0);
        return [w,h,...[[2,2],[w-3,2],[2,h-3],[w-3,h-3]].map(([a,b])=>label(x.getImageData(a,b,1,1).data))];
      }
      async function load(b64,type){
        const i=new Image();i.src='data:'+type+';base64,'+b64;await i.decode();return sample(i,i.naturalWidth,i.naturalHeight);
      }
      const out=[];
      for(const row of rows){
        const type=row.fmt==='JPEG'?'image/jpeg':'image/webp';
        const original=await load(row.original,type),normalized=await load(row.normalized,'image/webp');
        const result={fmt:row.fmt,orient:row.orient,raw:row.raw,expected:row.expected,original,normalized,originalPass:JSON.stringify(original)===JSON.stringify(row.expected),normalizedPass:JSON.stringify(normalized)===JSON.stringify(row.expected),normalizedExif:row.normalizedExif,chunks:row.chunks};
        if(row.early){result.earlyExif=await load(row.early,type);result.earlyPass=JSON.stringify(result.earlyExif)===JSON.stringify(row.expected)}
        if(row.orient===6){
          const blob=new Blob([Uint8Array.from(atob(row.original),c=>c.charCodeAt(0))],{type});
          const paths={};
          for(const option of ['from-image','flipY','none']){
            try{const i=await createImageBitmap(blob,{imageOrientation:option});paths[option]=sample(i,i.width,i.height);i.close()}catch(e){paths[option]={error:e.name}}
          }
          result.bitmapPaths=paths;
        }
        out.push(result);
      }
      return out;
    },data.rows);
    if(!rows.every(x=>x.normalizedPass&&x.normalizedExif===null))throw Error('normalized path mismatch');
    console.log(JSON.stringify({browser:browser.version(),pillow:data.pillow,rows},null,2));
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
