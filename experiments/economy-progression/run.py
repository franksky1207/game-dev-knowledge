"""Original isolated economy models; Python 3 standard library only.
No game data or third-party code is used. Run: python3 run.py > results.json
"""
from fractions import Fraction as F
from collections import defaultdict
from functools import lru_cache
import json, sys

def add(d, k, v):
    if v: d[k] += v

def first_passage(kind, goal=100, horizon=100):
    # State (wealth below goal, previous reward indicator). Initial Markov chain
    # is stationary: same mean reward per day even when rewards correlate.
    state = {(0, 0): F(1, 2), (0, 1): F(1, 2)}
    pmf, survival = [], [F(1)]
    for day in range(1, horizon+1):
        mass = defaultdict(F); hit = F(0)
        for (wealth, last), p in state.items():
            if kind == "fixed":
                outcomes = [(10, last, F(1))]
            else:
                p_same = {"independent": F(1,2), "persistent": F(9,10), "alternate": F(0)}[kind]
                outcomes = [(20*last,last,p_same),(20*(1-last),1-last,1-p_same)]
            for value, nxt, q in outcomes:
                if wealth+value >= goal: hit += p*q
                else: add(mass,(wealth+value,nxt),p*q)
        state = mass
        pmf.append(hit); survival.append(sum(state.values(), F(0)))
        assert sum(pmf)+survival[-1] == 1
    def quantile(x):
        return next((i for i,v in enumerate(survival) if 1-v>=x), None)
    return {
        "expectedRewardPerDay":10,
        "p10":quantile(F(1,10)), "p50":quantile(F(1,2)), "p90":quantile(F(9,10)),
        "p99":quantile(F(99,100)),
        "probReachedBy10":float(1-survival[10]),
        "probReachedBy20":float(1-survival[20]),
        "notReachedBy100":float(survival[-1]),
        "restrictedMeanDays100":float(sum(survival[:-1])),
        "cdf":[[i,round(float(1-survival[i]),9)] for i in range(1,41)],
    }

LEVEL_CAP=5; BASE=8; INCREMENT=5; COST_BASE=40; COST_STEP=8
PROFILES={"daily":{"interval":1,"activeGain":8},
          "everyThirdDay":{"interval":3,"activeGain":18},
          "weekly":{"interval":7,"activeGain":30}}

def credit(level, interval, cap, active, passive_scale=1):
    return (BASE+INCREMENT*level)*min(interval,cap)*passive_scale+active

def cost(level):return COST_BASE+COST_STEP*level

def fixed_policy(profile, cap, limit, goal, passive_scale=1, horizon=140):
    interval=profile["interval"]; active=profile["activeGain"]
    wallet=0; level=0; visits=0; purchases=[]
    for day in range(interval,horizon+1,interval):
        visits+=1
        wallet+=credit(level,interval,cap,active,passive_scale)
        if wallet>=goal:return {"finishDay":day,"visits":visits,"level":level,"balance":wallet,"purchases":purchases}
        while level<limit and wallet>=cost(level):
            old=wallet; wallet-=cost(level); level+=1
            purchases.append([day,level,old,wallet])
        assert wallet>=0
    return {"finishDay":None,"visits":visits,"level":level,"balance":wallet,"purchases":purchases}

def optimal(profile, cap, goal, passive_scale=1, horizon=140):
    # Deterministic complete attendance schedule; minimum calendar day goal reached,
    # no perfect knowledge of random reward or real-world behavior is assumed.
    interval=profile["interval"]; active=profile["activeGain"]
    @lru_cache(None)
    def dp(visits, wallet, level):
        day=(visits+1)*interval
        if day>horizon:return (10**9, ())
        wallet+=credit(level,interval,cap,active,passive_scale)
        if wallet>=goal:return(day, ())
        best=(10**9, ()); bought=0
        # Lexicographic comparison naturally uses fewer current-visit upgrades
        # when both finish times are equal.
        while True:
            t, plan=dp(visits+1,wallet,level)
            candidate=(t, (bought,)+plan)
            if candidate<best:best=candidate
            if level>=LEVEL_CAP or wallet<cost(level):break
            wallet-=cost(level); level+=1; bought+=1
        return best
    day, plan=dp(0,0,0)
    if day<10**9:
        # Independently replay witness with the actual per-day ledger.
        wallet=0; level=0
        for n,bought in enumerate(plan,1):
            wallet+=credit(level,interval,cap,active,passive_scale)
            assert wallet<goal
            for _ in range(bought):
                assert level<LEVEL_CAP and wallet>=cost(level)
                wallet-=cost(level); level+=1
        wallet+=credit(level,interval,cap,active,passive_scale)
        assert wallet>=goal and (len(plan)+1)*interval==day
    return {"finishDay":day if day<10**9 else None,"purchasesPerVisit":list(plan),"states":dp.cache_info().currsize}

def test():
    # Analytic checks for non-random cases
    assert first_passage("fixed")["p90"]==10
    assert first_passage("alternate")["p50"]==9 and first_passage("alternate")["p90"]==10
    # Identical mean, but independent case exact binomial CDF.
    import math
    assert abs(first_passage("independent")["probReachedBy10"]-sum(math.comb(10,k)/2**10 for k in range(5,11)))<1e-12
    rows={}
    for goal in [160,400,800]:
        rows[str(goal)]={}
        for name,p in PROFILES.items():
            rows[str(goal)][name]={}
            for cap in [1,3,7]:
                individual=[fixed_policy(p,cap,n,goal) for n in range(LEVEL_CAP+1)]
                opt=optimal(p,cap,goal)
                known=[i["finishDay"] for i in individual if i["finishDay"] is not None]
                assert not known or opt["finishDay"]<=min(known)
                rows[str(goal)][name][str(cap)]={
                    "fixedLimitsFinishDay":[x["finishDay"] for x in individual],
                    "optimal":opt,
                    "oneUpgradeExample":individual[1]["purchases"]
                }
    # Sensitivity changes base+increment together; 0.75/1.25 selected so all
    # balances remain exactly representable in binary floating point.
    sensitivity={name:{str(scale):optimal(p,3,400,scale) for scale in [0.75,1,1.25]} for name,p in PROFILES.items()}
    return {"model":{"goals":[160,400,800],"levelCap":LEVEL_CAP,"passiveBase":BASE,
        "passivePerLevel":INCREMENT,"costBase":COST_BASE,"costStep":COST_STEP,
        "profiles":PROFILES,"horizonDays":140},
        "firstPassage":{"goal":100,"observationDays":100,
            "distributions":{x:first_passage(x) for x in ["fixed","independent","persistent","alternate"]}},
        "investmentPaths":rows,"sensitivity":sensitivity,
        "checks":["probability mass conserved exactly","fixed/alternating/independent analytic checks",
                  "nonnegative wallet","optimal witness plan independently replayed","optimal policy no later than best specified cap policy"]}
if __name__=="__main__":
    print(json.dumps(test(),ensure_ascii=False,indent=2))
