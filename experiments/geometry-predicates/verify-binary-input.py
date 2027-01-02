"""Separate decimal quantization errors from float-arithmetic determinant errors."""
from fractions import Fraction as F
from collections import Counter
from math import lcm
import random,json

def integer_orientation(points):
    # Independently compare integer determinant of homogeneous scaled points.
    d=lcm(*(v.denominator for p in points for v in p))
    (ax,ay),(bx,by),(cx,cy)=[tuple(int(x*d) for x in p) for p in points]
    det=ax*by+bx*cy+cx*ay-ay*bx-by*cx-cy*ax
    return (det>0)-(det<0)
def sign(x):return (x>0)-(x<0)
rng=random.Random(17)
result={}
for exponent in [0,4,8,12,16]:
    rows=Counter()
    for i in range(512):
        base=F(10**exponent)
        a=(base+F(rng.randint(-100,100)),base+F(rng.randint(-100,100)))
        u,v=(rng.randint(1,100),rng.randint(1,100))
        k=F(rng.randint(2,20),10); dy=F(rng.choice([-1,0,1]),10**rng.randint(3,15))
        b=(a[0]+u,a[1]+v); c=(a[0]+k*u,a[1]+k*v+dy)
        # Author case generated with positive AB x component, so sign(dy) is independent oracle.
        truth=sign(dy);assert integer_orientation((a,b,c))==truth
        floats=[tuple(map(float,p)) for p in (a,b,c)]
        rounded_exact=integer_orientation([tuple(F(q) for q in p) for p in floats])
        (ax,ay),(bx,by),(cx,cy)=floats
        actual=sign((bx-ax)*(cy-ay)-(by-ay)*(cx-ax))
        rows["original_input_changed_sign"]+=rounded_exact!=truth
        rows["binary_determinant_wrong"]+=actual!=rounded_exact
        rows["both_errors"]+=actual!=rounded_exact and rounded_exact!=truth
        rows["arithmetic_error_restores_original_sign_accidentally"]+=actual!=rounded_exact and actual==truth
        rows["naive_vs_original"]+=actual!=truth
    result[str(exponent)]={"n":512,**rows}
print(json.dumps({"seed":17,"groups":result},indent=2))
