"""Original 2D label assignment with measured text boxes; not generic optimizer."""
import random, json
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle, Circle
from matplotlib.transforms import IdentityTransform
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

names=["A₁","B₂","C₃","D₄","E₅","F₆"]
font=FontProperties(size=12)
fig=Figure(figsize=(3.2,2.2),dpi=100)
renderer=FigureCanvasAgg(fig).get_renderer()
sizes=[renderer.get_text_width_height_descent(n,font,False) for n in names]
# A little safety margin around actual text extents.
sizes=[(w+6,h+d+6) for w,h,d in sizes]
W,H=280,180
dirs=[(1,1),(-1,1),(1,-1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1)]
def overlap(a,b):return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]
def opts(p,width,height,points):
    x,y=p; ans=[]
    for rank,(dx,dy) in enumerate(dirs):
        left=x+(7 if dx==1 else -width-7 if dx==-1 else -width/2)
        bot=y+(7 if dy==1 else -height-7 if dy==-1 else -height/2)
        box=(left,bot,left+width,bot+height)
        if min(left,bot)<3 or box[2]>W-3 or box[3]>H-3:continue
        if any(overlap(box,(a-4,b-4,a+4,b+4)) for a,b in points):continue
        ans.append((rank,box))
    return ans
def greedy(options,order):
    found={}
    for i in order:
        for rank,b in options[i]:
            if not any(overlap(b,c[1]) for c in found.values()):
                found[i]=(rank,b); break
    return found
def solve(options):
    # Fail-fast most constrained, branch-and-bound minimal ranking cost. Complete search for this finite candidate set.
    order=sorted(range(len(options)),key=lambda i:len(options[i]))
    best=None; cost=100000; nodes=0
    def visit(pos,chosen,g):
        nonlocal best,cost,nodes
        nodes+=1
        if g>=cost:return
        if pos==len(order):best=dict(chosen);cost=g;return
        i=order[pos]
        for rank,b in options[i]:
            if not any(overlap(b,c[1]) for c in chosen.values()):
                chosen[i]=(rank,b)
                visit(pos+1,chosen,g+rank)
                del chosen[i]
    visit(0,{},0)
    return best,nodes
summary=Counter(); witnesses={}; case_results=[]
for seed in range(100):
    r=random.Random(seed)
    points=[]
    # Cluster deliberately, but retain distinct anchors.
    for _ in names:
        while True:
            p=(r.randrange(105,175),r.randrange(60,120))
            if all(abs(p[0]-q[0])+abs(p[1]-q[1])>=11 for q in points):break
        points.append(p)
    options=[opts(p,*size,points) for p,size in zip(points,sizes)]
    g=greedy(options,range(len(names)))
    m=greedy(options,sorted(range(len(names)),key=lambda i:len(options[i])))
    f,nodes=solve(options)
    summary['total_nodes']+=nodes;summary['max_nodes']=max(summary['max_nodes'],nodes)
    summary['greedy_all']+=len(g)==len(names)
    summary['constrained_greedy_all']+=len(m)==len(names)
    summary['exact_all']+=bool(f)
    case_results.append({'seed':seed,'cost':sum(v[0] for v in f.values()) if f else None,'nodes':nodes})
    if f:
        boxes=[v[1] for v in f.values()]
        assert len(f)==len(names) and not any(overlap(b,c) for i,b in enumerate(boxes) for c in boxes[i+1:])
    for key,cond in [('greedy_failure',f and len(g)<len(names)),('no_assignment',f is None),('constrained_greedy_failure',f and len(m)<len(names))]:
        if cond and key not in witnesses:witnesses[key]={'seed':seed,'points':points,'g':g,'m':m,'f':f,'candidates':list(map(len,options))}
# Show measured placements at identical viewport scale. Data points never move.
fig=plt.figure(figsize=(9.6,4.4),dpi=100)
axes=[[fig.add_axes([(20+320*col)/960,(20+220*(1-row))/440,W/960,H/440]) for col in range(3)] for row in range(2)]
checks=[]
for row,key in enumerate(['constrained_greedy_failure','no_assignment']):
    w=witnesses[key]
    for col,(k,label) in enumerate([('g','Greedy'),('m','Constrained first'),('f','Complete assignment')]):
        ax=axes[row][col]
        ax.set(xlim=(0,W),ylim=(0,H),aspect='equal',title=f'{label} | seed {w["seed"]}')
        ax.set_xticks([]);ax.set_yticks([])
        pts=w['points']
        # point markers only; line drawing behind optional. This experiment hard constraints don't include edges.
        for i,(x,y) in enumerate(pts): ax.add_patch(Circle((x,y),3,fc='#324d5d',ec='none'))
        placement=w[k]
        if placement is None:
            ax.text(W/2,H-14,'No assignment in candidate set',ha='center',color='#a02424',fontsize=10)
        elif placement:
            for i,(rank,b) in placement.items():
                ax.add_patch(Rectangle(b[:2],b[2]-b[0],b[3]-b[1],ec='#a0bdce',fc='#f4fafd',lw=.7))
                t=ax.text((b[0]+b[2])/2,(b[1]+b[3])/2,names[i],ha='center',va='center',fontproperties=font)
                checks.append((ax,t,b))
                ax.plot([pts[i][0],(b[0]+b[2])/2],[pts[i][1],(b[1]+b[3])/2],color='#a0bdce',zorder=0,lw=.5)
            ax.text(9,H-12,f'{len(placement)}/{len(names)} labels',fontsize=10)
fig.canvas.draw()
for ax,t,b in checks:
    got=t.get_window_extent(fig.canvas.get_renderer()); lo,hi=ax.transData.transform([b[:2],b[2:]])
    assert got.x0>=lo[0]-.01 and got.y0>=lo[1]-.01 and got.x1<=hi[0]+.01 and got.y1<=hi[1]+.01
summary['rendered_text_fit_checks']=len(checks)
fig.savefig('comparison.png')
print(json.dumps({'matplotlib':matplotlib.__version__,'seeds':100,'sizes':sizes,'summary':summary,'case_results':case_results,'witnesses':witnesses},indent=2))
