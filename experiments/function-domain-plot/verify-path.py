"""Verify the cleaned Matplotlib path opcodes, not only raw sampled vertices."""
import matplotlib
matplotlib.use('Agg')
from matplotlib.lines import Line2D
from matplotlib.path import Path
import numpy as np
import json
x=np.array([-1.,0.,1.])
cases={
    "nan":Line2D(x,[-1.,np.nan,1.]),
    "masked":Line2D(x,np.ma.array([-1.,0.,1.],mask=[False,True,False])),
    "delete":Line2D([-1.,1.],[-1.,1.]),
    "explicit_between_samples":Line2D([-1.,-.01,np.nan,.01,1.],[-1.,-.01,np.nan,.01,1.])
}
out={}
for name,line in cases.items():
    segments=[(int(code), list(map(float,verts))) for verts,code in line.get_path().iter_segments(remove_nans=True,simplify=False)]
    moves=sum(code==Path.MOVETO for code,_ in segments)
    joins=sum(code==Path.LINETO for code,_ in segments)
    assert (moves,joins)==({'nan':(2,0),'masked':(2,0),'delete':(1,1),'explicit_between_samples':(2,2)}[name])
    out[name]={"MOVETO":int(moves),"LINETO":int(joins),"path":segments}
print(json.dumps({"matplotlib":matplotlib.__version__,"cases":out},indent=2))
