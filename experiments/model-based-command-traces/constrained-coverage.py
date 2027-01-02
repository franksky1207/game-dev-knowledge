#!/usr/bin/env python3
"""Small synthetic constrained covering suites. No external packages, no real product."""
from itertools import combinations, product
import json
import platform

AXES = {'layout': ('portrait','short','desktop'), 'input': ('touch','keyboard','pointer'),
        'scene': ('overview','activity','result'), 'network': ('online','offline'),
        'release': ('current','old'), 'density': ('empty','normal','many')}
KEYS=tuple(AXES)
FULL=list(product(*AXES.values()))
INDEX={k:i for i,k in enumerate(KEYS)}

def legal(r):
    # Toy supported device/scene compatibility; not assertions about actual devices.
    return not ((r[0]=='desktop' and r[1]=='touch') or (r[0]=='portrait' and r[1]=='pointer') or
                (r[2]=='result' and r[5]=='empty') or
                (r[3]=='offline' and r[4]=='old' and r[5]=='empty'))

LEGAL=[r for r in FULL if legal(r)]
PAIR_GROUPS=list(combinations(range(len(KEYS)),2))
TRIPLE_GROUPS=list(combinations(range(len(KEYS)),3))
RISK_GROUPS=[tuple(INDEX[x] for x in ('layout','input','density')),
             tuple(INDEX[x] for x in ('scene','network','release'))]

def proj(r,groups):
    return {(g,tuple(r[i] for i in g)) for g in groups}

def feasible(rows,groups):
    return set().union(*(proj(r,groups) for r in rows)) if rows else set()

def build(rows,groups,seed=()):
    target=feasible(rows,groups)
    assert all(r in rows for r in seed)
    uncovered=target-feasible(seed,groups)
    cases=list(seed)
    projections={r:proj(r,groups) for r in rows}
    # Greedy set cover, deterministic ties by input order, not claimed optimal.
    while uncovered:
        chosen=max(rows,key=lambda r:len(projections[r]&uncovered))
        count=len(projections[chosen]&uncovered)
        assert count>0
        uncovered-=projections[chosen]
        cases.append(chosen)
    assert len(cases)==len(set(cases))
    return cases

def verify(rows,groups):
    # Separately enumerate each group-value assignment, determine an extension to a legal full row,
    # then count rows matching the assignment. No assumption that every value tuple is feasible.
    coverage={}
    missed=[]
    by_group={}
    for g in groups:
        total=0; covered=0
        for values in product(*(AXES[KEYS[i]] for i in g)):
            if not any(all(r[i]==v for i,v in zip(g,values)) for r in LEGAL):
                continue
            total+=1
            if any(all(r[i]==v for i,v in zip(g,values)) for r in rows):
                covered+=1
            else:
                missed.append({'parameters':[KEYS[i] for i in g], 'values':values})
        coverage[','.join(KEYS[i] for i in g)]={'covered':covered,'feasible':total}
        by_group[g]=total
    return {'covered':sum(x['covered'] for x in coverage.values()),
            'feasible':sum(x['feasible'] for x in coverage.values()),
            'lower_bound_rows':max(by_group.values()), 'missed':missed}

# Deliberate fault signatures declared before generation; each returns visibly invalid state.
FAULTS={
    'one_factor_many':{'density':'many'},
    'two_factors_short_keyboard':{'layout':'short','input':'keyboard'},
    'three_factors_portrait_touch_many':{'layout':'portrait','input':'touch','density':'many'},
    'three_factors_offline_old_activity':{'network':'offline','release':'old','scene':'activity'},
    'three_other_short_pointer_result':{'layout':'short','input':'pointer','scene':'result'},
    'four_factors_old_offline_keyboard_result':{'release':'old','network':'offline','input':'keyboard','scene':'result'},
    'four_other_portrait_keyboard_activity_many':{'layout':'portrait','input':'keyboard','scene':'activity','density':'many'},
}

def candidate_response(row,fault=None):
    if not legal(row): return {'kind':'reject','changes':0}
    attrs=dict(zip(KEYS,row))
    failed=fault is not None and all(attrs[k]==v for k,v in FAULTS[fault].items())
    return {'kind':'accept','changes':2 if failed else 1}

# The oracle is separate from the generated coverage: valid action exactly once, invalid action cannot mutate.
def oracle(response,valid):
    return response==({'kind':'accept','changes':1} if valid else {'kind':'reject','changes':0})

def assess(rows):
    assert all(legal(r) for r in rows)
    assert all(oracle(candidate_response(r),True) for r in rows)
    pair=verify(rows,PAIR_GROUPS); triple=verify(rows,TRIPLE_GROUPS); risks=verify(rows,RISK_GROUPS)
    return {'rows':len(rows),'pair':{k:v for k,v in pair.items() if k!='missed'},
            'triple':{k:v for k,v in triple.items() if k!='missed'},
            'risk_triples':{k:v for k,v in risks.items() if k!='missed'},
            'first_uncovered_pair':pair['missed'][:1],
            'first_uncovered_triple':triple['missed'][:1],
            'faults_detected':{f:sum(not oracle(candidate_response(r,f),True) for r in rows) for f in FAULTS},
            'cases':[dict(zip(KEYS,r)) for r in rows]}

def main():
    unconstrained=build(FULL,PAIR_GROUPS)
    after_filter=[r for r in unconstrained if legal(r)]
    pairs=build(LEGAL,PAIR_GROUPS)
    mixed=build(LEGAL,PAIR_GROUPS+RISK_GROUPS,seed=tuple(pairs))
    triples=build(LEGAL,TRIPLE_GROUPS)
    assert verify(pairs,PAIR_GROUPS)['covered']==verify(pairs,PAIR_GROUPS)['feasible']
    assert verify(mixed,RISK_GROUPS)['covered']==verify(mixed,RISK_GROUPS)['feasible']
    assert verify(triples,TRIPLE_GROUPS)['covered']==verify(triples,TRIPLE_GROUPS)['feasible']
    assert verify(after_filter,PAIR_GROUPS)['missed']
    # Keep two explicit high-risk known regression anchors beyond t=3, even if a generated array misses them.
    witnesses=[]
    for f in ['four_factors_old_offline_keyboard_result','four_other_portrait_keyboard_activity_many']:
        witness=next(r for r in LEGAL if not oracle(candidate_response(r,f),True))
        witnesses.append(witness)
    anchored=build(LEGAL,PAIR_GROUPS+RISK_GROUPS,seed=tuple(dict.fromkeys(mixed+witnesses)))
    invalid=[r for r in FULL if not legal(r)]
    negative={f:sum(not oracle(candidate_response(r,f),False) for r in invalid) for f in FAULTS}
    assert not any(negative.values())
    outputs={k:assess(v) for k,v in [('unconstrained_then_filter',after_filter),('feasible_pairs',pairs),
                                    ('pairs_plus_risk_groups',mixed),('all_feasible_triples',triples),
                                    ('mixed_plus_known_anchors',anchored),('exhaustive_legal',LEGAL)]}
    outputs['exhaustive_legal'].pop('cases')
    # Retrospective diagnostic, not a held-out validation: materialize one uncovered legal triple
    # as a pure interaction fault and prove that the independent policy oracle would detect it.
    missing=verify(pairs,TRIPLE_GROUPS)['missed'][0]
    FAULTS['posthoc_uncovered_triple']=dict(zip(missing['parameters'],missing['values']))
    diagnostic={k:sum(not oracle(candidate_response(r,'posthoc_uncovered_triple'),True) for r in v)
                for k,v in [('pairs',pairs),('mixed',mixed),('triples',triples),('exhaustive',LEGAL)]}
    del FAULTS['posthoc_uncovered_triple']
    assert diagnostic['pairs']==0 and diagnostic['triples']>0
    print(json.dumps({'python':platform.python_version(),'axes':AXES,'cartesian':len(FULL),'legal':len(LEGAL),
                      'unconstrained_generated_rows':len(unconstrained),'invalid_count':len(invalid),
                      'invalid_are_rejected_without_mutation':sum(oracle(candidate_response(r),False) for r in invalid),
                      'fault_signatures':FAULTS, 'retrospective_uncovered_triple':{'signature':missing,'detected':diagnostic}, 'results':outputs},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
