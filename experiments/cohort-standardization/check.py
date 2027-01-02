"""Synthetic cohorts only. No real records."""
import json, math
from statistics import mean,pstdev,pvariance
def z(xs):
    if pstdev(xs)==0:return None
    return [(x-mean(xs))/pstdev(xs) for x in xs]
def combined(groups):
    ns=list(map(len,groups)); ms=list(map(mean,groups)); vs=list(map(pvariance,groups))
    N=sum(ns); m=sum(n*x for n,x in zip(ns,ms))/N
    within=sum(n*v for n,v in zip(ns,vs))/N
    between=sum(n*(x-m)**2 for n,x in zip(ns,ms))/N
    total=within+between
    flat=[v for g in groups for v in g]
    assert math.isclose(mean(flat),m) and math.isclose(pvariance(flat),total)
    return {"n":ns,"means":ms,"equal_class_mean":mean(ms),"student_weighted_mean":m,"class_mean_z":z(ms),
            "student_z_of_class_mean":[(v-m)/math.sqrt(total) for v in ms],"within_variance":within,
            "between_variance":between,"total_variance":total}
g1=[[40,60],[70]*7+[90]*7]
g2=[[49,51],[79]*7+[81]*7]
# Affine change leaves class relative z, common improvement and scale invisible.
a=[40,50,60];b=[2*x-20 for x in a]
assert all(math.isclose(x,y) for x,y in zip(z(a),z(b)))
c=[45,80,80] # class 0 moved 40->45 but relative z worsens.
assert c[0]>a[0] and z(c)[0]<z(a)[0]
# Show same group means+sizes can have distinct student SD.
r1=combined(g1);r2=combined(g2)
assert r1['means']==r2['means'] and r1['n']==r2['n'] and r1['total_variance']!=r2['total_variance']
print(json.dumps({'two_same_summaries':[r1,r2],'class_temporal':[{'means':v,'z':z(v)} for v in [a,b,c]],'equal_means_z':z([50,50])},indent=2))
