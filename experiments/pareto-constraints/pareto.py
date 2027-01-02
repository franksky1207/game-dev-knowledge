#!/usr/bin/env python3
import itertools,json,math
from fractions import Fraction as F
from dataclasses import dataclass
@dataclass(frozen=True)
class Plan:
    id: str
    cost: int
    benefit: int

def dominates(a,b):
    return a.cost<=b.cost and a.benefit>=b.benefit and (a.cost<b.cost or a.benefit>b.benefit)
def front(rows):
    return [p for p in rows if not any(dominates(q,p) for q in rows)]
def weighted(rows,lam):
    mx=max(p.benefit-lam*p.cost for p in rows)
    return [p for p in rows if p.benefit-lam*p.cost==mx]
def exact_support(p,rows):
    # λ≥0, p must beat each q. Each inequality defines lower / upper bound.
    lo=F(0);hi=None
    for q in rows:
        d=p.cost-q.cost; b=p.benefit-q.benefit
        if d==0:
            if b<0:return False
        elif d>0: hi=F(b,d) if hi is None else min(hi,F(b,d))
        else:lo=max(lo,F(b,d))
    return hi is None or lo<=hi
def epsilon(rows):
    out={}
    for budget in range(max(p.cost for p in rows)+1):
        eligible=[p for p in rows if p.cost<=budget]
        if not eligible:continue
        # Tie-break at smaller cost.
        p=min(eligible,key=lambda p:(-p.benefit,p.cost,p.id))
        out[p.id]=p
    return list(out.values())
simple=[Plan("A",0,0),Plan("B",3,2),Plan("C",4,4),Plan("D",5,2)]
# synthetic choices where multiple features combine under mutually exclusive policy:
# a budget of at most10, no both alternatives, a required foundation for a dependent feature
items=[("base",2,2),("layout",3,4),("assist",4,8),("visual",3,3),("audio",2,3),("verify",3,5),("fastAlternative",2,2)]
feasible=[]
for mask in itertools.product((0,1),repeat=len(items)):
    selected={x[0] for x,t in zip(items,mask) if t}
    cost=sum(x[1] for x,t in zip(items,mask) if t)
    benefit=sum(x[2] for x,t in zip(items,mask) if t)
    if cost>10 or ("assist" in selected and "base" not in selected) or {"layout","fastAlternative"}<=selected:continue
    feasible.append(Plan("+".join(sorted(selected)) or "-",cost,benefit))
def records(plans):
    pf=front(plans); ep=epsilon(plans)
    # Use objective pairs because several equivalent legal witnesses are possible.
    val=lambda rows:sorted(set((p.cost,p.benefit) for p in rows))
    assert val(pf)==val(ep)
    return {"feasible_witnesses":len(plans),"front_objectives":val(pf),"epsilon_objectives":val(ep),
            "unsupported_objectives":val([p for p in pf if not exact_support(p,plans)]),
            "front_witnesses":[p.__dict__ for p in ep]}
actions=[(3,0),(0,3),(2,2)]
def solve(target):
    for n in range(30):
        for a in range(n+1):
            for b in range(n-a+1):
                c=n-a-b
                if (3*a+2*c>=target[0] and 3*b+2*c>=target[1]):
                    return n,[a,b,c],[3*a+2*c,3*b+2*c]
    raise AssertionError("out of scope")
targets=[(7,7),(12,0),(5,8)]
cert=[]
for t in targets:
    n,w,out=solve(t)
    # For x,y≥0 coefficients, any action contributes at most 1 to the weighted total.
    lam=(F(1,4),F(1,4))
    assert all(sum(l*c for l,c in zip(lam,a))<=1 for a in actions)
    lower=math.ceil(sum(l*g for l,g in zip(lam,t)))
    cert.append({"target":t,"count":n,"witness":w,"output":out,"valid_lower_bound":lower,"optimality_proven_by_bound":lower==n})
print(json.dumps({"simple":records(simple),"discrete_plan":records(feasible),"bound_witnesses":cert},indent=2))
