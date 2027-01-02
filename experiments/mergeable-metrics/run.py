import json, math, statistics, sys
from fractions import Fraction
from pathlib import Path
import numpy as np

def agg(xs):
    n=0; mean=0.0; m2=0.0
    for x in xs:
        n+=1; delta=x-mean; mean+=delta/n; m2+=delta*(x-mean)
    return n,mean,m2
def merge(a,b):
    na,ma,sa=a; nb,mb,sb=b
    if not na:return b
    if not nb:return a
    delta=mb-ma; n=na+nb
    return n,ma+delta*nb/n,sa+sb+delta*delta*na*nb/n
def tree(parts):
    while len(parts)>1:
        parts=[merge(parts[i],parts[i+1]) if i+1<len(parts) else parts[i] for i in range(0,len(parts),2)]
    return parts[0]
def exact(x):
    mu=Fraction(sum(x),len(x)); return sum((Fraction(i)-mu)**2 for i in x)/len(x)

# All source values exactly representable binary64, very small spread relative to origin.
x=[10**12 + ((i*17)%23-11) for i in range(4096)]
mean=math.fsum(x)/len(x)
reference=float(exact(x))
naive=math.fsum(v*v for v in x)/len(x)-mean**2
two_pass=math.fsum((v-mean)**2 for v in x)/len(x)
assert abs(naive-reference)>1
summary=[]
for width in (1,17,256,4096):
    blocks=[agg(x[i:i+width]) for i in range(0,len(x),width)]
    for label,ps in (("forward",blocks),("reverse",blocks[::-1])):
        n,m,s=tree(ps)
        assert n==len(x)
        val=s/n
        summary.append({"width":width,"merge_order":label,"variance":val,"absolute_error":abs(val-reference)})
assert max(r["absolute_error"] for r in summary) < .01
vals=[10**16,1,-10**16]
float_order=[float(np.sum(np.array(v,dtype=np.float64))) for v in (vals,[vals[0],vals[2],vals[1]])]
assert float_order==[0.,1.]
int_overflow=int(np.sum(np.array([2**62,2**62],dtype=np.int64)))
assert int_overflow==-(2**63)
# Median of medians cannot recover global median; even equal-size partial sets and medians.
cases_a=[[0,5,6],[3,10,11],[4,20,21]]
cases_b=[[4,5,100],[6,10,101],[9,20,102]]
assert [statistics.median(v) for v in cases_a]==[statistics.median(v) for v in cases_b]
med_a=statistics.median(sum(cases_a,[])); med_b=statistics.median(sum(cases_b,[]))
assert med_a != med_b
result={"numpy":np.__version__,"samples":len(x),"exact_variance_fraction":str(exact(x)),
        "exact_variance_float":reference,"naive":naive,"two_pass":two_pass,
        "stdlib_pvariance":statistics.pvariance(x),"numpy_var":float(np.var(np.asarray(x,dtype=np.float64))),
        "merge_summaries":summary,"same_sum_different_order":float_order,
        "math_fsum":math.fsum(vals),"np_int64_result":int_overflow,"python_int_result":sum([2**62,2**62]),
        "same_partition_medians": [statistics.median(v) for v in cases_a],
        "different_combined_medians":[med_a,med_b]}
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,indent=2))
