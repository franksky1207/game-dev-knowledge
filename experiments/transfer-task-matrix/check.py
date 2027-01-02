from fractions import Fraction as F
from itertools import product
import json
TYPES=('direct','inverse','affine_nonzero')
CONTEXTS=('workshop','library','exhibit')
FORMATS=('table','prose','graph')
X=(2,3,4); TARGET=5
def author_value(t,k,x):
    return F(k*x) if t=='direct' else F(k,x) if t=='inverse' else F(k*x+3)
def author(t,k,npoints=3):
    return [(F(x),author_value(t,k,x)) for x in X[:npoints]],author_value(t,k,TARGET)
def fit(data,t):
    (x,y),(z,w)=data[:2]
    if t=='direct':
        k=y/x;fun=lambda v:k*v
    elif t=='inverse':
        k=x*y;fun=lambda v:k/v
    else:
        k=(w-y)/(z-x);b=y-k*x
        if b==0:return None
        fun=lambda v:k*v+b
    return fun if all(fun(x)==y for x,y in data) else None
def unvalidated_answer(data,t):
    # Shortcut chooses a rule by context and only uses enough data to instantiate it.
    # 'affine' calculation can accidentally solve direct tasks despite wrong classification.
    (x,y),(z,w)=data[:2]
    if t=='direct':return y/x*TARGET
    if t=='inverse':return x*y/TARGET
    k=(w-y)/(z-x);b=y-k*x
    return k*TARGET+b

def matrix(rows):
    models=('context_shortcut','format_shortcut','relation_check')
    counts={m:{'classification_correct':0,'answer_correct':0,'false_classification_correct_answer':0} for m in models}
    ambiguities=0; two_point_amb=0
    for context,fmt,t,k in rows:
        data,y=author(t,k)
        cand={v:fit(data,v) for v in TYPES}
        feasible=[v for v,fn in cand.items() if fn is not None]
        if len(feasible)!=1:ambiguities+=1;continue
        assert feasible==[t] and cand[t](TARGET)==y
        candidates_2=[v for v in TYPES if fit(data[:2],v) is not None]
        two_point_amb+=len(candidates_2)>1
        predicted={'context_shortcut':TYPES[CONTEXTS.index(context)],
                   'format_shortcut':TYPES[FORMATS.index(fmt)],'relation_check':feasible[0]}
        for model,chosen in predicted.items():
            answer=cand[t](TARGET) if model=='relation_check' else unvalidated_answer(data,chosen)
            cls=chosen==t; correct=answer==y
            counts[model]['classification_correct']+=cls;counts[model]['answer_correct']+=correct
            counts[model]['false_classification_correct_answer']+=(not cls and correct)
    return {'n':len(rows),'ambiguous_three_points':ambiguities,'ambiguous_two_points':two_point_amb,'models':counts}

def main():
    train=[(CONTEXTS[i],FORMATS[i],TYPES[i],k) for i in range(3) for k in (2,3)]
    test=list(product(CONTEXTS,FORMATS,TYPES,(4,5,6)))
    out={'training_correlated_surface':matrix(train),'test_crossed_surface_structure':matrix(test)}
    assert out['training_correlated_surface']['models']['context_shortcut']['classification_correct']==len(train)
    assert out['test_crossed_surface_structure']['models']['relation_check']['answer_correct']==len(test)
    data,y=author('inverse',6)
    out['inverse_two_point_example']={'observations':[[str(v) for v in pair] for pair in data],
      'two_point_candidates_and_target':{t:str(fit(data[:2],t)(TARGET)) for t in TYPES if fit(data[:2],t)},
      'three_point_candidates':[t for t in TYPES if fit(data,t)],'true_target':str(y)}
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
