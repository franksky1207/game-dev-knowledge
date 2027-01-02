from fractions import Fraction as F
import sympy as S
from scipy.optimize import brentq
import scipy,numpy as np
import json
x=S.Symbol('x');a=S.Rational(1037,1000)
CASES={
 'even_tangent':(x-a)**2,
 'close_pair_1e-6':(x-a)**2-S.Rational(1,10**12),
 'close_pair_1e-9':(x-a)**2-S.Rational(1,10**18),
 'no_real_near_1e-9':(x-a)**2+S.Rational(1,10**18),
 'odd_tangent':(x-a)**3,
 'sixfold':(x-1)**6,
 'irrational':x*x-2,
 'mixed_multiplicity':(x-S.Rational(1,3))**2*(x-S.Rational(7,5))**3*(x*x+1)
}
def trim(p):
    p=list(p)
    while p and p[-1]==0:p.pop()
    return p
def derivative(p):return trim([i*v for i,v in enumerate(p)][1:])
def divmod_p(p,q):
    p=trim(p);q=trim(q);out=[F(0)]*max(0,len(p)-len(q)+1)
    while p and len(p)>=len(q):
        k=len(p)-len(q);c=p[-1]/q[-1];out[k]=c
        for j,v in enumerate(q):p[j+k]-=c*v
        p=trim(p)
    return trim(out),p
def squarefree(p):
    a,b=trim(p),derivative(p)
    while b:a,b=b,divmod_p(a,b)[1]
    if not a:return p
    g=[v/a[-1] for v in a];sf,r=divmod_p(p,g)
    assert r==[]
    return sf
def ev(p,z):
    y=F(0)
    for v in reversed(p):y=y*z+v
    return y
def variations(seq,z):
    vals=[ev(p,z) for p in seq]
    signs=[1 if v>0 else -1 for v in vals if v]
    return sum(s!=t for s,t in zip(signs,signs[1:]))
def count_open(p,lo,hi):
    sf=squarefree(p)
    assert ev(sf,lo)!=0 and ev(sf,hi)!=0
    seq=[sf,derivative(sf)]
    while seq[-1]:
        r=divmod_p(seq[-2],seq[-1])[1]
        if not r:break
        seq.append([-v for v in r])
    return variations(seq,lo)-variations(seq,hi)

def main():
    out={'sympy':S.__version__,'numpy':np.__version__,'scipy':scipy.__version__,'cases':{}}
    for name,expr in CASES.items():
        p=S.Poly(expr,x,domain=S.QQ)
        co=list(map(F,reversed(p.all_coeffs())))
        intervals=p.intervals(eps=S.Rational(1,10**12),inf=0,sup=2)
        independent=count_open(co,F(0),F(2))
        assert independent==len(intervals)==p.count_roots(0,2)
        for (lo,hi),m in intervals:
            if lo==hi:
                assert ev(co,F(lo))==0
                q=co;mm=0
                while q and ev(q,F(lo))==0:mm+=1;q=derivative(q)
                assert mm==m
            else:
                assert count_open(co,F(lo),F(hi))==1
        # Exact sampled sign, no floating arithmetic needed to expose missed brackets.
        grid=[F(i,10) for i in range(21)]
        zeros=[v for v in grid if ev(co,v)==0]
        brackets=[(lo,hi) for lo,hi in zip(grid,grid[1:]) if ev(co,lo)*ev(co,hi)<0]
        f=S.lambdify(x,expr,'math')
        bracket_roots=[]
        for lo,hi in brackets:
            root,record=brentq(f,float(lo),float(hi),full_output=True,disp=False)
            result={'root':root,'converged_default':record.converged,'iterations_default':record.iterations}
            if not record.converged:
                z,rr=brentq(f,float(lo),float(hi),full_output=True,disp=False,maxiter=400)
                result['longer_budget']={'root':z,'converged':rr.converged,'iterations':rr.iterations}
            bracket_roots.append(result)
        float_coeffs=np.array([float(v) for v in p.all_coeffs()])
        nr=np.roots(float_coeffs)
        binary_co=list(map(F,reversed(float_coeffs)))
        # Exact binary polynomial differs from the exact authored one.
        n_binary=count_open(binary_co,F(0),F(2))
        out['cases'][name]={'author_polynomial':str(expr),'isolating_intervals':[[str(lo),str(hi),m] for (lo,hi),m in intervals],
          'exact_sturm_distinct_count':independent,'total_including_multiplicity':sum(m for _,m in intervals),
          'sampled_grid_zero_nodes':[str(v) for v in zeros],'brentq_roots_from_sign_brackets':bracket_roots,
          'binary_coeff_polynomial_exact_distinct_count':n_binary,'exact_binary_coefficients_ascending':[str(v) for v in binary_co],
          'numpy_roots':[{'real':float(z.real),'imag':float(z.imag)} for z in nr]}
    assert len({tuple(out['cases'][n]['exact_binary_coefficients_ascending']) for n in ('even_tangent','close_pair_1e-9','no_real_near_1e-9')})==1
    # Explicit boundary check separate from open-interval theorem; API includes endpoints.
    p=S.Poly(x*(x-2)*(x-1)**2,x)
    out['boundary_roots']={'closed_count':int(p.count_roots(0,2)),
        'intervals':[[str(lo),str(hi),m] for (lo,hi),m in p.intervals(inf=0,sup=2)]}
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
