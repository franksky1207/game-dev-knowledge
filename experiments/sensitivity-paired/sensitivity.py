#!/usr/bin/env python3
"""Exact finite probabilistic sensitivity, plus deterministic paired scenario comparison."""
import itertools, json, random, statistics
from collections import defaultdict
from fractions import Fraction as F

levels=(-2,-1,0,1,2)
def f(x,y,z):return 5*x+4*x*y+z
def var(xs):
    m=sum(xs,F(0))/len(xs)
    return sum((x-m)**2 for x in xs)/len(xs)
def by(rows,indices):
    d=defaultdict(list)
    for row in rows:d[tuple(row[i] for i in indices)].append(F(f(*row)))
    return d
def weighted_variance_of_means(groups,n):
    granmean=sum(sum(g,F(0)) for g in groups.values())/n
    return sum(F(len(g),n)*(sum(g,F(0))/len(g)-granmean)**2 for g in groups.values())
def stats(rows):
    target=[F(f(*r)) for r in rows];n=len(rows);variance=var(target)
    a=[];g=[]
    for i in range(3):
        first=weighted_variance_of_means(by(rows,[i]),n)/variance
        other=by(rows,[j for j in range(3) if j!=i])
        total=sum(F(len(v),n)*var(v) for v in other.values())/variance
        a.append(str(first));g.append(str(total))
    return {"sample_count":n,"variance":str(variance),"first_conditional_variance":a,"total_conditional_variance":g}
def pairstudy(mode):
    rng=random.Random(20270102)
    out=[]
    for _ in range(200):
        ds=[]
        for _ in range(32):
            # Same underlying random scenario positively or negatively couples outcomes.
            x=rng.randint(-20,20)
            y=x if mode=="paired-positive" else -x if mode=="paired-negative" else rng.randint(-20,20)
            ds.append((103+y)-(100+x))
        out.append(statistics.mean(ds))
    return {"repeat_means_variance":round(statistics.variance(out),8),"mean_difference":round(statistics.mean(out),8)}
ind=list(itertools.product(levels,repeat=3))
corr=[(x,x,z) for x,z in itertools.product(levels,repeat=2)]
result={
  "model":"5*x+4*x*y+z","levels":levels,
  "central_differences_at_zero":[(f(*(1 if j==i else 0 for j in range(3)))-f(*(-1 if j==i else 0 for j in range(3))))/2 for i in range(3)],
  "independent_exact":stats(ind),"perfectly_correlated_x_y":stats(corr),
  "paired_comparisons":{m:pairstudy(m) for m in ["independent","paired-positive","paired-negative"]}
}
print(json.dumps(result,indent=2))
