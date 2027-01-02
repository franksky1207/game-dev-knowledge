#!/usr/bin/env python3
"""Original small reverse distance field with local Bellman repair.
No real maps, navigation service, or third-party algorithm code."""
import heapq,math,random,json
N=24; V=[(x,y) for y in range(N) for x in range(N)]
goal=(N-1,N-1); INF=math.inf; rng=random.Random(2027)
def key(a,b):return tuple(sorted((a,b)))
edges={key(v,(v[0]+dx,v[1]+dy)):1 for v in V for dx,dy in ((1,0),(0,1)) if 0<=v[0]+dx<N and 0<=v[1]+dy<N}
adj={v:[] for v in V}
for a,b in edges: adj[a].append(b);adj[b].append(a)
def cost(a,b):return edges[key(a,b)]
def reference():
    g={v:INF for v in V};g[goal]=0;q=[(0,goal)];vis=0
    while q:
        d,v=heapq.heappop(q)
        if g[v]!=d:continue
        vis+=1
        for u in adj[v]:
            nd=d+cost(u,v)
            if nd<g[u]:g[u]=nd;heapq.heappush(q,(nd,u))
    return g,vis
class Field:
    def __init__(self):
        self.g={v:INF for v in V};self.rhs={v:INF for v in V};self.q=[];self.todo={};self.update(goal)
    def update(self,v):
        self.rhs[v]=0 if v==goal else min((cost(v,u)+self.g[u] for u in adj[v]),default=INF)
        self.todo.pop(v,None)
        if self.g[v]!=self.rhs[v]:
            k=min(self.g[v],self.rhs[v]);self.todo[v]=k;heapq.heappush(self.q,(k,v))
    def repair(self):
        visits=0
        while self.q:
            k,v=heapq.heappop(self.q)
            if self.todo.get(v)!=k:continue
            self.todo.pop(v);visits+=1
            if self.g[v]>self.rhs[v]:
                self.g[v]=self.rhs[v]
                for u in adj[v]:self.update(u)
            else:
                self.g[v]=INF
                self.update(v)
                for u in adj[v]:self.update(u)
        assert not self.todo
        return visits
    def change(self,changes):
        for e,w in changes:
            edges[e]=w
            for v in e:self.update(v)
        return self.repair()
    def witness(self,v):
        if self.g[v]==INF:return None
        result=0;seen=set()
        while v!=goal:
            assert v not in seen;seen.add(v)
            w,u=min((cost(v,u)+self.g[u],u) for u in adj[v])
            assert self.g[v]==w and self.g[u]<self.g[v]
            result+=cost(v,u);v=u
        return result
f=Field();first=f.repair();ref,full=reference();assert ref==f.g
rows=[]
def scenario(label,changes):
    changed=len(changes); repaired=f.change(changes); r,full=reference();assert r==f.g
    # all-node optimality equality; additionally construct witnesses for four corners
    for v in [(0,0),(N-1,0),(0,N-1),(N//2,N//2)]:
        w=f.witness(v);assert w==(None if r[v]==INF else r[v])
    rows.append(dict(label=label,changes=changed,repair_pops=repaired,full_pops=full,reachable=sum(v<INF for v in r.values())))
# Two local edits (penalty then restore) for 32 deterministic edges near random locations.
keys=sorted(edges)
for _ in range(32):
    e=rng.choice(keys);scenario('local-raise',[(e,7)]);scenario('local-restore',[(e,1)])
barrier=[e for e in keys if e[0][0]==N//2-1 and e[1][0]==N//2]
scenario('disconnect-barrier',[(e,INF) for e in barrier])
scenario('restore-barrier',[(e,1) for e in barrier])
scenario('global-double',[(e,2) for e in keys]);scenario('global-restore',[(e,1) for e in keys])
scenario('heterogeneous',[(e,rng.randint(1,5)) for e in keys])
for _ in range(32):
    e=rng.choice(keys);prev=edges[e];scenario('hetero-local-raise',[(e,prev+9)]);scenario('hetero-local-restore',[(e,prev)])
from collections import defaultdict
groups=defaultdict(list)
for r in rows:groups[r['label']].append(r)
print(json.dumps(dict(grid=N,initial_repair=first,initial_full=full,groups={k:dict(cases=len(v),repair=sum(r['repair_pops'] for r in v),full=sum(r['full_pops'] for r in v),max_repair=max(r['repair_pops'] for r in v)) for k,v in groups.items()},rows=rows),indent=2))
