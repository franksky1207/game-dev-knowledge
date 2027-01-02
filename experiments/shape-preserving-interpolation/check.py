import numpy as np
import scipy
from scipy.interpolate import CubicSpline,PchipInterpolator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
from pathlib import Path
CASES=[
 ('Steep middle / bounded',np.array([0,1,2,3,4]),np.array([0,.01,.90,.91,1.])),
 ('Uneven knot spacing',np.array([0,.2,1,1.1,4]),np.array([.05,.1,.91,.92,1.])),
 ('Flat segments',np.array([0,1,2,3,4]),np.array([0,0,.4,.4,1.])),
]
def extrema(poly):
    # Direct local coefficients + independent numerical root calculation.
    # Uses float coefficients returned by library, not exact original model.
    ranges=[]; derivative_mins=[]
    for i,h in enumerate(np.diff(poly.x)):
        c=poly.c[:,i]; d=np.polyder(c)
        roots=[float(z.real) for z in np.roots(d) if abs(z.imag)<1e-10 and 0<z.real<h]
        vals=np.polyval(c,[0,h]+roots)
        dd=np.polyder(d)
        rootsd=[float(z.real) for z in np.roots(dd) if abs(z.imag)<1e-10 and 0<z.real<h]
        derivatives=np.polyval(d,[0,h]+rootsd)
        ranges.append((float(vals.min()),float(vals.max())))
        derivative_mins.append(float(derivatives.min()))
    return ranges,derivative_mins
def calc(poly,x,y):
    r,dm=extrema(poly)
    grid=np.linspace(x[0],x[-1],10001); values=poly(grid)
    return {'global_min':min(a for a,b in r),'global_max':max(b for a,b in r),
      'intervals_beyond_endpoint_range':int(sum(a<min(y[i],y[i+1])-1e-10 or b>max(y[i],y[i+1])+1e-10 for i,(a,b) in enumerate(r))),
      'most_negative_derivative':min(dm),
      'dense_min':float(values.min()),'dense_max':float(values.max()),
      'dense_negative_increments':int(np.sum(np.diff(values)<-1e-10)),
      'max_sample_reconstruction_error':float(np.max(abs(poly(x)-y))),
      'largest_second_derivative_jump':float(max(abs(6*poly.c[0,i-1]*(x[i]-x[i-1])+2*poly.c[1,i-1]-2*poly.c[1,i]) for i in range(1,len(x)-1)))}
def main():
    out={'scipy':scipy.__version__,'numpy':np.__version__,'matplotlib':matplotlib.__version__,'cases':[]}
    fig,axes=plt.subplots(3,1,figsize=(8.2,8.9),layout='constrained')
    for ax,(name,x,y) in zip(axes,CASES):
        cs=CubicSpline(x,y);pc=PchipInterpolator(x,y)
        r={'name':name,'x':x.tolist(),'y':y.tolist(),'cubic':calc(cs,x,y),'pchip':calc(pc,x,y),
            'pchip_outside_plus2':float(pc(x[-1]+2)),
            'pchip_no_extrapolation_nan':bool(np.isnan(PchipInterpolator(x,y,extrapolate=False)(x[-1]+2)))}
        assert r['pchip']['intervals_beyond_endpoint_range']==0 and r['pchip']['most_negative_derivative']>=-1e-10
        out['cases'].append(r)
        grid=np.linspace(x[0],x[-1],10001)
        ax.axhspan(0,1,color='#eef8f2',label='permitted range [0,1]')
        ax.plot(grid,cs(grid),color='#a9362e',linestyle='--',label='CubicSpline (default)')
        ax.plot(grid,pc(grid),color='#1f6f68',linewidth=2,label='PCHIP')
        ax.plot(x,y,linestyle=':',color='#3b4e69',label='Piecewise linear')
        ax.scatter(x,y,color='#182339',zorder=5,label='Observed samples')
        ax.set_title(name,loc='left',fontsize=12);ax.set_xlabel('x');ax.set_ylabel('value')
        ax.grid(alpha=.2);ax.legend(loc='best',fontsize=8,ncols=2)
    fig.savefig(Path(__file__).with_name('comparison.png'),dpi=150)
    plt.close(fig)
    try:PchipInterpolator([0,1,1],[0,.1,.2]);out['duplicate_x_rejected']=False
    except ValueError:out['duplicate_x_rejected']=True
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
