#!/usr/bin/env python3
"""Pure standard-library synthetic experiment; not an FSRS implementation or learning simulation."""
from itertools import product
import argparse, json, math
from pathlib import Path

def single(t, s, p):
    return (1 + (0.9**(-1/p)-1)*t/s)**(-p)

def inverse_single(s, p, r):
    return s * math.expm1(-math.log(r)/p)/math.expm1(-math.log(0.9)/p)

def mixture(t, components):
    # components = normalized weight, positive scale coefficient, decay magnitude
    return sum(w*(1+c*t)**(-p) for w,c,p in components)

def derivative(t, components):
    return -sum(w*p*c*(1+c*t)**(-p-1) for w,c,p in components)

def solve_bisect(target, components, budget=100):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        if mixture(hi,components) <= target:
            break
        hi *= 2
    else:
        raise ValueError("target not bracketed")
    # Unlike fixed absolute time tolerance, terminate on the probability residual.
    for i in range(1,budget+1):
        mid=(lo+hi)/2
        y=mixture(mid,components)
        if abs(y-target)<=1e-10:
            return mid,i
        if y > target: lo=mid
        else: hi=mid
    raise ValueError("bisection iteration budget exceeded")

def raw_newton(target, components, initial):
    t=initial
    for _ in range(20):
        if not math.isfinite(t) or t<0:
            return None
        y=mixture(t,components)
        if abs(y-target)<=1e-10:
            return t
        d=derivative(t,components)
        if abs(d)<1e-30:
            return None
        t -= (y-target)/d
    return None

def hybrid(target, components, initial):
    z=math.log(initial)
    for i in range(8):
        t=math.exp(max(-100,min(100,z)))
        y=mixture(t,components)
        if abs(y-target)<=1e-10:
            return t,False
        d=derivative(t,components)*t
        if abs(d)<1e-30:
            break
        z-=max(-4,min(4,(y-target)/d))
    return solve_bisect(target,components)[0],True

def run():
    s_values=[0.1,0.5,1,10,100]
    targets=[0.8,0.85,0.9,0.95,0.99]
    # single-trace direct inverse, using illustrative p (not supplied as a product default)
    table=[]
    for s,r in product(s_values,targets):
        t=inverse_single(s,0.2,r)
        rounded=max(1,math.floor(t+0.5))
        assert abs(single(t,s,0.2)-r)<1e-12
        table.append({"s_days":s,"target":r,"ideal_days":round(t,9),"min1_rounded_days":rounded,
                      "retention_at_rounded":round(single(rounded,s,0.2),9),
                      "target_error":round(single(rounded,s,0.2)-r,9)})

    # Synthetic two-timescale mixture; parameter ranges chosen for stress testing.
    cases=0; raw_fail=0; fallback=0; max_error=0; max_bisect_iterations=0; sample_fail=[]
    for c1,c2,p1,p2,w,target in product([0.01,1,100,10000],[0.0001,0.01,1,100],[0.1,0.5],[0.15,0.8],[0.05,0.5,0.95],[0.05,0.5,0.85,0.9,0.99,0.999]):
        comp=((w,c1,p1),(1-w,c2,p2))
        start=max(1/c1,1/c2)
        ref,iters=solve_bisect(target,comp)
        max_bisect_iterations=max(max_bisect_iterations,iters)
        raw=raw_newton(target,comp,start)
        if raw is None:
            raw_fail+=1
            if len(sample_fail)<4:
                sample_fail.append({"components":comp,"target":target,"initial":start,"bisect_days":ref})
        t,used=hybrid(target,comp,start)
        fallback+=used
        err=abs(mixture(t,comp)-target)
        assert err<=1.000001e-10
        max_error=max(err,max_error)
        cases+=1
    return {"assumption":"illustrative one- and two-component decay curves; no human data or actual scheduler",
            "single_trace_decay":0.2,"single_trace_intervals":table,
            "mixture_cases":cases,"raw_time_newton_unresolved":raw_fail,"hybrid_fallback_count":fallback,
            "hybrid_unresolved":0,"max_probability_residual":max_error,
            "max_bisection_iterations_after_bracket":max_bisect_iterations,
            "raw_unresolved_examples":sample_fail}

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--output",type=Path); a=p.parse_args()
    data=json.dumps(run(),indent=2)+"\n"
    if a.output: a.output.write_text(data)
    else: print(data,end="")
