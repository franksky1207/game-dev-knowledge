"""Independent analytic SDF, not msdfgen or Valve source. Requires numpy, Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import json
ROOT=Path(__file__).resolve().parent
def dist(shape,x,y):
    if shape=="circle": return .31 - np.hypot(x-.51,y-.48)
    if shape=="square":
        qx,qy=np.abs(x-.52)-.28,np.abs(y-.48)-.28
        return -np.hypot(np.maximum(qx,0),np.maximum(qy,0))-np.minimum(np.maximum(qx,qy),0)
    if shape=="thin":
        qx,qy=np.abs(x-.48)-.29,np.abs(y-.47)-.014
        return -np.hypot(np.maximum(qx,0),np.maximum(qy,0))-np.minimum(np.maximum(qx,qy),0)
    raise ValueError(shape)
def grid(n,ox=0,oy=0):
    return np.meshgrid((np.arange(n)+.5+ox)/n,(np.arange(n)+.5+oy)/n)
def coverage(shape,n,ss=32,offset=.23):
    return sum((dist(shape,*grid(n,(i+.5)/ss-.5+offset,(j+.5)/ss-.5+offset))>=0) for i in range(ss) for j in range(ss))/(ss*ss)
def interp(tex,x,y):
    n=tex.shape[0]
    u=np.clip(x*n-.5,0,n-1);v=np.clip(y*n-.5,0,n-1)
    lx=np.floor(u).astype(int);ly=np.floor(v).astype(int);hx=np.minimum(lx+1,n-1);hy=np.minimum(ly+1,n-1)
    a=u-lx;b=v-ly
    return tex[ly,lx]*(1-a)*(1-b)+tex[ly,hx]*a*(1-b)+tex[hy,lx]*(1-a)*b+tex[hy,hx]*a*b
def main():
    N=16
    distance_range=4/N
    # Values encoded as unsigned 8-bit; [0,1] interpreted as linear data.
    result={"texture_size":N,"range_in_source_texels":distance_range*N,"samples_reference_per_pixel":1024,"results":{}}
    sheet=Image.new("RGB",(620,3*180),"#20232a"); draw=ImageDraw.Draw(sheet)
    for row,shape in enumerate(["circle","square","thin"]):
        true=coverage(shape,N,offset=0)
        d=dist(shape,*grid(N))
        sdf=np.round(np.clip(.5+d/distance_range,0,1)*255)/255
        true=np.round(true*255)/255
        for n in [8,16,32,64,128]:
            ref=coverage(shape,n)
            x,y=grid(n,.23,.23)
            sampled=interp(true,x,y)
            recon=np.clip((interp(sdf,x,y)-.5)*distance_range*n+.5,0,1)
            explicit=np.clip(dist(shape,x,y)*n+.5,0,1)
            values={"raster_coverage":sampled,"sdf":recon,"analytic_sdf":explicit}
            result['results'][f"{shape}_{n}"]={k:{"mae":round(float(np.mean(np.abs(ref-v))),6),"area_error_pixels":round(float(np.sum(v-ref)),4),"max":round(float(np.max(np.abs(v-ref))),6)} for k,v in values.items()}
            if n==128:
                for col,(title,v) in enumerate([("supersampled",ref),*values.items()]):
                    im=Image.fromarray(np.uint8(np.clip(v,0,1)*255)).convert("RGB")
                    sheet.paste(im,(10+col*150,row*180+28))
                    draw.text((10+col*150,row*180+7),shape+" "+title,fill="white")
    sheet.save(ROOT/'preview.png')
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=="__main__":main()
