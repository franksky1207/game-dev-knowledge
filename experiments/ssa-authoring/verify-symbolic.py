"""Independent symbolic positive-root representation on a bounded stratified subset."""
from fractions import Fraction as F
from collections import Counter
import sympy as S
import random,json
x=S.symbols('x',real=True)
dirs=[(F(3,5),F(4,5)),(F(12,13),F(5,13)),(F(8,17),F(15,17)),(F(0),F(1)),(F(-3,5),F(4,5)),(F(-12,13),F(5,13))]
r=random.Random(31)
result=Counter(); boundaries=0
for c,s in dirs:
    chosen={(r.randint(1,30),r.randint(1,30)) for _ in range(20)}
    chosen.update((a,b) for a in range(1,31) for b in range(1,31) if a==b or a==b*s)
    for a,b in sorted(chosen):
        h=b*s
        expected=(int(a>b) if c<=0 else (0 if a<h else 1 if a==h or a>=b else 2))
        # SymPy solveset over positive real ray, independently checks the exact polynomial roots.
        eq=(x-b*S.Rational(c))**2+b*b*S.Rational(s)**2-a*a
        roots=S.solveset(eq,x,domain=S.Interval.open(0,S.oo))
        assert isinstance(roots,S.FiniteSet) or roots is S.S.EmptySet,(c,s,a,b,roots)
        assert len(roots)==expected,(c,s,a,b,roots,expected)
        assert all(S.simplify(eq.subs(x,v))==0 for v in roots)
        result[str(expected)]+=1
        boundaries+=a==b or a==b*s
print(json.dumps({"sympy":S.__version__,"cases":sum(result.values()),"boundary_cases":boundaries,"root_count":dict(result),"mismatch":0},indent=2))
