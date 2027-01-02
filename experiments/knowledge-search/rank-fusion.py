#!/usr/bin/env python3
"""Small ranking-fusion comparison, no model or external dependency."""
import collections, importlib.util, json, statistics
from pathlib import Path
R=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('search',R/'tools/search-knowledge.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
REF='3993eca837d2fe41870b04450b3f38b9ee6d77ca'
pairs=s.corpus(R,REF); chunks=[c for p,t in pairs for c in s.chunks(p,t)]
# These are earlier independent AI annotations, not newly tuned target labels.
qsets=[json.loads((Path(__file__).parent / p).read_text()) for p in ('holdout.json','holdout74.json')]
models={'bigram':s.BM25(chunks,title_weight=3),'trigram':s.BM25(chunks,title_weight=3,chinese=3),'document':s.BM25(s.full_docs(pairs))}
def rank(m,q):
    return [d['path'] for _,d in m.rank(q,20)]
def fuse(lists,k=60):
    scores=collections.defaultdict(float)
    for l in lists:
        for position,d in enumerate(l,1): scores[d]+=1/(k+position)
    return sorted(scores,key=lambda d:(-scores[d],d))
out=[]
for qs in qsets:
    rows=[]
    for x in qs:
        q=x['query'];relevant=x['relevant'];a,b,c=[rank(m,q) for m in models.values()]
        variants=dict(bigram=a,trigram=b,document=c,rrf2=fuse([a,b]),rrf3=fuse([a,b,c]),duplicated=fuse([a,b,b]))
        result={name:dict(top5=v[:5],rr=next((1/(i+1) for i,d in enumerate(v[:5]) if d in relevant),0)) for name,v in variants.items()}
        rows.append(dict(query=q,relevant=relevant,results=result))
    pos=[x for x in rows if x['relevant']]
    out.append(dict(positive=len(pos),summary={n:dict(top1=sum(x['results'][n]['rr']==1 for x in pos),recall_first3=sum(x['results'][n]['rr']>=1/3 for x in pos),mrr5=round(statistics.mean(x['results'][n]['rr'] for x in pos),4)) for n in variants},rows=rows))
print(json.dumps(dict(ref=REF,documents=len(pairs),segments=len(chunks),lists_depth=20,k=60,groups=out),ensure_ascii=False,indent=2))
