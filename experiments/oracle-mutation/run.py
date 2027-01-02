#!/usr/bin/env python3
"""Original deterministic toy interval union oracle comparison, no dependencies."""
import itertools, json, random, sys
random.seed(317)
def implementation(items, mode='baseline'):
    xs = [(a,b) for a,b in items if b>a or (mode=='zero' and a==b)]
    if mode == 'drop-negative':
        xs = [(a,b) for a,b in xs if a>=0]
    if mode == 'equivalent-deduplicate':
        xs=list(set(xs))
    if mode != 'skip-sort':
        xs.sort()
    out=[]
    for a,b in xs:
        if mode == 'inclusive':
            b += 1
        # Canonical form merges contiguous spans into maximal intervals
        if out and (a<out[-1][1] if mode=='no-touch' else a<=out[-1][1]):
            p,q=out[-1]
            out[-1]=(p,b if mode=='nested' else max(q,b))
        else:
            out.append((a,b))
    if mode=='empty':
        out=[]
    if mode=='shift':
        out=[(a+1,b+1) for a,b in out]
    if mode=='length-double':
        return out,2*sum(b-a for a,b in out)
    if mode=='off-by-total':
        return out,sum(b-a for a,b in out)+(1 if out else 0)
    return out,sum(b-a for a,b in out)

def oracle(items):
    covered={x for a,b in items for x in range(a,b)}
    out=[]
    for x in sorted(covered):
        if out and out[-1][1]==x:
            out[-1]=(out[-1][0],x+1)
        else:
            out.append((x,x+1))
    return out,len(covered)
cases=[[],[(0,0)],[(0,5)],[(1,3),(2,4)],[(1,5),(2,3)],[(0,2),(2,4)],[(5,8),(0,1)], [(-3,0),(0,3)], [(-3,-2),(2,4)], [(0,1)]*2]
cases += [[tuple(sorted(random.choices(range(-6,7),k=2))) for _ in range(random.randint(0,7))] for _ in range(180)]
assert all(a<=b for case in cases for a,b in case)
modes=['baseline','zero','drop-negative','skip-sort','inclusive','no-touch','nested','empty','shift','length-double','off-by-total','equivalent-deduplicate']
def test(mode):
    f=lambda c:implementation(c,mode)
    failures={}
    count={}
    def check(key,truth,case):
        count[key]=count.get(key,0)+1
        if not truth and key not in failures:
            failures[key]=case
    # One representative positive input reaches both append and merge; assert only length nonnegative.
    probe= [(2,3),(2,4),(5,7)]
    check('weak',f(probe)[1]>=0,probe)
    # A deliberately sparse domain anchor, no dependence on implementation.
    for case in ([],[(0,1)],[(0,3),(1,2)]):
        check('anchor',f(case)==oracle(case),case)
    for case in cases:
        out,length=f(case)
        check('shape',all(a<b for a,b in out) and all(b<c for (_,b),(c,_) in zip(out,out[1:])) and length==sum(b-a for a,b in out),case)
        check('shuffle',f(list(reversed(case)))==(out,length),case)
        check('duplicate',f(case+case)==(out,length),case)
        check('zero',f(case+[(9,9)])==(out,length),case)
        check('translate',f([(a+8,b+8) for a,b in case])==([(a+8,b+8) for a,b in out],length),case)
        check('scale',f([(a*2,b*2) for a,b in case])==([(a*2,b*2) for a,b in out],length*2),case)
        split=[(u,v) for a,b in case for u,v in [(a,(a+b)//2),((a+b)//2,b)]]
        check('split',f(split)==(out,length),case)
        check('exact',f(case)==oracle(case),case)
    return {'first_failed_case':failures,'checks':count}
res={m:test(m) for m in modes}
assert not res['baseline']['first_failed_case']
assert not res['equivalent-deduplicate']['first_failed_case']
# Invalid MR: union length is not additive when spans overlap.
a,b=[(0,3)],[(1,4)]
invalid_mr={'left':a,'right':b,'sum_separate':implementation(a)[1]+implementation(b)[1],'union':implementation(a+b)[1]}
assert invalid_mr['sum_separate']!=invalid_mr['union']
groups={'weak':['weak'],'shape':['shape'],'anchor':['anchor'],'metamorphic':['shuffle','duplicate','zero','translate','scale','split'],'mr+shape':['shuffle','duplicate','zero','translate','scale','split','shape'],'mr+shape+anchor':['shuffle','duplicate','zero','translate','scale','split','shape','anchor'],'exact':['exact']}
summary={}
for group,checks in groups.items():
    caught=[m for m in modes[1:-1] if any(k in res[m]['first_failed_case'] for k in checks)]
    summary[group]={'caught':caught,'survived':[m for m in modes[1:-1] if m not in caught]}
# Independent length oracle: exact finite inclusion-exclusion over nonempty subsets.
# Distinct algorithm from sorted integer-cell oracle (no set of covered cells).
def inclusion_exclusion(case):
    answer=0
    for n in range(1,len(case)+1):
        for subset in itertools.combinations(case,n):
            length=max(0,min(b for a,b in subset)-max(a for a,b in subset))
            answer+=length if n%2 else -length
    return answer
def restricted_exhaustive(low,high):
    universe=[(a,b) for a in range(low,high+1) for b in range(a,high+1)]
    cases=[list(case) for n in range(4) for case in itertools.product(universe,repeat=n)]
    # compare independently calculated length with canonical oracle
    assert all(inclusion_exclusion(case)==oracle(case)[1] for case in cases)
    misses={m:{'canonical':0,'length_only':0} for m in modes}
    for case in cases:
        expected=oracle(case)
        length=inclusion_exclusion(case)
        for m in modes:
            actual=implementation(case,m)
            if actual!=expected: misses[m]['canonical']+=1
            if actual[1]!=length: misses[m]['length_only']+=1
    return {'cases':len(cases),'domain':[low,high],'max_input_spans':3,'violations':misses}
domains={'signed':restricted_exhaustive(-2,2),'nonnegative':restricted_exhaustive(0,4)}
assert domains['signed']['violations']['drop-negative']['canonical']>0
assert domains['nonnegative']['violations']['drop-negative']['canonical']==0
assert domains['signed']['violations']['no-touch']['canonical']>0
assert domains['signed']['violations']['no-touch']['length_only']==0
# Retrospective train/holdout split for a selection-proxy illustration. Costs are check counts, not timings.
train=['inclusive','nested','no-touch','skip-sort','drop-negative']
holdout=['zero','empty','shift','length-double','off-by-total']
candidate_checks=['anchor','shape','shuffle','duplicate','zero','translate','scale','split']
def detected(checkset,variants):
    return [mode for mode in variants if any(c in res[mode]['first_failed_case'] for c in checkset)]
options=[]
for n in range(1,len(candidate_checks)+1):
    for subset in itertools.combinations(candidate_checks,n):
        if len(detected(subset,train))==len(train):
            options.append((sum(res['baseline']['checks'][k] for k in subset),subset))
cost,subset=min(options)
held_detected=detected(subset,holdout)
assert list(subset)==['anchor','shuffle','split'] and held_detected==['empty','shift','length-double','off-by-total']
selection={'train_mutants':train,'holdout_mutants':holdout,'candidate_checks':candidate_checks,'minimum_cost_checks':cost,'chosen_checks':subset,
    'train_detected':detected(subset,train),'holdout_detected':held_detected,'holdout_missed':[m for m in holdout if m not in held_detected],
    'full_candidate_cost_checks':sum(res['baseline']['checks'][k] for k in candidate_checks)}
print(json.dumps({'python':sys.version.split()[0],'seed':317,'cases':len(cases),'variants':res,'comparisons':summary,'invalid_relation_counterexample':invalid_mr,'proved_equivalent_variant':'equivalent-deduplicate','restricted_exhaustive':domains,'retrospective_test_selection':selection},ensure_ascii=False,indent=2))
