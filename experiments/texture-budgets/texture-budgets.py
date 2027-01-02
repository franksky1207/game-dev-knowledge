#!/usr/bin/env python3
"""Original synthetic asset corpus, codecs and memory arithmetic. No third-party files."""
from io import BytesIO
import json, math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, __version__ as pilver, features

N=512; seed=1729
rng=np.random.default_rng(seed)
y,x=np.mgrid[:N,:N]
# vector-style interface, fine grid charts, painterly-like noise, translucent silhouettes.
ui=Image.new('RGBA',(N,N),(18,28,44,255)); d=ImageDraw.Draw(ui)
for i in range(6):
    yy=22+78*i
    d.rounded_rectangle((16,yy,496,yy+64),radius=13,fill=(47,57,80,255),outline=(189,160,75,255),width=2)
    d.rectangle((30,yy+10,78,yy+54),fill=(70,147,154,255))
    for j in range(3):
        d.rectangle((100,yy+14+j*13,180+i*22-j*8,yy+17+j*13),fill=(236,228,204,255))
    d.rectangle((370,yy+30,472,yy+36),fill=(17,20,40,255))
    d.rectangle((370,yy+30,370+(i+1)*16,yy+36),fill=(241,189,58,255))
lines=Image.new('RGBA',(N,N),(248,247,236,255)); d=ImageDraw.Draw(lines)
for i in range(0,N,16):
    d.line((i,0,i,N-1),fill=(84,140,174,255),width=1)
    d.line((0,i,N-1,i),fill=(84,140,174,255),width=1)
for k in range(7):
    pts=[(i,int(240+120*math.sin(i/(55+2*k)+k))) for i in range(16,N-16)]
    d.line(pts,fill=(215,44+k*20,66,255),width=1)
noise=rng.normal(0,10,(N,N))
arr=np.stack([126+45*np.sin(x/34)+37*np.sin(y/115)+noise,
              106+49*np.cos(y/45)+35*np.sin(x/140)+noise,
              152+42*np.sin((x+y)/66)+noise, np.full((N,N),255)],axis=-1)
background=Image.fromarray(np.rint(np.clip(arr,0,255)).astype(np.uint8),'RGBA')
a=np.clip((1-((x-256)/165)**2-((y-256)/215)**2)*22,0,1)
a*=np.clip((x+y-225)/65,0,1)
# bright foreground against transparent RGB of varying colors to exercise alpha compositing.
arr=np.stack([240-55*np.sin(y/24),90+70*np.cos(x/30),65+55*np.cos((x+y)/36),255*a],axis=-1)
sprite=Image.fromarray(np.rint(np.clip(arr,0,255)).astype(np.uint8),'RGBA')
subjects={'ui-flat':ui,'diagram-lines':lines,'background-texture':background,'alpha-sprite':sprite}
encoders=[('PNG','PNG',{'optimize':True}),
          ('WebP-lossless','WEBP',{'lossless':True,'method':6,'exact':True}),
          ('WebP-Q85','WEBP',{'quality':85,'method':6,'exact':True}),
          ('WebP-Q95','WEBP',{'quality':95,'method':6,'exact':True}),
          ('AVIF-Q85','AVIF',{'quality':85,'speed':6,'subsampling':'4:4:4'}),
          ('AVIF-Q95','AVIF',{'quality':95,'speed':6,'subsampling':'4:4:4'})]
bgs=[(18,28,44),(244,239,220)]
def composite(img,bg):
    return np.asarray(Image.alpha_composite(Image.new('RGBA',img.size,(*bg,255)),img).convert('RGB')).astype(np.float64)
def stats(orig,other):
    diff=np.abs(orig-other)
    mse=np.mean(diff**2)
    return {'psnrDb': None if mse==0 else round(10*math.log10(255**2/mse),5),
            'mae':round(float(diff.mean()),5),'maxChannelError':int(diff.max())}
def storage(w,h,block,blockbytes,mips):
    total=0
    while True:
        total+=math.ceil(w/block[0])*math.ceil(h/block[1])*blockbytes
        if not mips or (w==1 and h==1):return total
        w,h=max(1,w//2),max(1,h//2)
result={'version':1,'seed':seed,'dimensions':[N,N], 'pillow':pilver,'numpy':np.__version__,
        'codecVersions':{k:features.version(k) for k in ['webp','avif','zlib']},'encoders':{name:dict(format=fmt,**params) for name,fmt,params in encoders},
        'compositeBackgrounds':bgs,'subjects':{},'idealTexturePayloads':{}}
preview_cols=['original','WebP-Q85','WebP-Q95','AVIF-Q85']
preview=Image.new('RGB',(224*len(preview_cols),200*len(subjects)),(20,24,30))
pd=ImageDraw.Draw(preview)
for row,(name,orig) in enumerate(subjects.items()):
    orga=np.asarray(orig)[:,:,3].astype(np.int16)
    variants={'original':orig}
    codec_results={}
    for ename,fmt,params in encoders:
        buf=BytesIO(); orig.save(buf,format=fmt,**params)
        other=Image.open(BytesIO(buf.getvalue())).convert('RGBA')
        variants[ename]=other
        alpha_diff=np.abs(orga-np.asarray(other)[:,:,3].astype(np.int16))
        codec_results[ename]={'encodedBytes':len(buf.getvalue()),'rgba8PayloadBytes':N*N*4,
            'alphaMAE':round(float(alpha_diff.mean()),5),'alphaMaxError':int(alpha_diff.max()),
            'compositeDark':stats(composite(orig,bgs[0]),composite(other,bgs[0])),
            'compositeLight':stats(composite(orig,bgs[1]),composite(other,bgs[1]))}
    result['subjects'][name]=codec_results
    for col,variant in enumerate(preview_cols):
        # Same fixed 104x80 crop, scale by 2 (nearest-neighbour to see edges).
        cropbox={'ui-flat':(80,16,184,96),'diagram-lines':(120,120,224,200),'background-texture':(160,160,264,240),'alpha-sprite':(310,180,414,260)}[name]
        shown=Image.fromarray(composite(variants[variant],bgs[0]).astype(np.uint8)).crop(cropbox).resize((208,160),Image.Resampling.NEAREST)
        xx=224*col+8; yy=200*row+29
        preview.paste(shown,(xx,yy));pd.text((xx,yy-21),name+' / '+variant,fill=(240,240,240))
for w,h in [(512,512),(2048,2048),(1774,887),(65,65)]:
    result['idealTexturePayloads'][f'{w}x{h}']={name:{
        'level0':storage(w,h,block,blbytes,False),'fullMipChain':storage(w,h,block,blbytes,True)}
        for name,block,blbytes in [('RGBA8',(1,1),4),('BC1 4bpp',(4,4),8),('BC3/BC7/ASTC4x4 8bpp',(4,4),16),('ASTC6x6',(6,6),16)]}
    # theoretical payload only; not actual encoder/transcoder or GPU allocation.
if len(sys.argv)>1:
    pathlib.Path(sys.argv[1]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
else: print(json.dumps(result,ensure_ascii=False,indent=2))
if len(sys.argv)>2:
    preview.save(sys.argv[2],format='PNG',optimize=True)
