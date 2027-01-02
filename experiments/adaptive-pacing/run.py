"""Synthetic optional-demand scheduler; illustrative state, not human emotion.
All policies receive identical generated mandatory activity and optional items.
Original code, Python standard library.
"""
import random, statistics, math, json
HORIZON=300; DRAIN=600
SCENARIOS={"light":(0.04,2,3,8,12),"bursty":(0.10,3,4,13,16),"sustained":(0.1,5,9,9,17)}
ARRIVAL_GAP=6; OPTIONAL_COST=20; RECOVER=7
HIGH=70; LOW=35; MIN_REST=4; SIMPLE_LIMIT=50

def input_series(seed, profile):
    p,span_min,span_max,load_min,load_max=SCENARIOS[profile]
    rng=random.Random(seed)
    mandatory=[0]*HORIZON
    remaining=0
    for t in range(HORIZON):
        if remaining==0 and rng.random()<p:
            remaining=rng.randint(span_min,span_max)
        if remaining:
            mandatory[t]=rng.randint(load_min,load_max);remaining-=1
    # Same arrivals for all policy replays; mandatory events cannot be changed.
    arrivals=list(range(0,HORIZON,ARRIVAL_GAP))
    return mandatory,arrivals

def quantile(xs,p):
    return sorted(xs)[max(0,math.ceil(p*len(xs))-1)] if xs else None

def simulate(mandatory,arrivals,policy):
    intensity=0; backlog=[]; delay=[]; modes=[]; history=[]; delivered=0; rest=0
    paused=False; previous_release=-100; changes=0; last_delivery=None
    arrival_set=set(arrivals)
    for t in range(HORIZON+DRAIN):
        if t in arrival_set:backlog.append(t)
        mandatory_load=mandatory[t] if t<HORIZON else 0
        # Explicit synthetic state equation; activity itself may raise load.
        before=max(0,intensity-RECOVER)+mandatory_load
        if policy=='eager':
            allowed=True
        elif policy=='spacing':
            allowed=(t-previous_release>=8)
        elif policy=='threshold':
            allowed=before<=SIMPLE_LIMIT
        elif policy=='hysteresis':
            # Re-enter recovery only on a high crossing, and resume no earlier
            # than minimum recovery in a low-demand window.
            if not paused and before>=HIGH:
                paused=True;rest=0
            if paused:
                rest+=1
                if rest>=MIN_REST and before<=LOW:
                    paused=False
            allowed=not paused and before<=SIMPLE_LIMIT
        else:raise ValueError(policy)
        modes.append(allowed)
        if len(modes)>1 and modes[-1]!=modes[-2]:changes+=1
        if backlog and allowed:
            start=backlog.pop(0);delay.append(t-start);delivered+=1;last_delivery=t
            intensity=before+OPTIONAL_COST;previous_release=t
        else:intensity=before
        history.append(intensity)
        if t>=HORIZON-1 and not backlog and intensity==0:break
    return {"delivered":delivered,"undelivered":len(backlog),"arrivalCount":len(arrivals),
            "lastDeliveryStep":last_delivery,"terminalLoad":intensity,"recoveryEndStep":len(history)-1,
            "highLoadSteps":sum(x>=HIGH for x in history),
            "highLoadStepsDuringArrival":sum(x>=HIGH for x in history[:HORIZON]),
            "peak":max(history),"p95DuringArrival":quantile(history[:HORIZON],.95),
            "totalExcessOver70":sum(max(0,x-HIGH) for x in history),
            "delayP90":quantile(delay,.9),"delayMax":max(delay,default=None),"gateChanges":changes}

def main():
    rows={}
    for profile in SCENARIOS:
        treatment={k:[] for k in ['mandatoryOnly','eager','spacing','threshold','hysteresis']}
        for seed in range(1000,1100):
            m,a=input_series(seed,profile)
            for p in treatment:
                actual_a=[] if p=='mandatoryOnly' else a
                r=simulate(m,actual_a,'eager' if p=='mandatoryOnly' else p)
                assert r['arrivalCount']==len(actual_a)
                assert r['delivered']+r['undelivered']==len(actual_a)
                treatment[p].append(r)
        rows[profile]={}
        for p,replays in treatment.items():
            rows[profile][p]={"runs":len(replays)}
            for k in replays[0]:
                vals=[r[k] for r in replays]
                defined=[v for v in vals if v is not None]
                rows[profile][p][k+"Mean"]=round(statistics.fmean(defined),4) if defined else None
                if k in ('undelivered','delayMax','peak','highLoadSteps'):
                    rows[profile][p][k+"Worst"]=max(defined) if defined else None
    sample_m,sample_a=input_series(1000,'bursty')
    return {"model":{"arrivalHorizon":HORIZON,"maxDrain":DRAIN,"scenarios":SCENARIOS,"seeds":[1000,1099],
                     "arrivalGap":ARRIVAL_GAP,"optionalCost":OPTIONAL_COST,
                     "recoveryPerStep":RECOVER,"threshold":SIMPLE_LIMIT,
                     "hysteresisHigh":HIGH,"hysteresisLow":LOW,"minRest":MIN_REST},
            "aggregates":rows,"sampleBurstySeed1000":{
                "mandatoryInput":sample_m,"optionalArrivals":sample_a,
                "outcomes":{p:simulate(sample_m,sample_a,p) for p in ['eager','spacing','threshold','hysteresis']}}}
if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,indent=2))
