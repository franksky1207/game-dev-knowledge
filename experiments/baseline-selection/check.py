from fractions import Fraction as F
from itertools import product
from scipy.stats import linregress
import scipy
import json
def mean(x):return F(sum(x),len(x))
def cov(a,b):
    ma=mean(a);mb=mean(b)
    return mean([(x-ma)*(y-mb) for x,y in zip(a,b)])
def data(err):
    return [{'stable':t,'pre':t+u,'post':t+v,'independent_pre':t+w} for t,u,v,w in product((-1,1),(-err,err),(-err,err),(-err,err))]
def summary(rows):
    a=[r['pre'] for r in rows]; b=[r['post'] for r in rows]; c=[r['independent_pre'] for r in rows]
    return {'rows':len(rows),'true_mean':mean([r['stable'] for r in rows]),'baseline_mean':mean(a),'followup_mean':mean(b),
        'mean_gain':mean([y-x for x,y in zip(a,b)]),'gain_from_independent_baseline':mean([y-x for x,y in zip(c,b)])}
def main():
    out={'scipy':scipy.__version__,'models':[]}
    for err in (F(1,2),F(1),F(2)):
        rows=data(err)
        a=[r['pre'] for r in rows]; b=[r['post'] for r in rows]
        y=[q-p for p,q in zip(a,b)]
        slope=cov(a,y)/cov(a,a)
        observed=linregress(list(map(float,a)),list(map(float,y))).slope
        assert slope==-err**2/(1+err**2) and abs(float(slope)-observed)<1e-12
        lo=[r for r in rows if r['pre']==min(a)]; high=[r for r in rows if r['pre']==max(a)]
        out['models'].append({'measurement_error_amplitude':err,'full':summary(rows),'lowest_pre':summary(lo),'highest_pre':summary(high),
                              'cov_pre_gain':cov(a,y),'gain_regression_slope_exact':slope,'scipy_slope':observed})
        assert summary(lo)['mean_gain']==err and summary(high)['mean_gain']==-err
        assert summary(lo)['gain_from_independent_baseline']==0
    rows=data(F(1))
    selected=[r for r in rows if r['pre']<=0]
    # Exact within-selected balanced independent random assignment (two countermodels of same population).
    assigned=[dict(r,arm=a) for r in selected for a in (0,1)]
    c=summary([r for r in assigned if r['arm']==0]);t=summary([r for r in assigned if r['arm']==1])
    out['low_baseline_selection_no_effect']={'eligible':len(selected),'control_mean_gain':c['mean_gain'],'treated_mean_gain':t['mean_gain'],
      'difference_in_gains':t['mean_gain']-c['mean_gain'],'independent_baseline_gain':c['gain_from_independent_baseline']}
    treated_effect=[dict(r,post=r['post']+F(1,2)) for r in assigned if r['arm']==1]
    out['same_randomization_known_half_point_effect']={'control_gain':c['mean_gain'],'treatment_gain':summary(treated_effect)['mean_gain'],'difference':summary(treated_effect)['mean_gain']-c['mean_gain']}
    print(json.dumps(out,indent=2,default=str))
if __name__=='__main__':main()
