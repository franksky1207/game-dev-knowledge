#!/usr/bin/env python3
"""Finite abstract storylet graph example; not a game, content, or external engine."""
from collections import deque,defaultdict
from dataclasses import dataclass
import json

# state = (location, key, credits, has_hint, opened, completed, reward)
# Tokens and flags are bounded for exhaustive finite-state checking.
start=("plaza",False,2,False,False,False,0)
@dataclass(frozen=True)
class Action:
    id: str
    source: str
    dest: str
    guard: object
    effect: object
def update(s, **kwargs):
    fields=["location","key","credits","has_hint","opened","completed","reward"]
    return tuple(kwargs.get(k,v) for k,v in zip(fields,s))
def make(variant):
    a=[
      Action("visit-archive","plaza","archive",lambda s:True,lambda s:update(s,location="archive")),
      Action("read-clue","archive","archive",lambda s:not s[3],lambda s:update(s,has_hint=True)),
      Action("return-plaza","archive","plaza",lambda s:True,lambda s:update(s,location="plaza")),
      Action("visit-market","plaza","market",lambda s:True,lambda s:update(s,location="market")),
      Action("buy-key","market","market",lambda s:s[2]>=2 and not s[1] and not s[4],
             lambda s:update(s,key=True,credits=s[2]-2)),
      Action("buy-souvenir","market","market",lambda s:s[2]>=1 and (variant!="reserve" or s[1] or s[4]),
             lambda s:update(s,credits=s[2]-1)),
      Action("market-return","market","plaza",lambda s:True,lambda s:update(s,location="plaza")),
      Action("visit-gate","plaza","gate",lambda s:True,lambda s:update(s,location="gate")),
      Action("gate-return","gate","plaza",lambda s:True,lambda s:update(s,location="plaza")),
      Action("open-gate","gate","interior",lambda s:s[1] and s[3] and not s[4],lambda s:update(s,location="interior",opened=True,key=False)),
      Action("enter-open","gate","interior",lambda s:s[4],lambda s:update(s,location="interior")),
      Action("interior-return","interior","gate",lambda s:True,lambda s:update(s,location="gate")),
      Action("complete","interior","hall",lambda s:not s[5],
             lambda s:update(s,location="hall",completed=True,reward=s[6]+1)),
      Action("hall-return","hall","plaza",lambda s:True,lambda s:update(s,location="plaza")),
    ]
    if variant=="fallback":
        # Earn a bounded key alternative via a clue; optional spending cannot destroy all routes.
        a.append(Action("recover-key","archive","archive",lambda s:s[3] and not s[1] and not s[4],lambda s:update(s,key=True)))
    if variant=="repeat-reward":
        a=[Action(x.id,x.source,x.dest,(lambda s:s[6]<2) if x.id=="complete" else x.guard,x.effect) for x in a]
        a.append(Action("recover-key","archive","archive",lambda s:s[3] and not s[1] and not s[4],lambda s:update(s,key=True)))
    return a

def analyze(variant):
    a=make(variant); forward=defaultdict(list); back=defaultdict(list); seen={start}; q=deque([start]); parent={start:None}
    while q:
        s=q.popleft()
        for x in a:
            if s[0]!=x.source or not x.guard(s):continue
            t=x.effect(s)
            assert t[0]==x.dest and 0<=t[2]<=2 and 0<=t[6]<=2
            forward[s].append((x.id,t));back[t].append(s)
            if t not in seen:seen.add(t);parent[t]=(s,x.id);q.append(t)
    terminal={s for s in seen if s[5]}
    can=set(terminal);q=deque(sorted(terminal))
    while q:
        s=q.popleft()
        for prev in back[s]:
            if prev not in can:can.add(prev);q.append(prev)
    def trace(s):
        actions=[]
        while parent[s] is not None:s,x=parent[s];actions.append(x)
        return actions[::-1]
    stuck=seen-can
    choose=lambda states:min(states,key=lambda s:(len(trace(s)),trace(s),s)) if states else None
    soft=choose(stuck)
    dup=choose({s for s in seen if s[6]>1})
    # Static location graph (ignores guards) - reverse reach to hall.
    structural={"hall"}
    while True:
        union=structural|{x.source for x in a if x.dest in structural}
        if union==structural:break
        structural=union
    # Existence of reachable looping path does not imply all choices force progress.
    color={}
    def cycle(s):
        if s[5]:return False
        if color.get(s)==1:return True
        if color.get(s)==2:return False
        color[s]=1
        found=any(cycle(t) for _,t in forward[s])
        color[s]=2
        return found
    cycles=cycle(start)
    return {"structural_locations_reaching_hall":sorted(structural),"state_count":len(seen),"edge_count":sum(map(len,forward.values())),
            "can_finish_states":len(can),"cannot_finish_states":len(stuck),"reachable_complete_states":len(terminal),
            "dead_end_states":sum(not forward[s] and not s[5] for s in seen),
            "has_first_softlock_trace":trace(soft) if soft else None,"first_softlock_state":soft,
            "has_duplicate_reward_trace":trace(dup) if dup else None,"duplicate_reward_state":dup,
            "reachable_unfinished_cycle":cycles,
            "all_reachable_states_can_finish":len(stuck)==0,
            "reward_once_invariant":dup is None}
print(json.dumps({v:analyze(v) for v in ["unsafe","reserve","fallback","repeat-reward"]},indent=2))
