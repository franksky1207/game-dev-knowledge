from fractions import Fraction as F
from itertools import product
import numpy as np
import json

def mean(xs):return F(sum(xs),len(xs))
def var(xs):return mean([(x-mean(xs))**2 for x in xs])
def alpha(rows):
    n=len(rows[0]); v=var([sum(r) for r in rows])
    if not v:return None
    return F(n,n-1)*(1-sum(var(list(c)) for c in zip(*rows))/v)
def cross_check(rows):
    C=np.cov(np.array(rows),rowvar=False,bias=True)
    n=C.shape[0]
    return float(n/(n-1)*(1-np.trace(C)/C.sum())),int(np.linalg.matrix_rank(C))
def icc(A):
    n,k=len(A),len(A[0])
    person=[mean(r) for r in A]; raters=[mean(list(c)) for c in zip(*A)]; overall=mean(person)
    ms_p=k*sum((x-overall)**2 for x in person)/(n-1)
    ms_r=n*sum((x-overall)**2 for x in raters)/(k-1)
    ms_e=sum((A[i][j]-person[i]-raters[j]+overall)**2 for i in range(n) for j in range(k))/((n-1)*(k-1))
    return {'MS_person':str(ms_p),'MS_rater':str(ms_r),'MS_residual':str(ms_e),
        'ICC_consistency_single':str((ms_p-ms_e)/(ms_p+(k-1)*ms_e)),
        'ICC_absolute_single':str((ms_p-ms_e)/(ms_p+(k-1)*ms_e+k*(ms_r-ms_e)/n))}

def g_coeff(ni,nr):
    vP=F(4); rel=F(4,ni)+F(1,nr)+F(1,ni*nr)
    ab=rel+F(9,ni)+F(4,nr)+F(1,ni*nr)
    return {'relative_error_variance':str(rel),'absolute_error_variance':str(ab),
             'G_relative':str(vP/(vP+rel)),'Phi_absolute':str(vP/(vP+ab))}
def enumerate_variances(ni,nr):
    # Independent equiprobable signs for each separately sampled component.
    # Composite score scaled by ni*nr for cheapest exact enumeration.
    relative_coeffs=[2*nr]*ni+[ni]*nr+[1]*(ni*nr)
    absolute_coeffs=[3*nr]*ni+[2*ni]*nr+[1]*(ni*nr)
    coeffs=relative_coeffs+absolute_coeffs; div=(ni*nr)**2
    relSq=absSq=0;count=0
    for signs in product((-1,1),repeat=len(coeffs)):
        rel=sum(v*s for v,s in zip(relative_coeffs,signs))
        ab=rel+sum(v*s for v,s in zip(absolute_coeffs,signs[len(relative_coeffs):]))
        relSq+=rel**2;absSq+=ab**2;count+=1
    return F(relSq,count*div),F(absSq,count*div),count
def main():
    contexts=list(product((-1,1),repeat=2))
    model1=[[a]*8 for a,b in contexts]
    model2=[[a]*4+[b]*4 for a,b in contexts]
    out={'numpy':np.__version__,'alpha':{},
         'scoring_agreement':{'Pearson':float(np.corrcoef([1,2,3,4],[4,5,6,7])[0,1]),'mean_offset':3,
                             'pass_counts_at_3':[2,4],**icc([[i,i+3] for i in range(1,5)])},
         'generalizability':{}}
    for name,rows in [('all_A_duplicate',model1),('two_independent_dimensions',model2)]:
        q=alpha(rows); a,rank=cross_check(rows)
        assert abs(float(q)-a)<1e-12
        out['alpha'][name]={'alpha':str(q),'covariance_rank':rank,'correlation_total_with_target_B':float(np.corrcoef([sum(r) for r in rows],[b for a,b in contexts])[0,1])}
    out['alpha']['constant_total_undefined']=alpha([[0,1],[1,0]])
    for ni,nr in [(1,1),(2,1),(1,2),(2,2),(4,1),(1,4),(4,2)]:
        v=g_coeff(ni,nr)
        if ni<=2 and nr<=2:
            rel,ab,N=enumerate_variances(ni,nr)
            assert rel==F(v['relative_error_variance']) and ab==F(v['absolute_error_variance'])
            v['enumerated_sign_scenarios']=N
        out['generalizability'][f'{ni}_items_{nr}_raters']=v
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
