"""Synthetic information projections and skill contracts. Not a learner/cognition model."""
from fractions import Fraction as F
from collections import Counter
import itertools,json

worlds=[(m,b) for m,b in itertools.product(range(-2,3),range(-2,3))]
def facts(w):
 m,b=w
 return {"image_graph":(b,2*m+b),"points":((0,b),(2,2*m+b)),"single_point":(0,b),
         "rise_run":(2*m,2),"slope":m,"intercept":b}
rules=[
 ("read_graph",("image_graph",),"points",lambda g:((0,g[0]),(2,g[1]))),
 ("form_differences",("points",),"rise_run",lambda ps:(ps[1][1]-ps[0][1],ps[1][0]-ps[0][0])),
 ("compute_ratio",("rise_run",),"slope",lambda pair:F(pair[0],pair[1])),
]
projections={"graph":("image_graph",),"spoken_coordinates":("points",),
 "text_rise_run":("rise_run",),"answer_as_description":("points","slope"),"one_point_only":("single_point",)}
def closure(givens,enabled):
 current=dict(givens)
 while True:
  change=False
  for skill,needs,provides,fn in rules:
   if skill in enabled and provides not in current and all(k in current for k in needs):
    current[provides]=fn(*(current[n] for n in needs));change=True
  if not change:return current
def observe(projection,w):
 f=facts(w)
 return tuple(f[k] for k in projection)
def target_set(projection,w,target):
 obs=observe(projection,w)
 return {facts(v)[target] for v in worlds if observe(projection,v)==obs}
def partition(projection):
 # An observation partition of finite candidate worlds, not psychological effort.
 d={}
 for w in worlds:d.setdefault(observe(projection,w),[]).append(w)
 return sorted(tuple(v) for v in d.values())
skills={r[0] for r in rules}
summary={}
for name,projection in projections.items():
 c=Counter()
 for w in worlds:
  vals={k:facts(w)[k] for k in projection}
  target=facts(w)['slope'];sols=target_set(projection,w,'slope');assert target in sols
  c['uniquely_determined']+=len(sols)==1
  full=closure(vals,skills)
  if 'slope' in full: assert full['slope']==target
  c['slope_available_with_all_declared_skills']+='slope' in full
  for skill in sorted(skills):
   c['slope_available_without_'+skill]+='slope' in closure(vals,skills-{skill})
 c['information_partition_same_as_graph']=int(partition(projection)==partition(projections['graph']))
 summary[name]=dict(c)
assert summary['spoken_coordinates']['uniquely_determined']==25
assert summary['spoken_coordinates']['information_partition_same_as_graph']==1
assert summary['spoken_coordinates']['slope_available_without_read_graph']==25
assert summary['spoken_coordinates']['slope_available_without_compute_ratio']==0
assert summary['answer_as_description']['information_partition_same_as_graph']==1
assert summary['answer_as_description']['slope_available_without_compute_ratio']==25
assert summary['text_rise_run']['uniquely_determined']==25
assert summary['text_rise_run']['information_partition_same_as_graph']==0
assert summary['one_point_only']['uniquely_determined']==0
print(json.dumps({'candidate_worlds':len(worlds),'skills':sorted(skills),'results':summary},indent=2))
