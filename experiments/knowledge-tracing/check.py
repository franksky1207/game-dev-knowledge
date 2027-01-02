"""Synthetic two-state knowledge-tracing model, exact rationals, no student records."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
import json

def emission(state,response,g,s):
    if response is None:return F(1)
    hit=(1-s if state else g)
    return hit if response else 1-hit
def trans(before,after,t,f):
    return ((1-f if after else f) if before else (t if after else 1-t))
def forward(seq,prior,t,g,s,f):
    p=prior;likelihood=F(1)
    for r in seq:
        a=p*emission(1,r,g,s);b=(1-p)*emission(0,r,g,s)
        if a+b==0:return None,F(0)
        likelihood*=a+b
        posterior=a/(a+b)
        p=posterior*(1-f)+(1-posterior)*t
    return p,likelihood
def brute(seq,prior,t,g,s,f):
    total=F(0);mastered=F(0)
    for k in product((0,1),repeat=len(seq)+1):
        weight=prior if k[0] else 1-prior
        for i,r in enumerate(seq):
            weight*=emission(k[i],r,g,s)*trans(k[i],k[i+1],t,f)
        total+=weight;mastered+=weight*k[-1]
    return (mastered/total if total else None),total
base=(F(1,5),F(1,10),F(1,5),F(1,10),F(0))
alternate=(F(1,5),F(1,10),F(1,5),F(1,10),F(1,5))
data={}
all_sequences=list(product((0,1),repeat=6))
for name,p in [('base_no_forget',base),('alternative_forget',alternate)]:
    for seq in all_sequences:assert forward(seq,*p)==brute(seq,*p)
    ordered=sorted((forward(seq,*p)[0],seq) for seq in all_sequences if sum(seq)==4)
    data[name]={"four_correct_min":{"seq":ordered[0][1],"next_mastery":float(ordered[0][0])},"four_correct_max":{"seq":ordered[-1][1],"next_mastery":float(ordered[-1][0])}}
# Duplicate evidence produces extra update under assumptions, not proof of mastery.
p1,l1=forward([1,0,1],*base)
p2,l2=forward([1,0,1,1,1],*base)
# Missing observation: model here applies one transition per declared learning opportunity but no emission.
obs_none,lik_none=forward([None],*base)
assert lik_none==1 and obs_none==base[0]+(1-base[0])*base[1]
# Degenerate emission model: if P(correct|known)=P(correct|unknown), response distribution cannot identify states.
degenerateA=(F(1,10),F(1,20),F(1,3),F(2,3),F(0))
degenerateB=(F(9,10),F(3,4),F(1,3),F(2,3),F(1,3))
for seq in all_sequences:
    assert forward(seq,*degenerateA)[1]==forward(seq,*degenerateB)[1]
pA,llA=forward([1,0,1,0,1,1],*degenerateA)
pB,llB=forward([1,0,1,0,1,1],*degenerateB)
assert pA!=pB and llA==llB
# Same first-item hit likelihood from different prior/slip/guess combinations.
pa=(F(1,5),F(0),F(1,4),F(1,4),F(0)) # hit .35
pb=(F(1,2),F(0),F(1,10),F(2,5),F(0)) # hit .35
assert forward([1],*pa)[1]==forward([1],*pb)[1]
# Analytic test of impossible emission in the defined HMM versus treating zero likelihood as neutral.
p_zero,l_zero=forward([1],F(1,5),F(0),F(0),F(1,10),F(0))
neutralized_zero=F(1,5)*F(9,10)/(F(1,5)*F(9,10)+F(4,5))
assert p_zero==1 and neutralized_zero==F(9,49)
print(json.dumps({"zero_emission_test":{"exact_posterior":str(p_zero),"zero_as_neutral_posterior":str(neutralized_zero)},"model":"observation then transition","exact_forward_vs_exhaustive":128,
 "same_total_order_effect":data,
 "extra_duplicate_evidence":{"before":float(p1),"after":float(p2)},
 "missing_emission_but_opportunity":float(obs_none),
 "nonidentification":{"equal_likelihood_all_binary_length6":64,
  "same_example_likelihood":str(llA),"next_mastery_a":float(pA),"next_mastery_b":float(pB)},
 "one_observation_same_likelihood":{"likelihood":str(forward([1],*pa)[1]),"mastery_a":str(forward([1],*pa)[0]),"mastery_b":str(forward([1],*pb)[0])}},indent=2))
