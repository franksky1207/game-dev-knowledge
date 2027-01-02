"""Numerical finite-state stationary solver for an illustrative staircase difficulty.
No player data, external code, or learned parameters. Python stdlib only."""
import math,json

def success(d,skill,scale=2):
    return 1/(1+math.exp((d-skill)/scale))

def solve(skill,up,down,max_d=20,tol=1e-13):
    n=max_d+1
    pi=[1/n]*n
    for i in range(100000):
        nxt=[0.0]*n
        for d,w in enumerate(pi):
            p=success(d,skill)
            nxt[min(max_d,d+up)]+=w*p
            nxt[max(0,d-down)]+=w*(1-p)
        diff=sum(abs(a-b) for a,b in zip(pi,nxt))
        # Lazy iteration suppresses near-periodic chains but has the same stationary distribution.
        pi=[(a+b)*.5 for a,b in zip(pi,nxt)]
        if diff<tol:break
    else:raise RuntimeError("nonconvergence")
    assert abs(sum(pi)-1)<1e-10
    mu=sum(d*w for d,w in enumerate(pi))
    mean_p=sum(w*success(d,skill) for d,w in enumerate(pi))
    expected_delta=sum(w*(success(d,skill)*(min(max_d,d+up)-d)+(1-success(d,skill))*(max(0,d-down)-d)) for d,w in enumerate(pi))
    assert abs(expected_delta)<1e-10
    unbounded_delta=mean_p*up-(1-mean_p)*down
    return {"stationarySuccessRate":mean_p,"unboundedInteriorTarget":down/(up+down),
            "meanDifficulty":mu,"difficultySD":math.sqrt(sum(w*(d-mu)**2 for d,w in enumerate(pi))),
            "probAtBounds":pi[0]+pi[-1],"expectedDelta":expected_delta,"unboundedDelta":unbounded_delta,
            "iterations":i+1,"residualL1":diff,"stationaryDistribution":pi}
def main():
    output={}
    for skill in [0,4,10,16,20,26]:
        output[str(skill)]={f"{u}/{d}":solve(skill,u,d) for u,d in [(1,1),(1,3),(2,6)]}
    # Oversaturated state demonstration: an estimator allowed to go 2
    # beyond actual max produces delay in selecting lower visible template.
    def trace(cap):
        s=20; a=[]
        for outcome in 'WWWWLLLL':
            s=min(cap,max(0,s+(1 if outcome=='W' else -1)))
            a.append([outcome,s,min(20,s)])
        return a
    return {"difficultyRange":[0,20],"logisticScale":2,"skillCases":[0,4,10,16,20,26],"stationary":output,
            "saturationTrace":{"clampedAtVisibleMax":trace(20),"hiddenScoreMayExceedVisibleByTwo":trace(22)}}
if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,indent=2))
