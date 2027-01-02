"""Synthetic authored geometry predicates. Python stdlib only; no external code."""
from fractions import Fraction as F
from collections import Counter
import json, math, random

def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def sign(x): return (x>0)-(x<0)
def epssign(x): return 0 if abs(x)<=1e-9 else sign(x)
def df(p): return tuple(map(float,p))
def decimal_exact(p): return tuple(map(F,p))
def circ_kind(d2,r,s):
    # distance squared avoids sqrt in predicate. Positive radii assumed.
    if d2==0: return "coincident" if r==s else "nested"
    lo,hi=(r-s)**2,(r+s)**2
    if d2<lo:return "nested"
    if d2>hi:return "separate"
    if d2==lo or d2==hi:return "tangent"
    return "two"

n=512
rng=random.Random(17)
by={}
for exponent in [0,4,8,12,16]:
    counts=Counter()
    examples=[]
    offset=F(10**exponent)
    for i in range(n):
        a=(offset+F(rng.randint(-100,100)),offset+F(rng.randint(-100,100)))
        u,v=(rng.randint(1,100),rng.randint(1,100))
        k=F(rng.randint(2,20),10)
        dy=F(rng.choice([-1,0,1]),10**rng.randint(3,15))
        b=(a[0]+u,a[1]+v);c=(a[0]+k*u,a[1]+k*v+dy)
        truth=sign(orient(a,b,c))
        actual=sign(orient(*map(df,(a,b,c))))
        epsilon=epssign(orient(*map(df,(a,b,c))))
        counts["exact_zero"]+=truth==0
        counts["float_wrong"]+=actual!=truth
        counts["eps_wrong"]+=epsilon!=truth
        counts["float_false_zero"]+=actual==0 and truth!=0
        counts["float_false_nonzero"]+=actual!=0 and truth==0
        if actual!=truth and len(examples)<1:
            examples.append({"points":[list(map(str,p)) for p in (a,b,c)],"exact":truth,"float":actual})
    by[str(exponent)]={"n":n,**counts,"example":examples}
circles=[]
for gap in ["-0.0000000000000001","0","0.0000000000000001","-0.000001","0.000001"]:
    d=F(2)+F(gap); ex=circ_kind(d*d,F(1),F(1)); fl=circ_kind(float(d)**2,1.,1.)
    circles.append({"gap":gap,"exact":ex,"float":fl})
# Exact orientation on rounded construction inputs can still misjudge intended relation.
a,b,c=(F(0),F(0)),(F(3),F(1)),(F(1),F(1,3))
construction={"true":sign(orient(a,b,c)),"on_float_reencoded":sign(orient(*[tuple(F(x) for x in df(p)) for p in (a,b,c)]))}
# Scale dependence of absolute tolerance: exact point geometry has same orientation sign.
p=((F(0),F(0)),(F(1),F(0)),(F(1), F(1,10**5)))
scales=[{"scale":s,"exact":sign(orient(*[tuple(x*F(s) for x in q) for q in p])),"epsilon_1e-9":epssign(orient(*[tuple(float(x*F(s)) for x in q) for q in p]))} for s in ("1","0.001","1000")]
assert construction=={"true":0,"on_float_reencoded":-1}
assert circles[0]["exact"]=="two" and circles[0]["float"]=="tangent"
assert circles[2]["exact"]=="separate" and circles[2]["float"]=="tangent"
print(json.dumps({"seed":17,"orient_groups":by,"circle_intersections":circles,"construction_rounding":construction,"absolute_epsilon_scale":scales},indent=2,sort_keys=True))
