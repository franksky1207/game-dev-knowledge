"""Constructed finite Boolean and action systems; no formal puzzle content."""
from pathlib import Path
import itertools, json, math
from collections import deque, Counter
N=8
solution=(0,1,1,0,1,0,0,1)
def equation(indices,values=solution):
    return (tuple(indices),sum(values[i] for i in indices)%2)
def all_solutions(rows):
    return [a for a in itertools.product((0,1),repeat=N) if all(sum(a[i] for i in ids)%2==rhs for ids,rhs in rows)]
def unit(rows):
    assigned={}
    rounds=[]
    while True:
        forced={}
        for ids,rhs in rows:
            missing=[i for i in ids if i not in assigned]
            residue=(rhs-sum(assigned[i] for i in ids if i in assigned))%2
            if not missing and residue: return {"contradiction":True,"assigned":len(assigned),"rounds":rounds}
            if len(missing)==1:
                i=missing[0]
                if i in forced and forced[i]!=residue:return {"contradiction":True,"assigned":len(assigned),"rounds":rounds}
                forced[i]=residue
        if not forced:break
        assigned.update(forced);rounds.append(len(forced))
    return {"contradiction":False,"assigned":len(assigned),"rounds":rounds}
def gf2(rows):
    A=[[int(j in ids) for j in range(N)]+[rhs]for ids,rhs in rows]
    rank=0; adds=0;pivots=[]
    for col in range(N):
        pivot=next((i for i in range(rank,len(A))if A[i][col]),None)
        if pivot is None:continue
        A[rank],A[pivot]=A[pivot],A[rank]
        for i in range(len(A)):
            if i!=rank and A[i][col]:
                A[i]=[a^b for a,b in zip(A[i],A[rank])];adds+=1
        pivots.append(col);rank+=1
    inconsistent=any(not any(row[:-1]) and row[-1] for row in A)
    return {"rank":rank,"inconsistent":inconsistent,"solutions":0 if inconsistent else 2**(N-rank),"xor_row_additions":adds,"rref":A}
pair=[equation((i,i+1)) for i in range(N-1)]
direct=[equation((i,))for i in range(N)]
chain_seed=[equation((0,))]+pair
full=pair+[equation((0,2,5))]
cases={"direct":direct,"chain":chain_seed,"unique_requires_combination":full,"ambiguous_global_complement":pair,"irrelevant_free_bits":direct[:3],"contradiction":full+[(full[0][0],1-full[0][1])]}
out={}
for name,rows in cases.items():
    sols=all_solutions(rows)
    r=gf2(rows);assert r['solutions']==len(sols)
    # Observable projection is explicit hypothesis: pairwise relative ordering/colour vs absolute bit values.
    relative=lambda s:tuple(a^s[0] for a in s)
    out[name]={"constraints":[[list(i),rhs]for i,rhs in rows],"exact_count":len(sols),"first_two_witnesses":sols[:2],"relative_to_first_projection_count":len(set(relative(s) for s in sols)),"first_three_projection_count":len(set(s[:3]for s in sols)),"unit":unit(rows),"gf2":r}
assert out['direct']['unit']['rounds']==[8]
assert out['chain']['unit']['rounds']==[1]*8
assert out['unique_requires_combination']['exact_count']==1 and out['unique_requires_combination']['unit']['assigned']==0
assert out['ambiguous_global_complement']['exact_count']==2 and out['ambiguous_global_complement']['relative_to_first_projection_count']==1
assert out['irrelevant_free_bits']['exact_count']==32 and out['irrelevant_free_bits']['first_three_projection_count']==1
# Independent six switches: monotone mask transition, shortest paths count by DP.
Nsw=6
goal=(1<<Nsw)-1
paths=Counter({0:1})
for mask in range(goal+1):
    for bit in range(Nsw):
        if not(mask&(1<<bit)):paths[mask|(1<<bit)]+=paths[mask]
assert paths[goal]==math.factorial(Nsw)
# Enumerate every shortest path and quotient by adjacent independent swaps.
perms=list(itertools.permutations(range(Nsw)))
seen={perms[0]};q=deque([perms[0]])
while q:
    p=q.popleft()
    for i in range(Nsw-1):
        a=list(p);a[i],a[i+1]=a[i+1],a[i];a=tuple(a)
        # Both possible orders leave identical rule state and cost.
        if a not in seen:seen.add(a);q.append(a)
assert len(seen)==len(perms)==720
switch={"reachable_states":len(paths),"shortest_actions":Nsw,"shortest_sequences":paths[goal],"adjacent_commuting_swap_equivalence_component":len(seen),"equivalence_classes":1}
# Tiny resource routes: both dimensions minimized, budget uses remaining energy/time. Finish cost (1,1).
budget=(5,5)
branches={"fast":(1,3),"cheap":(3,1),"dominated":(4,4),"trap":(5,0)}
rows={}
for route,(t,e) in branches.items():
    initial=t<=budget[0] and e<=budget[1]
    total=(t+1,e+1)
    rows[route]={"initial_legal":initial,"goal_feasible":initial and all(a<=b for a,b in zip(total,budget)),"total_cost":total}
goals={k:v['total_cost']for k,v in rows.items()if v['goal_feasible']}
pareto=lambda x:not any(all(a<=b for a,b in zip(y,x)) and any(a<b for a,b in zip(y,x))for y in goals.values())
non_dominated=[k for k,v in goals.items()if pareto(v)]
out={"boolean":out,"switch_sequences":switch,"route_choices":{"budget":budget,"finish_cost":[1,1],"branches":rows,"goal_routes":len(goals),"non_dominated_routes":non_dominated,"initial_legal_dead_routes":[k for k,v in rows.items()if v['initial_legal'] and not v['goal_feasible']]}}
assert set(non_dominated)=={'fast','cheap'}
assert out['route_choices']['initial_legal_dead_routes']==['trap']
(Path(__file__).parent/'results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:{'solutions':v['exact_count'],'rounds':v['unit']['rounds'],'gf2_rank':v['gf2']['rank'],'relative_count':v['relative_to_first_projection_count'],'first_three_count':v['first_three_projection_count']}for k,v in out['boolean'].items()},indent=2))
print('switch',switch,'routes',out['route_choices'])
