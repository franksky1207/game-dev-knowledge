import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
import scipy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import json
CASES={
  'curved':[(0,0),(0,8),(.1,0),(10,0)],
  'straight_nonuniform':[(0,0),(0,0),(0,0),(10,0)],
  'collinear_reversal':[(0,0),(2,0),(-2,0),(0,0)],
  'closed_near_reversal':[(0,0),(3,2),(-3,-1.999999),(0,0)],
  'zero_length':[(1,2)]*4}
def point(P,t):
    t=np.asarray(t);v=np.stack([(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3],axis=-1)
    return v@P
def speed(P,t):
    d=np.diff(P,axis=0)
    return float(np.linalg.norm(3*((1-t)**2*d[0]+2*(1-t)*t*d[1]+t*t*d[2])))
def integral(P,a,b):
    if a==b:return 0.
    # For reversal/near cusp, adaptive quadrature receives known collinear stationary estimates.
    return quad(lambda t:speed(P,t),a,b,epsabs=1e-10,epsrel=1e-10,limit=200,
                points=[z for z in [(3-np.sqrt(3))/6,(3+np.sqrt(3))/6] if a<z<b])[0]
def subdivide(P):
    a=(P[:-1]+P[1:])/2;b=(a[:-1]+a[1:])/2;c=(b[0]+b[1])/2
    return np.array([P[0],a[0],b[0],c]),np.array([c,b[1],a[2],P[3]])
def bounds(P,tol=1e-5,depth=0):
    lo=float(np.linalg.norm(P[-1]-P[0]));hi=float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum())
    if hi-lo<=tol:return lo,hi,1
    assert depth<30
    L,R=subdivide(P);a,b,m=bounds(L,tol/2,depth+1);c,d,n=bounds(R,tol/2,depth+1)
    return a+c,b+d,m+n
def lookup(P,N,u):
    if np.all(P==P[0]):return np.zeros_like(u),0.
    ts=np.linspace(0,1,N+1);pts=point(P,ts)
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    if lengths[-1]==0:return np.zeros_like(u),0.
    # Strictly increasing cumulative lengths required for inversion. Preserve endpoints separately.
    keep=np.r_[True,np.diff(lengths)>0]
    v=np.interp(u*lengths[-1],lengths[keep],ts[keep])
    v[0]=0.;v[-1]=1.
    return v,float(lengths[-1])
def summary(P,ts,L):
    values=[integral(P,a,b) for a,b in zip(ts,ts[1:])]
    target=L/(len(ts)-1)
    return {'min_interval_arc':min(values),'max_interval_arc':max(values),
            'max_abs_relative_interval_error':max(abs(x/target-1) for x in values),
            'max_arc_position_error':max(abs(integral(P,0,t)-i*target) for i,t in enumerate(ts))}
def main():
    u=np.linspace(0,1,21);out={'scipy':scipy.__version__,'numpy':np.__version__,'cases':{}}
    fig,axes=plt.subplots(2,2,figsize=(10,7.2),layout='constrained')
    for ax,(name,ps) in zip(axes.ravel(),list(CASES.items())[:4]):
        P=np.array(ps,dtype=float); L=integral(P,0,1);lo,hi,leaves=bounds(P)
        assert lo-1e-9<=L<=hi+1e-9
        ts=np.array([0.]+[brentq(lambda t:integral(P,0,t)-v*L,0,1,xtol=1e-13) for v in u[1:-1]]+[1.])
        res={'control':ps,'reference_quadrature_length':L,'subdivision_lower':lo,'subdivision_upper':hi,'subdivision_leaves':leaves,
             'uniform_parameter':summary(P,u,L),'reference_inverse':summary(P,ts,L),'lookup':{}}
        for N in [16,64,200]:
            v,approx=lookup(P,N,u);res['lookup'][str(N)]={'chord_length':approx,'total_length_error':approx-L,**summary(P,v,L)}
        if name in ('straight_nonuniform','collinear_reversal'):
            exact=10. if name=='straight_nonuniform' else 4/np.sqrt(3)
            assert abs(L-exact)<1e-10
            res['analytic_length_check']=float(exact)
        out['cases'][name]=res
        grid=point(P,np.linspace(0,1,1001));aa=point(P,u);bb=point(P,ts)
        ax.plot(grid[:,0],grid[:,1],color='#aaa',label='Same path')
        if np.all(P[:,1]==P[0,1]):
            # Same collinear path; distinguish marker strips with fixed visual offsets, not movement.
            ax.scatter(aa[:,0],aa[:,1]-.06,marker='x',color='#b34439',label='Uniform t (display offset)')
            ax.scatter(bb[:,0],bb[:,1]+.06,facecolors='none',edgecolors='#16655e',label='Uniform arc (display offset)')
        else:
            ax.scatter(aa[:,0],aa[:,1],marker='x',color='#b34439',label='Uniform t')
            ax.scatter(bb[:,0],bb[:,1],facecolors='none',edgecolors='#16655e',label='Uniform arc')
        ax.set_title(name.replace('_',' '),loc='left');ax.grid(alpha=.2)
        if np.all(P[:,1]==P[0,1]): ax.set_ylabel('Marker offset (display only)')
        if not np.all(P[:,1]==P[0,1]):ax.set_aspect('equal')
    P=np.array(CASES['zero_length'],dtype=float);L=integral(P,0,1);v,approx=lookup(P,16,u)
    assert L==approx==0 and np.all(point(P,v)==P[0])
    out['cases']['zero_length']={'control':CASES['zero_length'],'length':L,'same_fixed_position':True,'relative_arc_error_undefined':True}
    handles,labels=axes.ravel()[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside upper center',ncols=3,fontsize=9)
    fig.savefig(Path(__file__).with_name('comparison.png'),dpi=150);plt.close(fig)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
