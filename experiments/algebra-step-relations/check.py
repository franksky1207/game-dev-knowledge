"""Algebra step relations using typed, trusted authored SymPy expressions only."""
import sympy as S
import json
x=S.Symbol("x",real=True)
R=S.S.Reals
def solve(expr,domain):
    return S.solveset(expr,x,domain=domain)
def relation(a,b):
    if isinstance(a,S.ConditionSet) or isinstance(b,S.ConditionSet):return "unknown"
    p,q=(a-b).is_empty,(b-a).is_empty
    if p is True and q is True:return "equivalent"
    if p is True and q is False:return "expanded_candidates"
    if p is False and q is True:return "lost_candidates"
    if p is False and q is False:return "changed_both"
    return "unknown"

cases=[
# name, previous expr==0, next expr==0, previous domain, next domain, expected
("factor equivalent",x*x-4,(x-2)*(x+2),R,R,"equivalent"),
("square both sides",x-2,x*x-4,R,R,"expanded_candidates"),
("divide by x",x*(x-2),x-2,R,R,"lost_candidates"),
("clear denominator preserve original x!=1",(x*x-1)/(x-1)-2,x*x-1-2*(x-1),R-S.FiniteSet(1),R-S.FiniteSet(1),"equivalent"),
("clear denominator silently enlarge",(x*x-1)/(x-1)-2,x*x-1-2*(x-1),R-S.FiniteSet(1),R,"expanded_candidates"),
("square root equation candidate extra",S.sqrt(x+2)-x,x*x-x-2,S.Interval(-2,S.oo),S.Interval(-2,S.oo),"expanded_candidates"),
("same set different multiplicity",(x-3)**2,x-3,R,R,"equivalent"),
("drop root but add other",x*(x-2),x*(x-3),R,R,"changed_both"),
("domain enlargement changes all solutions",x/x-1,S.Integer(0),R-S.FiniteSet(0),R,"expanded_candidates"),
("same roots different expression domain",x-2,x-2,R-S.FiniteSet(1),R,"equivalent"),
("correct finite root set with limited domain",x*x-4,x-2,S.Interval(0,S.oo),S.Interval(0,S.oo),"equivalent"),
]
result=[]
for name,ea,eb,da,db,want in cases:
    a,b=solve(ea,da),solve(eb,db)
    got=relation(a,b);assert got==want,(name,got)
    result.append({"name":name,"previous":str(a),"next":str(b),"relation":got,"extra":str(b-a),"lost":str(a-b),"domain_changed": da!=db})
# A result with conditions cannot be guessed as correct/incorrect.
assert relation(S.ConditionSet(x,S.Eq(x+S.sin(x),0),R),S.FiniteSet(0))=="unknown"
print(json.dumps({"sympy":S.__version__,"cases":result,"unknown_case":"unevaluated ConditionSet explicitly routed to unknown"},indent=2))
