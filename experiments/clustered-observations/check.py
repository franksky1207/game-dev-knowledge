from fractions import Fraction as F
from itertools import product
import numpy as np
from scipy.stats import bootstrap
import scipy
import json
def theoretical(k,m):
    # Independent cluster effect ±2 and independent within-cluster effect ±1.
    true=F(4,k)+F(1,k*m); naive=F(5,k*m)
    return dict(k=k,m=m,true_mean_variance=str(true),naive_iid_mean_variance=str(naive),design_effect=str(true/naive),effective_n_under_this_model=str(F(k*m)/(true/naive)))
def exact_small(k,m):
    N=k+k*m
    v=sum(sum(2*m*signs[i] for i in range(k))+sum(signs[k:]) for signs in product((-1,1),repeat=N))
    assert v==0
    var=F(sum((sum(2*m*signs[i] for i in range(k))+sum(signs[k:]))**2 for signs in product((-1,1),repeat=N)),2**N*(k*m)**2)
    return var,2**N
def boot(data,stat,paired=False):
    b=bootstrap(data,stat,paired=paired,method='percentile',n_resamples=4096,rng=np.random.default_rng(13279))
    return {'se_of_bootstrap_distribution':float(b.standard_error),'percentile_95':[float(b.confidence_interval.low),float(b.confidence_interval.high)]}
def difference(a,b,axis=-1):return np.mean(b-a,axis=axis)
def main():
    out={'scipy':scipy.__version__,'numpy':np.__version__,'theoretical':[]}
    for k,m in [(3,2),(8,1),(8,5),(8,20),(8,100),(40,20)]:
        row=theoretical(k,m)
        if (k,m)==(3,2):
            var,N=exact_small(k,m);assert var==F(row['true_mean_variance']);row['exact_sign_enumerations']=N
        out['theoretical'].append(row)
    # one balanced illustrative realized data set, not repeated trials/coverage study
    means=np.array([-2]*4+[2]*4)
    residuals=np.array([-1,1]*10)
    data=means[:,None]+residuals[None,:]
    assert data.shape==(8,20) and data.mean()==0
    out['illustrative_bootstrap']={'same_data_mean':float(data.mean()),'naive_rows':boot((data.ravel(),),np.mean),
                                  'whole_cluster_means':boot((data.mean(axis=1),),np.mean)}
    a=means.astype(float); b=a+np.array([.4,.6]*4)
    out['paired_bootstrap']={'same_observed_mean_difference':float(np.mean(b-a)),
                            'paired':boot((a,b),difference,True),'independent':boot((a,b),difference,False)}
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
