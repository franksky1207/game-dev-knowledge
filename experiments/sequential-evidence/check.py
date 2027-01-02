from fractions import Fraction as F
from math import comb
from functools import lru_cache
from collections import defaultdict
from itertools import product
from scipy.stats import binomtest,false_discovery_control
import scipy
import json
@lru_cache(None)
def tail(n,k):
    return F(sum(comb(n,i) for i in range(k,n+1)),2**n)
def exact_boundary(n,alpha):
    return next((k for k in range(n+1) if tail(n,k)<=alpha),n+1)

def crossing(H,rule):
    survivors={0:1}; rejected=0
    for t in range(1,H+1):
        new=defaultdict(int); rejected*=2
        for k,c in survivors.items():
            for a in (0,1):
                if rule(t,k+a):rejected+=c
                else:new[k+a]+=c
        survivors=new
        assert rejected+sum(survivors.values())==2**t
    return F(rejected,2**H)

def boundary_rule(looks,alpha):
    L={n:exact_boundary(n,alpha) for n in looks}
    return lambda n,k:n in L and k>=L[n]

def e_rule(n,k):
    # fixed alternative .7 vs .5; likelihood ratio 1.4^k * .6^(n-k).
    return F(7,5)**k*F(3,5)**(n-k) >=20

def main():
    H=100; looks=list(range(10,H+1,10)); alpha=F(1,20)
    rules={'one_final_look':boundary_rule([H],alpha),
           '10_looks_same_local_alpha':boundary_rule(looks,alpha),
           '91_looks_same_local_alpha':boundary_rule(list(range(10,H+1)),alpha),
           '10_looks_bonferroni':boundary_rule(looks,alpha/len(looks)),
           '91_looks_bonferroni':boundary_rule(list(range(10,H+1)),alpha/91),
           'all_times_likelihood_ratio':e_rule}
    out={'scipy':scipy.__version__,'fixed_null_p':0.5,'crossing_probability_at_H100':{}}
    for name,rule in rules.items():
        q=crossing(H,rule)
        out['crossing_probability_at_H100'][name]={'exact':str(q),'decimal':float(q)}
    for name,rule in rules.items():
        # Independent explicit enumeration all 2^12 trajectories verifies dynamic count.
        explicit=F(sum(any(rule(n,sum(path[:n])) for n in range(1,13)) for path in product((0,1),repeat=12)),2**12)
        assert explicit==crossing(12,rule)
    out['exhaustive_H12_count_validated']=len(rules)
    checked=0
    for n in range(10,101):
        for level in [alpha,alpha/10,alpha/91]:
            k=exact_boundary(n,level)
            for j in [k-1,k]:
                if 0<=j<=n:
                    assert abs(float(tail(n,j))-binomtest(j,n,.5,alternative='greater').pvalue)<1e-12
                    checked+=1
    out['actual_scipy_binomial_boundary_comparisons']=checked
    p=[.001,.012,.02,.06,.15]
    out['adjusted_pvals']={'raw':p,'BH':false_discovery_control(p,method='bh').tolist(),
         'BY':false_discovery_control(p,method='by').tolist(),'Bonferroni':[min(1,5*v) for v in p]}
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
