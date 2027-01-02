import numpy as np
import math,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
CASES={'curved':[(0,0),(0,8),(.1,0),(10,0)],
       'collinear_overshoot':[(0,0),(4,0),(-3,0),(1,0)],
       'closed_loop':[(0,0),(2,3),(-2,3),(0,0)],
       'straight_nonuniform':[(0,0),(0,0),(0,0),(10,0)],
       'point':[(1,2)]*4}
def point(P,t):
    t=np.asarray(t);v=np.stack([(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3],axis=-1)
    return v@P
def dist_segment(V,A,B,clamp=True):
    d=B-A;n=d@d
    if n==0:return np.linalg.norm(V-A,axis=-1)
    s=(V-A)@d/n
    if clamp:s=np.clip(s,0,1)
    near=A+s[...,None]*d
    return np.linalg.norm(V-near,axis=-1)
def split(P):
    a=(P[:-1]+P[1:])/2;b=(a[:-1]+a[1:])/2;c=(b[0]+b[1])/2
    return np.array([P[0],a[0],b[0],c]),np.array([c,b[1],a[2],P[3]])
def bound(P,which):
    if which=='infinite_line':return float(max(dist_segment(P,P[0],P[-1],False)))
    if which=='segment':return float(max(dist_segment(P,P[0],P[-1],True)))
    Q=P[0]+np.linspace(0,1,4)[:,None]*(P[-1]-P[0])
    return float(max(np.linalg.norm(P-Q,axis=1)))
def flatten(P,tol,which,a=0,b=1,depth=0):
    if bound(P,which)<=tol:return [(a,b)]
    assert depth<24
    L,R=split(P);m=(a+b)/2
    return flatten(L,tol,which,a,m,depth+1)+flatten(R,tol,which,m,b,depth+1)
def wang(P,tol):
    # max second derivative of cubic <= max norm of its two linear control vectors
    M=6*max(np.linalg.norm(P[0]-2*P[1]+P[2]),np.linalg.norm(P[1]-2*P[2]+P[3]))
    n=max(1,math.ceil(math.sqrt(M/(8*tol))))
    return list(zip(np.arange(n)/n,np.arange(1,n+1)/n))
def check(P,segs):
    geometric=timed=0.
    for a,b in segs:
        s=np.linspace(0,1,1001);V=point(P,a+(b-a)*s)
        A,B=point(P,np.array([a,b]));L=A+s[:,None]*(B-A)
        geometric=max(geometric,float(max(dist_segment(V,A,B,True))))
        timed=max(timed,float(max(np.linalg.norm(V-L,axis=1))))
    return {'segments':len(segs),'max_sampled_curve_to_assigned_segment_error':geometric,'max_sampled_same_t_error':timed}
def main():
    tol=.05;out={'numpy':np.__version__,'tolerance':tol,'cases':{}}
    for name,coords in CASES.items():
        P=np.array(coords,dtype=float)
        methods={k:flatten(P,tol,k) for k in ('infinite_line','segment','parametric')}
        methods['wang_uniform']=wang(P,tol)
        out['cases'][name]={k:check(P,v) for k,v in methods.items()}
        assert out['cases'][name]['segment']['max_sampled_curve_to_assigned_segment_error']<=tol+1e-12
        for k in ('parametric','wang_uniform'):
            assert out['cases'][name][k]['max_sampled_same_t_error']<=tol+1e-12
    P=np.array(CASES['curved'],dtype=float);screen=P*np.array([10,2])
    out['screen_transform']={'world_flattening_checked_in_screen':check(screen,flatten(P,tol,'parametric')),
      'screen_space_flattening':check(screen,flatten(screen,tol,'parametric'))}
    # Visual panel: same parameter/geometry distinction in collinear cases, one curved approximation.
    fig,axes=plt.subplots(1,3,figsize=(12,3.7),layout='constrained')
    for ax,name in zip(axes[:2],['collinear_overshoot','straight_nonuniform']):
        P=np.array(CASES[name],dtype=float);s=np.linspace(0,1,1001);y=point(P,s)[:,0]
        ax.plot(s,y,label='Curve x(t)',color='#205a62',linewidth=2)
        ax.plot([0,1],[P[0,0],P[-1,0]],'--',label='Single chord x(t)',color='#ab382a')
        ax.set(title=name.replace('_',' '),xlabel='parameter t',ylabel='x position');ax.grid(alpha=.2)
        ax.legend(fontsize=8)
    ax=axes[2];P=np.array(CASES['curved'],dtype=float);V=point(P,np.linspace(0,1,1001));segs=flatten(P,tol,'parametric')
    line=point(P,[segs[0][0]]+[b for a,b in segs])
    ax.plot(V[:,0],V[:,1],label='True sampled curve',color='#205a62',linewidth=2)
    ax.plot(line[:,0],line[:,1],'x--',label='Flattened chords',color='#ab382a',markersize=4)
    ax.set(title='adaptive parameter bound',xlabel='x',ylabel='y');ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.savefig(Path(__file__).with_name('comparison.png'),dpi=150);plt.close(fig)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
