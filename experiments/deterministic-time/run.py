"""Original models: coupled production and milestone event convergence.
No game data or external executable code. Python 3 stdlib only.
"""
from fractions import Fraction as F
import json
def chain(duration, step, mode):
    x,y=F(0),F(1); a,b=F(2),F(3); elapsed=F(0)
    while elapsed<duration:
        dt=min(step,duration-elapsed)
        if mode=='forward':
            x+=a*y*dt; y+=b*dt
        elif mode=='backward':
            y+=b*dt; x+=a*y*dt
        else:
            x+=a*y*dt+a*b*dt*dt/2; y+=b*dt
        elapsed+=dt
    return x,y

def advance_events(wallet, level, seconds, max_level=10):
    """Piecewise constant rate; exact analytical first threshold, then update."""
    wallet=F(wallet); seconds=F(seconds)
    elapsed=F(0); milestones=[]
    while seconds>0 and level<max_level:
        rate=F(1+2*level)
        cost=F(10+3*level)
        next_time=max(F(0),(cost-wallet)/rate)
        if next_time>seconds:break
        wallet+=rate*next_time-cost
        elapsed+=next_time; seconds-=next_time; level+=1
        milestones.append((elapsed,level))
    wallet+=F(1+2*level)*seconds
    return wallet,level,milestones

def advance_ticks(duration,step,max_level=10):
    wallet=F(0); level=0; elapsed=F(0); milestones=[]
    while elapsed<duration:
        dt=min(step,duration-elapsed); elapsed+=dt
        wallet+=F(1+2*level)*dt
        while level<max_level and wallet>=10+3*level:
            wallet-=10+3*level; level+=1; milestones.append((elapsed,level))
    return wallet,level,milestones

def num(x):return round(float(x),9)

def result(row,exact):
    wallet,level,events=row
    return {"balance":num(wallet),"level":level,"relativeBalanceError":num((wallet-exact[0])/exact[0]),
            "purchaseTimes":[[num(t),i] for t,i in events]}

def main():
    duration=F(120)
    true_chain=F(2)*duration+F(2)*F(3)*duration*duration/2
    chain_results={}
    for step in [F(60),F(20),F(10),F(1),F(1,10)]:
        chain_results[str(step)]={}
        for mode in ['forward','backward','exact']:
            x,y=chain(duration,step,mode)
            assert y==1+3*duration
            if mode=='exact':assert x==true_chain
            chain_results[str(step)][mode]={"currency":num(x),"errorRatio":num((x-true_chain)/true_chain)}
    expected=advance_events(0,0,duration)
    # Independent partition identity: same model and full elapsed time, exact event
    # method should not depend on host scheduling or save/reload batch boundaries.
    splits=[F(1),F(10),F(13),F(37,5),F(60),F(100)]
    for split in splits:
        w,l,ev=advance_events(0,0,split); w2,l2,ev2=advance_events(w,l,duration-split)
        assert (w2,l2)==expected[:2]
        assert ev+[(split+t,i) for t,i in ev2]==expected[2]
    tick_results={str(dt):result(advance_ticks(duration,dt),expected) for dt in [60,20,10,1,F(1,10)]}
    # Coarse caps should be explicit policy, not silently identical to full time.
    return {"durationSeconds":int(duration),
      "chain":{"a":2,"b":3,"initialX":0,"initialY":1,"analyticalCurrency":int(true_chain),"tickResults":chain_results},
      "events":{"initialRate":1,"incrementPerLevel":2,"initialCost":10,"costIncreasePerLevel":3,
                "maxLevel":10,"exact":result(expected,expected),"tickResults":tick_results,
                "splitChecks":[str(x) for x in splits]}}
if __name__=="__main__":print(json.dumps(main(),ensure_ascii=False,indent=2))
