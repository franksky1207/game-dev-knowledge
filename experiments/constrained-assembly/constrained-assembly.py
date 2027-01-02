#!/usr/bin/env python3
"""Small exact assembly oracle for synthetic item metadata; no psychometric estimates."""
from itertools import combinations
from dataclasses import dataclass
from collections import Counter
from random import Random
from pathlib import Path
import argparse,json,statistics

@dataclass(frozen=True)
class Item:
    id:int
    topic:int
    minutes:int
    priority:int

N=12;K=6
def make(seed):
    r=Random(seed)
    pool=[Item(i,i//4,r.randint(1,9),r.randint(1,50)) for i in range(N)]
    witness=tuple(sorted(i for j in range(3) for i in r.sample(range(j*4,(j+1)*4),2)))
    forbidden={p for p in combinations(range(N),2) if r.random()<.12 and not set(p)<=set(witness)}
    budget=sum(pool[i].minutes for i in witness)+r.randint(0,2)
    return pool,forbidden,budget,witness

def partial_ok(selected,pool,forbidden,budget):
    ss=set(selected)
    return (len(ss)==len(selected) and len(selected)<=K and
            all(v<=2 for v in Counter(pool[i].topic for i in selected).values()) and
            sum(pool[i].minutes for i in selected)<=budget and
            not any(set(c)<=ss for c in forbidden))
def complete_ok(sel,pool,forbidden,budget):
    return len(sel)==K and partial_ok(sel,pool,forbidden,budget)

def score(sel,priorities):return sum(priorities[i] for i in sel)
def greedy(pool,forbidden,budget,priorities,feasible=None):
    selected=[]
    for step in range(K):
        available=sorted(set(range(N))-set(selected),key=lambda i:(-priorities[i],i))
        candidates=[]
        for i in available:
            next_sel=selected+[i]
            if not partial_ok(next_sel,pool,forbidden,budget):continue
            if feasible is not None and not any(set(next_sel)<=set(q) for q in feasible):continue
            candidates.append(i)
        if not candidates:return selected
        selected.append(candidates[0])
    return selected

def exact_plan(feasible,priorities,fixed=()):
    fixed=set(fixed)
    plans=[p for p in feasible if fixed<=set(p)]
    if not plans:return None
    return max(plans,key=lambda q:(score(q,priorities),tuple(-i for i in q)))

def run():
    records=[];fails=0;feas_gaps=[];partial_gaps=[];adaptive_pass=0;adaptive_deadends=0;first=None
    for seed in range(128):
        pool,forbidden,budget,witness=make(seed)
        all_plans=[p for p in combinations(range(N),K) if complete_ok(p,pool,forbidden,budget)]
        assert witness in all_plans
        base={i.id:i.priority for i in pool}
        optimal=exact_plan(all_plans,base)
        g=greedy(pool,forbidden,budget,base)
        safe=greedy(pool,forbidden,budget,base,all_plans)
        assert complete_ok(safe,pool,forbidden,budget)
        opt_score=score(optimal,base)
        d={'seed':seed,'feasible_plans':len(all_plans),'partial_greedy':g,'lookahead':safe,
           'optimal':optimal,'optimal_score':opt_score,'lookahead_score':score(safe,base)}
        feas_gaps.append(opt_score-score(safe,base))
        if len(g)!=K:
            fails+=1
            if first is None:
                first={'seed':seed,'pool':[i.__dict__ for i in pool],'budget':budget,'conflicts':sorted(forbidden),
                       'witness':witness,'greedy':g,'full_optimal':optimal,'lookahead':safe}
        else:
            assert complete_ok(g,pool,forbidden,budget)
            partial_gaps.append(opt_score-score(g,base))
        # Synthetic objective changes each round, not derived from learner answers.
        # Select only from exact feasible full plan, keep all administered choices fixed.
        selected=[]; rng=Random(seed^20270102)
        for t in range(K):
            priorities={i:base[i]+rng.randint(-20,20) for i in base}
            plan=exact_plan(all_plans,priorities,selected)
            assert plan is not None and set(selected)<=set(plan)
            next_choice=max(set(plan)-set(selected),key=lambda i:(priorities[i],-i))
            selected.append(next_choice)
            assert any(set(selected)<=set(p) for p in all_plans)
        assert complete_ok(selected,pool,forbidden,budget)
        adaptive_pass+=1
        # Hard constraints can change, eliminating all completions; report not silently relax.
        # Ban all remaining items after a partial completion to make infeasibility explicit.
        fixed=selected[:2];changed=[p for p in all_plans if set(p)<=set(fixed)]
        if exact_plan(changed,base,fixed) is None:adaptive_deadends+=1
        d['adaptive_selection']=selected
        records.append(d)
    def gap_stat(gaps):return {'count':len(gaps),'suboptimal':sum(v>0 for v in gaps),'mean_gap':statistics.mean(gaps),'max_gap':max(gaps)}
    return {'scope':'synthetic 12 items, exact 6 item assembly, no human/IRT estimates',
            'seed_cases':128,'partial_greedy_deadends':fails,'lookahead_feasible':128,
            'lookahead_gap':gap_stat(feas_gaps),'successful_partial_greedy_gap':gap_stat(partial_gaps),
            'adaptive_objective_changes_full_feasible':adaptive_pass,'explicit_infeasible_after_pool_removal':adaptive_deadends,
            'feasible_plan_count_range':[min(r['feasible_plans'] for r in records),max(r['feasible_plans'] for r in records)],
            'first_greedy_failure':first}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.output:a.output.write_text(data)
    else:print(data,end='')
