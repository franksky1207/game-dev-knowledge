"""Independent toy graphs; 1-WL style refinement vs exact small-graph canonicalization."""
import itertools,random,json
from collections import Counter
from hashlib import sha256
from fractions import Fraction
def H(v):return sha256(repr(v).encode()).hexdigest()
def graph(n,edges,colors=None,directed=False):
 colors=tuple(colors or ['node']*n)
 es=tuple(sorted(set(tuple(e) if directed else tuple(sorted(e)) for e in edges)))
 return n,es,colors,directed
def canonical(g):
 n,es,colors,directed=g
 # Compare exact structural tuples, not hashes. Permute old indices within each equal-color class.
 groups=[tuple(i for i in range(n) if colors[i]==c) for c in sorted(set(colors))]
 ordered_colors=tuple(c for c in sorted(set(colors)) for _ in range(colors.count(c)))
 best=None
 for order in itertools.product(*(itertools.permutations(v) for v in groups)):
  new_to_old=[i for chunk in order for i in chunk]
  old_to_new={v:i for i,v in enumerate(new_to_old)}
  edges=tuple(sorted((old_to_new[u],old_to_new[v]) if directed else tuple(sorted((old_to_new[u],old_to_new[v]))) for u,v in es))
  key=(directed,ordered_colors,edges)
  if best is None or key<best:best=key
 return best
def wl(g,rounds=5):
 n,es,colors,di=g; labels=list(map(H,colors));out=[]
 for k in range(rounds):
  next_labels=[]
  for i in range(n):
   outgoing=[v for u,v in es if u==i]
   incoming=[u for u,v in es if v==i]
   if di:neighbors=(tuple(sorted(labels[j] for j in outgoing)),tuple(sorted(labels[j] for j in incoming)))
   else:neighbors=tuple(sorted(labels[j] for j in outgoing+incoming))
   next_labels.append(H((labels[i],neighbors)))
  labels=next_labels;out.append(sorted(Counter(labels).items()))
 return H((di,out))
def perm(g,seed):
 n,es,cs,di=g;r=random.Random(seed);p=list(range(n));r.shuffle(p); colors=['']*n
 for i,v in enumerate(p):colors[v]=cs[i]
 return graph(n,[(p[u],p[v]) for u,v in es],colors,di)
cycle=graph(6,[(i,(i+1)%6) for i in range(6)])
tri=graph(6,[(0,1),(1,2),(2,0),(3,4),(4,5),(5,3)])
k33=graph(6,itertools.product(range(3),range(3,6)))
prism=graph(6,list(tri[1])+[(i,i+3) for i in range(3)])
flow=graph(3,[(0,1),(1,2)],['given','transform','answer'],True)
reversed_flow=graph(3,[(1,0),(2,1)],['given','transform','answer'],True)
# Identical undirected shape, role labels change semantic target.
role_change=graph(4,[(0,1),(1,2),(1,3)],['answer','given','given','given'])
role_center=graph(4,[(0,1),(1,2),(1,3)],['given','answer','given','given'])
def triangles(g):
 n,edges,colors,directed=g
 edge_set=set(edges)
 return sum(all(tuple(sorted((a,b))) in edge_set for a,b in itertools.combinations(nodes,2)) for nodes in itertools.combinations(range(n),3))
def components(g):
 n,edges,colors,directed=g;remaining=set(range(n));count=0
 while remaining:
  wave={remaining.pop()};count+=1
  while wave:
   adjacent={v for u,v in edges if u in wave}|{u for u,v in edges if v in wave}
   wave=adjacent&remaining;remaining-=wave
 return count
assert triangles(k33)==0 and triangles(prism)==2
assert components(cycle)==1 and components(tri)==2
pairs={}
for name,a,b,expected in [('cycle_vs_disconnected_triangles',cycle,tri,False),('connected_K33_vs_prism',k33,prism,False),('directed_dependency_reversed',flow,reversed_flow,False),('answer_role_center_vs_leaf',role_change,role_center,False),('renamed_cycle',cycle,perm(cycle,9),True)]:
 same=canonical(a)==canonical(b); assert same==expected
 pairs[name]={"exact_same":same,"wl_equal":wl(a)==wl(b)}
for g in [cycle,tri,k33,prism,flow,role_center]:
 for seed in range(40):
  r=perm(g,seed);assert canonical(g)==canonical(r) and wl(g)==wl(r)
# Distinguish exact question fact/target vs narrower family: translation/rescaling of same direction.
variants=[]
for u,v in [(1,2),(2,4),(2,1),(-1,2)]:
 for x0,y0 in [(-1,-1),(0,0),(3,4)]:
  fact=((x0,y0),(x0+u,y0+v));p,q=Fraction(v,u).as_integer_ratio()
  variants.append({"fact":fact,"slope_family":(p,q)})
assert len({v['fact'] for v in variants})==12
assert len({v['slope_family'] for v in variants})==3
print(json.dumps({"pairs":pairs,"independent_invariants":{"cycle_components":components(cycle),"triangles_components":components(tri),"k33_triangle_count":triangles(k33),"prism_triangle_count":triangles(prism)},"permutation_invariance_cases":240,"slope_variants":{"exact":12,"families":3}},indent=2))
