#!/usr/bin/env python3
"""Sandbox experiment using already-present SymPy 1.14.0, no freeform parsing/eval."""
from dataclasses import dataclass
from pathlib import Path
import argparse,json
import sympy as sp
from sympy.solvers.solveset import domain_check

x=sp.Symbol('x',real=True)
class Invalid(ValueError): pass
@dataclass
class Value:
    expression: object
    # Each element = polynomial required nonzero before any simplification.
    exclusions: tuple=()

def const(n,d=1):return {'op':'const','n':n,'d':d}
def var():return {'op':'x'}
def add(*args):return {'op':'add','args':list(args)}
def mul(*args):return {'op':'mul','args':list(args)}
def pow_(b,e):return {'op':'pow','base':b,'exp':e}
def neg(a):return mul(const(-1),a)
def div(a,b):return mul(a,pow_(b,-1))

def finite_nodes(root):
    stack=[(root,0)];count=0
    while stack:
        node,depth=stack.pop();count+=1
        if count>64 or depth>16:raise Invalid('AST budget')
        if not isinstance(node,dict):raise Invalid('node not record')
        op=node.get('op')
        if op=='const':
            if set(node)!= {'op','n','d'} or any(type(node[k]) is not int for k in ('n','d')) or abs(node['n'])>100 or not 1<=node['d']<=100:raise Invalid('constant')
        elif op=='x':
            if set(node)!= {'op'}:raise Invalid('symbol')
        elif op in ('add','mul'):
            if set(node)!= {'op','args'} or not isinstance(node['args'],list) or not 2<=len(node['args'])<=8:raise Invalid('args')
            stack.extend((a,depth+1) for a in node['args'])
        elif op=='pow':
            if set(node)!= {'op','base','exp'} or type(node['exp']) is not int or node['exp']==0 or abs(node['exp'])>8:raise Invalid('exp')
            stack.append((node['base'],depth+1))
        else:raise Invalid('unknown op')
    return count

def checked_fraction(expr):
    num,den=sp.cancel(expr).as_numer_denom()
    for p in (num,den):
        poly=sp.Poly(p,x,domain='QQ')
        if poly.degree()>12 or any(max(abs(int(c.p)),abs(int(c.q)))>10**9 for c in poly.all_coeffs()):raise Invalid('intermediate polynomial budget')
    return num,den

def build(root):
    finite_nodes(root)
    def node(t):
        op=t['op']
        if op=='const':return Value(sp.Rational(t['n'],t['d']))
        if op=='x':return Value(x)
        if op in ('mul','add'):
            args=[node(a) for a in t['args']]
            expr=sp.S.One if op=='mul' else sp.S.Zero
            for v in args:
                expr=expr*v.expression if op=='mul' else expr+v.expression
                checked_fraction(expr)
            return Value(expr,tuple(e for v in args for e in v.exclusions))
        child=node(t['base']);p=t['exp'];excl=child.exclusions
        if p<0:
            num,_=checked_fraction(child.expression)
            if num==0:raise Invalid('division by zero')
            excl=excl+(num,)
        expr=child.expression**p
        checked_fraction(expr)
        return Value(expr,excl)
    return node(root)

def nonzero_requirements(value):
    roots=sp.S.EmptySet
    for expr in value.exclusions:
        rs=sp.solveset(expr,x,domain=sp.S.Reals)
        if rs is not sp.S.EmptySet and not isinstance(rs,sp.FiniteSet):return None
        roots |= rs
    return roots

def check(a,b,domain_excluded=sp.S.EmptySet):
    lhs,rhs=build(a),build(b)
    left,right=nonzero_requirements(lhs),nonzero_requirements(rhs)
    zero=sp.cancel(lhs.expression-rhs.expression)==0
    if not zero:return {'status':'wrong','cancelled_difference':str(sp.cancel(lhs.expression-rhs.expression)),
                        'left_exclusions':str(left),'right_exclusions':str(right)}
    if left is None or right is None:return {'status':'unknown'}
    left=left-domain_excluded;right=right-domain_excluded
    return {'status':'correct' if left==right else 'different_domain',
            'left_exclusions_within_declared_domain':str(left),'right_exclusions_within_declared_domain':str(right),
            'cancelled_difference':'0'}

def run():
    t=var();one=const(1);zero=const(0)
    cases=[
      ('expansion',pow_(add(t,one),2),add(pow_(t,2),mul(const(2),t),one),sp.S.EmptySet,'correct'),
      ('self-division',div(t,t),one,sp.S.EmptySet,'different_domain'),
      ('self-division on nonzero',div(t,t),one,sp.FiniteSet(0),'correct'),
      ('cancel factor',div(add(pow_(t,2),const(-1)),add(t,const(-1))),add(t,one),sp.S.EmptySet,'different_domain'),
      ('cancel on restricted domain',div(add(pow_(t,2),const(-1)),add(t,const(-1))),add(t,one),sp.FiniteSet(1),'correct'),
      ('nested division',div(one,div(one,t)),t,sp.S.EmptySet,'different_domain'),
      ('polynomial different',pow_(t,2),pow_(t,4),sp.S.EmptySet,'wrong'),
      ('domain preserved despite expression becoming zero',mul(zero,pow_(t,-1)),zero,sp.S.EmptySet,'different_domain'),
    ]
    observed={}
    for name,a,b,excluded,expected in cases:
        result=check(a,b,excluded)
        assert result['status']==expected
        observed[name]=result
    invalids=[{'op':'unsupported'},pow_(t,999),const(1,0),{'op':'const','n':True,'d':1},
              {'op':'x','attribute':'extra'},div(one,zero),{'op':'add','args':['not a record',one]},pow_(pow_(t,8),8)]
    invalid_reasons=[]
    for bad in invalids:
        try:build(bad)
        except Invalid as exc:invalid_reasons.append(str(exc))
        else:raise AssertionError('bad AST accepted')
    # Exactly why already-simplified CAS object is insufficient for school-domain questions.
    raw=sp.Mul(x,sp.Pow(x,-1,evaluate=False),evaluate=False)
    assert domain_check(x/x,x,0) and not domain_check(raw,x,0)
    candidates=sp.solveset(x+2-x**2,x,domain=sp.S.Reals)
    actual=sp.solveset(sp.sqrt(x+2)-x,x,domain=sp.S.Reals)
    assert candidates==sp.FiniteSet(-1,2) and actual==sp.FiniteSet(2)
    # A known fixed testing grid can be fooled by a polynomial engineered to vanish there.
    samples=tuple(range(-3,4))
    false_poly=sp.prod(x-i for i in samples)
    assert all(false_poly.subs(x,i)==0 for i in samples)
    assert false_poly.subs(x,4)!=0 and not sp.Poly(false_poly,x).is_zero
    return {'sympy_version':sp.__version__,'case_results':observed,'invalid_AST_cases':invalid_reasons,
            'cas_automatic_domain_erasure':{'simplified':str(x/x),'domain_check_at_zero':domain_check(x/x,x,0),
                                             'unevaluated':str(raw),'domain_check_unevaluated_at_zero':domain_check(raw,x,0)},
            'squaring_extra_root':{'squared_candidates':str(candidates),'actual_real_solution':str(actual)},
            'sampling_counterexample':{'samples':samples,'all_sample_results_zero':True,
                                       'degree':sp.Poly(false_poly,x).degree(),'witness_at_4':int(false_poly.subs(x,4)),
                                       'exact_polynomial_zero':sp.Poly(false_poly,x).is_zero}}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.output:a.output.write_text(data)
    else:print(data,end='')
