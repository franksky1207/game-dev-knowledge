"""Independent Cartesian-product verification of 100 finite label assignment cases."""
import itertools,json,random
from collections import Counter
from pathlib import Path
res=json.loads(Path(__file__).with_name("results.json").read_text())
sizes=res["sizes"]; W,H=280,180
directions=((1,1),(-1,1),(1,-1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1))
def positive_area_intersection(a,b):
    return min(a[2],b[2])-max(a[0],b[0])>0 and min(a[3],b[3])-max(a[1],b[1])>0
def options(p,size,points):
    cx,cy=p; w,h=size
    center_offsets=lambda d,l: d*(7+l/2)
    candidates=[]
    for rank,(dx,dy) in enumerate(directions):
        x=cx+center_offsets(dx,w); y=cy+center_offsets(dy,h)
        box=(x-w/2,y-h/2,x+w/2,y+h/2)
        if box[0]<3 or box[1]<3 or box[2]>W-3 or box[3]>H-3:continue
        if any(positive_area_intersection(box,(a-4,b-4,a+4,b+4)) for a,b in points):continue
        candidates.append((rank,box))
    return candidates
out=Counter()
for seed in range(100):
    r=random.Random(seed);points=[]
    while len(points)<len(sizes):
        p=(r.randrange(105,175),r.randrange(60,120))
        if all(abs(p[0]-q[0])+abs(p[1]-q[1])>=11 for q in points):points.append(p)
    opts=[options(p,s,points) for p,s in zip(points,sizes)]
    best=None; examined=0
    for combination in itertools.product(*opts):
        examined+=1
        if any(positive_area_intersection(a[1],b[1]) for a,b in itertools.combinations(combination,2)):continue
        cost=sum(x[0] for x in combination)
        if best is None or cost<best:best=cost
    out['total_combinations']+=examined
    out['max_combinations']=max(out['max_combinations'],examined)
    out['complete_cases']+=best is not None
    assert res['case_results'][seed]['cost']==best,(seed,best,res['case_results'][seed])
    out['all_case_cost_match']+=1
    for w in res['witnesses'].values():
        if w['seed']==seed:
            expected=None if w['f'] is None else sum(v[0] for v in w['f'].values())
            assert expected==best,(seed,expected,best)
            assert w['candidates']==list(map(len,opts)),(seed,w['candidates'],list(map(len,opts)))
            out['witness_min_cost_match']+=1
assert out['complete_cases']==res['summary']['exact_all']
print(json.dumps(dict(out),indent=2))
