from fractions import Fraction as F
from collections import Counter
from math import asin, sin, acos, pi, sqrt
import json

def exact_ray_roots(a,b,c,s):
    # A at origin, C=(b*c,b*s), B=(x,0) x>0, |B-C|=a.
    h2=b*b*s*s
    D=a*a-h2
    p=b*c
    if D<0:return 0
    if D==0:return int(p>0)
    # x+ = p+sqrt(D); x- = p-sqrt(D). Compare without approximating radical.
    return int(p>=0 or D>p*p)+int(p>0 and p*p>D)

def triangle_cases(a,b,c,s):
    # independent geometry classification: ray starts positive side iff acute
    h=b*s
    if c<=0:return int(a>b)
    if a<h:return 0
    if a==h:return 1
    if a<b:return 2
    return 1

def naive_asin(a,b,c,s):
    alpha=acos(float(c))
    x=float(b*s/a)
    if x>1:return 0
    beta=asin(x)
    return int(alpha+beta<pi)

def complete_asin(a,b,c,s):
    alpha=acos(float(c)); q=float(b*s/a)
    if q>1:return 0
    beta=asin(q)
    return sum(alpha+x<pi for x in {beta,pi-beta})

dirs=[("acute3-4-5",F(3,5),F(4,5)),("acute12-5-13",F(12,13),F(5,13)),("acute8-15-17",F(8,17),F(15,17)),("right",F(0),F(1)),("obtuse3-4-5",F(-3,5),F(4,5)),("obtuse12-5-13",F(-12,13),F(5,13))]
result={}
for name,c,s in dirs:
    counts=Counter()
    examples=[]
    for a in range(1,31):
        for b in range(1,31):
            t=exact_ray_roots(a,b,c,s)
            assert t==triangle_cases(a,b,c,s)
            counts[str(t)]+=1
            n=naive_asin(a,b,c,s); f=complete_asin(a,b,c,s)
            counts["naive_mismatch"]+=n!=t
            counts["two_branch_float_mismatch"]+=f!=t
            if n!=t and len(examples)<3:examples.append({"a":a,"b":b,"actual_count":t,"naive":n,"float_two":f})
    result[name]={"cases":900,"counts":dict(counts),"examples":examples}
print(json.dumps(result,indent=2,sort_keys=True))
