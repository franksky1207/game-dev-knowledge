#!/usr/bin/env python3
"""Deterministic synthetic assessment diagnostics; standard library only."""
import argparse,json,math,statistics
from fractions import Fraction
from pathlib import Path

def ratio(k,n):return Fraction(k,n)

def raw(groups):return ratio(sum(k for k,n in groups),sum(n for k,n in groups))
def standard(groups,weights):
    return sum(w*ratio(k,n) for w,(k,n) in zip(weights,groups))

def mh_or(a,b):
    # Mantel-Haenszel common odds ratio orientation group A / group B.
    num=Fraction();den=Fraction()
    for (ak,an),(bk,bn) in zip(a,b):
        nk=an+bn
        num+=Fraction(ak*(bn-bk),nk)
        den+=Fraction((an-ak)*bk,nk)
    if not den:return None
    return num/den

def wilson(k,n,z=1.959963984540054):
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d
    m=z*((p*(1-p)/n+z*z/(4*n*n))**.5)/d
    return c-m,c+m

def pairing(a,b):
    return {'A_within_stratum_rate':[float(ratio(*v)) for v in a],
            'B_within_stratum_rate':[float(ratio(*v)) for v in b],
            'A_counts':a,'B_counts':b,'A_raw':float(raw(a)),'B_raw':float(raw(b)),
            'A_standardized':float(standard(a,[Fraction(1,2)]*2)),
            'B_standardized':float(standard(b,[Fraction(1,2)]*2)),
            'MH_OR_A_over_B':float(mh_or(a,b))}

def correlated(rest,item):
    overall=[r+x for r,x in zip(rest,item)]
    def safe_corr(a,b):
        if len(set(a))<2 or len(set(b))<2:return None
        return statistics.correlation(a,b)
    return {'facility':statistics.mean(item),'item_rest':safe_corr(item,rest),'item_total':safe_corr(item,overall)}

def logistic(x):return 1/(1+math.exp(-x))
def information(a,b,theta):
    p=logistic(a*(theta-b));return p,a*a*p*(1-p)

def run():
    # Identical per-level behavior, different cohort composition.
    pair1=pairing([(240,800),(160,200)],[(60,200),(640,800)])
    assert math.isclose(pair1['A_raw'],.4) and math.isclose(pair1['B_raw'],.7)
    assert pair1['A_standardized']==pair1['B_standardized']==.55
    assert pair1['MH_OR_A_over_B']==1
    # A harder in each stratum; different mix reverses apparent ordering.
    pair2=pairing([(25,100),(675,900)],[(315,900),(85,100)])
    assert pair2['A_raw']>.6 and pair2['B_raw']<.5
    assert pair2['A_standardized']<pair2['B_standardized']
    # Exact balanced contingency, no random sample required.
    rest=[];independent=[]; positive=[]
    for r in range(5):
        for i in range(20):
            rest.append(r);independent.append(i<10)
            positive.append(i<2+4*r)
    independent=[int(x) for x in independent]
    positive=[int(x) for x in positive]
    negative=[1-x for x in positive]
    own={'independent_random_like':correlated(rest,independent),
         'positive':correlated(rest,positive),
         'reversed_answer_key':correlated(rest,negative),
         'all_correct':correlated(rest,[1]*len(rest))}
    assert own['independent_random_like']['item_rest']==0
    assert math.isclose(own['independent_random_like']['item_total'],1/3)
    assert own['positive']['item_rest']>0 and own['reversed_answer_key']['item_rest']<0
    assert own['all_correct']['item_rest'] is None
    cis={f'{k}/{n}':wilson(k,n) for k,n in [(9,10),(90,100),(900,1000)]}
    for l,h in cis.values():assert l<=.9<=h
    # Same difficulty (b=0) at mean theta, differing slope/information.
    curves={str(a):[{ 'theta':theta,'probability':p,'information':v}
                       for theta in [-2,-1,0,1,2]
                       for p,v in [information(a,0,theta)]]
            for a in [.5,1,2]}
    # Common scale ambiguity: theta and b can both shift, scale can trade with a.
    ident=0
    for theta in [-2,-1,0,1,2]:
        for b in [-1,0,1]:
            for a in [.5,1,2]:
                p=logistic(a*(theta-b))
                assert math.isclose(p,logistic(a*((theta+4)-(b+4))),rel_tol=1e-12)
                assert math.isclose(p,logistic(a/3*((theta*3)-(b*3))),rel_tol=1e-12)
                ident+=1
    return {'scope':'synthetic counts and 2PL mathematical illustrations; no human data/model fit',
            'same_item_different_composition':pair1,'reversed_raw_version_order':pair2,
            'part_whole_correlation':own,'wilson_95pct_intervals':cis,'2PL_hypothetical_curves':curves,
            '2PL_scale_shift_invariance_cases':ident}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.output:a.output.write_text(data)
    else:print(data,end='')
