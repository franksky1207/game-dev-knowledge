#!/usr/bin/env python3
"""Exact enumeration of a 3x3 orthogonal graph; not a game/playability test."""
from collections import defaultdict, deque
from fractions import Fraction as F
from itertools import combinations
from math import comb
import json
from pathlib import Path

N=9; START=0; GOAL=8
EDGES=tuple((i,j) for i in range(N) for j in range(i+1,N) if abs(i//3-j//3)+abs(i%3-j%3)==1)
M=len(EDGES); assert M==12

def graph(mask):
    a=[[] for _ in range(N)]
    for k,(i,j) in enumerate(EDGES):
        if mask>>k&1: a[i].append(j); a[j].append(i)
    return a

def distances(a,s):
    d={s:0}; q=deque([s])
    while q:
        i=q.popleft()
        for j in a[i]:
            if j not in d: d[j]=d[i]+1; q.append(j)
    return d

def transpose_mask(mask):
    transform=lambda i: 3*(i%3)+i//3
    return sum(1<<EDGES.index(tuple(sorted((transform(i),transform(j))))) for k,(i,j) in enumerate(EDGES) if mask>>k&1)

def characteristics(mask,a,d):
    return mask.bit_count()-N+1, d[GOAL], sum(len(a[i])==1 for i in range(N) if i not in (START,GOAL))

connected={}; exit_reachable=0
for mask in range(1<<M):
    a=graph(mask); d=distances(a,START)
    if GOAL in d: exit_reachable+=1
    if len(d)==N: connected[mask]=characteristics(mask,a,d)
trees=[m for m in connected if m.bit_count()==8]
assert len(trees)==192

# Independent edge selection, exact conditional law after rejecting disconnected graphs.
def independent(p):
    w={m:p**m.bit_count()*(1-p)**(M-m.bit_count()) for m in connected}
    r=sum(w.values()); return r,{m:x/r for m,x in w.items()}

# Construct one uniformly selected spanning tree, add each of the four other edges independently.
# Different final graphs can contain different numbers of starting trees.
def constructive(p):
    weights=defaultdict(F)
    for tree in trees:
        extras=[k for k in range(M) if not tree>>k&1]
        for n in range(len(extras)+1):
            w=p**n*(1-p)**(len(extras)-n)/len(trees)
            for ks in combinations(extras,n):
                mask=tree|sum(1<<k for k in ks)
                weights[mask]+=w
    assert set(weights)==set(connected) and sum(weights.values())==1
    return weights

def mean_edges(weights): return sum(m.bit_count()*w for m,w in weights.items())

def stats(weights):
    bins=defaultdict(F); shortest=defaultdict(F); loops=defaultdict(F); dead=defaultdict(F)
    for mask,w in weights.items():
        a,b,c=connected[mask]
        bins[(a,b,c)]+=w; loops[a]+=w; shortest[b]+=w; dead[c]+=w
    emit=lambda d: {str(k): round(float(v),8) for k,v in sorted(d.items())}
    return {'support':len(weights),'canonical_support_start_goal_fixed_diagonal':len({min(m,transpose_mask(m)) for m in weights}),
            'mean_edges':float(mean_edges(weights)), 'occupied_behavior_bins':len(bins),
            'loops':emit(loops),'shortest_path':emit(shortest),'optional_dead_ends':emit(dead),
            'behavior_joint':emit(bins)}

r0,w0=independent(F(1,2)); calibrated=(mean_edges(w0)-8)/4; w1=constructive(calibrated)
assert mean_edges(w0)==mean_edges(w1)
assert 0<calibrated<1
assert all(d[1]>=4 for d in connected.values())
assert exit_reachable>=len(connected)
assert sum(w0.values())==sum(w1.values())==1

out={'graph_nodes':N,'possible_edges':EDGES,'enumerated':1<<M,
     'exit_reachable':exit_reachable,'all_rooms_reachable':len(connected),'spanning_trees':len(trees),
     'same_mean_comparison': {'conditional_uniform':stats(w0),'conditional_acceptance':float(r0),
                              'constructive_add_probability':str(calibrated),'constructive':stats(w1),
                              'total_variation_final_graph':float(sum(abs(w0[m]-w1[m]) for m in w0)/2),
                              'max_graph_probability_ratio_constructive_to_uniform':float(max(w1[m]/w0[m] for m in w0)),
                              'min_graph_probability_ratio_constructive_to_uniform':float(min(w1[m]/w0[m] for m in w0))},
     'independent_before_conditioning_probabilities':{}}
for p in [F(3,10),F(1,2),F(7,10)]:
    r,w=independent(p); out['independent_before_conditioning_probabilities'][str(p)]={'acceptance':float(r),'conditional':stats(w)}
Path(__file__).with_name('results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='independent_before_conditioning_probabilities'},ensure_ascii=False,indent=2))
