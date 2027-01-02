from fractions import Fraction as F
import numpy as np
import scipy
from scipy.linalg import solve
import warnings,json

def gauss(A,b):
    n=len(b);M=[list(row)+[rhs] for row,rhs in zip(A,b)]
    for i in range(n):
        p=max(range(i,n),key=lambda j:abs(M[j][i]))
        if M[p][i]==0:return None
        M[i],M[p]=M[p],M[i];q=M[i][i];M[i]=[v/q for v in M[i]]
        for j in range(n):
            if i==j:continue
            q=M[j][i];M[j]=[a-q*c for a,c in zip(M[j],M[i])]
    x=[r[-1] for r in M]
    assert [sum(a*y for a,y in zip(row,x)) for row in A]==b
    return x
def infnorm(x):return max(abs(v) for v in x)
def compare(n):
    A=[[F(1,i+j+1) for j in range(n)] for i in range(n)]
    b=[sum(r) for r in A];expected=[F(1)]*n
    assert gauss(A,b)==expected
    Af=np.array(A,dtype=float);bf=np.array(b,dtype=float)
    Ab=[[F(v) for v in r] for r in Af];bb=list(map(F,bf));exact_binary=gauss(Ab,bb)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        xf=solve(Af,bf)
    xfb=list(map(F,xf))
    rb=[y-sum(a*x for a,x in zip(row,xfb)) for row,y in zip(Ab,bb)]
    denom=infnorm(bb)+max(sum(abs(v) for v in row) for row in Ab)*infnorm(xfb)
    return {'n':n,'numpy_cond2_estimate':float(np.linalg.cond(Af)),
            'original_forward_error_inf':float(infnorm([p-q for p,q in zip(xfb,expected)])),
            'binary_input_shift_inf':float(infnorm([p-q for p,q in zip(exact_binary,expected)])),
            'solver_vs_exact_binary_forward_error_inf':float(infnorm([p-q for p,q in zip(xfb,exact_binary)])),
            'binary_exact_residual_inf':float(infnorm(rb)),
            'float_residual_inf':float(np.linalg.norm(bf-Af@xf,ord=np.inf)),
            'normwise_backward_error_binary':float(infnorm(rb)/denom),
            'warning_classes':[type(w.message).__name__ for w in ws]}
def main():
    out={'numpy':np.__version__,'scipy':scipy.__version__,'hilbert':[compare(n) for n in (3,5,8,10,12)],
      'rank':[]}
    for exp in (8,10,12,14,15,16,17,18):
        delta=F(1,10**exp)
        A=[[F(1),F(1)],[F(1),1+delta]];Af=np.array(A,dtype=float)
        exact_det=A[1][1]-1;binary_det=F(Af[1,1])-1
        out['rank'].append({'exp':exp,'authored_det':str(exact_det),'binary_det':str(binary_det),
          'numeric_rank_default':int(np.linalg.matrix_rank(Af)),'numeric_rank_tol_zero':int(np.linalg.matrix_rank(Af,tol=0)),
          'singular_values':np.linalg.svd(Af,compute_uv=False).tolist()})
    delta=F(1,10**10);A=[[F(1),F(1)],[F(1),1+delta]]
    b=[F(2),F(2)+F(3,2)*delta];x=gauss(A,b)
    assert x==[F(1,2),F(3,2)]
    Af=np.array(A,dtype=float);bf=np.array(b,dtype=float)
    out['perturbed_rhs']={'delta':str(delta),'exact_target':[str(v) for v in x],'fits':[]}
    for rcond in (None,1e-8):
        x,r,rank,s=np.linalg.lstsq(Af,bf,rcond=rcond)
        out['perturbed_rhs']['fits'].append({'rcond':rcond,'reported_rank':int(rank),'solution':x.tolist(),'residual_inf':float(np.linalg.norm(Af@x-bf,np.inf))})
    out['rectangular_least_squares']=[]
    for exp in (4,6,8,10):
        d=F(1,10**exp); A=[[F(1),1+d*i] for i in range(6)]
        b=[2*r[0]-r[1] for r in A]; af=np.array(A,dtype=float);bf=np.array(b,dtype=float)
        true=np.array([2.,-1.]); g=af.T@af
        x_lsq,_,rank,_=np.linalg.lstsq(af,bf,rcond=None)
        try:
            xn=np.linalg.solve(g,af.T@bf)
            normal={'solution':xn.tolist(),'forward_error_inf':float(np.linalg.norm(xn-true,np.inf))}
        except np.linalg.LinAlgError:
            normal=None
        out['rectangular_least_squares'].append({'exp':exp,'design_cond2_estimate':float(np.linalg.cond(af)),
            'normal_equation_cond2_estimate':float(np.linalg.cond(g)),'numpy_lstsq_rank':int(rank),
            'numpy_lstsq_forward_error_inf':float(np.linalg.norm(x_lsq-true,np.inf)), 'normal_equations':normal})
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
