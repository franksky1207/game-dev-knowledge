import sympy as S
import mpmath as M
import cmath
import json
z,w=S.symbols('z w'); p,q=S.symbols('p q',positive=True)
def main():
    out={'sympy':S.__version__,'mpmath':M.__version__,'forced_simplifications':[]}
    cases=[
        ('sqrt_square',S.sqrt(z**2),S.powdenest(S.sqrt(z**2),force=True),{z:-1}),
        ('sqrt_product',S.sqrt(z)*S.sqrt(w),S.powsimp(S.sqrt(z)*S.sqrt(w),force=True),{z:-1,w:-1}),
        ('expand_log',S.log(z*w),S.expand_log(S.log(z*w),force=True),{z:-1,w:-1}),
        ('combine_log',S.log(z)+S.log(w),S.logcombine(S.log(z)+S.log(w),force=True),{z:-1,w:-1}),
    ]
    for name,l,r,witness in cases:
        a=S.simplify(l.subs(witness,simultaneous=True));b=S.simplify(r.subs(witness,simultaneous=True))
        assert S.simplify(a-b)!=0
        out['forced_simplifications'].append({'name':name,'original':str(l),'forced':str(r),'witness_original':str(a),'witness_forced':str(b)})
    out['assumptions']={'sqrt_general':str(S.sqrt(z**2)),
        'sqrt_refine_real':str(S.refine(S.sqrt(z**2),S.Q.real(z))),
        'sqrt_refine_positive':str(S.refine(S.sqrt(z**2),S.Q.positive(z))),
        'sqrt_refine_negative':str(S.refine(S.sqrt(z**2),S.Q.negative(z))),
        'log_expand_positive':str(S.expand_log(S.log(p*q)))}
    principal=S.expand_complex(S.Pow(-8,S.Rational(1,3),evaluate=False))
    real=S.real_root(-8,3)
    assert S.simplify(principal**3+8)==0 and real**3==-8 and principal!=real
    out['cube_root']={'principal':str(principal),'real':str(real),'principal_squared':str(S.expand_complex(principal**2)),
                      'real_squared':str(real**2)}
    out['inverse_trig']={name:{'input':str(t),'composed':str(fn(t))}
       for name,t,fn in [('asin_sin',3*S.pi/4,lambda v:S.asin(S.sin(v))),
                         ('acos_cos',5*S.pi/4,lambda v:S.acos(S.cos(v))),
                         ('atan_tan',3*S.pi/4,lambda v:S.atan(S.tan(v)))]}
    assert S.asin(S.sin(3*S.pi/4))==S.pi/4
    out['principal_log_exp']={'input':str(2*S.pi*S.I),'output':str(S.log(S.exp(2*S.pi*S.I)))}
    with M.workdps(80):
        out['cuts']=[]
        for exponent in [4,12,30,50]:
            e=M.mpf(10)**(-exponent);z1=M.mpc(-1,e);z2=M.mpc(-1,-e)
            observed=M.im(M.log(z1)-M.log(z2));analytic=2*(M.pi-M.atan(e))
            assert M.almosteq(observed,analytic)
            out['cuts'].append({'epsilon':M.nstr(e,5),
                'input_distance':M.nstr(abs(z1-z2),15),'log_difference_abs':M.nstr(abs(M.log(z1)-M.log(z2)),25),
                'sqrt_difference_abs':M.nstr(abs(M.sqrt(z1)-M.sqrt(z2)),25),
                'log_jump_matches_analytic':True})
    out['exact_negative_real_axis_cmath_signed_zero_observation']={
        'upper':str(cmath.log(complex(-1.0,+0.0))),'lower':str(cmath.log(complex(-1.0,-0.0)))}
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
