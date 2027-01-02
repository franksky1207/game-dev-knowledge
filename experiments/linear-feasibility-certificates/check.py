from fractions import Fraction as F
from scipy.optimize import linprog
from scipy.optimize._highspy import _core
import scipy
import json

def valid_certificate(A,b,y):
    return (len(A)==len(b)==len(y) and all(v>=0 for v in y)
            and all(sum(y[i]*A[i][j] for i in range(len(A)))==0 for j in range(len(A[0])))
            and sum(v*w for v,w in zip(y,b))<0)

def valid_solution(A,b,x,integer=False):
    return (all(sum(v*w for v,w in zip(row,x))<=rhs for row,rhs in zip(A,b))
            and (not integer or all(v.denominator==1 for v in x)))

def model(exp,scale,feasible=False):
    eps=F(1,10**exp)
    A=[[F(scale)],[-F(1)]]
    b=[scale*(1+eps if feasible else 1-eps),-F(1)]
    cert=[F(1,scale),F(1)]
    return A,b,cert

def main():
    out={'scipy':scipy.__version__,'highs':'.'.join(str(getattr(_core,'HIGHS_VERSION_'+x)) for x in ('MAJOR','MINOR','PATCH')),'cases':[]}
    for exp in (5,6,7,8,9,10,11,16,17,18):
        for scale in (1,1000,1000000):
            for tol in (1e-7,1e-10):
                A,b,y=model(exp,scale)
                assert valid_certificate(A,b,y)
                assert not valid_certificate(A,b,[y[0],y[1]+F(1,1000)])
                assert not valid_certificate(A,b,[-i for i in y])
                Af=[[float(v) for v in row] for row in A]; bf=[float(v) for v in b]
                r=linprog([0],A_ub=Af,b_ub=bf,bounds=[(None,None)],method='highs',options={'primal_feasibility_tolerance':tol})
                exact_binary_b=list(map(F,bf))
                exact_binary_A=[list(map(F,row)) for row in Af]
                out['cases'].append({'exp':exp,'scale':scale,'tolerance':tol,
                    'solver_status':r.status,'authored_certificate_valid':True,
                    'binary_certificate_valid':valid_certificate(exact_binary_A,exact_binary_b,y),
                    'returned_authored_valid':None if r.x is None else valid_solution(A,b,list(map(F,r.x))),
                    'normalized_max_violation':None if r.x is None else str(max(F(),*( (sum(v*w for v,w in zip(row,map(F,r.x)))-rhs)/max(abs(v) for v in row) for row,rhs in zip(A,b))))})
    out['summary']={}
    for tol in (1e-7,1e-10):
        for scale in (1,1000,1000000):
            cases=[r for r in out['cases'] if r['scale']==scale and r['tolerance']==tol]
            out['summary'][f'{scale},{tol}']={
               'solver_status_0_exponents':[r['exp'] for r in cases if r['solver_status']==0],
               'authored_infeasible_but_binary_feasible':[r['exp'] for r in cases if not r['binary_certificate_valid']]}
    A,b,y=model(8,1,True)
    assert not valid_certificate(A,b,y)
    assert valid_solution(A,b,[F(1)])
    out['feasible_control']={'false_certificate_rejected':True,'exact_witness':True,'solver_status':linprog([0],A_ub=[[1],[-1]],b_ub=[float(b[0]),-1],bounds=[(None,None)],method='highs').status}
    # 2x=1, x constrained to integer (no integer solution) vs LP feasible.
    A=[[F(2)],[-F(2)]]; b=[F(1),-F(1)]
    lp=linprog([0],A_ub=[[2],[-2]],b_ub=[1,-1],bounds=[(None,None)],method='highs')
    mip=linprog([0],A_ub=[[2],[-2]],b_ub=[1,-1],bounds=[(None,None)],method='highs',integrality=[1])
    assert valid_solution(A,b,[F(1,2)]) and not valid_solution(A,b,[F(1,2)],integer=True)
    out['integer_vs_real']={'LP_status':lp.status,'LP_witness':str(F(float(lp.x[0]))),'MIP_status':mip.status,'LP_farkas_certificate_possible':False,'integer_reason':'2x even, cannot equal 1'}
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
