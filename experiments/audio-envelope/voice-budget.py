#!/usr/bin/env python3
"""Synthetic event scheduling, no audio media or copyrighted source."""
from collections import Counter
import json

events=[]
# Burst schedules: inspect critical alert amidst decoration, with deterministic IDs.
for t in range(0,5000,40):
    for n in range(3):
        events.append(dict(id=f"fx-{t}-{n}",time=t,duration=250,group="hit",priority=1))
for t in range(100,5000,400):
    events.append(dict(id=f"ui-{t}",time=t,duration=180,group="confirmation",priority=2))
for t in (121,521,921,1321,1721,2121,2521,2921,3321,3721,4121,4521,4921):
    events.append(dict(id=f"notice-{t}",time=t,duration=300,group="notice",priority=3))
events.sort(key=lambda e:(e["time"], e["id"]))

def trial(mode, events):
    active=[]; accepted=Counter(); dropped=Counter(); stolen=Counter(); started=set(); last={}; max_live=0
    for e in events:
        t=e["time"];active=[v for v in active if v["end"]>t]
        if mode=="priority-retrigger" and e["group"]=="hit" and t-last.get("hit",-10000)<100:
            dropped["hit"]+=1;continue
        if mode!="unbounded" and len(active)>=6:
            old=min(active,key=lambda v:(v["priority"],v["time"],v["id"]))
            if mode in ("priority-only", "priority-retrigger") and old["priority"]<e["priority"]:
                active.remove(old);stolen[old["group"]]+=1
            else:
                dropped[e["group"]]+=1; continue
        active.append(dict(e,end=t+e["duration"]));accepted[e["group"]]+=1;started.add(e["id"]);last[e["group"]]=t
        max_live=max(max_live,len(active))
    assert len(started)+sum(dropped.values())==len(events)
    return {"accepted":dict(accepted),"dropped":dict(dropped),"stolen_before_end":dict(stolen),"max_active_logical_voices":max_live,"required_notice_started":accepted["notice"],"required_notice_completed":accepted["notice"]-stolen["notice"]}

modes=["unbounded","first-come","priority-only","priority-retrigger"]
stress=sorted(events+[dict(id=f"simultaneous-notice-{i}",time=552,duration=300,group="notice",priority=3) for i in range(10)],key=lambda e:(e["time"],e["id"]))
def scenario(events):
    return {"events":len(events),"groups":dict(Counter(e["group"] for e in events)),"results":{m:trial(m,events) for m in modes}}
print(json.dumps({"max_budget":6,"steady":scenario(events),"critical_overload":scenario(stress)},indent=2))
