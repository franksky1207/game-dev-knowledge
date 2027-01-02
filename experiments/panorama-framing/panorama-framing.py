#!/usr/bin/env python3
"""Original partial equirectangular camera model. Synthetic directions, not a real panorama."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,__version__ as pilver
def radians(a):return np.deg2rad(a)
def degrees(a):return np.rad2deg(a)
def hfov(v,ratio):return float(degrees(2*np.arctan(ratio*np.tan(radians(v)/2))))
def vfov(h,ratio):return float(degrees(2*np.arctan(np.tan(radians(h)/2)/ratio)))
viewports=[(1280,900),(1440,900),(390,844),(320,720),(844,390),(1024,360)]
poses=[(0,15),(35,15),(0,35)]
# True source coverage (a partial sphere, not a whole 2:1 equirect assumed from file aspect).
bounds={'yaw':[-90,90],'pitch':[-30,60]}
landmarks=[(-45,0),(0,0),(45,0),(0,40),(-30,35),(30,35)]
policies=['fixed-H90','fixed-V60','cap-H100-V75']
def axes(yaw,pitch):
    y,p=radians(yaw),radians(pitch)
    forward=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    right=np.array([np.cos(y),0,-np.sin(y)])
    up=np.cross(forward,right)
    return right,up,forward
def angles(w,h,H,V,yaw,pitch):
    xx=(np.arange(w)+.5)/w*2-1; yy=1-(np.arange(h)+.5)/h*2
    r,u,f=axes(yaw,pitch)
    d=f+xx[None,:,None]*np.tan(radians(H)/2)*r+yy[:,None,None]*np.tan(radians(V)/2)*u
    long=degrees(np.arctan2(d[:,:,0],d[:,:,2]))
    lat=degrees(np.arctan2(d[:,:,1],np.sqrt(d[:,:,0]**2+d[:,:,2]**2)))
    valid=(long>=bounds['yaw'][0])&(long<=bounds['yaw'][1])&(lat>=bounds['pitch'][0])&(lat<=bounds['pitch'][1])
    return long,lat,valid
def projection(w,h,H,V,yaw,pitch,landmark):
    rr,uu,ff=axes(yaw,pitch); _,_,d=axes(*landmark)
    z=float(d@ff)
    if z<=0:return None
    x=(float(d@rr)/z/np.tan(radians(H)/2)+1)/2*w
    y=(1-float(d@uu)/z/np.tan(radians(V)/2))/2*h
    if not(0<=x<w and 0<=y<h):return None
    return [round(x,2),round(y,2)]
def fields(policy,a):
    if policy=='fixed-H90':H=90;V=vfov(H,a)
    elif policy=='fixed-V60':V=60;H=hfov(V,a)
    else:H=min(100,hfov(75,a));V=vfov(H,a)
    return H,V
def round5(x):return round(float(x),5)
results={'version':1,'boundsDegrees':bounds,'posesDegrees':poses,'landmarksDegrees':landmarks,
 'pillow':pilver,'numpy':np.__version__,'cases':[]}
for w,h in viewports:
    for yaw,pitch in poses:
        row={'viewport':[w,h],'pose':[yaw,pitch],'policies':{}}
        for p in policies:
            H,V=fields(p,w/h)
            long,lat,valid=angles(w,h,H,V,yaw,pitch)
            visible=[projection(w,h,H,V,yaw,pitch,k) for k in landmarks]
            row['policies'][p]={'hfov':round5(H),'vfov':round5(V),
                'missingPixelPercent':round5(np.mean(~valid)*100),
                'longitudeMinMax':[round5(long.min()),round5(long.max())],
                'latitudeMinMax':[round5(lat.min()),round5(lat.max())],
                'axisEdgeMagnificationRelativeToCenter':[round5(1/np.cos(radians(H)/2)**2),round5(1/np.cos(radians(V)/2)**2)],
                'visibleLandmarkPoints':visible,'visibleCount':sum(v is not None for v in visible)}
        results['cases'].append(row)
# Original procedural angular grid preview. Colour cells in yaw/pitch space and draw projected markers.
def render(w,h,H,V,yaw,pitch):
    long,lat,valid=angles(w,h,H,V,yaw,pitch)
    cells=(np.floor((long+90)/15)+np.floor((lat+30)/15))%2
    rgb=np.zeros((h,w,3),np.uint8)
    rgb[:]=[24,47,66]
    rgb[cells==1]=[43,83,98]
    line=(abs((long+7.5)%15-7.5)<.3)|(abs((lat+7.5)%15-7.5)<.3)
    rgb[line]=[154,185,181]
    rgb[~valid]=[136,30,93]
    pic=Image.fromarray(rgb)
    draw=ImageDraw.Draw(pic)
    for i,k in enumerate(landmarks):
        q=projection(w,h,H,V,yaw,pitch,k)
        if q:
            x,y=q
            draw.ellipse((x-5,y-5,x+5,y+5),fill='gold',outline='black',width=1)
            draw.text((x+6,y-7),str(i+1),fill='white',stroke_width=1,stroke_fill='black')
    return pic
canvas=Image.new('RGB',(900,760),(16,24,35));draw=ImageDraw.Draw(canvas)
for row,(w,h) in enumerate([(1280,900),(390,844),(1024,360)]):
    for col,p in enumerate(policies):
        H,V=fields(p,w/h)
        scale=min(280/w,197/h);pw=int(w*scale);ph=int(h*scale)
        pic=render(pw,ph,H,V,0,15)
        cx=300*col;cy=245*row+12
        canvas.paste(pic,(cx+(300-pw)//2,cy+36+(197-ph)//2))
        draw.text((cx+8,cy),f'{w}x{h} / {p}',fill=(230,231,235))
        draw.text((cx+8,cy+16),f'H{H:.1f} V{V:.1f}',fill=(230,231,235))
draw.text((12,745),'Synthetic angular grid / yaw 0 pitch 15. Gold: six fixed directional landmarks. Magenta: source outside bounds.',fill=(230,231,235))
if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(results,indent=2)+'\n')
else:print(json.dumps(results,indent=2))
if len(sys.argv)>2:canvas.save(sys.argv[2],optimize=True)
