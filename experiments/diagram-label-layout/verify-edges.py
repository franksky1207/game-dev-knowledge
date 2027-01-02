"""Add diagram line obstacles while preserving fixed point geometry."""
import json, random, math
from pathlib import Path
from collections import Counter
base=json.loads(Path(__file__).with_name('results.json').read_text())
sizes=base['sizes']; W,H=280,180
dirs=((1,1),(-1,1),(1,-1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1))
def overlap(a,b):
 return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])
def segment_rect(p,q,b):
 """Closed segment vs closed rectangle slab clipping."""
 lo,hi=0.,1.
 for i in range(2):
  delta=q[i]-p[i]
  if delta==0:
   if not b[i]<=p[i]<=b[i+2]:return False
  else:
   a,c=(b[i]-p[i])/delta,(b[i+2]-p[i])/delta
   lo=max(lo,min(a,c));hi=min(hi,max(a,c))
   if lo>hi:return False
 return True
def segment_rect_independent(p,q,b):
 # Segment endpoints inside or intersection with any of 4 sides.
 if any(b[0]<=x<=b[2] and b[1]<=y<=b[3] for x,y in (p,q)):return True
 def hit(a,c):
  def sign(r,s,t):
   v=(s[0]-r[0])*(t[1]-r[1])-(s[1]-r[1])*(t[0]-r[0])
   return (v>0)-(v<0)
  if any(max(min(p[i],q[i]),min(a[i],c[i]))>min(max(p[i],q[i]),max(a[i],c[i])) for i in (0,1)):return False
  return sign(p,q,a)*sign(p,q,c)<=0 and sign(a,c,p)*sign(a,c,q)<=0
 corners=[(b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3])]
 return any(hit(a,c) for a,c in zip(corners,corners[1:]+corners[:1]))
count=Counter()
def opts(p,size,points,edges,rings):
 x,y=p;w,h=size;out=[]
 for radius in rings:
  for rank,(dx,dy) in enumerate(dirs):
   cx=x+dx*(radius+w/2);cy=y+dy*(radius+h/2)
   b=(cx-w/2,cy-h/2,cx+w/2,cy+h/2)
   if b[0]<3 or b[1]<3 or b[2]>W-3 or b[3]>H-3:continue
   if any(overlap(b,(a-4,z-4,a+4,z+4)) for a,z in points):continue
   inflated=(b[0]-1,b[1]-1,b[2]+1,b[3]+1)
   if edges:
    hits=[]
    for p1,p2 in edges:
     aa=segment_rect(p1,p2,inflated);bb=segment_rect_independent(p1,p2,inflated)
     assert aa==bb,(p1,p2,inflated,aa,bb)
     count["independent_segment_box_checks"]+=1
     hits.append(aa)
    if any(hits):continue
   out.append((int((radius-rings[0])*2)+rank,b))
 return out
def solve(options):
 order=sorted(range(len(options)),key=lambda i:len(options[i]));best=None;cost=10**9
 def visit(i,chosen,g):
  nonlocal best,cost
  if g>=cost:return
  if i==len(order):best=dict(chosen);cost=g;return
  k=order[i]
  for rank,b in options[k]:
   if any(overlap(c[1],b) for c in chosen.values()):continue
   chosen[k]=(rank,b);visit(i+1,chosen,g+rank);del chosen[k]
 visit(0,{},0);return best
witness=None
for seed in range(100):
 r=random.Random(seed);pts=[]
 while len(pts)<6:
  p=(r.randrange(105,175),r.randrange(60,120))
  if all(abs(p[0]-q[0])+abs(p[1]-q[1])>=11 for q in pts):pts.append(p)
 # Two authored triangles; only edge lines are obstacles, no fill.
 edges=[(pts[i],pts[j]) for i,j in [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3)]]
 point_only=solve([opts(p,s,pts,[],[7]) for p,s in zip(pts,sizes)])
 edge_aware=solve([opts(p,s,pts,edges,[7]) for p,s in zip(pts,sizes)])
 expanded=solve([opts(p,s,pts,edges,[7,20,34]) for p,s in zip(pts,sizes)])
 count["point_only_complete"]+=point_only is not None
 count["edge_aware_complete"]+=edge_aware is not None
 count["edge_aware_expanded_complete"]+=expanded is not None
 if point_only:
  hit=sum(segment_rect(a,z,(b[0]-1,b[1]-1,b[2]+1,b[3]+1)) for _,b in point_only.values() for a,z in edges)
  count["point_only_with_edge_hit"]+=bool(hit)
  count["point_only_edge_hits"]+=hit
  if hit and edge_aware is None and expanded and witness is None:witness={"seed":seed,"points":pts,"edges":edges,"point_only":point_only,"edge_aware":edge_aware,"expanded":expanded}
 if edge_aware:assert point_only
 if edge_aware:assert expanded
 for f in (edge_aware,expanded):
  if f:
   assert not any(segment_rect(a,z,(b[0]-1,b[1]-1,b[2]+1,b[3]+1)) for _,b in f.values() for a,z in edges)
# Actual drawing in same viewport pixel scale; labels do not move anchors.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle
fig=plt.figure(figsize=(9.6,2.2),dpi=100)
checks=[]
for idx,(key,title) in enumerate([("point_only","Point-only: edges obscured"),("edge_aware","Edges + near labels"),("expanded","Edges + extended label positions")]):
 ax=fig.add_axes([(20+320*idx)/960,20/220,W/960,H/220]);ax.set(xlim=(0,W),ylim=(0,H),aspect='equal',title=title)
 ax.set_xticks([]);ax.set_yticks([])
 for a,b in witness["edges"]:ax.plot([a[0],b[0]],[a[1],b[1]],color="#555",lw=1)
 for x,y in witness["points"]:ax.add_patch(Circle((x,y),3,fc="#324d5d",ec="none"))
 placement=witness[key]
 if placement is None:ax.text(W/2,H-12,"No near-candidate solution",fontsize=10,color="#a02424",ha="center")
 else:
  for i,(_,b) in placement.items():
   px,py=witness["points"][i]
   cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
   ax.plot([px,cx],[py,cy],color="#a0bdce",lw=.6,zorder=.5)
   violated=any(segment_rect(a,z,(b[0]-1,b[1]-1,b[2]+1,b[3]+1)) for a,z in witness["edges"])
   ax.add_patch(Rectangle(b[:2],b[2]-b[0],b[3]-b[1],ec="#bd3333" if violated else "#a0bdce",fc="#fff2f2" if violated else "#f4fafd",lw=.7,zorder=2))
   t=ax.text(cx,cy,["A₁","B₂","C₃","D₄","E₅","F₆"][i],fontsize=12,ha="center",va="center",zorder=3)
   checks.append((ax,t,b))
fig.canvas.draw()
for ax,t,b in checks:
 got=t.get_window_extent(fig.canvas.get_renderer());lo,hi=ax.transData.transform([b[:2],b[2:]])
 assert got.x0>=lo[0]-.01 and got.y0>=lo[1]-.01 and got.x1<=hi[0]+.01 and got.y1<=hi[1]+.01
fig.savefig("edge-comparison.png")
print(json.dumps({"cases":100,"counts":count,"witness":witness,"rendered_text_checks":len(checks)},indent=2))
