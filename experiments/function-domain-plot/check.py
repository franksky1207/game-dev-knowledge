"""Own four cases. Actual Matplotlib rendering with domain-aware segment breaks."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
import numpy as np

cases=[
    ("Pole: 1/(x-.17)",lambda x: 1/(x-.17), .17, None,None),
    ("Hole: (x²-.17²)/(x-.17)",lambda x:x+.17,.17,.34,None),
    ("Jump at .17",lambda x:np.where(x<.17,-1.,1.),.17,-1.,1.),
    ("Steep continuous line",lambda x:60*(x-.17),None,None,None)
]
xs=np.linspace(-1,1,11)
def count_cross(line,c):
    verts=line.get_path().vertices
    return sum(np.isfinite(p).all() and np.isfinite(q).all() and p[0]<c<q[0] for p,q in zip(verts,verts[1:]))
fig,axs=plt.subplots(4,3,figsize=(10,9))
data={}
for row,(name,f,cut,openval,closedval) in enumerate(cases):
    truthcut=.17 if cut is None else cut
    data[name]={}
    for col,mode in enumerate(["sample only","threshold dy>3","domain branches"]):
        ax=axs[row,col]
        xx=xs.copy(); yy=f(xx)
        if mode=="threshold dy>3":
            yy=np.insert(yy, np.flatnonzero(np.abs(np.diff(yy))>3)+1,np.nan)
            xx=np.insert(xx, np.flatnonzero(np.abs(np.diff(f(xs)))>3)+1,np.nan)
        if mode=="domain branches" and cut is not None:
            left=np.linspace(-1,cut-1e-6,70); right=np.linspace(cut+1e-6,1,70)
            xx=np.r_[left,np.nan,right]; yy=f(xx)
            # np.where returns finite at NaN, but x remains NaN and path is broken.
            if openval is not None: ax.scatter([cut],[openval],facecolors='white',edgecolors='#00648c',zorder=5)
            if closedval is not None: ax.scatter([cut],[closedval],color='#00648c',zorder=5)
        line=ax.plot(xx,yy,color='#00648c',linewidth=1.4)[0]
        ax.set(xlim=(-1,1),ylim=(-4,4)); ax.axhline(0,color='grey',lw=.5);ax.axvline(0,color='grey',lw=.5)
        if row==0: ax.set_title(mode)
        if col==0: ax.set_ylabel(name)
        verts=line.get_path().vertices
        data[name][mode]={"cross_cut_segment_count":int(count_cross(line,truthcut)),"finite_segments":sum(int(np.isfinite(p).all() and np.isfinite(q).all()) for p,q in zip(verts,verts[1:]))}
fig.tight_layout()
fig.savefig('comparison.png',dpi=105)
plt.close(fig)
print(json.dumps({"matplotlib":matplotlib.__version__,"samples":11,"data":data},indent=2))
